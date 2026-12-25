"""Web deployment composition using the existing run harness and pinned worker."""
from copy import deepcopy
import json
import re
from pathlib import Path
from investigator.adapters.demo_cloud_database import connector
from investigator.adapters.demo_cloud_captures import Captures, MissingFinalCapture
from investigator.adapters.demo_cloud_plan import prepare
from investigator.demo_cloud_budget import Budget
from investigator.demo_cloud_history import History
from investigator.demo_cloud_runs import RunControl,CloudHarnessRunner
from investigator.shared_state import SharedState


def install(manifest, transport, *, root, bootstrap, materializer_source):
    settings=deepcopy(manifest['cloud']);root=Path(root);root.mkdir(parents=True,exist_ok=True)
    for key, estate in settings['estates'].items():
        estate['mode']=manifest['estates'][key].get('mode','disabled')
    connect=connector(credential=transport.credential,**settings['database'])
    state=SharedState(connect,backend='postgresql',mode='live')
    history=History(connect);controls=RunControl(connect);captures=Captures(transport)
    budget=Budget(state,round_start=settings['anthropic_round_start'],
        cash_at_start=settings['cash_at_round_start'],estates=settings['estates'])
    def prepare_ticket(request,identity):
        source=settings['estates'][request['estate_id']]
        blueprint=source['blueprint']
        def control(event):
            if event.get('kind')=='CLOUD_JOB_STARTED':
                controls.started(identity,{key:event[key] for key in ('execution_name','run_id','image')})
        try:
            return prepare(request,identity,blueprint=blueprint,runner_config=source['runner'],
                transport=transport,root=root,bootstrap=bootstrap,materializer_source=materializer_source,
                image=settings['image'],control=control)
        except Exception as error:
            # Preparation can upload input, but cannot submit an Azure job.
            from investigator.adapters.demo_cloud_launcher import BeforeStartError
            controls.prestart_failed(identity)
            raise BeforeStartError('TICKET_PREPARATION_FAILED') from error
    runner=CloudHarnessRunner(controls=controls,root=root,prepare=prepare_ticket,
        budget=budget.total,round_start=budget.round_start,admit=budget.admit,
        progress=lambda user,run:captures.progress(run['run_id']))
    from investigator.demo_cloud_replies import send
    runner.reply=lambda key,text:send(connect,key,text)
    runner.image_tag=settings['image_tag']
    from investigator.demo_cloud_runs import reconcile_claim
    runner.reconcile=lambda:reconcile_claim(runner,controls,transport)
    from demo_native_installation import check_frozen_case_budget
    runner.validate_remaining=check_frozen_case_budget
    from investigator.demo_conversation import CatalogQuestions
    questions=CatalogQuestions(settings['catalogs'])
    def clarify(request):
        return questions(request)
    runner.clarify=clarify
    return runner,history,controls,captures


