"""Evidence-only display projections. Never plans, reads, evaluates or changes a verdict."""
from copy import deepcopy
from datetime import datetime, timezone
import logging
import json
import re


def plain(value):
    text = str(value or '')
    text = re.sub(r'\b(?:native|query|case-evidence):[^\s,;)]+', '', text)
    text = re.sub(r'\b[0-9a-f]{8}-[0-9a-f-]{27,}\b|\b(?=[0-9a-f]*[a-f])[0-9a-f]{9,}\b', '', text, flags=re.I)
    text = re.sub(r'[_ ](?=[0-9a-f]{6,8}\b)(?=[0-9a-f]*[a-f])[0-9a-f]{6,8}\b', '', text, flags=re.I)
    return re.sub(r'\s+', ' ', text.replace('{', '').replace('}', '')).strip()


def role(layer, context):
    if layer == (context.get('system_of_record') or {}).get('layer'): return 'Source app'
    label = context.get('layers', {}).get(layer, {}).get('label', layer) or ''
    if str(context.get('layers',{}).get(layer,{}).get('dialect','')).upper() == 'DAX': return 'Model'
    for word, name in [('bronze', 'Bronze'), ('raw', 'Bronze'), ('silver', 'Silver'),
                       ('gold', 'Gold'), ('mart', 'Gold'), ('model', 'Model'), ('semantic', 'Model')]:
        if word in label.lower(): return name
    if any(o.get('kind') == 'SemanticModel' for o in context.get('layers', {}).get(layer, {}).get('objects', [])): return 'Model'
    return plain(label)


def native_name(item):
    if item.get('name'):return item['name']
    metadata=item.get('metadata',{})
    name=metadata.get('name')
    return '.'.join(x for x in (metadata.get('schema_name'),name) if x) if name else ''


def query(row, context):
    rows = (row.get('result') or {}).get('rows')
    label = role(row.get('layer'), context)
    objects = {o['id']: o for x in context.get('layers', {}).values() for o in x.get('objects', []) if o.get('id')}
    names = [native_name(objects[a]) for a in row.get('asset_ids', []) if a in objects]
    container=context.get('layers',{}).get(row.get('layer'),{}).get('label','')
    # The sealed worker result already contains the compiler's proof. Display
    # must not import the engine/compiler or retrospectively re-run it.
    from .ticket_target_confirmation import recorded_query_proof
    proof=recorded_query_proof(row,context)
    return dict(id=row.get('id'), kind='DAX' if re.match(r'\s*(EVALUATE|DEFINE)', row.get('text', ''), re.I) else 'SQL',
                layer=label, native_layer=row.get('layer'), object=plain(' / '.join(dict.fromkeys([container,*names]))) or label,
                text=row.get('executed_text') or row.get('text'), duration_seconds=row.get('duration_seconds'),
                rows=deepcopy(rows[:5]) if isinstance(rows, list) else [],
                row_count=row.get('row_count', len(rows) if isinstance(rows, list) else None),
                status=row.get('status'), error_class=row.get('error_type'), error=plain(row.get('error')),
                purpose=row.get('purpose'), asset_ids=row.get('asset_ids', []), read_only=True,
                **({'scope_evidence':proof} if proof else {}))


def definitions(case):
    """Only content actually returned to a tool; retained references alone aren't reads."""
    found = []
    def contents(value):
        if not isinstance(value, dict): return
        for key in ('content', 'expression', 'excerpt', 'text'):
            text = value.get(key)
            if isinstance(text, str) and text:
                yield text
        for key in ('result', 'retained_native_definition'):
            if isinstance(value.get(key), dict): yield from contents(value[key])
    for identity, item in case.get('evidence', {}).items():
        if item.get('tool') not in ('get_evidence', 'get_definition', 'read_definition', 'get_measure_definition', 'get_transformation_definition'): continue
        value = item.get('result', {})
        for text in contents(value):
            # Exact source expressions, never a UI reconstruction of code. Full JSON stays raw.
            if text.lstrip().startswith(('{', '[')): continue
            spans = [n.get('provenance',{}).get('span',{}) for n in case.get('context',{}).get('path',{}).get('nodes',[])
                     if n.get('provenance',{}).get('source_id') == value.get('asset_id')]
            excerpts = [text[s['start']:s['end']] for s in spans if s.get('kind')=='TEXT' and
                        isinstance(s.get('start'),int) and isinstance(s.get('end'),int)]
            if excerpts: text = '\n\n'.join(dict.fromkeys(excerpts))
            if '{' in text or '}' in text: continue  # full serialized definitions stay behind raw
            found.append(dict(id=identity, kind='definition', object=plain(value.get('name') or item['tool']),
                              text=text, read_only=True, rows=[], row_count=None))
    unique = {x['id'] + x['text']: x for x in found}
    return list(unique.values())


