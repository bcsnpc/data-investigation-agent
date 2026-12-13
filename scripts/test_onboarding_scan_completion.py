import unittest
from datetime import datetime, timedelta, timezone
from investigator.onboarding_scans import matches
from investigator.shared_state import sha


class CompletionTests(unittest.TestCase):
    def test_slow_completed_scan_is_not_mistaken_for_an_old_scan(self):
        now = datetime.now(timezone.utc)
        config = {'estate': 'example'}
        snapshot = {'revision': 1}
        receipt = {'run_id': 'scan', 'estate': 'example', 'config_hash': sha(config),
                   'graph_snapshot_hash': sha(snapshot),
                   'observed_at': (now - timedelta(minutes=20)).isoformat(),
                   'completed_at': (now - timedelta(minutes=1)).isoformat()}
        def check(value):
            return matches(value, 'scan', 'example', config, snapshot, now=now)
        self.assertTrue(check(receipt))
        for change in (
            {'completed_at': (now - timedelta(minutes=11)).isoformat()},
            {'completed_at': (now + timedelta(seconds=1)).isoformat()},
            {'completed_at': (now - timedelta(minutes=21)).isoformat()},
            {'completed_at': 'not-a-time'}, {'completed_at': now.replace(tzinfo=None).isoformat()},
            {'config_hash': 'wrong'}, {'graph_snapshot_hash': 'wrong'},
            {'estate': 'other'}, {'run_id': 'other'}, {'status': 'FAILED'},
        ):
            with self.subTest(change=change):
                self.assertFalse(check({**receipt, **change}))
        legacy = {k: v for k, v in receipt.items() if k != 'completed_at'}
        self.assertFalse(check(legacy))
        legacy['observed_at'] = (now - timedelta(minutes=1)).isoformat()
        self.assertTrue(check(legacy))


if __name__ == '__main__':
    unittest.main()