def restore(row, *, controls, captures, estates, image_tag):
    reference=row.get('result_reference') or ''
    try:ui=controls.get('ui:'+row['id'])
    except KeyError:ui={}
    if not reference and ui:
        return {**ui,'events':[],'progress':[],
                **({'result':ui['failure_result']} if ui.get('failure_result') else {})}
    if reference.startswith('replay:'):
        recording=captures.saved_case(reference.removeprefix('replay:'))
        from investigator.investigation_api import signature
        if signature(recording['request'])!=signature(ui['request']):raise ValueError('REPLAY_REFERENCE_DIFFERS')
        return {**ui,'events':[],'progress':recording.get('progress',[]),'display':recording.get('display'),
                'result':recording['result'],'status':'COMPLETED'}
    if not reference.startswith('native:'):
        from investigator.demo_cloud_auth import display_people
        return display_people(captures.saved_case(reference),legacy_name='Prasad')
    execution_id=reference.removeprefix('native:')
    if not re.fullmatch('[0-9a-f]{32}',execution_id):raise ValueError('NATIVE_CASE_REFERENCE_DIFFERS')
    run=controls.get(execution_id)
    from investigator.demo_runner import trace_events
    from investigator.demo_projection import event as project_event
    progress=[project_event(event) for record in captures.progress(run['run_id']) for event in trace_events(record)]
    case={'id':row['id'],'estate_id':row['estate'],'requester':row['requester_name'],
          'requester_object_id':row['requester_object_id'],'mode':'LIVE','status':row['status'],
          'started_at':row['started_at'],'request':{'estate_id':row['estate'],'requester':row['requester_name'],'text':row['ticket_text'],'mode':'live'},
          'progress':progress,'events':[],'result_reference':reference,'events_reference':row.get('events_reference')}
    case.update({k:v for k,v in ui.items() if k not in ('id','estate_id','result_reference','events_reference')})
    case.setdefault('conversation',[{'role':'user','text':row['ticket_text']}])
    execution=captures.transport.status(run['execution_name'])['properties']
    if execution.get('status') not in ('Succeeded','Failed','Stopped','Cancelled','Canceled'):
        case['status']='RUNNING'
        meaningful=[e for e in progress if e.get('phase')!='Heartbeat']
        if meaningful and meaningful[-1].get('phase')=='Question':
            question=meaningful[-1].get('value') or {}
            if ui.get('worker_resume_key')==question.get('resume_key') and ui.get('status')=='RESUMING':
                case['status']='RESUMING'
            elif ui.get('worker_resume_key')==question.get('resume_key') and ui.get('question'):
                case['status']='CLARIFYING';case['question']=ui['question']
            else:case['_cloud_question']=question
        return case
    try:outcome=captures.outcome(run)
    except MissingFinalCapture:
        # A startup failure can precede the sealed final capture. Only an
        # independently confirmed native failure permits this failure-only view.
        # Success, unreadable storage and invalid seals remain errors.
        if execution.get('status') not in ('Failed','Stopped','Cancelled','Canceled'):raise
        case.update(status='FAILED',error='FINAL_CAPTURE_ABSENT',result={
            'status':'FAILED','verdict':'Run failed','evidence':[],
            'explanation':'The investigation did not finish. This is a run failure, not an answer to your question. Its partial capture has been retained for diagnosis.'})
        case.pop('question',None)
        controls.release(execution_id)
        return case
    from investigator.demo_service import present
    body=outcome.get('result',outcome)
    if body.get('status')=='NEEDS_INPUT':
        case['logical_request_key']=body.get('logical_request_key',run['run_id'])
        case['continuation_source']={k:deepcopy(body[k]) for k in
            ('status','question','intake','ticket_request_budget','physical_requests','timing') if k in body}
        # _continue accounts for previous attempts. Durable UI records omit
        # answers, so rebuild only billing metadata from the sealed capture
        # and the recorded allowance at this attempt's start.
        from investigator.admission_policy import deployment_limits
        limit=deployment_limits('demo').per_ticket_microdollars
        remaining=case.get('remaining_microdollars',limit)
        charge=(body.get('cost') or {}).get('charged_microdollars')
        attempts=case.setdefault('attempts',[])
        current=next((a for a in attempts if a.get('execution_id')==execution_id),None)
        if current is None:
            current={'execution_id':execution_id};attempts.append(current)
        previous=[a for a in attempts if a is not current]
        prior=limit-remaining if type(remaining) is int and 0<=remaining<=limit else limit
        if previous:
            for a in previous:a.pop('result',None)
            # An explicitly labelled aggregate of earlier case spend, not an
            # invented per-model charge. Original captures remain unchanged.
            previous[0]['result']={'cost':{'charged_microdollars':prior,'basis':'RETAINED_PRIOR_CASE_SPEND'}}
        elif prior:
            # Inconsistent retained history must not grant another allowance.
            charge=limit
        current.update(status='CLARIFYING',result={'cost':{
            'charged_microdollars':charge if type(charge) is int and charge>=0 else remaining,
            'basis':'SEALED_ATTEMPT_CAPTURE' if type(charge) is int and charge>=0 else 'UNCERTAIN_ATTEMPT_RESERVATION'}})
        current['result']['cost_is_cumulative']=body.get('cost_is_cumulative',False)
        question=body.get('question') or (body.get('intake') or {}).get('question')
        case['conversation']=[message for message in case['conversation']
            if message.get('role')=='user' or
            isinstance(message.get('text'),str) and message['text']!='[object Object]']
        case.pop('result',None)
        case.pop('worker_resume_key',None)
        case['status']='CLARIFYING'
        case['saved_input_required']=True
        # Preserve the displayed question ID across refresh/check-status so a
        # reply in another tab cannot silently answer a different question.
        if isinstance(question,dict) and question.get('text'):
            # Compare the same allowlisted shape _ask persists, rather than
            # unrendered producer metadata that would rotate the ID on polls.
            fields=[]
            for field in question.get('fields',[]):
                if field.get('field') not in ('report','page','visual','choice','measure','filter_field'):continue
                choices=[{'id':str(c['id']),'name':str(c['name']),
                          **({'detail':str(c['detail'])} if c.get('detail') else {})}
                         for c in field.get('choices',[]) if isinstance(c,dict) and c.get('id') and c.get('name')]
                if choices:fields.append({'field':field['field'],'choices':choices})
            question={**question,'fields':fields}
            previous=ui.get('question') or {}
            if previous.get('text')==question['text'] and previous.get('fields')==question.get('fields',[]):
                case['question']=previous
            else:
                case.pop('question',None)
                case['_cloud_question']=question
        else:
            case.pop('question',None)
            case['_cloud_question']={'text':'The saved run needs more information before investigation can continue. Please describe the report, page and visual.','fields':[]}
        controls.release(execution_id)
        return case
    from investigator.demo_projection import estate_graph
    result=present(outcome);result['display']['graph']=estate_graph(result['display']['graph'],estates[row['estate']])
    result['display']['image_tag']=image_tag
    mapping=result['display']['graph'].get('layers',{})
    for query in result['display']['queries']:
        if query.get('native_layer') in mapping:query['layer']=mapping[query['native_layer']]
    case.update(result=result,status='INTERRUPTED' if result.get('status') in ('INTERRUPTED','FAILED','HELD') else 'COMPLETED',elapsed_seconds=row.get('duration_seconds'))
    if not case['conversation'] or case['conversation'][-1].get('text')!=result['explanation']:
        case['conversation'].append({'role':'assistant','text':result['explanation']})
    controls.release(execution_id)
    return case