def graph(context, queries=()):
    path = context.get('path') or {}
    nodes = path.get('nodes', [])
    all_nodes = {n['id']: n for n in nodes}
    owners = {}
    assets = {}
    for lid, layer in context.get('layers', {}).items():
        for item in layer.get('objects', []):
            assets[item['id']] = (lid, item)
            owners.setdefault(item['id'].split('/table/')[0], lid)
    result = []
    for n in nodes:
        if n.get('kind') in ('COLUMN', 'MODEL'): continue
        asset = n.get('properties', {}).get('asset_id', '')
        lid = assets.get(asset, (owners.get(n.get('owner')), {}))[0]
        layer = 'Report' if n['kind'] == 'VISUAL' else 'Model' if n['kind'] == 'MEASURE' else role(lid, context) if lid else ('Build step' if n['kind'] == 'QUERY_STEP' else '')
        if n.get('owner') in {x.get('owner') for x in nodes if x.get('kind')=='MODEL'}: layer='Model' if n['kind']!='VISUAL' else 'Report'
        full_name=' / '.join(x for x in (context.get('layers',{}).get(lid,{}).get('label'),n['label']) if x)
        result.append(dict(id=n['id'], label=plain(n['label']), full_name=plain(full_name), layer=layer, layer_id=lid, asset_id=asset, kind=n['kind'],
                           provenance=deepcopy(n.get('provenance', {})), state='unchecked'))
    visible = {n['id'] for n in result}
    edges = []
    # Collapse intermediary column nodes only along actual directed native edges.
    adjacent = {}
    for e in path.get('edges', []): adjacent.setdefault(e['source'], []).append(e)
    for node in result:
        pending = [(node['id'], [])]; seen = set()
        while pending:
            identity, proofs = pending.pop()
            if identity in seen: continue
            seen.add(identity)
            for edge in adjacent.get(identity, []):
                target = edge['target']; proof = proofs + [edge.get('provenance', {})]
                if target in visible and target != node['id']:
                    edges.append(dict(source=node['id'], target=target, traced=True, provenance=proof))
                elif all_nodes.get(target, {}).get('kind') == 'COLUMN': pending.append((target, proof))
    # Objects actually queried but absent from the declared graph remain disconnected.
    for row in queries:
        for asset in row.get('asset_ids', []):
            if any(n.get('asset_id') == asset for n in result): continue
            item = assets.get(asset, (row.get('layer'), {}))[1]
            if not item: continue
            result.append(dict(id=asset, asset_id=asset, label=plain(native_name(item)), layer_id=row.get('layer'), layer=role(row.get('layer'), context), state='unchecked'))
    return dict(nodes=result, edges=edges, gaps=deepcopy(path.get('stops', [])),
                layers={lid:role(lid,context) for lid in context.get('layers',{})},
                objects={identity:{'id':identity,'asset_id':identity,'label':plain(native_name(item)),
                         'layer':role(lid,context),'layer_id':lid} for identity,(lid,item) in assets.items()},
                qualification='Native definition dependencies; execution and freshness require separate evidence.')


def estate_graph(value, estate):
    """Display roles from exact configured native addresses, never fuzzy object names."""
    value=deepcopy(value)
    aliases={'source':'Source app','bronze':'Bronze','silver':'Silver','gold':'Gold','model':'Model','report':'Report'}
    configured={}
    connectors={c['id']:c for c in estate.get('connectors',[])}
    for name,layer in estate.get('layers',{}).items():
        addresses=list(layer.get('objects',[]))
        for ref in layer.get('connectors',[]):
            connector=connectors.get(ref,{})
            if connector.get('kind','').endswith('-sql'):
                addresses.extend(connector.get('objects',[]))
        for asset in addresses:
            root=asset.split('/table/')[0] if '/table/' in asset else asset.split('/object/')[0]
            configured.setdefault(root,set()).add(aliases.get(name,name))
    for node in value.get('nodes',[]):
        asset=node.get('asset_id','')
        root=asset.split('/table/')[0] if '/table/' in asset else asset.split('/object/')[0]
        roles=configured.get(root,set())
        if roles:
            node['layer']=' / '.join(sorted(roles,key=lambda x:list(aliases.values()).index(x) if x in aliases.values() else 99))
            if node.get('layer_id'):value['layers'][node['layer_id']]=node['layer']
        elif node.get('kind')=='VISUAL':node['layer']='Report'
        elif node.get('kind')=='MEASURE':node['layer']='Model'
        elif node.get('kind')=='QUERY_STEP':node['layer']='Build step'
    for obj in value.get('objects',{}).values():
        asset=obj['asset_id'];root=asset.split('/table/')[0] if '/table/' in asset else asset.split('/object/')[0]
        roles=configured.get(root,set())
        if roles:
            obj['layer']=' / '.join(sorted(roles,key=lambda x:list(aliases.values()).index(x) if x in aliases.values() else 99))
            if obj.get('layer_id'):value['layers'][obj['layer_id']]=obj['layer']
    return value


