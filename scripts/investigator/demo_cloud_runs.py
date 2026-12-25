"""Durable single-run admission for a web process that can scale to zero.

An interrupted process leaves its claim held. Reconciliation uses saved worker
execution IDs; this store never starts, retries or cancels a worker.
"""
import json
import re
from .demo_runner import HarnessRunner

DDL = """CREATE TABLE IF NOT EXISTS dia_web.run_control (
 identity text PRIMARY KEY, body jsonb NOT NULL CHECK (octet_length(body::text)<=1048576)
);"""


class RunControl:
    def __init__(self, connect):self.connect=connect

    def _operation(self, sql, values, *, fetch=False):
        connection=self.connect()
        try:
            with connection.cursor() as cursor:
                cursor.execute(sql,values)
                result=cursor.fetchone() if fetch else None
            connection.commit()
            return result
        except Exception:
            connection.rollback();raise
        finally:connection.close()

    def claim(self, case_id):
        if not re.fullmatch('[0-9a-f]{32}',case_id):raise ValueError('CASE_ID_INVALID')
        row=self._operation("INSERT INTO dia_web.run_control(identity,body) VALUES ('admission',%s::jsonb) ON CONFLICT(identity) DO NOTHING RETURNING identity",
            (json.dumps({'case_id':case_id}),),fetch=True)
        if not row:raise ValueError('DEMO_RUN_ACTIVE_OR_UNCERTAIN_RECONCILE_FIRST')

    def release(self, case_id):
        self._operation("DELETE FROM dia_web.run_control WHERE identity='admission' AND body->>'case_id'=%s",(case_id,))

    def started(self, case_id, run):
        if not re.fullmatch('[0-9a-f]{32}',case_id):raise ValueError('CASE_ID_INVALID')
        if set(run)!={'execution_name','run_id','image'}:raise ValueError('RUN_REFERENCE_FIELDS_ONLY')
        if not all(isinstance(v,str) and 0<len(v)<512 for v in run.values()):raise ValueError('RUN_REFERENCE_BOUND')
        # Never replace an execution ID after a possibly accepted submission.
        row=self._operation('INSERT INTO dia_web.run_control(identity,body) VALUES (%s,%s::jsonb) ON CONFLICT(identity) DO NOTHING RETURNING identity',
            (case_id,json.dumps(run)),fetch=True)
        if not row:raise ValueError('RUN_REFERENCE_ALREADY_RECORDED')

    def prestart_failed(self, case_id):
        if not re.fullmatch('[0-9a-f]{32}',case_id):raise ValueError('CASE_ID_INVALID')
        self._operation('INSERT INTO dia_web.run_control(identity,body) VALUES (%s,%s::jsonb) ON CONFLICT(identity) DO NOTHING',
            ('prestart:'+case_id,json.dumps({'confirmed_no_start':True})))

    def get(self, case_id):
        row=self._operation('SELECT body FROM dia_web.run_control WHERE identity=%s',(case_id,),fetch=True)
        if row is None:raise KeyError(case_id)
        return row[0] if isinstance(row[0],dict) else json.loads(row[0])

    def blocking(self):
        """Read the admission owner without retrying or releasing its claim."""
        row=self._operation("""SELECT u.body->>'id',u.body->>'estate_id',u.body->>'status'
          FROM dia_web.run_control a LEFT JOIN dia_web.run_control u
          ON left(u.identity,3)='ui:' AND u.body->'attempts' @>
             jsonb_build_array(jsonb_build_object('execution_id',a.body->>'case_id'))
          WHERE a.identity='admission' LIMIT 1""",(),fetch=True)
        if row is None:return None
        return {'case_id':row[0],'estate':row[1],'status':row[2],
                'state':'STOPPING' if row[2]=='STOPPING' else 'RUNNING' if row[2] in ('RUNNING','RESUMING') else
                        'WAITING' if row[2]=='CLARIFYING' else 'RECONCILIATION_REQUIRED'}

    def stop_intent(self, identity, value):
        row=self._operation('INSERT INTO dia_web.run_control(identity,body) VALUES (%s,%s::jsonb) ON CONFLICT(identity) DO NOTHING RETURNING identity',
                            ('stop:'+identity,json.dumps(value)),fetch=True)
        return bool(row)

    def stop_confirmed(self, identity, native_status):
        self._operation("UPDATE dia_web.run_control SET body=body || %s::jsonb WHERE identity=%s",
                        (json.dumps({'confirmed':True,'native_status':native_status}),'stop:'+identity))

    def save_ui(self, case):
        if not re.fullmatch('[0-9a-f]{32}',case['id']):raise ValueError('CASE_ID_INVALID')
        fields=('id','estate_id','requester','requester_object_id','mode','status','started_at',
                'conversation','question','question_at','worker_resume_key','askback_v4',
                'answered_once','remaining_microdollars','result_reference','events_reference','image_digest','saved_input_required',
                'continuation_source','logical_request_key','continuation','failure_result')
        value={key:case[key] for key in fields if key in case}
        if case.get('status')=='FAILED' and isinstance(case.get('result'),dict):
            value['failure_result']={k:case['result'][k] for k in
                ('status','verdict','explanation','message','admission_reason','worker_started')
                if k in case['result']}
        value['request']={k:v for k,v in case.get('request',{}).items() if k!='screenshot'}
        value['attempts']=[{k:v for k,v in attempt.items() if k in ('execution_id','status')} for attempt in case.get('attempts',[])]
        body=json.dumps(value,ensure_ascii=False)
        if len(body.encode('utf8'))>1000000:raise ValueError('WEB_CONTEXT_BOUND')
        self._operation('INSERT INTO dia_web.run_control(identity,body) VALUES (%s,%s::jsonb) ON CONFLICT(identity) DO UPDATE SET body=excluded.body',
            ('ui:'+case['id'],body))


