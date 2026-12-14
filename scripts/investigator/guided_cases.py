"""Submit/poll for guided cases over existing shared application storage.

An installed engine factory supplies transports/validators; neither tickets nor
HTTP callers can select a Python module, identity or connection. CAS claiming
prevents two workers from executing the same queued case.
"""
from copy import deepcopy
from datetime import datetime,timezone
from .estate_graph_contract import digest
from .guided_intake import Catalog,admit,admit_or_question,admit_investigation_candidate
from .shared_state import StateConflict


class Cases:
    namespace='guided_investigation_cases_v1'

    def __init__(self,*,state,graph,estate,engine_factory,recording_class='EXACT'):
        if recording_class!='EXACT':
            raise ValueError('GUIDED_PROJECTED_STORAGE_NOT_INSTALLED_NO_RAW_FALLBACK')
        if not callable(engine_factory):raise ValueError('INSTALLED_ENGINE_FACTORY_REQUIRED')
        self.state,self.graph,self.estate,self.engine_factory=state,graph,estate,engine_factory

    def submit(self,body):
        if (not isinstance(body,dict) or not {'request_key','intake'}<=set(body)<={'request_key','intake','source'}
                or not isinstance(body['request_key'],str) or not body['request_key']):
            raise ValueError('GUIDED_REQUEST_KEY_AND_INTAKE_REQUIRED')
        catalog=Catalog.from_graph(self.graph)
        admission_error=None
        origin=body.get('source')
        if origin is not None:
            if not isinstance(origin,dict) or set(origin)!={'kind','text','provenance','figure_mentions'} or origin['kind']!='MAPPED_TEXT':
                raise ValueError('MAPPED_TEXT_SOURCE_REQUIRED')
            from .guided_text_resolver import Resolver
            origin_checker=(getattr(self.engine_factory,'check_text_origin')if callable(getattr(type(self.engine_factory),'check_text_origin',None))else None)
            checked=(origin_checker(origin,body['intake'],catalog)if callable(origin_checker)else
                Resolver(catalog=catalog,model=None,record=lambda _:None).check(origin['text'],
                {'proposal':body['intake'],'provenance':origin['provenance'],'figure_mentions':origin['figure_mentions']}))
            if checked['status']!='READY':return checked
            resolved=checked
        else:
            checker=getattr(type(self.engine_factory),'check_form_intake',None)
            if callable(checker):candidate,checks,queries=self.engine_factory.check_form_intake(body['intake'],catalog)
            else:
                from .form_candidate_admission import check
                candidate,checks,queries=check(body['intake'],catalog)
            resolved=admit_or_question(candidate,catalog)
            if checks:resolved['form_candidate_checks']=checks
            if queries:resolved['intake_queries']=queries
            if resolved.get('status') == 'NEEDS_INPUT':
                admission_error=resolved.get('reason',resolved['code'])
        identity='guided:'+digest([self.estate,body['request_key']]);fingerprint=digest([body['intake'],origin])
        try:prior=self.state.get(self.namespace,identity)
        except KeyError:prior=None
        if prior:
            if prior['body']['intake_hash']!=fingerprint:raise StateConflict('REQUEST_KEY_DIFFERENT_INTAKE')
            return self.poll(identity)
        value={'id':identity,'estate':self.estate,'intake_hash':fingerprint,
               'intake':resolved['prefilled'] if admission_error else resolved,
               'source':deepcopy(origin) if origin else {'kind':'FORM'},
               'status':'QUEUED','outcome':None,'created_at':datetime.now(timezone.utc).isoformat()}
        if not origin:
            value['form_candidate_checks']=deepcopy(resolved.get('form_candidate_checks',[]))
            value['intake_queries']=deepcopy(resolved.get('intake_queries',[]))
        if admission_error:
            question=deepcopy(resolved['question'])
            if resolved.get('form_candidate_checks'):question['checked_candidates']=deepcopy(resolved['form_candidate_checks'])
            choices=[choice for field in question['fields'] for choice in field['choices']]
            question.update(question=question['text'],choices=choices,reason=admission_error)
            outcome={'status':'NEEDS_INPUT','business':question['question'],'question':question,
                'stop':admission_error,'handoff':{'intake':deepcopy(body['intake']),'queries':[],
                    'stopping_point':admission_error,'next_checks':['Resolve the selected target from the catalog choices.'],
                    'catalog_choices':choices,'ruled_out':[]}}
            value.update(status='NEEDS_INPUT',outcome=outcome)
        try:self.state.put(self.namespace,identity,value)
        except StateConflict:
            prior=self.state.get(self.namespace,identity)['body']
            if prior['intake_hash']!=fingerprint:raise
        return self.poll(identity)

    def submit_candidates(self,*,request_key,intake,inventory,source):
        """Internal installed-runner entry: keep alternatives, not a picked target.

        This is not exposed as an arbitrary HTTP callback. All candidate
        addresses are admitted against the same retained catalog before queueing.
        """
        from .estate_graph_contract import canonical
        catalog=Catalog.from_graph(self.graph)
        candidates=deepcopy(inventory['candidates'])
        if not 1<=len(candidates)<=5:raise ValueError('TARGET_CANDIDATE_BOUND')
        if not isinstance(request_key,str)or not request_key:raise ValueError('REQUEST_KEY_REQUIRED')
        for candidate in candidates:
            candidate['intake']=admit_investigation_candidate(candidate['intake'],catalog)
            for field,value in candidate.get('explicit',{}).items():
                if candidate['intake'].get(field)!=value:raise ValueError('EXPLICIT_TARGET_CHANGED:'+field)
        identity='guided:'+digest([self.estate,request_key])
        fingerprint=digest([intake,source,inventory])
        try:prior=self.state.get(self.namespace,identity)
        except KeyError:prior=None
        if prior:
            if prior['body']['intake_hash']!=fingerprint:raise StateConflict('REQUEST_KEY_DIFFERENT_INTAKE')
            return self.poll(identity)
        value={'id':identity,'estate':self.estate,'intake_hash':fingerprint,'intake':deepcopy(intake),
               'source':deepcopy(source),'candidate_inventory':{**deepcopy(inventory),'candidates':candidates},
               'status':'QUEUED','outcome':None,'created_at':datetime.now(timezone.utc).isoformat()}
        self.state.put(self.namespace,identity,value)
        return self.poll(identity)

    def poll(self,identity):
        saved=self.state.get(self.namespace,identity)
        value=saved['body']
        if value['estate']!=self.estate:raise PermissionError('CASE_OUTSIDE_ESTATE')
        return deepcopy(value)

    def resume(self, identity, *, intake, source, answer, question_hash):
        """Continue a saved question under the original case identity and ledger.

        A checkpoint keeps its original target/context and receives the answer as
        a message. A pre-engine question re-admits the newly clarified intake.
        The CAS prevents two replies from dispatching the same pause twice.
        """
        saved=self.state.get(self.namespace,identity);case=saved['body']
        if case['estate']!=self.estate or case['status']!='NEEDS_INPUT':
            raise StateConflict('CASE_NOT_WAITING_FOR_REPLY')
        if digest(case['outcome'].get('question'))!=question_hash:
            raise StateConflict('CASE_QUESTION_CHANGED')
        from .investigator_checkpoint import SharedStore
        checkpoint=SharedStore(self.state,'ai-query:'+identity,resume=True).load()
        if checkpoint is not None:
            if checkpoint.get('outcome',{}).get('status')!='NEEDS_INPUT' or checkpoint.get('pending'):
                raise StateConflict('CASE_CHECKPOINT_NOT_AT_QUESTION')
            case['resume_checkpoint']=True
            case['resume_answer']=answer
        else:
            resolved=admit(intake,Catalog.from_graph(self.graph))
            if source is not None and source.get('kind')!='FORM':
                from .guided_text_resolver import Resolver
                checked=Resolver(catalog=Catalog.from_graph(self.graph),model=None,record=lambda _:None).check(
                    source['text'],{'proposal':intake,'provenance':source['provenance'],'figure_mentions':source['figure_mentions']})
                if checked['status']!='READY':raise ValueError('CLARIFIED_INTAKE_NOT_READY')
            case.update(intake=resolved,source=deepcopy(source) if source else {'kind':'FORM'})
        case['status']='QUEUED'
        self.state.put(self.namespace,identity,case,revision=saved['revision'])
        return self.run(identity)

    def run(self,identity):
        if self.state.mode=='live':
            from .round23_calendar import require_live_window
            require_live_window()
        saved=self.state.get(self.namespace,identity);case=saved['body']
        if case['estate']!=self.estate:raise PermissionError('CASE_OUTSIDE_ESTATE')
        if case['status']!='QUEUED':return self.poll(identity)
        claimed={**case,'status':'RUNNING'}
        try:claim=self.state.put(self.namespace,identity,claimed,revision=saved['revision'])
        except StateConflict:return self.poll(identity)
        engine=None
        try:
            engine=self.engine_factory(deepcopy(claimed))
            outcome=engine.run()
            if claimed.get('resume_checkpoint'):
                if outcome.get('status')!='NEEDS_INPUT' or not callable(getattr(engine,'resume_answer',None)):
                    raise ValueError('CASE_CHECKPOINT_RESUME_REQUIRED')
                outcome=engine.resume_answer(claimed['resume_answer'])
            if not isinstance(outcome,dict) or not outcome.get('status') or not outcome.get('business'):
                raise ValueError('ENGINE_MUST_DELIVER_BUSINESS_OUTCOME')
            finished={**claimed,'status':outcome['status'],'outcome':outcome}
            finished.pop('resume_checkpoint',None);finished.pop('resume_answer',None)
        except Exception as error:
            # Private checkpoints retain precise native/model diagnostics.
            # This lifecycle row does not echo arbitrary exception payloads.
            from .planner_recording import _safe
            message=str(error)
            try:_safe(message.encode())
            except ValueError:message='Details withheld by secret protection'
            handoff={'intake':deepcopy(claimed['intake']),'queries':[],
                'query_history_status':'NOT_ESTABLISHED_BEFORE_ENGINE_INITIALIZATION',
                'lineage_status':'NOT_ESTABLISHED_BEFORE_ENGINE_INITIALIZATION',
                'ruled_out':[],'stopping_point':type(error).__name__+': '+message,
                'next_checks':['Inspect the retained initialization error and native control receipts in this run capture.']}
            if engine is not None:
                context=getattr(engine,'context',None)
                queries=getattr(getattr(engine,'queries',None),'records',None)
                if isinstance(context,dict):handoff.update(context=deepcopy(context),lineage_status='RETAINED_ENGINE_CONTEXT')
                if isinstance(queries,list):handoff.update(queries=deepcopy(queries),query_history_status='RETAINED_ENGINE_QUERY_RECORDS')
            finished={**claimed,'status':'INTERRUPTED','error_type':type(error).__name__,
                      'outcome':{'status':'INTERRUPTED','business':'The investigation did not establish completion; partial case evidence is retained.',
                                 'stop':type(error).__name__+': '+message,'handoff':handoff}}
        self.state.put(self.namespace,identity,finished,revision=claim['revision'])
        return deepcopy(finished)


def install(workspace,*,graph,state,estate,engine_factory,recording_class='EXACT'):
    workspace.guided_graph=graph
    workspace.guided_cases=Cases(state=state,graph=graph,estate=estate,
        engine_factory=engine_factory,recording_class=recording_class)
    return workspace.guided_cases
