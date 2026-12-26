"""Resolve explicit target and compile its declared scope before investigation.

This proves an address and a reproducible ticket scope, not a value or live UI
state. Only an executed, exactly matching compiled recreation proves a number.
"""
from copy import deepcopy
from .estate_graph_contract import digest


class TargetNeedsInput(ValueError):
    """A catalog selection or scope needs clarification, before any model turn."""
    def __init__(self, reason, question):
        super().__init__(reason)
        self.question = question

    def run(self):
        return {'status': 'NEEDS_INPUT', 'business': self.question['question'],
                'question': deepcopy(self.question), 'stop': str(self)}


class TargetSetupBlocked(ValueError):
    """An unsupported retained definition is a setup fault, not missing user input."""
    def run(self):
        return {'status':'BLOCKED','business':'The supplied target and filters were retained, but their scope could not be compiled. This estate needs a setup check.',
                'stop':str(self)}


def confirm(factory, case):
    try:
        return _confirm(factory, case)
    except ValueError as error:
        from .guided_intake import Catalog
        catalog = Catalog(factory.graph.intake_catalog())
        intake = case['intake']
        report, page, visual = (intake.get(k) for k in ('report', 'page', 'visual'))
        if report not in {r['id'] for r in catalog.reports()}:
            field, choices = 'report', catalog.reports()
        elif page not in {p['id'] for p in catalog.pages(report)}:
            field, choices = 'page', catalog.pages(report)
        else:
            visuals = catalog.visuals(report, page)
            selected = next((v for v in visuals if v['id'] == visual), None)
            if selected is None:
                field, choices = 'visual', visuals
            elif not intake.get('measure') and len(selected.get('measures', [])) > 1:
                field, choices = 'measure', selected['measures']
            else:
                field, choices = 'intake_details', []
        choices = [{'id': r['id'], 'name': r['name']} for r in choices]
        reason=str(error)
        if hasattr(error,'choices'):
            field='filter_field';choices=deepcopy(error.choices)
            text='Which report field does the filter '+str(error.field)+' refer to? The supplied value is retained.'
            raise TargetNeedsInput(reason,{'question':text,'text':text,'fields':[{'field':field,'choices':choices}],'choices':choices}) from error
        if not choices:
            if reason=='CANDIDATE_FILTER_COLUMN_NOT_BOUND':
                names=', '.join(str(f.get('field','')) for f in intake.get('details',{}).get('filters',[]))
                text='Which report field does this filter refer to: '+names+'? The supplied values are retained.'
            elif reason=='CANDIDATE_CELL_NOT_UNIQUE':
                text='Which row, column or total in the selected visual should I check? The page and filters are retained.'
            elif reason.startswith('CANDIDATE_RELATIVE_DATE_'):
                text='What exact start and end dates does this relative date filter cover? The named page, visual and other filters are retained.'
            elif reason=='CANDIDATE_INTERACTIVE_OR_RELATIVE_SCOPE_UNESTABLISHED':
                text='Which bookmark or highlighted selection was applied, and what exact dates does it cover? The named page and visual are retained.'
            elif reason=='CANDIDATE_DECLARED_SCOPE_UNSUPPORTED' and 'filters' not in intake.get('details',{}):
                text='Which filters were selected on this page? List their values, or confirm that all filters were cleared. The page and visual are retained.'
            else:raise TargetSetupBlocked(reason) from error
        else:text='Please choose the '+field+' before investigation starts.'
        raise TargetNeedsInput(str(error), {'question': text, 'text': text,
            'fields': [{'field': field, 'choices': choices}], 'choices': choices}) from error


