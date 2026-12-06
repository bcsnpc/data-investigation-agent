import io
import json
import unittest
from unittest.mock import patch
from investigator.worker_console import ConsoleSteps


class WorkerConsoleTests(unittest.TestCase):
    def test_each_provider_retry_is_a_separate_call_without_response_content(self):
        out=io.StringIO();log=ConsoleSteps('run-test',stream=out)
        def event(name,**values):log.observe('guided-case-event',{'event':name,**values})
        event('WORKER_MODEL_START',role='INVESTIGATOR',provider='anthropic',model='model-test')
        event('REASONING_REQUEST',reservation='call-one',body={'system':'private prompt'})
        event('REASONING_TRANSIENT',error='private diagnostic')
        event('REASONING_REQUEST',reservation='call-two',body={'system':'private prompt'})
        event('REASONING_RESPONSE',reservation='call-two',body={'content':'private answer','usage':{'input_tokens':5,'cache_read_input_tokens':7,'output_tokens':3}})
        event('WORKER_MODEL_END',role='INVESTIGATOR',status='COMPLETED',duration_seconds=4)
        rows=[json.loads(x) for x in out.getvalue().splitlines()]
        calls=[r for r in rows if r['event']=='model_end']
        self.assertEqual(len(calls),2);self.assertEqual(calls[0]['status'],'FAILED_OR_USAGE_UNKNOWN')
        self.assertEqual(calls[1]['input_tokens'],12);self.assertEqual(calls[1]['output_tokens'],3)
        self.assertNotIn('private',out.getvalue())

    def test_existing_capture_hook_projects_normal_audit_once(self):
        import tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from investigator.normal_audit import AuditContext
        out=io.StringIO();console=ConsoleSteps('run-test',stream=out)
        with tempfile.TemporaryDirectory() as root:
            parent=SimpleNamespace(root=Path(root),console=console,record=lambda *args:None)
            audit=AuditContext(parent,'run-test')
            audit.record('guided-case-event',{'event':'WORKER_TURN','turn':2,'case_id':'case-test'})
        rows=[json.loads(line) for line in out.getvalue().splitlines()]
        self.assertEqual(len(rows),1);self.assertEqual(rows[0]['turn'],2)

    def test_model_wrapper_preserves_result_and_exception(self):
        from types import SimpleNamespace
        from investigator.adapters.provider_runtime import UnifiedClient
        events=[]
        client=UnifiedClient(SimpleNamespace(budget=SimpleNamespace(purpose='EVALUATOR'),model='test-model'),provider='anthropic',record=events.append)
        result={'normalized_usage':{'input_tokens':2,'output_tokens':1},'content':'private response'}
        with patch.object(client,'_complete',return_value=result):
            self.assertIs(client.complete(tools=[{'name':'repair_delivery'}]),result)
        self.assertEqual(events[0]['role'],'repair');self.assertEqual(events[-1]['input_tokens'],2)
        self.assertNotIn('private response',json.dumps(events))
        failure=RuntimeError('private provider failure')
        with patch.object(client,'_complete',side_effect=failure):
            with self.assertRaises(RuntimeError) as caught:client.complete()
        self.assertIs(caught.exception,failure)
        self.assertEqual(events[-1]['status'],'FAILED');self.assertNotIn('private provider failure',json.dumps(events))

    def test_capture_steps_are_ordered_without_payloads(self):
        out=io.StringIO();log=ConsoleSteps('run-test',stream=out,clock=lambda:10)
        log.observe('status',{'status':'STARTED'})
        log.observe('guided-case-event',{'event':'WORKER_MODEL_START','role':'INTAKE','provider':'anthropic','model':'model-test','prompt':'private prompt'})
        log.observe('guided-case-event',{'event':'WORKER_MODEL_END','role':'INTAKE','provider':'anthropic','model':'model-test','duration_seconds':2,'input_tokens':123,'output_tokens':45,'status':'COMPLETED','response':'private response'})
        log.observe('guided-case-event',{'event':'WORKER_TURN','turn':1,'case_id':'case-test'})
        log.observe('guided-case-event',{'event':'QUERY_RESULT','query':{'text':'SELECT private_cell FROM dbo.orders','layer':'gold','id':'query:test:1','asset_ids':['dbo.orders'],'status':'SUCCEEDED','row_count':1,'result':{'rows':[{'customer':'private_cell'}]},'duration_seconds':3}})
        log.observe('guided-case-event',{'event':'DELIVERY_EVALUATION_CLASSIFIED','checks':{'target':{'passed':False,'failure_kind':'completeness','reason':'private model response'}}})
        log.observe('guided-investigator-result',{'conclusion':{'verdict_class':'DEVIATION'},'business':'private answer'})
        log.observe('status',{'status':'COMPLETED'})
        self.assertFalse(log.ended) # Capture completion is before final seal.
        log.observe('worker-completed',{'status':'COMPLETED'})
        text=out.getvalue();rows=[json.loads(x) for x in text.splitlines()]
        self.assertEqual([x['sequence'] for x in rows],list(range(1,len(rows)+1)))
        self.assertTrue(all(x['code'].startswith('scripts/') and len(x['code'].split(':'))==2 for x in rows))
        self.assertEqual(rows[0]['event'],'run_start');self.assertEqual(rows[-1]['event'],'run_end')
        self.assertTrue(any(x['event']=='verdict' for x in rows))
        self.assertNotIn('private',text);self.assertNotIn('SELECT',text)
        query=next(x for x in rows if x['event']=='query_end')
        self.assertEqual(query['row_count'],1);self.assertEqual(query['validation'],'allowed')
        self.assertEqual(query['target_objects'],['dbo.orders'])

    def test_rejection_never_copies_query_or_diagnostic(self):
        out=io.StringIO();log=ConsoleSteps('run-test',stream=out)
        log.observe('guided-case-event',{'event':'QUERY_RESULT','query':{'text':'SELECT secret_column','native_dispatched':False,'failure_class':'SCHEMA','error':'patient 123 is private','result':{'rows':['private']}}})
        row=json.loads(out.getvalue());self.assertEqual(row['validation'],'rejected')
        self.assertNotIn('patient',out.getvalue());self.assertNotIn('secret_column',out.getvalue())

    def test_secrets_are_withheld_even_in_permitted_fields(self):
        for secret in ('Bearer abcdefghijklmnop','password=abcdefghijklmnop','sk-ant-abcdefghijklmnop','https://x/?token=abc'):
            out=io.StringIO();log=ConsoleSteps(secret,stream=out)
            log.observe('guided-case-event',{'event':'WORKER_MODEL_START','role':'INTAKE','provider':secret,'model':secret})
            self.assertNotIn(secret,out.getvalue())
        with patch.dict('os.environ',{'FAKE_API_KEY':'abcdefghijklmnop'}):
            out=io.StringIO();log=ConsoleSteps('run-test',stream=out)
            log.observe('guided-case-event',{'event':'WORKER_MODEL_START','role':'INTAKE','model':'abcdefghijklmnop'})
            self.assertNotIn('abcdefghijklmnop',out.getvalue())

    def test_broken_stdout_and_malformed_events_do_not_change_execution(self):
        class Broken:
            def write(self,*args):raise OSError('closed')
        log=ConsoleSteps('run-test',stream=Broken())
        log.observe('status',{'status':'STARTED'})
        log.observe('guided-case-event',{'event':'QUERY_RESULT','query':None})
        log.observe('guided-case-event',{'event':'DELIVERY_EVALUATION_CLASSIFIED','checks':42})


if __name__=='__main__':unittest.main()
