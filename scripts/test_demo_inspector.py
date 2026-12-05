import hashlib
import json
import subprocess
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from investigator.demo_inspector import project, safe, sealed_records, inspect_saved, numeric_values, preview_rows, arithmetic_checks, ticket_inputs, context_refs
from investigator.demo_cloud_auth import cloud_facade, EntraIdentity
from investigator.process_tape import bytes_of


def event(name, **kwargs):
    return {'pointer':'saved#'+name,'kind':'guided-case-event','value':{'event':name,**kwargs}}


class InspectorTests(unittest.TestCase):
    def test_only_captured_events_and_specialized_roles(self):
        records=[event('REASONING_REQUEST',reservation='r',body={'model':'m','system':'SECRET_PROMPT','messages':[], 'tools':[{'name':'run_sql'}]}),
                 event('REASONING_RESPONSE',reservation='r',body={'content':[{'type':'thinking','thinking':'PRIVATE_THOUGHT'}, {'type':'tool_use','name':'run_sql','input':{'query':'SELECT 1'}}]}),
                 event('AI_NORMALIZED_USAGE',step='INVESTIGATOR',cost_microdollars=10,normalized_usage={'input_tokens':5,'output_tokens':2})]
        value=project(records)
        self.assertEqual(len(value['events']),2)
        self.assertEqual(value['summary']['calls_by_role'],{'Investigator':1})
        self.assertTrue(all(e['pointer'] in {r['pointer'] for r in records} for e in value['events']))
        self.assertEqual(value['events'][1]['origin'],'Investigator')
        self.assertEqual(value['events'][1]['destination'],'Orchestrator')
        self.assertNotIn('SECRET_PROMPT',json.dumps(value));self.assertNotIn('PRIVATE_THOUGHT',json.dumps(value))
        self.assertTrue(all(e['offset_seconds'] is None for e in value['events']))

    def test_sensitive_values_never_reach_projection(self):
        value=safe({'password':'DO_NOT_SHOW','connection_string':'private','text':'Bearer abc.xyz.123 Password=example; Server=db;PWD=bad', 'nested':{'api_key':'no'}})
        raw=json.dumps(value)
        for token in ('DO_NOT_SHOW','private','abc.xyz.123','example','PWD=bad'):self.assertNotIn(token,raw)

    def test_seal_and_path_and_record_hash_checked(self):
        body={'run_id':'r','records':[{'key':'r/00000001-normal-audit-batch.json','sha256':'bad'}]}
        body['seal']=hashlib.sha256(bytes_of(body)).hexdigest()
        t=Mock();t.capture.side_effect=[json.dumps(body).encode(),b'{}']
        with self.assertRaisesRegex(ValueError,'HASH'):sealed_records(t,'r')
        t.status.assert_not_called();t.start.assert_not_called()
        body['records'][0]['key']='r/../other.json';body.pop('seal');body['seal']=hashlib.sha256(bytes_of(body)).hexdigest()
        t.capture.side_effect=[json.dumps(body).encode()]
        with self.assertRaisesRegex(ValueError,'PATH'):sealed_records(t,'r')

    def test_no_live_actions_and_estate_access(self):
        history=Mock();history.get.return_value={'estate':'x','status':'RUNNING'};captures=Mock();controls=Mock()
        with self.assertRaises(PermissionError):inspect_saved('a'*32,history=history,controls=controls,captures=captures,estates={},code_pack={})
        with self.assertRaisesRegex(ValueError,'FINISHED'):inspect_saved('a'*32,history=history,controls=controls,captures=captures,estates={'x':{}},code_pack={})
        captures.outcome.assert_not_called();controls.release.assert_not_called()

    def test_inspector_requires_signed_allowlisted_user(self):
        claims={'tid':'t','oid':'owner','name':'Owner'}
        identity=EntraIdentity(tenant_id='t',client_id='a',allowed_object_ids=['owner'],verify=lambda t:claims)
        service=Mock();service.inspect_saved.return_value={'events':[]}
        app=cloud_facade(service,identity,hostname='host',assets='.',tickets=[])
        env={'HTTP_HOST':'host','PATH_INFO':'/v1/investigations/'+'a'*32+'/inspector','REQUEST_METHOD':'GET'}
        def request():
            status=[];raw=b''.join(app(env,lambda s,h:status.append(s)));return status[0],raw
        self.assertTrue(request()[0].startswith('401'));service.inspect_saved.assert_not_called()
        env['HTTP_X_MS_TOKEN_AAD_ID_TOKEN']='signed';claims['oid']='other'
        self.assertTrue(request()[0].startswith('403'));service.inspect_saved.assert_not_called()
        claims['oid']='owner';self.assertTrue(request()[0].startswith('200'))

    def test_exact_source_lines_at_bound_commit(self):
        root=Path(__file__).resolve().parents[1]
        pack=json.loads((root/'apps/demo-kit/inspector-code.json').read_text())
        if not (root/'.git').exists():self.skipTest('Exact-commit source verification runs in the checkout, not the code-only image')
        for image,mapping in pack.items():
            self.assertIn('@sha256:',image)
            if subprocess.run(['git','cat-file','-e',mapping['commit']],cwd=root,capture_output=True).returncode:self.skipTest('Historical commit absent from shallow checkout; verified during package generation')
            for entry in [*mapping['events'].values(),*mapping.get('references',[])]:
                source=subprocess.check_output(['git','show',entry['commit']+':'+entry['file']],cwd=root).decode('utf-8-sig').splitlines()
                self.assertEqual(entry['source'],'\n'.join(source[entry['start']-1:entry['end']]))
                self.assertLessEqual(entry['end']-entry['start']+1,30)
                self.assertIn('/blob/'+entry['commit']+'/',entry['url'])

    def test_replay_without_audit_does_not_invent_ai_steps(self):
        history=Mock();history.get.return_value={'estate':'x','status':'COMPLETED','result_reference':'replay:ref'}
        captures=Mock();captures.saved_case.return_value={'result':{'explanation':'Retained answer'}}
        result=inspect_saved('a'*32,history=history,controls=Mock(),captures=captures,estates={'x':{}},code_pack={})
        self.assertEqual(result['events'],[]);self.assertEqual(result['answer']['explanation'],'Retained answer')

    def test_legacy_hyphenated_run_id_preserves_record_kind(self):
        raw=bytes_of({'business':'Saved answer','conclusion':{'verdict_class':'UNRESOLVED'}})
        manifest={'run_id':'old-run','records':[{'key':'old-run/00000001-result.json','sha256':hashlib.sha256(raw).hexdigest()}]}
        manifest['seal']=hashlib.sha256(bytes_of(manifest)).hexdigest()
        transport=Mock();transport.capture.side_effect=[bytes_of(manifest),raw]
        records=sealed_records(transport,'old-run')
        self.assertEqual(records[0]['kind'],'result')
        self.assertEqual(project(records)['answer']['business'],'Saved answer')

    def test_rejection_preserves_recorded_reason(self):
        result=project([event('DEMO_EVIDENCE_READ',evidence_id='e',evidence={'rejected_tool':'submit_finding','reason':'Scope differs','error_type':'ValueError'})])
        self.assertEqual(result['events'][0]['label'],'Tool rejected')
        self.assertEqual(result['events'][0]['reason'],'Scope differs')
        self.assertEqual(result['events'][0]['style'],'attention')

    def test_json_embedded_secret_and_rows_are_bounded(self):
        result=safe({'text':'{"api_key":"hidden-value","result":"visible"}', 'rows':list(range(20))})
        self.assertNotIn('hidden-value',str(result));self.assertEqual(len(result['rows']),5)

    def test_browser_metrics_handle_missing_legacy_values(self):
        import shutil
        if not shutil.which('node'):self.skipTest('Node unavailable in Python-only shard')
        root=Path(__file__).resolve().parents[1]
        result=subprocess.check_output(['node','-e',"const m=require('./apps/demo-kit/inspector.js');console.log(JSON.stringify([m.metricValue('duration_seconds',null),m.metricValue('cost_microdollars',125000),m.metricValue('input_tokens',12000)]))"],cwd=root,text=True)
        self.assertEqual(json.loads(result),['Not recorded','$0.125000','12,000'])

    def test_unknown_historical_cost_is_not_reported_as_zero(self):
        for cost in (None,0.2,{}):
            result=project([{'pointer':'saved#result','kind':'result','value':{'cost':cost}}])
            self.assertIsNone(result['summary']['cost_microdollars'])
            self.assertIsNone(result['summary']['input_tokens'])

    def test_sql_decimal_strings_and_cited_rows_beyond_preview(self):
        rows=[{'value':str(n)} for n in range(10,18)]
        selected,positions=preview_rows(rows,numeric_values(['17']))
        self.assertEqual(len(selected),5);self.assertIn(rows[-1],selected);self.assertIn(8,positions)
        self.assertEqual(numeric_values('17.00'),numeric_values(17))
        self.assertEqual(numeric_values('There are 17 items'),set())
        projection=project([event('QUERY_RESULT',query={'id':'q','layer':'source','result':{'rows':rows}}),
                            {'pointer':'saved#answer','kind':'result','value':{'technical':{'numbers':[17]}}}])
        self.assertEqual(projection['answer_map']['numbers'][0]['evidence_ids'],['q'])
        self.assertIn(8,projection['events'][0]['detail']['preview_row_numbers'])

    def test_arithmetic_requires_recorded_expression_and_support(self):
        index={'q':numeric_values(['17','12','5'])}
        self.assertEqual(arithmetic_checks('17 - 12 = 5',index)[0]['status'],'Verified from retained values')
        self.assertEqual(arithmetic_checks('17 - 12 = 4',index)[0]['status'],'Not verified')
        self.assertEqual(arithmetic_checks('The difference is five',index),[])

    def test_ticket_input_comes_from_call_not_later_history(self):
        body={'model':'m','messages':[{'role':'user','content':json.dumps({'ticket':{'text':'Original question','report':'addr8'}})}]}
        result=project([event('REASONING_REQUEST',reservation='r',body=body)],ticket='Later edited question')
        self.assertEqual(result['events'][0]['detail']['ticket_fields_in_call'],[{'text':'Original question','report':'addr8'}])
        self.assertNotIn('Later edited question',json.dumps(result['events']))
        self.assertIn('addr8',context_refs(body))

    def test_code_mapping_is_runtime_and_provider_specific(self):
        root=Path(__file__).resolve().parents[1]
        pack=json.loads((root/'apps/demo-kit/inspector-code.json').read_text())
        for image,mapping in pack.items():
            for entry in mapping['events'].values():
                self.assertFalse(Path(entry['file']).name.startswith('test_'))
            self.assertIn('reasoning_anthropic.py',mapping['events']['REASONING_REQUEST:anthropic']['file'])
            records=[event('REASONING_REQUEST',provider='anthropic',reservation='r',body={})]
            value=project(records,run={'image':image},code_pack=pack)
            self.assertEqual(value['events'][0]['code']['file'],'scripts/investigator/adapters/reasoning_anthropic.py')
            records[0]['value']['provider']='unknown'
            self.assertIsNone(project(records,run={'image':image},code_pack=pack)['events'][0]['code'])


if __name__=='__main__':unittest.main()
