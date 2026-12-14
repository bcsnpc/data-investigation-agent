"""Coverage checks over admitted scope and cited reads; no semantic guesses."""
from .primary_verification import no_comparison, query_references


def conditional_definition(args, case, resolution):
    """Explain measured alternatives without selecting one on the user's behalf."""
    intake = case['intake']
    issue = intake.get('classified_issue_type') or intake.get('issue_type')
    if (issue != 'HOW_IS_THIS_CALCULATED' or intake.get('reported_figure')
            or not no_comparison(intake) or args.get('selected_target') is not None
            or args.get('verdict_class') != 'AS DESIGNED'
            or args.get('verdict') not in ('as designed', 'definition explained')
            or not args.get('undecided')):
        return False
    inventory = case['context'].get('candidate_inventory', {})
    from .intake_candidates import select_unique
    exact_definition=False
    if not inventory.get('exhaustive'):
        from .delivery_references import calculation_measure
        measure=calculation_measure(case['context'],args)
        node=next((n for n in case['context'].get('path',{}).get('nodes',[])
                   if n['id']==measure and n['kind']=='MEASURE'),{})
        asset=node.get('properties',{}).get('asset_id')
        references=query_references(case,args['evidence_ids'])
        exact_definition=bool(asset and any(q['id'] in references and q.get('status')=='SUCCEEDED'
            and asset in q.get('asset_ids',[]) for q in case['queries']) and any(
                case['evidence'].get(i,{}).get('kind')=='RETAINED_DEFINITION_REFERENCE'
                and case['evidence'][i].get('asset_id')==asset for i in args['evidence_ids']))
        if not exact_definition:return False
    # Pure definition of an exact admitted measure does not assert that the
    # bounded inventory covers every visual. Keep its incompleteness recorded.
    checked = select_unique({**inventory,'exhaustive':bool(inventory.get('exhaustive') or exact_definition)}, resolution.get('observations', []), None)
    if not checked['exhaustive'] or checked['selected'] is not None:
        return False
    references = query_references(case, args['evidence_ids'])
    queries = {q['id']: q for q in case['queries']}
    return all(o['evidence_id'] in references
               and queries.get(o['evidence_id'], {}).get('status') == 'SUCCEEDED'
               for o in checked['observations'])


def explicit_observed_target(args, case):
    """Reuse a cited native measure read for an already explicit target.

    This binds identity and a proven scope, never causal correctness.
    Ambiguous inventories still require the normal candidate-check tool.
    """
    from .intake_candidates import select_unique
    from .primary_verification import direct_row_measure_column
    context = case['context']
    inventory = context.get('candidate_inventory', {})
    if not inventory.get('exhaustive') or len(inventory.get('candidates', [])) != 1:
        return None
    candidate = inventory['candidates'][0]
    identity = candidate['id']
    explicit = context.get('explicit_target', {})
    field = next((f for f in ('visual', 'measure') if explicit.get(f) == identity), None)
    if (not field or case['intake'].get(field) != identity
            or candidate.get('explicit', {}).get(field) != identity):
        return None
    path = context.get('path', {})
    nodes = {n['id']: n for n in path.get('nodes', [])}
    measures = ({identity} if field == 'measure' else {
        e['target'] for e in path.get('edges', [])
        if e.get('source') == identity and e.get('kind') == 'COMPUTED_FROM'
        and nodes.get(e.get('target'), {}).get('kind') == 'MEASURE'})
    if len(measures) != 1:
        return None
    measure_id = next(iter(measures))
    stated_measure = case['intake'].get('measure') or (case['intake'].get('details') or {}).get('measure')
    if (stated_measure and stated_measure != measure_id) or (explicit.get('measure') and explicit['measure'] != measure_id):
        return None
    asset = nodes.get(measure_id, {}).get('properties', {}).get('asset_id')
    if not asset:
        return None
    cited = query_references(case, args.get('evidence_ids', []))
    observations = []
    for query in case.get('queries', []):
        if (query['id'] not in cited or query.get('status') != 'SUCCEEDED'
                or query.get('purpose') != 'recreate' or query.get('truncated')):
            continue
        layer = context.get('layers', {}).get(query.get('layer'), {})
        rows = query.get('result', {}).get('rows', [])
        if layer.get('dialect') != 'DAX' or len(rows) != 1 or not isinstance(rows[0], dict):
            continue
        column = direct_row_measure_column(query, layer, asset, rows[0])
        from .adapters.saved_target_scope import unfiltered_recreation
        if column is not None and unfiltered_recreation(case, candidate, query, asset):
            observations.append({'candidate': identity, 'status': 'SUCCEEDED',
                                 'evidence_id': query['id'], 'value': rows[0][column],
                                 'truncated': False})
    if not observations:
        return None
    result = select_unique(inventory, observations, case['intake'].get('reported_figure'))
    if result.get('reason') != 'EXPLICIT_TARGET' or result.get('selected') != identity:
        return None
    return {**result, 'basis': 'EXPLICIT_TARGET_CITED_NATIVE_RECREATION'}