def presentation(body):
    case = body.get('case', {})
    context = case.get('context', {})
    rows = case.get('queries', [])
    delivery = body.get('delivery', {})
    technical = body.get('technical') or body.get('outputs', {}).get('technical')
    if isinstance(technical,str) and technical.lstrip().startswith(('{','[')):
        try:technical=json.loads(technical)
        except ValueError:technical=None  # malformed serialization remains raw-only
    handoff = {k:deepcopy(technical[k]) for k in ('cause','checked','numbers','qualifications','routing','stopping_point','ruled_out','next_checks') if k in technical} if isinstance(technical,dict) else technical
    target=[]
    retained={a['id']:a for a in context.get('retained_native_definitions',[]) if a.get('id')}
    for node in context.get('path',{}).get('nodes',[]):
        if node.get('kind') not in ('VISUAL','MEASURE'):continue
        native=retained.get(node.get('provenance',{}).get('source_id'),{})
        metadata=native.get('metadata',{})
        expression=metadata.get('expression')
        if isinstance(expression,str):target.append(dict(kind='definition',object=plain(node['label']),text=expression,read_only=True))
        text=metadata.get('content')
        if isinstance(text,str) and node['kind']=='VISUAL':
            # Exact native lines only. Opaque IDs/serialized objects are raw-only.
            lines=[line for line in text.splitlines() if re.search(r'"(?:queryRef|visualType)"\s*:',line)
                   and not re.search(r'[{}]|\b[0-9a-f]{16,}\b',line,re.I)]
            if lines:target.append(dict(kind='definition',object=plain(node['label']),text='\n'.join(lines),read_only=True))
    for binding in context.get('path',{}).get('declared_route_bridges',[]):
        source=binding.get('partition_source',{})
        if isinstance(source,dict):
            binding_rows=[{'Property':k,'Value':v} for k,v in source.items() if isinstance(v,str) and k.lower() in ('entityname','schemaname','type')]
            if binding_rows:target.append(dict(kind='definition',object='Model table binding',rows=binding_rows,read_only=True))
    projected=[query(q,context) for q in rows]
    for index,item in enumerate(projected[:-1]):
        if item.get('error_class'):item['next']='Next captured read: '+projected[index+1]['object']+'.'
    return dict(graph=graph(context, rows), queries=projected, definitions=definitions(case),
                ticket_scope=deepcopy((context.get('target_confirmation')or{}).get('scope')),
                target_definitions=target, conclusion=deepcopy(body.get('conclusion')),
                proof_checks=deepcopy((body.get('delivery_evaluation') or {}).get('checks',{})),
                business=body.get('business') or body.get('outputs', {}).get('business'),
                technical=handoff,
                delivery=deepcopy(delivery), run_id=body.get('case_id'),
                phase_timings=body.get('timing'), model_calls=body.get('model_calls'), cost=body.get('cost'))


def event(value):
    """Every event has a template; unknown event types never print raw data."""
    value = deepcopy(value)
    phase = value.get('phase')
    templates = {
        'Ticket': 'Read the submitted question.', 'Understand': 'Read the question and supplied comparison.',
        'Pick target': 'Found the target visual and its recorded scope.',
        'Planning started': 'Working out the next check.', 'Planning finished': 'Finished planning the next check.',
        'Query started': 'Started a read-only check.', 'Query': 'Finished a read-only check.',
        'Definition': 'Read the recorded definition.', 'Finding': 'Recorded a finding from the cited evidence.',
        'Checks': 'Recorded the proof check.', 'Verdict': 'Prepared the answer from the checked evidence.',
        'Heartbeat': 'The runner is still working.', 'Path': 'Loaded the declared upstream path.',
        'Question':'Waiting for your answer.', 'Assumption':'Continuing with a recorded assumption.',
    }
    if phase not in templates:
        logging.getLogger(__name__).info('Untemplated demo event phase=%r', phase)
    sentence = templates.get(phase, 'Working…')
    if phase == 'Pick target' and isinstance(value.get('value'), dict) and value['value'].get('visual'):
        sentence = 'Found ' + plain(value['value']['visual']) + '.'
    if phase == 'Finding' and value.get('evidence_ids') and isinstance(value.get('value'), str): sentence = plain(value['value'])
    if phase == 'Assumption' and isinstance(value.get('value'),str): sentence = plain(value['value'])
    if phase == 'Checks' and isinstance(value.get('value'),dict) and 'approved' in value['value']:
        proof = value['value']
        sentence = 'Proof check passed.' if proof['approved'] else 'Proof check recorded issues.'
        if proof.get('advisory_failures') and not proof.get('blocking_failures'): sentence = 'Proof check: advisory issues remain; no blocking rejection.'
    if phase in ('Query', 'Query started'):
        layer = plain(value.get('layer_name'))
        if layer: sentence = ('Checking ' if phase == 'Query started' else 'Finished checking ') + layer + '.'
        if value.get('error_class'): sentence = 'The read failed (' + plain(value['error_class']) + ').'
        if value.get('retry_planned'): sentence = 'Timed out, will retry.'
        rows = value.get('value')
        if phase == 'Query' and isinstance(rows,list) and len(rows)==1 and isinstance(rows[0],dict) and len(rows[0])<=3:
            numbers = [plain(k)+': '+format(v,',') for k,v in rows[0].items() if isinstance(v,(int,float)) and not isinstance(v,bool)]
            if numbers: sentence = 'Read finished: '+ '; '.join(numbers)+'.'
    value['sentence'] = sentence
    value.setdefault('at', datetime.now(timezone.utc).isoformat())
    return value
