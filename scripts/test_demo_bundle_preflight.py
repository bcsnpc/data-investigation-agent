import hashlib
import ast
import json
from pathlib import Path
import tempfile
import unittest
from demo_bundle_preflight import bootstrap, validate_materialized, require_receipt
from investigator.estate_config import engine_manifest


class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.estate=json.loads((Path(__file__).resolve().parents[1]/'config/estates/practice-fixture.json').read_bytes())
        self.manifest=engine_manifest(self.estate)

    def test_current_schemas_and_exact_reference_are_checked_without_intake(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);path=root/'manifest.json';path.write_text(json.dumps(self.manifest))
            (root/'definition.json').write_bytes(b'{}')
            blueprint={'archive':{'sha256':'a'*64},'spec':{'definition':{'path':'/inputs/definition.json','sha256':hashlib.sha256(b'{}').hexdigest()},'ticket':{'path':'/inputs/generated-only.json','sha256':'b'*64}}}
            result=validate_materialized({'manifest':'/inputs/manifest.json'},blueprint,self.estate,root)
            self.assertEqual(result['reference_count'],1);self.assertEqual(result['ai_calls'],0)
            self.assertEqual(result['ticket_runs'],0);self.assertEqual(result['estate_reads'],0)
            self.manifest['fixture_states']=[];path.write_text(json.dumps(self.manifest))
            with self.assertRaisesRegex(ValueError,'fixture_states'):
                validate_materialized({'manifest':'/inputs/manifest.json'},blueprint,self.estate,root)

    def test_expired_cost_observation_fails_valid_bundle_before_intake(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'manifest.json').write_text(json.dumps(self.manifest))
            blueprint={'archive':{'sha256':'a'*64},'spec':{}}
            config={'manifest':'/inputs/manifest.json','platform_cost_observation':{
                'observed_at':100000-86401,'charged_microdollars':0,'source':'synthetic-cost-query'}}
            with patch('demo_bundle_preflight.time.time',return_value=100000):
                with self.assertRaisesRegex(ValueError,'RUNNER_PLATFORM_COST_OBSERVATION_STALE'):
                    validate_materialized(config,blueprint,self.estate,root)
                config['platform_cost_observation']['observed_at']=100000-86400
                result=validate_materialized(config,blueprint,self.estate,root)
            self.assertEqual((result['ticket_runs'],result['ai_calls'],result['estate_reads']),(0,0,0))

    def test_hash_and_path_mismatch_fail_preflight(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);(root/'manifest.json').write_text(json.dumps(self.manifest))
            blueprint={'archive':{'sha256':'a'*64},'spec':{'definition':{'path':'/inputs/manifest.json','sha256':'b'*64}}}
            with self.assertRaisesRegex(ValueError,'HASH_DIFFERS'):
                validate_materialized({'manifest':'/inputs/manifest.json'},blueprint,self.estate,root)
            with self.assertRaisesRegex(ValueError,'PATH_INVALID'):
                validate_materialized({'manifest':'/inputs/../outside.json'},blueprint,self.estate,root)

    def test_dry_bootstrap_has_no_ticket_dispatch(self):
        base=(Path(__file__).resolve().parents[1]/'infra/demo-web/file-bootstrap.py').read_text()
        source=bootstrap(base,{'archive':{},'spec':{}},self.estate,Path(__file__).with_name('demo_bundle_preflight.py').read_text())
        compile(source,'preflight','exec')
        calls=[n.func.id for n in ast.walk(ast.parse(source)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)]
        self.assertNotIn('run',calls)
        self.assertIn('validate_materialized',source)
        self.assertTrue(source.endswith('raise SystemExit(0)\n'))

    def test_promotion_requires_matching_successful_zero_intake_worker(self):
        estate={};blueprint={'archive':{'sha256':'a'*64}};image='registry@sha256:'+'b'*64
        receipt={'status':'CONFIG_VALIDATED_NO_INTAKE','bundle_sha256':'a'*64,
                 'estate_sha256':hashlib.sha256(b'{}').hexdigest(),'ticket_runs':0,'ai_calls':0,'estate_reads':0}
        native={'properties':{'status':'Succeeded','template':{'containers':[{'image':image}]}}}
        self.assertTrue(require_receipt(receipt,blueprint=blueprint,estate=estate,image=image,native_execution=native))
        for key,value in (('bundle_sha256','c'*64),('estate_sha256','c'*64),('ai_calls',1),('estate_reads',1),('ticket_runs',1)):
            with self.assertRaisesRegex(ValueError,'NOT_PROVEN'):
                require_receipt({**receipt,key:value},blueprint=blueprint,estate=estate,image=image,native_execution=native)
        for state in ('Running','Failed'):
            native['properties']['status']=state
            with self.assertRaisesRegex(ValueError,'NOT_PROVEN'):
                require_receipt(receipt,blueprint=blueprint,estate=estate,image=image,native_execution=native)


if __name__=='__main__':unittest.main()
