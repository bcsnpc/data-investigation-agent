"""Local debugger cannot submit tickets or expose private capture payloads."""
import io
import json
import os
from pathlib import Path
import unittest
from unittest.mock import patch

from dev.step_through import launch_document, main, read_member
from investigator.step_mode import panel
from investigator.worker_console import ConsoleSteps


class StepThroughTests(unittest.TestCase):
    def test_exact_opt_in_only(self):
        for value in ('', '0', 'true', 'yes'):
            output = io.StringIO()
            with patch.dict(os.environ, {'DIA_STEP_MODE': value}):
                panel({'event': 'turn_start'}, stream=output, read=lambda _: self.fail('paused'))
            self.assertEqual(output.getvalue(), '')

    def test_enabled_panel_pauses_and_excludes_payloads(self):
        output = io.StringIO(); pauses = []
        with patch.dict(os.environ, {'DIA_STEP_MODE': '1'}):
            panel({'event': 'query', 'code': 'scripts/investigator/query_sql.py:compile_query',
                   'validation': 'rejected', 'reason': 'ONE_SELECT_REQUIRED',
                   'result': {'rows': [{'name': 'PRIVATE_CELL_CANARY'}]},
                   'query_text': 'PRIVATE_QUERY_CANARY', 'prompt': 'PRIVATE_PROMPT_CANARY'},
                  stream=output, read=pauses.append)
        self.assertEqual(len(pauses), 1)
        self.assertIn('ONE_SELECT_REQUIRED', output.getvalue())
        self.assertIn('query_sql.py:compile_query', output.getvalue())
        self.assertNotIn('PRIVATE_', output.getvalue())

    def test_hook_uses_sanitized_projection(self):
        output = io.StringIO()
        with patch.dict(os.environ, {'DIA_STEP_MODE': '1'}), patch('builtins.input', return_value=''):
            ConsoleSteps('local-replay', stream=output).observe('guided-case-event', {
                'event': 'WORKER_QUERY', 'validation': 'rejected', 'language': 'SQL',
                'query_text': 'DO_NOT_PRINT_QUERY', 'result': {'rows': [['PRIVATE_CELL']]},
                'reason': 'ONE_SELECT_REQUIRED'})
        self.assertNotIn('DO_NOT_PRINT_QUERY', output.getvalue())
        self.assertNotIn('PRIVATE_CELL', output.getvalue())
        self.assertIn('DIA step: query', output.getvalue())

    def test_launch_uses_only_enabled_normal_estates_and_all_saved_runs(self):
        config = {'one': {'enabled': True, 'mode': 'live'},
                  'two': {'enabled': True, 'mode': 'evaluation_only'},
                  'three': {'enabled': False, 'mode': 'live'}}
        runs = [{'id': 'past-run', 'estate': 'two'}]
        doc = launch_document(config, runs, '.local/replays')
        self.assertEqual(doc['inputs'][0]['options'], ['one'])
        self.assertEqual(doc['inputs'][2]['options'][0]['value'], 'past-run')
        for launch in doc['configurations']:
            self.assertTrue(launch['justMyCode'])
            self.assertEqual(launch['cwd'], '${workspaceFolder}')
            self.assertEqual(launch['env']['DIA_LIVE_ACCESS_DISABLED'], '1')
            self.assertNotIn('ticket text', launch['args'])

    def test_live_is_explicitly_blocked_before_auth_or_submission(self):
        with patch('builtins.print') as output:
            self.assertEqual(main(['live', '--estate', 'arbitrary', '--ticket-text', 'anything']), 2)
        self.assertIn('No ticket submitted', output.call_args.args[0])

    def test_checked_in_debug_files_pass_secret_scanner(self):
        from investigator.planner_recording import _safe
        root = Path(__file__).resolve().parents[1]
        for name in ('scripts/dev/step_through.py', 'scripts/investigator/step_mode.py'):
            raw = (root / name).read_bytes()
            _safe(raw)
            self.assertNotIn(b'AccountKey=', raw)
            self.assertNotIn(b'BEGIN PRIVATE KEY', raw)
        # Editor files are deliberately not included in the public worker image.
        launch = root / '.vscode/launch.json'
        if launch.exists():
            _safe(launch.read_bytes())
            json.loads(launch.read_bytes())

    def test_reference_must_match_hash(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root/'case.json').write_text('{}')
            with self.assertRaisesRegex(ValueError, 'HASH_DIFFERS'):
                read_member(root, {'path': 'case.json', 'sha256': 'changed'})


if __name__ == '__main__':
    unittest.main()