def _confirm(factory, case):
    from .guided_intake import Catalog
    catalog = Catalog(factory.graph.intake_catalog())
    intake = case['intake']
    if intake.get('table') and not intake.get('report'):
        return None  # A source-table ticket has no report scope to invent.
    visual = intake.get('visual')
    if not visual or not intake.get('report') or not intake.get('page'):
        raise ValueError('TICKET_TARGET_SELECTION_REQUIRED_BEFORE_INVESTIGATION')
    matches = [v for v in catalog.visuals(intake['report'], intake['page']) if v['id'] == visual]
    if len(matches) != 1:
        raise ValueError('TICKET_TARGET_OUTSIDE_SELECTED_PAGE')
    metrics = matches[0].get('measures', [])
    measure = intake.get('measure')
    if not measure and len(metrics) == 1:
        measure = metrics[0]['id']
    if not measure or measure not in {m['id'] for m in metrics}:
        raise ValueError('TICKET_MEASURE_SELECTION_REQUIRED_BEFORE_INVESTIGATION')
    if not factory.candidate_query_for:
        raise ValueError('TICKET_SCOPE_COMPILER_REQUIRED')
    plan = factory.candidate_query_for(catalog, visual, intake, measure_id=measure)
    if any(plan['intake'].get(k) != intake.get(k) for k in ('report', 'page', 'visual')):
        raise ValueError('TICKET_SCOPE_COMPILER_CHANGED_TARGET')
    scope = {'target': visual, 'measure': measure,
             'filters': deepcopy(plan['scope_evidence']['restrictions']),
             'ask_back_choice': {k: intake[k] for k in ('report', 'page', 'visual')}}
    return {'kind': 'TICKET_TARGET_CONFIRMATION', 'version': 'ticket-target/1',
            'scope': scope, 'intake_hash': digest(intake), 'layer': plan['layer'],
            'query': plan['query'], 'scope_evidence': deepcopy(plan['scope_evidence']),
            'native_addresses': {k: catalog.nodes[intake[k]].get('properties', {}).get('asset_id')
                                 for k in ('report', 'page', 'visual')},
            'qualification': 'Confirmed ticket reconstruction; live interactive page state was not read.',
            'instruction': 'Run this compiled recreation unchanged to establish the ticket quantity. '
                           'Other exploratory queries are allowed but do not prove this target scope.'}


def query_proof(query, context):
    confirmation = context.get('target_confirmation')
    if (not confirmation or query.get('status') != 'SUCCEEDED' or query.get('truncated')
            or query.get('layer') != confirmation['layer'] or query.get('purpose') != 'recreate'):
        return None
    from .investigative_queries import validate
    layer = context['layers'][query['layer']]
    try:
        actual = validate(query['text'], layer)
        expected = validate(confirmation['query'], layer)
    except (ValueError, KeyError):
        return None
    if (actual['query'], actual.get('parameters', []), actual['asset_ids']) != (
            expected['query'], expected.get('parameters', []), expected['asset_ids']):
        return None
    return {**deepcopy(confirmation['scope']), 'verified': True,
            'basis': 'EXACT_COMPILED_TICKET_RECONSTRUCTION',
            'native_addresses':deepcopy(confirmation['native_addresses']),
            'intake_hash': confirmation['intake_hash']}


def recorded_query_proof(query, context):
    """Project a retained proof without executing the compiler in the portal."""
    confirmation=context.get('target_confirmation')
    proof=query.get('scope_evidence')
    if (not isinstance(confirmation,dict) or not isinstance(proof,dict)
            or query.get('status')!='SUCCEEDED' or query.get('truncated')
            or query.get('purpose')!='recreate' or query.get('layer')!=confirmation['layer']
            or proof.get('verified') is not True
            or proof.get('basis')!='EXACT_COMPILED_TICKET_RECONSTRUCTION'
            or proof.get('intake_hash')!=confirmation['intake_hash']
            or proof.get('native_addresses')!=confirmation['native_addresses']
            or any(proof.get(k)!=v for k,v in confirmation['scope'].items())):
        return None
    return deepcopy(proof)


def resolution(args, case):
    confirmation = case['context'].get('target_confirmation')
    if not confirmation or confirmation['intake_hash'] != digest(case['intake']):
        return None
    from .primary_verification import query_references
    cited = query_references(case, args.get('evidence_ids', []))
    queries = [q for q in case['queries'] if q['id'] in cited and query_proof(q, case['context'])]
    if not queries:
        return None
    selected = confirmation['scope']['target']
    rows=queries[0].get('result',{}).get('rows',[])
    value=next(iter(rows[0].values())) if len(rows)==1 and len(rows[0])==1 else None
    return {'selected': selected, 'matches': [selected], 'exhaustive': True,
            'reason': 'EXPLICIT_TARGET', 'basis': 'CONFIRMED_TICKET_SCOPE_AND_CITED_RECREATION',
            'observations': [{'candidate': selected, 'status': 'SUCCEEDED',
                              'evidence_id': queries[0]['id'],'value':value}]}