def reconcile_claim(runner, controls, transport):
    """Recover only a physically terminal or proven pre-dispatch claim.

    This clears serial admission, never usage-ledger holds or incurred charges.
    Missing references and uncertain dispatches remain blocked.
    """
    from .demo_cloud_stop import TERMINAL
    try:attempt=controls.get('admission')['case_id']
    except KeyError:return
    try:record=controls.get(attempt)
    except KeyError:
        try:proof=controls.get('prestart:'+attempt)
        except KeyError:return
        if proof.get('confirmed_no_start') is not True:return
    else:
        if transport.status(record['execution_name'])['properties']['status'] not in TERMINAL:return
    runner.release_terminal(attempt)


class CloudHarnessRunner(HarnessRunner):
    def __init__(self, *, controls, **kwargs):
        self.controls,self.owned_case=controls,None
        self.reconcile=None
        super().__init__(**kwargs)

    def admit(self, value, *, case_id):
        if callable(self.reconcile):self.reconcile()
        self.controls.claim(case_id)
        self.owned_case=case_id
        try:return super().admit(value,case_id=case_id)
        except Exception:
            # Existing admission only reads budgets and records its local claim;
            # it has not invoked prepare or submitted a job at this point.
            self.controls.release(case_id);self.owned_case=None;raise

    def run(self, request, *, case_id, emit):
        from .adapters.demo_cloud_launcher import BeforeStartError
        try:return super().run(request,case_id=case_id,emit=emit)
        except BeforeStartError:
            # The cloud transport proves no start POST was attempted.
            # A dispatch timeout never has this type and keeps its claim.
            with self.lock:
                self.claims.pop(case_id,None)
                self._claims()
            raise

    def release_terminal(self, case_id):
        # Caller has independently confirmed terminal/pre-dispatch state.
        # Clear the same process-local hold as well as the durable exact claim.
        with self.lock:
            self.claims.pop(case_id,None)
            HarnessRunner._claims(self)
            self.controls.release(case_id)
            if self.owned_case==case_id:self.owned_case=None

    def _claims(self):
        super()._claims()
        if self.owned_case and self.owned_case not in self.claims:
            self.controls.release(self.owned_case);self.owned_case=None
