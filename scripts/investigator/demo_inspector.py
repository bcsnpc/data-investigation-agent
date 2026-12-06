"""Read-only projection of retained audit events. Never executes an investigation.

The allow-list is deliberately independent of the capture schema: bootstrap,
system prompts, thinking, credentials and arbitrary metadata never leave here.
"""
import hashlib
import json
import logging
import re
from collections import Counter
from datetime import datetime
from decimal import Decimal, InvalidOperation

LOG = logging.getLogger(__name__)
BLOCKED = re.compile(r'(?i)(secret|password|authorization|credential|connection.?string|access.?token|api.?key|signature|thinking|system_prompt)')
SENSITIVE = re.compile(r'(?i)(?:Bearer\s+\S+|(?:password|pwd|client_secret|api_key|AccountKey|SharedAccessSignature)\s*[=:]\s*[^\s;,]+|https?://[^\s]*[?][^\s]*|(?:Server|Data Source)\s*=\s*[^\n]+|\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)')


def safe(value):
    if isinstance(value, str):
        if value.lstrip().startswith(('{','[')):
            try:return json.dumps(safe(json.loads(value)),ensure_ascii=False)
            except (ValueError,RecursionError):pass
        return SENSITIVE.sub('[redacted]', value)
    if isinstance(value, list): return [safe(v) for v in value]
    if isinstance(value, dict): return {str(k): safe(v[:5] if k=='rows' and isinstance(v,list) else v) for k, v in value.items() if not BLOCKED.search(str(k))}
    return value if isinstance(value, (int, float, bool, type(None))) else None


def fields(value, names):
    return safe({k: value[k] for k in names.split() if k in value}) if isinstance(value, dict) else {}


def context_refs(body):
    """Extract references, not arbitrary prompt values or instructions."""
    ids = set()
    for message in [*body.get('messages', []),{'content':body.get('system',[])}]:
        content = message.get('content', '')
        text = content if isinstance(content, str) else json.dumps(content)
        ids.update(re.findall(r'(?:native|query|case-evidence|evidence):[\w:./-]+', text))
        ids.update(re.findall(r'\b(?:addr\d+|native_text_\d+)\b',text))
    return sorted(ids)


def ticket_inputs(body):
    """Extract ticket fields from the actual call, not from later history rows."""
    found=[]
    blocks=[*body.get('messages',[]),{'content':body.get('system',[])}]
    for block in blocks:
        content=block.get('content',[])
        texts=[content] if isinstance(content,str) else [v.get('text','') for v in content if isinstance(v,dict) and v.get('type')=='text']
        for text in texts:
            for line in text.splitlines():
                if not line.lstrip().startswith('{'):continue
                try:packet=json.loads(line)
                except ValueError:continue
                if not isinstance(packet,dict):continue
                if 'ticket_tokens' in packet:found.append({'ticket_tokens':safe(packet['ticket_tokens'])})
                for candidate in (packet.get('ticket'),packet.get('context',{}).get('intake') if isinstance(packet.get('context'),dict) else None):
                    if isinstance(candidate,dict):
                        projected=fields(candidate,'text description details report page visual reported_figure compared_with issue_type filters date_range')
                        if projected:found.append(projected)
    return found


def numeric_values(value):
    """SQL decimal cells are often JSON strings; never parse numbers from prose."""
    if isinstance(value,dict):return set().union(*(numeric_values(v) for v in value.values())) if value else set()
    if isinstance(value,list):return set().union(*(numeric_values(v) for v in value)) if value else set()
    if isinstance(value,bool) or value is None:return set()
    if isinstance(value,(int,float)) or isinstance(value,str) and re.fullmatch(r'-?\d+(?:\.\d+)?',value):
        try:
            number=Decimal(str(value))
            return {number} if number.is_finite() else set()
        except InvalidOperation:pass
    return set()


def preview_rows(rows, cited):
    matched=[i for i,row in enumerate(rows) if numeric_values(row)&cited]
    selected=matched[:5]
    selected += [i for i in range(len(rows)) if i not in selected][:5-len(selected)]
    selected.sort()
    return [rows[i] for i in selected], [i+1 for i in selected]


def arithmetic_checks(text, numeric_index):
    """Verify only equalities already written in the retained explanation."""
    number=r'-?\d[\d,]*(?:\.\d+)?'
    result=[]
    for match in re.finditer(rf'({number})\s*([+\-−])\s*({number})\s*=\s*({number})',text or ''):
        a,b,c=(Decimal(match[i].replace(',','')) for i in (1,3,4))
        ids={str(n):[key for key,values in numeric_index.items() if n in values] for n in (a,b,c)}
        supported=all(ids.values());correct=(a+b if match[2]=='+' else a-b)==c
        result.append({'expression':match[0],'arithmetic_correct':correct,'numbers_in_evidence':supported,
                       'evidence_ids':sorted({key for keys in ids.values() for key in keys}),
                       'status':'Verified from retained values' if supported and correct else 'Not verified'})
    return result


