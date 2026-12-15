"""Code-only portal/worker protocol smoke with synthetic external responses.

The caller supplies the estate's real retained catalog, selected native target,
routes and scope compiler. All model and query I/O is replaced at the installed
ports. Admission, intake validation, cases, investigator, query validation,
checkpoints, evaluator, delivery and portal projection are real application code.
This does not submit a ticket to a deployed service or read an estate.
"""
from copy import deepcopy
from datetime import datetime
import io
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import time


def check(*,estate,catalog,intake,routes,candidate_query,context_for,recording=None,path=None,allowed=None,investigation_limit=40):
    from .shared_state import SharedState
    from .guided_investigator_installation import Factory
    from .guided_cases import Cases
    from .guided_text_resolver import Resolver
    from .guided_intake import VERSION
    from .intake_span_references import tokens
    from .demo_service import DemoService,browser_app
    from .investigation_api import TokenAuth
    from .ticket_target_confirmation import confirm
    from .ticket_request_budget import TicketRequests
    from .ticket_continuation import Session
    from .demo_conversation import worker_text
    from .reasoning_budget import TicketBudget,RateCard
    from .estate_graph_contract import digest
    from .model_spend import SpendHold
    recording=deepcopy(recording or json.loads((Path(__file__).parents[1]/'fixtures/offline-ticket-flow.json').read_text()))
    selected={k:catalog.nodes[intake[k]]['label'] for k in ('report','page','visual')}
    graph_data={'nodes':list(catalog.nodes.values()),'edges':catalog.edges}
    graph_path=deepcopy(path or graph_data)
    graph=SimpleNamespace(allowed=set(allowed) if allowed is not None else set(catalog.nodes)|{n['id'] for n in graph_path['nodes']},intake_catalog=lambda:deepcopy(graph_data),
        path_to_source=lambda _:deepcopy(graph_path),calculation_path=lambda _:deepcopy(graph_path))
    receipts=[]
    with TemporaryDirectory() as directory:
        root=Path(directory);state=SharedState.offline(root/'state.sqlite');state.migrate()
        events=[];native_calls=[];model_roles=[];logical_keys=[]
        active={}
        def response(name,args):return {'content':[{'type':'tool_use','id':'recorded-call','name':name,'input':deepcopy(args)}]}
        def span(text,name,*,number=False):
            matched=re.search(r'(?<!\w)'+re.escape(name)+r'(?!\w)',text,re.I) if number else None
            start=matched.start() if matched else text.casefold().find(name.casefold())
            if start<0:raise ValueError('OFFLINE_REFERENCE_ABSENT')
            ts=tokens(text);matches=[t['id'] for t in ts if t['start']>=start and t['end']<=start+len(name)]
            return [min(matches),max(matches)]
        class RecordedModel:
            model=recording['model']
            def __init__(self,case_id,role):
                self.case_id,self.role=case_id,role
                self.budget=TicketBudget(state,case_id=case_id,owner='offline-worker',
                    rate=RateCard(model=self.model,**recording['rate']),
                    clock=lambda:datetime.fromisoformat(recording['recorded_at']).timestamp(),
                    actual_usage_limit=__import__('investigator.admission_policy',fromlist=['ticket_limit_microdollars']).ticket_limit_microdollars())
                self.budget.strict_ticket_limit=True
            def complete(self,**kwargs):
                body={'model':self.model,'max_tokens':kwargs.get('max_tokens',4096),
                      'system':kwargs.get('system',''),'messages':kwargs.get('messages',[]),'tools':kwargs.get('tools',[])}
                reservation=self.budget.reserve(body,input_tokens_upper_bound=recording['usage']['input_tokens'])
                self.budget.settle(reservation,recording['usage']);model_roles.append(self.role)
                if self.role=='INTAKE':
                    text=active['text'];proposal=deepcopy(active['proposal'])
                    active['intake_attempts']+=1
                    if recording.get('omit_filters_first') and active['intake_attempts']==1:
                        proposal['details'].pop('filters',None)
                    provenance={k:span(text,selected[k]) for k in ('visual',) if k in proposal}
                    mentions=[]
                    if proposal.get('reported_figure'):
                        provenance['reported_figure']=span(text,recording.get('reported_quote',proposal['reported_figure']['value']),number=True)
                        mentions=[{'reference':provenance['reported_figure'],'role':'PRIMARY'}]
                    return response('resolve_intake',{'proposal':proposal,'provenance':provenance,'figure_mentions':mentions})
                if self.role=='EVALUATOR':return response('evaluate_delivery',recording['review'])
                engine=factory.last_engine
                if not engine.queries.records:
                    confirmation=engine.context['target_confirmation']
                    return response('run_dax' if engine.queries.layers[confirmation['layer']]['dialect']=='DAX' else 'run_sql',
                        {'layer':confirmation['layer'],'query':confirmation['query'],'purpose':'recreate'})
                draft=deepcopy(recording['draft'])
                draft['checked']=[q['layer'] for q in engine.queries.records]
                draft['evidence_ids']=[q['id'] for q in engine.queries.records]
                return response('submit_finding',draft)
        def model(case_id,step='INVESTIGATOR'):return RecordedModel(case_id,step)
        def native(layer,bound,**kwargs):
            return active['requests'].query('DAX',lambda:recorded_native(layer,bound))
        def recorded_native(layer,bound):
            native_calls.append({'layer':layer,'query':bound})
            return deepcopy(recording['native_result'])
        factory=Factory(state=state,graph=graph,routes=routes,native=native,
            context_for=context_for,candidate_query_for=candidate_query,confirm_target=confirm,
            triage_for=lambda *_:SimpleNamespace(run=lambda:{'facts':[]}),model_for=model,model_for_step=model,
            reserve=lambda *_:None,persist=lambda _,e:events.append(e),job_runs=lambda *_:[],refresh_history=lambda *_:[])
        class CheckedFactory:
            def __getattr__(self,name):return getattr(factory,name)
            def __call__(self,case):
                import traceback
                try:engine=factory(case)
                except Exception:
                    active['failure_trace']=traceback.format_exc();raise
                run=engine.run
                def observed():
                    try:return run()
                    except Exception:
                        active['failure_trace']=traceback.format_exc();raise
                engine.run=observed
                return engine
        cases=Cases(state=state,graph=graph,estate=estate,engine_factory=CheckedFactory())
        class Runner:
            def admit(self,*args,**kwargs):return {'offline_recorded':True}
            def run(self,request,*,case_id,emit):
                continuation=request.get('_demo_continuation')
                session=Session(state,estate=estate,request_key=case_id,continuation=continuation)
                key=session.request_key
                logical_keys.append(key);logical_id=session.case_id
                active['logical_id']=logical_id
                active['requests']=TicketRequests(lambda operation:operation(),investigation_limit,
                    initial_used=continuation['requests'] if continuation else None)
                active['requests'].physical('retained_setup',lambda:None)
                active['text']=worker_text(request)
                proposal=deepcopy(intake);proposal.update(version=VERSION,issue_type='NUMBER_LOOKS_WRONG',
                    compared_with={'kind':'NOTHING'},description=active['text'],
                    details={'filters':deepcopy(recording.get('filters',[]))},
                    reported_figure={'state':'NUMBER','value':recording.get('reported_figure','0'),'precision':'EXACT'})
                if active.get('ask_back') and not continuation:
                    for k in ('page','visual','reported_figure'):proposal.pop(k,None)
                active['proposal']=proposal
                active['intake_attempts']=0
                mapped=Resolver(catalog=catalog,model=model(logical_id,'INTAKE'),record=events.append).resolve(active['text'])
                active['mapped']=mapped
                if mapped['status']!='READY':raise AssertionError('OFFLINE_INTAKE_NOT_READY: '+json.dumps(mapped))
                result=session.dispatch(cases,{'intake':mapped['intake'],'source':mapped['source']})
                out=deepcopy(result['outcome'])
                active['outcome']=out
                if out.get('status')=='NEEDS_INPUT':
                    # Real workers publish an interim mailbox question before
                    # finishing with the durable NEEDS_INPUT capture. That key
                    # must not survive as a reply target after execution ends.
                    emit({'phase':'Question','value':{**deepcopy(out['question']),
                        'text':out['question'].get('text',out['question'].get('question')),
                        'resume_key':'recorded-mailbox-no-longer-running'}})
                out.update(logical_request_key=key,cost_is_cumulative=True,
                    cost=model(logical_id).budget.status(),physical_requests=sum(active['requests'].used.values()),
                    ticket_request_budget=active['requests'].snapshot())
                out=session.finish(out,active['requests'])
                active['last_budget']=out['ticket_request_budget']
                return {'result':out}
        # Validated estate configuration is checked separately by onboarding.
        # The disposable service needs only its actual mode/identity here.
        from unittest.mock import patch
        with patch('investigator.estate_config.validate',side_effect=deepcopy):
            service=DemoService(root=root/'portal',estates={estate:{'id':estate,'mode':'live','enabled':True,'display_name':estate}},recordings=[],live_runner=Runner())
        import secrets
        auth=TokenAuth(secrets.token_urlsafe(48),principal='offline-presenter',estates=[estate])
        app=browser_app(service,auth,port=8787,assets=Path(__file__).parents[2]/'apps/demo-kit',tickets=[])
        def call(path,body=None):
            raw=json.dumps(body).encode() if body is not None else b'';status=[]
            env={'REQUEST_METHOD':'POST' if body is not None else 'GET','PATH_INFO':path,'HTTP_HOST':'127.0.0.1:8787',
                 'CONTENT_TYPE':'application/json','CONTENT_LENGTH':str(len(raw)),'HTTP_X_DIA_DEMO':'1','wsgi.input':io.BytesIO(raw)}
            value=b''.join(app(env,lambda s,h:status.append(int(s.split()[0]))))
            if status[0] not in (200,202):raise AssertionError('OFFLINE_PORTAL_HTTP: '+value.decode())
            return json.loads(value)
        def settled(path):
            for _ in range(1000):
                result=call(path)
                if result['status'] not in ('RUNNING','RESUMING') and not service._active:return result
                time.sleep(.005)
            raise AssertionError('OFFLINE_PORTAL_DID_NOT_SETTLE')
        for scenario in ('direct','ask_back','explicit_scope'):
            active['calls_before_ticket']=len(model_roles)
            active['ask_back']=scenario=='ask_back';before_calls=len(native_calls);before_keys=len(logical_keys)
            text=recording['incomplete_ticket' if active['ask_back'] else 'ticket'].format(**selected)
            request={'text':text,'estate_id':estate,'requester':'offline-presenter','mode':'live'}
            if scenario=='explicit_scope':request.update(selected)
            path=call('/v1/investigations',request)['status_url'];first=settled(path)
            initial_cost=0
            if active['ask_back']:
                if first['status']!='CLARIFYING' or not first.get('question'):raise AssertionError('OFFLINE_QUESTION_NOT_SHOWN')
                case=service.get(first['case_id'],'offline-presenter',[estate])
                initial_cost=case['attempts'][-1]['result']['cost']['charged_microdollars']
                call(path+'/replies',{'question_id':first['question']['id'],'answers':{},'text':recording['answer'].format(**selected)})
                final=settled(path)
                if logical_keys[-1]!=logical_keys[-2]:raise AssertionError('OFFLINE_LOGICAL_RUN_RESET')
            else:final=first
            if final['status']!='COMPLETED':raise AssertionError('OFFLINE_FINAL_NOT_RENDERED: '+json.dumps({'portal':final,'intake':active.get('mapped'),'stop':active.get('outcome',{}).get('stop'),'trace':active.get('failure_trace')}))
            rendered=call(path+'/result')
            if not rendered.get('display') or not rendered.get('explanation'):raise AssertionError('OFFLINE_ANSWER_EMPTY')
            raw_case=service.get(final['case_id'],'offline-presenter',[estate])
            final_cost=raw_case['result']['cost']['charged_microdollars']
            if final_cost<=initial_cost:raise AssertionError('OFFLINE_MODEL_USAGE_RESET')
            with state.transaction() as db:
                records=state.sql(db,'SELECT detail FROM state_reservations WHERE owner=? AND status=?',
                                  ('offline-worker','SETTLED')).fetchall()
            usage=[json.loads(row[0]).get('settlement',{}).get('usage',{}) for row in records
                   if json.loads(row[0]).get('case_id')==active['logical_id']]
            calls=len(model_roles)-active['calls_before_ticket']
            if (sum(u.get('input_tokens',0) for u in usage)!=calls*recording['usage']['input_tokens']
                    or sum(u.get('output_tokens',0) for u in usage)!=calls*recording['usage']['output_tokens']):
                raise AssertionError('OFFLINE_MODEL_TOKEN_LEDGER_RESET')
            if len(native_calls)-before_calls!=1:raise AssertionError('OFFLINE_QUERY_DUPLICATED')
            expected_setup=2 if active['ask_back'] else 1
            if active['last_budget']['used']!={'setup':expected_setup,'investigation':1}:
                raise AssertionError('OFFLINE_REQUEST_BUDGET_RESET')
            receipts.append({'scenario':scenario,'status':'PASS','portal_final':final['status'],
                'same_case':True,'same_logical_run':len(set(logical_keys[before_keys:]))==1,
                'model_tokens_carried':True,'query_count':len(native_calls)-before_calls,
                'charged_before_reply':initial_cost,'charged_final':final_cost,
                'request_budget':deepcopy(active['last_budget'])})
        return {'status':'PASS','estate':estate,'scenarios':receipts,'live_ai_calls':0,'estate_reads':0,
                'external_io':'SYNTHETIC_PROTOCOL_PORTS_NOT_LIVE_CAPTURE','model_roles':model_roles}
