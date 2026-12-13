"""Offline replay of the real tool loop; no provider or estate calls."""
import io
import json
import unittest
from unittest.mock import patch
from investigator.worker_console import ConsoleSteps
from investigator.worker_observation import span, checked, record
from test_round23_reasoning import LoopTests, tool


class InvestigationLoggingTests(unittest.TestCase):
    def test_replayed_tool_loop_preserves_result_and_emits_turns_queries_checks(self):
        fixture=LoopTests()
        query={'layer':'gold','query':'SELECT id FROM dbo.Items','purpose':'recreate'}
        responses=[tool('run_sql',{**query,'query':'DELETE FROM dbo.Items'}),tool('run_sql',query)]
        engine=fixture.assemble(responses);engine.tool_limit=2
        fixture.execute.return_value={'columns':['id'],'rows':[['PRIVATE_RESULT_CELL']]}
        output=io.StringIO();console=ConsoleSteps('synthetic-run',stream=output)
        events=[]
        def save(event):
            events.append(event);console.observe('guided-case-event',event)
        engine.queries.save=save
        result=engine.run()
        self.assertEqual(result['status'],'UNRESOLVED')
        self.assertEqual(fixture.execute.call_count,1)
        rows=[json.loads(line) for line in output.getvalue().splitlines()]
        starts=[r for r in rows if r['event']=='turn_start']
        ends=[r for r in rows if r['event']=='turn_end']
        self.assertEqual([r['turn'] for r in starts],[1,2])
        self.assertEqual([r['tools'] for r in ends],[['run_sql'],['run_sql']])
        queries=[r for r in rows if r['event']=='query']
        self.assertEqual(len(queries),2)
        self.assertEqual(queries[0]['validation'],'rejected')
        self.assertNotIn('query_text',queries[0])
        self.assertIn('SELECT',queries[1]['query_text'])
        self.assertEqual(queries[1]['rows'],1)
        evidence=next(r for r in rows if r['event']=='evidence')
        self.assertEqual(evidence['columns'],['id'])
        self.assertEqual(evidence['query_id'],queries[1]['evidence_id'])
        self.assertNotIn('PRIVATE_RESULT_CELL',output.getvalue())
        self.assertEqual([r['sequence'] for r in rows],list(range(1,len(rows)+1)))
        from pathlib import PurePosixPath
        for row in rows:
            path,function=row['code'].split(':')
            self.assertTrue(path.startswith('scripts/'))
            self.assertFalse(PurePosixPath(path).is_absolute())
            self.assertNotIn('..',PurePosixPath(path).parts)
            self.assertNotIn('\\',path)
            self.assertTrue(function)
        self.assertTrue(all(q['code']=='scripts/investigator/investigative_queries.py:run' for q in queries))
        self.assertTrue(all(r['code']=='scripts/investigator/ai_investigation.py:run' for r in starts+ends))

    def test_cached_query_still_has_one_request_event_without_another_read(self):
        fixture=LoopTests();engine=fixture.assemble([]);events=[];engine.queries.save=events.append
        for _ in range(2):engine.queries.run('gold','SELECT id FROM dbo.Items',kind='sql',purpose='recreate')
        self.assertEqual(fixture.execute.call_count,1)
        requests=[e for e in events if e['event']=='WORKER_QUERY']
        self.assertEqual(len(requests),2);self.assertTrue(requests[1]['cached'])

    def test_safe_projection_covers_setup_lineage_repair_and_both_checks(self):
        output=io.StringIO();console=ConsoleSteps('synthetic-run',stream=output)
        save=lambda e:console.observe('guided-case-event',e)
        with span(save,'schema_context_and_triage'):
            record(save,'WORKER_LINEAGE',estate='example',objects=4,duration_seconds=2)
        record(save,'WORKER_REPAIR',attempt=1,action='contract')
        checked(save,'delivery_finding',lambda:42)
        with self.assertRaisesRegex(ValueError,'MISSING_CITATION'):
            checked(save,'delivery_finding',lambda:(_ for _ in ()).throw(ValueError('MISSING_CITATION: PRIVATE_DATA')))
        record(save,'DELIVERY_EVALUATION_CLASSIFIED',checks={'question':{'passed':False,'reason':'PRIVATE_MODEL_RESPONSE','failure_kind':'completeness'}})
        rows=[json.loads(x) for x in output.getvalue().splitlines()]
        self.assertEqual([r['event'] for r in rows],['stage_start','lineage','stage_end','repair','check','check','check'])
        self.assertEqual(rows[-2]['reason'],'MISSING_CITATION')
        self.assertNotIn('PRIVATE',output.getvalue())

    def test_validated_text_truncated_and_secret_text_withheld_without_losing_event(self):
        for secret in ('Bearer abcdefghijklmnop','password=abcdefghijklmnop','Server=host;Password=abcdefghijklmnop','sk-ant-abcdefghijklmnop'):
            output=io.StringIO();console=ConsoleSteps('synthetic-run',stream=output)
            console.observe('guided-case-event',{'event':'WORKER_QUERY','validation':'allowed','query_text':'SELECT '+secret})
            row=json.loads(output.getvalue())
            self.assertEqual(row['event'],'query');self.assertNotIn('query_text',row)
            self.assertNotIn(secret,output.getvalue())
        output=io.StringIO();console=ConsoleSteps('synthetic-run',stream=output)
        console.observe('guided-case-event',{'event':'WORKER_QUERY','validation':'allowed','query_text':'SELECT '+('x'*3000)})
        self.assertEqual(len(json.loads(output.getvalue())['query_text']),2000)

    def test_layer_is_from_declared_native_binding_not_object_name(self):
        output=io.StringIO();console=ConsoleSteps('synthetic-run',stream=output)
        console.observe('guided-case-event',{'event':'WORKER_CONTEXT','estate':'example','layers':[{'asset_id':'fabric://workspace/container','role':'REFINED'}]})
        console.observe('guided-case-event',{'event':'WORKER_QUERY','target_objects':['fabric://workspace/container/table/unrelated_name'],'layer':'native:route','validation':'allowed'})
        row=json.loads(output.getvalue());self.assertEqual(row['layer'],'silver');self.assertEqual(row['estate'],'example')

    def test_bootstrap_and_capture_share_sequence_and_channel(self):
        from investigator.worker_console import bootstrap_stage,console_for_run
        with patch('investigator.worker_console._active_console',None),patch('sys.stdout',new_callable=io.StringIO) as output:
            with bootstrap_stage({'run_id':'synthetic-run','environment':{'DIA_LOG_CHANNEL':'servicenow'}}):pass
            console_for_run('synthetic-run').observe('status',{'status':'STARTED'})
            rows=[json.loads(x) for x in output.getvalue().splitlines()]
        self.assertEqual([r['event'] for r in rows],['run_start','stage_start','stage_end'])
        self.assertTrue(all(r['channel']=='servicenow' for r in rows))
        self.assertTrue(all(r['code'] for r in rows))

    def test_observation_failure_does_not_change_exception_or_return(self):
        broken=lambda e:(_ for _ in ()).throw(RuntimeError('logging unavailable'))
        self.assertEqual(checked(broken,'check',lambda:42),42)
        error=ValueError('BUSINESS_ERROR')
        with self.assertRaises(ValueError) as caught:
            with span(broken,'setup'):raise error
        self.assertIs(caught.exception,error)