def sealed_records(transport, run_id):
    from .process_tape import bytes_of
    from .run_capture import record_value
    if not re.fullmatch(r'[A-Za-z0-9-]{1,100}', run_id): raise ValueError('RUN_ID_INVALID')
    prefix = 'demo-kit/runner/'
    manifest = json.loads(transport.capture(prefix + run_id + '/run-record.json'))
    if manifest.get('run_id') != run_id or hashlib.sha256(bytes_of({k:v for k,v in manifest.items() if k != 'seal'})).hexdigest() != manifest.get('seal'):
        raise ValueError('CAPTURE_SEAL_INVALID')
    refs = manifest.get('records', [])
    if len(refs) > 20000: raise ValueError('CAPTURE_TOO_LARGE')
    records = []
    has_batches=any(r.get('key','').endswith('-normal-audit-batch.json') for r in refs)
    for ref in refs:
        key = ref['key']
        if not re.fullmatch(re.escape(run_id) + r'/\d{8}-[a-z-]+\.json', key): raise ValueError('CAPTURE_PATH_INVALID')
        if has_batches and not key.endswith(('-normal-audit-batch.json','-worker-step-events.json','-worker-code-index.json')): continue
        # Bootstrap and physical results are never needed by the inspector.
        if not any(key.endswith('-' + kind + '.json') for kind in ('worker-step-events','worker-code-index','normal-audit-batch','guided-case-event','guided-investigator-result','guided-observational-timestamps','result','progress')): continue
        raw = transport.capture(prefix + key)
        if len(raw) > 32 * 1024 * 1024 or hashlib.sha256(raw).hexdigest() != ref['sha256']: raise ValueError('CAPTURE_HASH_INVALID')
        value = record_value(raw, ref.get('encoding'))
        if key.endswith('-normal-audit-batch.json'):
            for n, entry in enumerate(value.get('records', [])):
                records.append({'pointer':key + '#records/' + str(n), 'kind':entry.get('kind'), 'value':entry.get('value', {})})
        else: records.append({'pointer':key,'kind':key.rsplit('/',1)[1].split('-',1)[1].removesuffix('.json'),'value':value})
    return records


