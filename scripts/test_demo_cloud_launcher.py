import base64
import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import Mock,patch
import zlib
from investigator.adapters.demo_cloud_launcher import file_template, ManagedIdentityCommands


class LauncherTests(unittest.TestCase):
    def test_unknown_native_state_does_not_fetch_outcome(self):
        from investigator.adapters.demo_cloud_launcher import user
        for native,expected in [('Unknown','Running'),(None,'Running'),('Pending','Running'),('Running','Running'),('Succeeded','Succeeded'),('Failed','Failed')]:
            with self.subTest(native=native),patch('investigator.adapters.investigator_harness_user.AzureCLIUser') as factory:
                factory.return_value.poll.return_value={'status':native}
                instance=user('unused',Mock(),'bootstrap')
                self.assertEqual(instance.poll({})['status'],expected)
                instance.outcome.assert_not_called()

    def test_large_bootstrap_roundtrips_and_executes_identically(self):
        import os
        bootstrap='#'+('native metadata '*12000)+'\nbootstrap_result=42\n'
        template={'containers':[{'image':'pinned','env':[{'name':'DIA_RUNNER_ESTATE_JSON','value':'{}'}]}]}
        value,_=file_template(template,bootstrap)
        container=value['containers'][0]
        self.assertLess(len(container['command'][2]),120000)
        self.assertTrue(all(len(e['value'])<120000 for e in container['env']))
        env={e['name']:e['value'] for e in container['env']}
        with patch.dict(os.environ,env,clear=True):
            result={};exec(container['command'][2],result)
            self.assertEqual(result['bootstrap_result'],42)
        corrupt={**env,'DIA_WEB_BOOTSTRAP_0':base64.b64encode(zlib.compress(b'bootstrap_result=0')).decode()}
        with patch.dict(os.environ,corrupt,clear=True),self.assertRaises(AssertionError):
            exec(container['command'][2],{})

    def test_start_timeout_is_marked_uncertain_before_dispatch(self):
        import tempfile
        transport=Mock();transport.job='/approved'
        transport.start.side_effect=TimeoutError('uncertain')
        commands=ManagedIdentityCommands(transport,'bootstrap')
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'input.json';path.write_text('{}')
            with patch('investigator.adapters.demo_cloud_launcher.file_template',return_value=({},{})):
                with self.assertRaises(TimeoutError):
                    commands(['az','rest','--method','post','--url','https://management.azure.com/approved/start','--body','@'+str(path)])
        self.assertTrue(commands.start_attempted)

    def test_file_transport_roundtrip_keeps_image_and_config_identical(self):
        raw=json.dumps({'checks':{'demo':{}},'environment':{'large':'x'*200000}})
        template={'containers':[{'image':'pinned@sha256:'+'a'*64,'command':['original'],
             'env':[{'name':'DIA_RUNNER_ESTATE_JSON','value':raw}]}]}
        value,proof=file_template(template,'verified bootstrap')
        env={r['name']:r['value'] for r in value['containers'][0]['env']}
        restored=zlib.decompress(base64.b64decode(''.join(env['DIA_HEALTHNET_FILE_CONFIG_'+str(i)] for i in range(int(env['DIA_HEALTHNET_FILE_CONFIG_PARTS'])))))
        self.assertEqual(restored,raw.encode())
        self.assertEqual(proof['config_sha256'],hashlib.sha256(restored).hexdigest())
        self.assertEqual(value['containers'][0]['image'],template['containers'][0]['image'])
        self.assertEqual(template['containers'][0]['command'],['original'])

    def test_preflight_lists_only_same_group_and_subscription(self):
        transport=Mock();transport.job='/subscriptions/sub/resourceGroups/rg/providers/Microsoft.App/jobs/job-dia-worker'
        transport.executions.return_value=[]
        commands=ManagedIdentityCommands(transport,'bootstrap')
        args=['az','containerapp','job','execution','list','--name','job-dia-graph-scan','--resource-group','rg','--subscription','sub']
        self.assertEqual(json.loads(commands(args).stdout),[])
        transport.executions.assert_called_once_with('job-dia-graph-scan')
        with self.assertRaises(ValueError):commands(args[:-1]+['another'])
        transport.start.assert_not_called()

    def test_no_arbitrary_command_or_other_job(self):
        transport=Mock();transport.job='/approved';transport.account='account'
        commands=ManagedIdentityCommands(transport,'bootstrap')
        with self.assertRaises(ValueError): commands(['az','role','assignment','create'])
        with self.assertRaises(ValueError):
            commands(['az','rest','--method','post','--url','https://management.azure.com/other/start','--body','@unused'])
        with self.assertRaises(ValueError):commands.fetch('https://other.blob.core.windows.net/captures/x')
        transport.start.assert_not_called()



class DescriptorBootstrapTests(unittest.TestCase):
    def test_materializer_precedes_unchanged_runner(self):
        from investigator.adapters.demo_cloud_launcher import descriptor_bootstrap
        base = "try:result=run(config,next(iter(config['checks'])))\nexcept Exception:raise\n"
        descriptor = {'url':'https://example.invalid/input','sha256':'a'*64,'size':42}
        script = descriptor_bootstrap(base, {'spec':{},'archive':{}}, descriptor, 'def materialize(*a,**kw): pass')
        compile(script, '<bootstrap>', 'exec')
        self.assertLess(script.index('materializer["materialize"]'), script.index('try:result=run'))
        self.assertIn('config.pop("input",None)',script)
        self.assertIn(base.strip(),script)
        with self.assertRaises(ValueError): descriptor_bootstrap('no entry', {}, descriptor, '')

if __name__=='__main__':unittest.main()
