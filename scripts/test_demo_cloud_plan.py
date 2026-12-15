import hashlib
import json
import tempfile
import unittest
from unittest.mock import Mock,patch
from investigator.adapters.demo_cloud_plan import prepare
from investigator.demo_cloud_inputs import canonical

class PlanTests(unittest.TestCase):
    def test_curated_image_includes_lazy_capture_validation(self):
        import subprocess
        import sys
        from pathlib import Path
        from investigator.adapters.demo_cloud_plan import packaging_selftest
        from build_demo_web_context import SEEDS
        self.assertIn('investigator.adapters.blob_artifacts',SEEDS)
        packaging_selftest()
        root=Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as folder:
            subprocess.run([sys.executable,str(root/'scripts/build_demo_web_context.py'),
                '--output',folder],check=True,capture_output=True)
            code=('import sys;sys.path.insert(0,'+repr(str(Path(folder)/'scripts'))+');'
                'from investigator.adapters.demo_cloud_plan import packaging_selftest;packaging_selftest();'
                'from investigator.demo_report_routing import resolve;'
                "assert resolve('An unspecified report', {}, {})['choices'] == []")
            subprocess.run([sys.executable,'-I','-c',code],cwd=folder,check=True,capture_output=True)

    def test_only_ticket_descriptor_uploaded_and_exact_archive_read_retained(self):
        account='https://testaccount.blob.core.windows.net'
        archive=account+'/captures/config/old/immutable.zip'
        blueprint={'spec':{},'archive':{'url':archive,'sha256':'b'*64,'compressed_limit':1000,'expanded_limit':2000}}
        capture={'account_url':account,'prefix':'prior-captures','channel':'worker'}
        policy={'identities':{'worker':{'runner_captures':[{'account_url':account,'prefix':'prior-captures','run_id':'old','max_bytes':1024}], 'http':[{'method':'GET','url':archive,'purpose':'platform_blob'}]}}}
        cfg={'run_id':'old','capture':capture,'environment':{'DIA_PLATFORM_GATEWAY_POLICY':json.dumps(policy)},'input':{'url':archive},'checks':{},'deployment':{'cli':[r'C:\tools\python.exe','-m','azure.cli']}}
        transport=Mock();transport.create_input.return_value={'url':account+'/captures/demo-kit/inputs/'+'a'*32+'.json','sha256':'c'*64,'size':100}
        with tempfile.TemporaryDirectory() as folder, patch('investigator.adapters.demo_cloud_plan.user',return_value='same-runner') as user:
            native,ticket=prepare({'text':'Why is this blank?','_log_channel':'teams'},'a'*32,blueprint=blueprint,runner_config=cfg,transport=transport,root=folder,
                bootstrap="try:result=run(config,next(iter(config['checks'])))\nexcept Exception:raise", materializer_source='',image='registry/image@sha256:'+'d'*64)
            self.assertEqual(native,'same-runner')
            self.assertEqual(ticket['text'],'Why is this blank?')
            uploaded=transport.create_input.call_args.kwargs
            self.assertEqual(set(uploaded),{'text','config_reference'})
            self.assertEqual(uploaded['config_reference'],'sha256:'+hashlib.sha256(canonical(blueprint)).hexdigest())
            saved=json.loads(user.call_args.args[0].read_bytes())
            grants=json.loads(saved['environment']['DIA_PLATFORM_GATEWAY_POLICY'])['identities']['worker']['http']
            self.assertEqual([g['url'] for g in grants],[archive,transport.create_input.return_value['url']])
            self.assertEqual(cfg['run_id'],'old')
            self.assertEqual(saved['image'],'registry/image@sha256:'+'d'*64)
            self.assertEqual(saved['deployment']['cli'],['az'])
            self.assertEqual(saved['environment']['DIA_LOG_CHANNEL'],'teams')
            self.assertNotIn('_log_channel',ticket)
            self.assertEqual(cfg['deployment']['cli'],[r'C:\tools\python.exe','-m','azure.cli'])

    def test_resume_preparation_uses_real_transport_with_saved_counters(self):
        from investigator.adapters.demo_cloud_transport import CloudTransport
        from investigator.ticket_continuation import from_capture
        body={'status':'NEEDS_INPUT','question':{'text':'Which field?'},
              'ticket_request_budget':{'used':{'setup':2,'investigation':7}},
              'timing':{'active_ticket_seconds':123},'physical_requests':9}
        continuation=from_capture(body,request_key='original-run',answer='The overview')
        account='https://testaccount.blob.core.windows.net';archive=account+'/captures/config/immutable.zip'
        blueprint={'spec':{},'archive':{'url':archive,'sha256':'b'*64,'compressed_limit':1000,'expanded_limit':2000}}
        policy={'identities':{'worker':{'runner_captures':[{'account_url':account,'prefix':'prior-captures','run_id':'old','max_bytes':1024}],
                 'http':[{'method':'GET','url':archive,'purpose':'platform_blob'}]}}}
        cfg={'run_id':'old','capture':{'account_url':account,'prefix':'prior-captures','channel':'worker'},
             'environment':{'DIA_PLATFORM_GATEWAY_POLICY':json.dumps(policy)},'input':{'url':archive},'checks':{}}
        session=Mock();session.request.return_value.status_code=201
        credential=Mock();credential.get_token.return_value.token='test-token'
        transport=CloudTransport(credential=credential,session=session,
            job_resource='/subscriptions/1234/resourceGroups/test/providers/Microsoft.App/jobs/job-test',account='testaccount')
        with tempfile.TemporaryDirectory() as folder,patch('investigator.adapters.demo_cloud_plan.user',return_value='worker'):
            native,ticket=prepare({'text':'Question','_demo_continuation':continuation},'a'*32,
                blueprint=blueprint,runner_config=cfg,transport=transport,root=folder,
                bootstrap="try:result=run(config,next(iter(config['checks'])))",materializer_source='',
                image='registry/image@sha256:'+'d'*64)
        self.assertEqual(native,'worker')
        calls=session.request.call_args_list
        self.assertEqual(len(calls),1)
        self.assertEqual(calls[0].args[0],'PUT')
        self.assertEqual(json.loads(calls[0].kwargs['data'])['continuation'],continuation)

    def test_portal_metadata_projection_preserves_layers_without_connectors(self):
        from pathlib import Path
        from build_demo_web_context import presentation_estate
        path=Path(__file__).resolve().parents[1]/'config/estates/practice-fixture.json'
        original=json.loads(path.read_bytes());before=canonical(original)
        projected=presentation_estate(original)
        self.assertEqual(projected['layers'],original['layers'])
        self.assertEqual(projected['source_of_truth'],original['source_of_truth'])
        self.assertIsNone(projected['installation'])
        self.assertFalse(projected['enabled'])
        self.assertTrue(all(not c['enabled'] for c in projected['connectors']))
        self.assertEqual(canonical(original),before)

if __name__=='__main__':unittest.main()
