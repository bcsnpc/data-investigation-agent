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

    def get(self, case_id):
        row=self._operation('SELECT body FROM dia_web.run_control WHERE identity=%s',(case_id,),fetch=True)
        if row is None:raise KeyError(case_id)
        return row[0] if isinstance(row[0],dict) else json.loads(row[0])

    def save_ui(self, case):
        if not re.fullmatch('[0-9a-f]{32}',case['id']):raise ValueError('CASE_ID_INVALID')
        fields=('id','estate_id','requester','requester_object_id','mode','status','started_at',
                'conversation','question','question_at','worker_resume_key','askback_v4',
                'answered_once','remaining_microdollars','result_reference','events_reference','image_digest')
        value={key:case[key] for key in fields if key in case}
        value['request']={k:v for k,v in case.get('request',{}).items() if k!='screenshot'}
        value['attempts']=[{k:v for k,v in attempt.items() if k in ('execution_id','status')} for attempt in case.get('attempts',[])]
        body=json.dumps(value,ensure_ascii=False)
        if len(body.encode('utf8'))>1000000:raise ValueError('WEB_CONTEXT_BOUND')
        self._operation('INSERT INTO dia_web.run_control(identity,body) VALUES (%s,%s::jsonb) ON CONFLICT(identity) DO UPDATE SET body=excluded.body',
            ('ui:'+case['id'],body))


class CloudHarnessRunner(HarnessRunner):
    def __init__(self, *, controls, **kwargs):
        self.controls,self.owned_case=controls,None
        super().__init__(**kwargs)

    def admit(self, value, *, case_id):
        self.controls.claim(case_id)
        self.owned_case=case_id
        try:return super().admit(value,case_id=case_id)
        except Exception:
            # Existing admission only reads budgets and records its local claim;
            # it has not invoked prepare or submitted a job at this point.
            self.controls.release(case_id);self.owned_case=None;raise

    def _claims(self):
        super()._claims()
        if self.owned_case and self.owned_case not in self.claims:
            self.controls.release(self.owned_case);self.owned_case=None
