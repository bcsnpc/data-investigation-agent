"""Demo live API uses a mocked existing runner; no model or estate calls."""
from copy import deepcopy
import io
import json
from pathlib import Path
import secrets
import tempfile
import time
import unittest
from unittest.mock import patch
from investigator.demo_service import DemoService, browser_app, present
from investigator.demo_runner import HarnessRunner, trace_events
from investigator.investigation_api import TokenAuth
from test_round28_configuration import draft


class Runner:
    def __init__(self): self.calls = []
    def admit(self, request, *, case_id): return {'funded': True}
    def run(self, request, *, case_id, emit):
        self.calls.append(request)
        emit(dict(phase='Query', label='Count', layer='Source', value=12, evidence_id='q1'))
        return dict(conclusion='AS DESIGNED', business='The count is 12.', technical='No change needed.',
                    case={'queries': [dict(id='q1', layer='Source', text='SELECT COUNT(*) FROM app.entries', result={'rows': [[12]]})]},
                    cost={'actual': 0.02}, timing={'wall_seconds': 1})


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.token = secrets.token_urlsafe(48)
        self.auth = TokenAuth(self.token, principal='demo-presenter', estates=['draft'])
        self.submitted = dict(text='Why 12?', estate_id='draft', requester='demo-presenter', mode='live')
        self.runner = Runner(); config = draft(); config['enabled'] = True; config['mode'] = 'live'
        self.recording = dict(request={**self.submitted, 'mode': 'replay'}, result={'verdict': 'As designed', 'explanation': 'Saved only'}, progress=[{'phase': 'Verdict', 'label': 'Saved verdict'}])
        with patch('investigator.estate_config.validate', side_effect=deepcopy):
            self.service = DemoService(root=self.tmp.name, estates={'draft': config}, recordings=[self.recording], live_runner=self.runner)
        self.app = browser_app(self.service, self.auth, port=8787, assets=Path(__file__).resolve().parents[1]/'apps/demo-kit', tickets=[])

    def call(self, path, body=None, **extra):
        raw = json.dumps(body).encode() if body else b''
        env = dict(REQUEST_METHOD='POST' if body else 'GET', PATH_INFO=path, HTTP_HOST='127.0.0.1:8787',
                   CONTENT_TYPE='application/json', CONTENT_LENGTH=str(len(raw)), HTTP_X_DIA_DEMO='1', **{'wsgi.input': io.BytesIO(raw)})
        env.update(extra); status=[]
        raw=b''.join(self.app(env, lambda s,h: status.append(int(s.split()[0]))))
        return status[0], raw

    def test_live_submit_poll_result_and_recording_no_token(self):
        code, raw=self.call('/v1/investigations', self.submitted); self.assertEqual(code,202)
        path=json.loads(raw)['status_url']
        for _ in range(100):
            status=json.loads(self.call(path)[1])
            if status['status']!='RUNNING': break
            time.sleep(.01)
        self.assertEqual(status['mode'],'LIVE'); self.assertEqual(status['status'],'COMPLETED')
        self.assertEqual(status['progress'][0]['evidence_id'],'q1')
        result=json.loads(self.call(path+'/result')[1]); self.assertEqual(result['verdict'],'As designed')
        self.assertEqual(len(self.runner.calls),1)
        self.assertEqual(len(list(Path(self.tmp.name).glob('recording-*.json'))),1)
        self.assertNotIn(self.token,''.join(p.read_text() for p in Path(self.tmp.name).glob('*')))

    def test_replay_has_visible_mode_and_saved_events_never_calls_live(self):
        _,raw=self.call('/v1/investigations',{**self.submitted,'mode':'replay','saved_run_id':next(iter(self.service.engine.saved_runs))})
        status=json.loads(self.call(json.loads(raw)['status_url'])[1])
        self.assertEqual(status['mode'],'REPLAY'); self.assertEqual(status['progress'],self.recording['progress'])
        self.assertEqual(self.runner.calls,[])

    def test_new_wording_uses_normal_intake_and_evaluation_is_not_public(self):
        fresh={**self.submitted,'text':'Please investigate this completely new business question.'}
        self.assertEqual(self.call('/v1/investigations',fresh)[0],202)
        for _ in range(100):
            if self.runner.calls: break
            time.sleep(.01)
        self.assertEqual(self.runner.calls[0]['text'],fresh['text'])
        for _ in range(100):
            if not self.service._active: break
            time.sleep(.01)
        self.assertEqual(self.call('/v1/investigations',{**fresh,'mode':'evaluation'})[0],400)

    def test_evaluation_only_denial_precedes_runner_admission(self):
        self.service.estates['draft']['mode']='evaluation_only'
        code,raw=self.call('/v1/investigations',self.submitted)
        self.assertEqual(code,400)
        self.assertEqual(json.loads(raw)['error'],'This estate is reserved for testing.')
        self.assertEqual(self.runner.calls,[])

    def test_replay_without_selected_saved_run_is_refused(self):
        code,raw=self.call('/v1/investigations',{**self.submitted,'mode':'replay'})
        self.assertEqual(code,400)
        self.assertEqual(self.runner.calls,[])

    def test_same_origin_and_custom_post_header_block_cross_site_requests(self):
        for extra in ({'HTTP_HOST':'evil.example'}, {'HTTP_ORIGIN':'http://evil.example'}, {'HTTP_X_DIA_DEMO':''}):
            self.assertEqual(self.call('/v1/investigations',self.submitted,**extra)[0],403)
        self.assertEqual(self.call('/../../CLAUDE.md')[0],404)
        self.assertNotIn(self.token,self.call('/')[1].decode())

    def test_disabled_live_and_admission_errors_do_not_start_worker(self):
        self.service.live_enabled=False
        self.assertEqual(self.call('/v1/investigations',self.submitted)[0],400)
        self.assertEqual(self.runner.calls,[])

    def test_presentation_excludes_private_config_and_trace_projects_real_values(self):
        v=present({'conclusion':'UNRESOLVED','environment':{'secret':'never'},'case':{'queries':[]}})
        self.assertNotIn('secret',json.dumps(v))
        self.assertEqual(trace_events({'case':{'queries':[{'id':'q','result':{'rows':[[7]]}}]}})[0]['value'],[[7]])
        self.assertEqual(trace_events({'event':'QUERY_RESULT','query':{'id':'q','result':{'rows':[[9]]}}})[0]['value'],[[9]])
        self.assertEqual(trace_events({'demo_event':{'phase':'Query','value':9}}),[{'phase':'Query','value':9}])
        self.assertEqual(present({'conclusion':{'verdict_class':'AS DESIGNED'}})['verdict'],'As designed')
        self.assertEqual(present({'conclusion':'CONSISTENT_TO_BOUNDARY'})['verdict'],'Unresolved')

    def test_presentation_keeps_visible_layer_names(self):
        v=present({'case':{'context':{'layers':{'opaque':{'label':'Source application'}}},'queries':[{'id':'q','layer':'opaque'}]}})
        self.assertEqual(v['evidence'][0]['layer'],'Source application')

    def test_difference_highlight_uses_declared_source_not_query_order(self):
        rows=[{'id':str(i),'layer':layer,'purpose':'compare','result':{'rows':[{'units':v}]}}
              for i,(layer,v)in enumerate([('gold',9),('source',7),('silver',7)])]
        source={'layer':'source','declared':True,'admitted_in_case':True,'reachable':True}
        v=present({'conclusion':{'verdict_class':'DEVIATION'},'case':{'context':{'system_of_record':source},'queries':rows}})
        self.assertEqual([p['changed']for p in v['layer_trace']],[True,False,False])

    def test_screenshot_transport_preserves_hash_without_changing_text_or_target(self):
        from cloud_guided_investigator import split_ticket_attachment
        attachment={'sha256':'a'*64,'field_names':[]}
        submitted={'text':'Why this number?', 'screenshot':attachment}
        plain,pinned=split_ticket_attachment(submitted)
        self.assertEqual(plain,{'text':'Why this number?'})
        self.assertEqual(pinned,attachment)
        self.assertEqual(submitted['screenshot'],attachment)
        legacy={'intake':{'visual':'selected'}}
        self.assertEqual(split_ticket_attachment(legacy),(legacy,None))
        with self.assertRaises(Exception): split_ticket_attachment({'text':'q','screenshot':{'sha256':'not-a-hash','field_names':[]}})

    def test_sum_aliases_highlight_only_matching_unfiltered_integer_quantity(self):
        layers={k:{'label':k,'objects':[{'id':k,'metadata':{'columns':[{'name':'units','data_type':'bigint'}]}}]} for k in ('source','gold')}
        rows=[dict(id='s',layer='source',asset_ids=['source'],purpose='compare',text='SELECT SUM(CAST(units AS bigint)) AS source_units FROM app.movements',result={'rows':[{'source_units':7}]}),
              dict(id='g',layer='gold',asset_ids=['gold'],purpose='compare',text='SELECT SUM(units) AS gold_units FROM dbo.values_table',result={'rows':[{'gold_units':9}]}),
              dict(id='subset',layer='gold',asset_ids=['gold'],purpose='compare',text='SELECT SUM(units) AS product_units FROM dbo.values_table WHERE product_id=7',result={'rows':[{'product_units':3}]})]
        context={'layers':layers,'system_of_record':{'layer':'source','declared':True,'admitted_in_case':True,'reachable':True}}
        v=present({'conclusion':'DEVIATION','case':{'context':context,'queries':rows}})
        self.assertEqual([x['changed']for x in v['layer_trace']],[False,True,False])
        layers['source']['objects'][0]['metadata']['columns'][0]['data_type']='decimal'
        v=present({'conclusion':'DEVIATION','case':{'context':context,'queries':rows}})
        self.assertFalse(any(x['changed']for x in v['layer_trace']))

    def test_arm_get_compatibility_never_rewrites_start(self):
        from demo_native_installation import control_command
        cli=['python','-m','azure.cli'];resource='/subscriptions/s/resourceGroups/g/providers/Microsoft.App/jobs/job-demo'
        read=control_command(cli+['containerapp','job','show','--ids',resource],cli,resource)
        self.assertEqual(read[len(cli):len(cli)+3],['rest','--method','get'])
        start=cli+['rest','--method','post','--url','https://management.azure.com'+resource+'/start?api-version=2025-01-01']
        self.assertEqual(control_command(start,cli,resource),start)

    def test_demo_capture_rebinding_survives_actual_execution_binding(self):
        from demo_native_installation import rebind_capture
        from investigator.adapters.runner_schedule import bind_execution
        scope=dict(account_url='https://example.blob.core.windows.net',prefix='prior/run',run_id='demo-one',max_bytes=1024)
        policy={'identities':{'capture':{'runner_captures':[scope]}}}
        updated=rebind_capture(policy,account_url=scope['account_url'],old_prefix='prior/run',new_prefix='demo-kit/runner',run_id='demo-one')
        self.assertEqual(scope['prefix'],'prior/run')
        cfg={'per_execution':True,'run_id':'demo-one','capture':dict(account_url=scope['account_url'],prefix='demo-kit/runner'),
             'environment':{'DIA_PLATFORM_GATEWAY_POLICY':json.dumps(updated)},'checks':{}}
        bound=bind_execution(cfg,identifier='fresh-worker')
        grant=json.loads(bound['environment']['DIA_PLATFORM_GATEWAY_POLICY'])['identities']['capture']['runner_captures'][0]
        self.assertEqual(grant,{**scope,'prefix':'demo-kit/runner','run_id':'fresh-worker'})
        with self.assertRaisesRegex(ValueError,'EXACT_CAPTURE'):
            rebind_capture(policy,account_url=scope['account_url'],old_prefix='unknown',new_prefix='demo-kit/runner',run_id='demo-one')
        with self.assertRaisesRegex(ValueError,'EXACT_CAPTURE'):
            rebind_capture({'identities':{'capture':{'runner_captures':[scope,scope]}}},account_url=scope['account_url'],old_prefix='prior/run',new_prefix='demo-kit/runner',run_id='demo-one')

    def test_round_stop_and_persistent_claims(self):
        runner=HarnessRunner(root=Path(self.tmp.name)/'runner',prepare=None,budget=lambda:70000000,round_start=0,admit=lambda _: {},progress=None)
        with self.assertRaisesRegex(ValueError,'DEMO_ADMISSION_STOP'): runner.admit({},case_id='one')
        runner.budget=lambda:0; runner.admit({},case_id='one')
        other=HarnessRunner(root=Path(self.tmp.name)/'runner',prepare=None,budget=lambda:0,round_start=0,admit=lambda _: {},progress=None)
        with self.assertRaisesRegex(ValueError,'UNCERTAIN'):other.admit({},case_id='two')


if __name__=='__main__': unittest.main()
