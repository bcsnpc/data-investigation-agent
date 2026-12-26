import unittest
from datetime import datetime

from investigator.build_phase import round24_limits


class NovemberRequestIncrease(unittest.TestCase):
    def test_owner_approved_month_only_and_model_unchanged(self):
        for month, total, scan, investigation in [('2026-11', 20500, 2500, 17905), ('2026-12', 14500, 11300, 3105), ('2027-01', 9000, 2500, 6405)]:
            with self.subTest(month=month):
                limits = round24_limits(datetime.fromisoformat(month + '-15T00:00:00+00:00').timestamp())
                self.assertEqual(limits['total_limit'], total)
                self.assertEqual(limits['limits'], {'SCAN': scan, 'INVESTIGATION': investigation, 'RESTORATION': 95})
                self.assertEqual(limits['model_microdollars'], 150000000)
                self.assertEqual(sum(limits['limits'].values()), total)


if __name__ == '__main__':
    unittest.main()