def project(records, *, run=None, code_pack=None, ticket=None):
    run = run or {}; code_pack = code_pack or {}
    mapping = code_pack.get(run.get('image'), {})
    events = []; evidence = {}; calls = []; pending = []; turns = Counter(); checks = Counter(); sources = Counter()
    timing = {}; final = {}; unhandled = Counter()
    # Normal audit preserves call order; match usage to the immediately preceding
    # response, not to a later guess about the model's role.
    result_kind='guided-investigator-result' if any(r.get('kind')=='guided-investigator-result' for r in records) else 'result'
    for record in records:
        v = record['value']
        if record.get('kind') == 'guided-observational-timestamps': timing = v
        if record.get('kind') == result_kind: final = v
    if not timing:timing=final.get('timing',{}).get('timestamps',{})
    layer_names={k:v.get('label',k) for k,v in final.get('case',{}).get('context',{}).get('layers',{}).items()}
    cited_numbers=numeric_values(final.get('technical',{}).get('numbers',[]))
    numeric_index={}
    usage = {}
    reservation = None
    for record in records:
        v = record['value']; name = v.get('event')
        if name == 'REASONING_RESPONSE': reservation = v.get('reservation')
        if name == 'AI_NORMALIZED_USAGE' and reservation is not None: usage[str(reservation)] = v
    start = timing.get('worker_started_at_utc')
    def add(record, label, origin, destination, detail, reason=None, at=None, style='normal'):
        name = record['value'].get('event', record['kind'])
        code_key=name
        if name in ('REASONING_REQUEST','REASONING_RESPONSE'):
            provider=record['value'].get('provider') or usage.get(str(record['value'].get('reservation')),{}).get('provider')
            code_key+=':'+str(provider)
        code = mapping.get('events', {}).get(code_key)
        if not code: LOG.info('inspector_code_unmapped event=%s', name)
        offset = None
        if start and at:
            try: offset = (datetime.fromisoformat(at.replace('Z','+00:00'))-datetime.fromisoformat(start.replace('Z','+00:00'))).total_seconds()
            except (ValueError,TypeError): pass
        events.append(dict(id=len(events), pointer=record['pointer'], captured_event=name, label=label,
                           origin=origin,destination=destination,detail=safe(detail),reason=safe(reason),
                           offset_seconds=offset,style=style,evidence_ids=list(evidence),code=code))
    for record in records:
        v = record['value']; name = v.get('event')
        if name in ('REASONING_REQUEST','REASONING_RESPONSE'):
            key = str(v.get('reservation')); u = usage.get(key, {}); role = u.get('step','Role not recorded').title()
            body = v.get('body', {}); request = name == 'REASONING_REQUEST'
            if request:
                turns[role] += 1
                detail = {'role':role,'turn':turns[role],'model':body.get('model'), 'ticket_fields_in_call':ticket_inputs(body),
                          'context_references':context_refs(body),'tools':[t.get('name') for t in body.get('tools',[])],
                          **fields(u,'provider cost_microdollars normalized_usage')}
                calls.append(detail); pending.append(key)
            else:
                # Never return thinking/signature blocks, including provider diagnostics.
                output = []
                for block in body.get('content', []):
                    if block.get('type') == 'tool_use': output.append(fields(block,'type name input'))
                    elif block.get('type') == 'text': output.append(fields(block,'type text'))
                detail = {'role':role,'turn':turns[role],'reply':output,'stop_reason':body.get('stop_reason')}
            reason=None
            if not request:
                reasons=[fields(b.get('input',{}),'reason plan purpose') for b in body.get('content',[]) if b.get('type')=='tool_use']
                reason=[r for r in reasons if r] or None
            add(record, ('Context sent to ' if request else 'Reply from ') + role + ' · Turn ' + str(turns[role]),
                'Orchestrator' if request else role, role if request else 'Orchestrator', detail,reason=reason,
                at=timing.get('first_model_dispatch_at_utc') if request and len(calls)==1 else None)
        elif name in ('QUERY_DISPATCH','QUERY_RESULT'):
            q = v.get('query', {}); source = layer_names.get(q.get('layer'),q.get('layer','Source not recorded')); finished=name=='QUERY_RESULT'
            detail = fields(q,'id layer asset_ids executed_text text parameters purpose duration_seconds row_count status error_type failure_class')
            if finished:
                rows=(q.get('result') or {}).get('rows',[]) or []
                preview,indices=preview_rows(rows,cited_numbers)
                detail['rows']=safe(preview);detail['preview_row_numbers']=indices;sources[source]+=1
                if q.get('id'):numeric_index[q['id']]=numeric_values(rows)
                if q.get('id'): evidence[q['id']] = {'id':q['id'],'layer':source,'query':detail}
            add(record,'Query result' if finished else 'Query dispatched',source if finished else 'Validator / gateway',
                'Evidence store' if finished else source,detail,at=None if finished else q.get('time'),
                style='attention' if q.get('error_type') else 'normal')
        elif name == 'DEMO_EVIDENCE_READ':
            from .demo_projection import definitions
            eid=v.get('evidence_id'); defs=definitions({'evidence':{eid:v.get('evidence',{})},'context':{'path':{'nodes':v.get('definition_spans',[])}}})
            native=v.get('evidence',{}); result=native.get('result',{})
            detail={'id':eid,'definitions':safe(defs),'tool':native.get('tool'),**fields(native,'kind name asset_id qualification rejected_tool error_type reason changes')}
            if native.get('tool') in ('run_sql','run_dax') and isinstance(result,dict):
                detail['query']=fields(result,'id layer asset_ids executed_text text parameters purpose duration_seconds row_count status error_type failure_class')
                all_rows=(result.get('result') or {}).get('rows',[]) or []
                preview,indices=preview_rows(all_rows,cited_numbers)
                detail['query']['rows']=safe(preview)
                detail['query']['preview_row_numbers']=indices
                numeric_index[eid]=numeric_values(all_rows)
                qid=result.get('id')
                if qid:numeric_index[qid]=numeric_index[eid]
                if qid in evidence:
                    evidence[qid]['query'].update(detail['query'])
                    for previous in events:
                        if previous['captured_event']=='QUERY_RESULT' and previous['detail'].get('id')==qid:
                            previous['detail']['rows']=detail['query']['rows']
                            previous['detail']['preview_row_numbers']=indices
                            previous['detail']['rows_capture_pointer']=record['pointer']
            elif native.get('tool')=='contribution_analysis':
                detail['result']=fields(result,'absolute_difference net_difference query_ids ranked_slices total_slices qualification')
            evidence[eid]=detail
            add(record,'Tool rejected' if native.get('rejected_tool') else 'Evidence read','Evidence store','Orchestrator',detail,
                reason=native.get('reason'),style='attention' if native.get('rejected_tool') else 'normal')
        elif name == 'DELIVERY_EVALUATION_CLASSIFIED':
            detail=fields(v,'mode approved blocking_failures advisory_failures checks')
            for check in v.get('checks',{}).values(): checks['passed' if check.get('passed') else 'failed']+=1
            add(record,'Evaluator findings classified','Orchestrator','Delivery',detail,
                reason=detail,style='attention' if v.get('advisory_failures') or v.get('blocking_failures') else 'normal')
        elif name in ('DEMO_INTAKE','GUIDED_INTAKE_ADMISSION','GUIDED_TEXT_CHECKED','GUIDED_TEXT_RESPONSE'):
            add(record,name.replace('_',' ').title(),'Orchestrator','Orchestrator',fields(v,'intake result target_names text status reason'))
        elif record.get('kind') == result_kind:
            add(record,'Investigation result','Orchestrator','Delivery',fields(v,'conclusion status explanation business delivery_evaluations delivery_repairs'),at=timing.get('answer_completed_at_utc'))
        elif record.get('kind')=='progress' and isinstance(v.get('demo_event'),dict):
            progress=v['demo_event'];phase=progress.get('phase','')
            if phase in ('Question','Retry','Repair','Timeout','Checks'):
                add(record,phase,'Orchestrator','Delivery' if phase=='Question' else 'Orchestrator',
                    fields(progress,'phase label value reason'),style='attention')
        elif name: unhandled[name]+=1
    lanes=['Channel (origin not recorded)','DIA API','Orchestrator']
    lanes += list(turns) + ['Validator / gateway'] + list(sources) + ['Evidence store','Delivery']
    for e in events:
        for lane in (e['origin'],e['destination']):
            if lane not in lanes: lanes.append(lane)
    retained_cost=final.get('cost')
    retained_charge=retained_cost.get('charged_microdollars') if isinstance(retained_cost,dict) else None
    technical=final.get('technical',{})
    citations=technical.get('evidence_ids',[])
    number_map=[]
    for number in technical.get('numbers',[]):
        if not isinstance(number,(int,float)) or isinstance(number,bool):continue
        matched=[key for key in evidence if Decimal(str(number)) in numeric_index.get(key,set())]
        number_map.append({'number':number,'evidence_ids':matched,'status':'Present in retained evidence' if matched else 'Numeric support not retained in this projection'})
    return safe({'version':1,'submitted_ticket':ticket,'lanes':lanes,'events':events,'evidence':evidence,
        'summary':{'calls_by_role':dict(turns),'duration_seconds':final.get('timing',{}).get('wall_seconds'),'input_tokens':sum(c.get('normalized_usage',{}).get('input_tokens',0) for c in calls) if calls else None,
                   'output_tokens':sum(c.get('normalized_usage',{}).get('output_tokens',0) for c in calls) if calls else None,
                   'cost_microdollars':sum(c.get('cost_microdollars',0) for c in calls) if calls else retained_charge,'queries_by_source':dict(sources),
                   'checks':dict(checks),'definitions_read':sum(len(e.get('definitions',[])) for e in evidence.values()),'timing':timing},
        'answer':fields(final,'conclusion business explanation delivery_evaluations delivery_repairs'),
        'answer_map':{'citations_as_recorded':citations,'numbers':number_map,
                      'arithmetic_checks':arithmetic_checks(final.get('conclusion',{}).get('calculation_explanation',''),numeric_index),
                      'qualification':'These are the draft’s recorded citations. Per-sentence attribution is not inferred.'},
        'image':run.get('image'),'commit':mapping.get('commit'),
        'source_reference_library':mapping.get('references',[]),
        'limitations':['Capture order is preserved. Missing timestamps are not estimated.',
                      'No direct role-to-role communication is inferred. Unrecorded gateway hops are not drawn.',
                      'Prompt bodies, thinking and configuration are excluded.'],
        'unrendered_event_counts':dict(unhandled)})


def inspect_saved(case_id, *, history, controls, captures, estates, code_pack):
    """History/control/blob reads only; no restore(), status polling or release()."""
    row=history.get(case_id)
    if row['estate'] not in estates: raise PermissionError('ACCOUNT_NOT_ALLOWED')
    if row.get('status') in ('RUNNING','RESUMING','CLARIFYING','STOPPING','PENDING','QUEUED'): raise ValueError('FINISHED_RUN_REQUIRED')
    ref=row.get('result_reference') or ''
    if ref.startswith('native:'):
        identity=ref.removeprefix('native:')
        if not re.fullmatch('[0-9a-f]{32}',identity): raise ValueError('CAPTURE_REFERENCE_INVALID')
        run=controls.get(identity)
        return project(sealed_records(captures.transport,run['run_id']),run=run,code_pack=code_pack,ticket=row.get('ticket_text'))
    saved=captures.saved_case(ref.removeprefix('replay:'))
    # Older presentation-only recordings must not masquerade as an AI audit.
    result=project([],code_pack=code_pack)
    result['limitations'].append('This saved recording has no retained model-call audit attached.')
    result['answer']=fields(saved.get('result',{}),'explanation conclusion business technical')
    return result