def canonical_selected_target(args,case):
    """Fill an omitted field only from the code's unique cited value match."""
    if args.get('selected_target') is not None:return args,None
    from .ticket_target_confirmation import resolution as confirmed_resolution
    confirmed=confirmed_resolution(args,case)
    if confirmed:return {**args,'selected_target':confirmed['selected']}, {'basis':confirmed['basis'],'selected':confirmed['selected']}
    checks=[r['result']for r in case['evidence'].values()if r.get('tool')=='check_target_candidates']
    if not checks:
        resolution = explicit_observed_target(args, case)
        if resolution:
            return {**args, 'selected_target': resolution['selected']}, {
                'basis': resolution['basis'], 'selected': resolution['selected'],
                'query_id': resolution['observations'][0]['evidence_id']}
        return args, None
    resolution=checks[-1];selected=resolution.get('selected')
    if (not selected or not resolution.get('exhaustive')
            or resolution.get('reason')!='UNIQUE_VALUE_MATCH'
            or resolution.get('matches')!=[selected]):return args,None
    references=query_references(case,args['evidence_ids'])
    observed=[o for o in resolution.get('observations',[])if o['candidate']==selected]
    if len(observed)!=1 or observed[0].get('evidence_id')not in references:return args,None
    return {**args,'selected_target':selected},{'basis':'UNIQUE_CITED_NATIVE_VALUE_MATCH','selected':selected,
        'query_id':observed[0]['evidence_id']}


def candidate_resolution(args, case):
    if not case['context'].get('candidate_inventory'):
        return None
    from .ticket_target_confirmation import resolution as confirmed_resolution
    confirmed=confirmed_resolution(args,case)
    if confirmed and args.get('selected_target')==confirmed['selected']:return confirmed
    checks = [r['result'] for r in case['evidence'].values()
              if r.get('tool') == 'check_target_candidates']
    if not checks:
        resolution = explicit_observed_target(args, case)
        if resolution and args.get('selected_target') == resolution['selected']:
            return resolution
        if (args.get('selected_target') is None and args.get('verdict_class')=='UNRESOLVED'
                and args.get('verdict')=='not found' and args.get('undecided')):
            refs=query_references(case,args['evidence_ids'])
            if any(q['id']in refs and q.get('status')=='SUCCEEDED' for q in case['queries']):
                return {'selected':None,'matches':[],'exhaustive':False,'observations':[],
                        'reason':'UNMEASURED_TARGET_EXPLICIT_HANDOFF'}
        raise ValueError('CHECK_TARGET_CANDIDATES_BEFORE_CONCLUSION')
    resolution = checks[-1]
    if args['selected_target'] != resolution.get('selected'):
        raise ValueError('TARGET_NOT_A_UNIQUE_OBSERVED_MATCH')
    unresolved = (args.get('verdict_class') == 'UNRESOLVED'
                  if case['context'].get('conclusion_contract') == 'question-first-v1'
                  else args.get('verdict') == 'not found')
    if (resolution.get('selected') is None and not unresolved
            and not conditional_definition(args, case, resolution)):
        raise ValueError('UNSELECTED_TARGET_REQUIRES_SIDE_BY_SIDE_FINDINGS_AND_EXACT_UNDECIDED_DISTINCTION')
    return resolution


def source_comparison_required(intake):
    # Authoritative comparison fields, not incidental words such as "source
    # rows" in a calculation explanation or "application load" in a job name.
    return any((intake.get(field) or {}).get('kind') == 'SOURCE_SYSTEM'
               for field in ('compared_with', 'comparison_context'))


def source_comparison(args, case):
    if source_comparison_required(case['intake']):
        from .adapters.source_comparison import require_source_read
        require_source_read(args,case)
