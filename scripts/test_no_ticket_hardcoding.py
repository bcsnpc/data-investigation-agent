"""Build guard: fixture identifiers/expected totals cannot enter runtime policy."""
import unittest
from audit_ticket_literals import violations


class NoTicketHardcodingTests(unittest.TestCase):
    def test_runtime_has_no_ticket_literals_or_saved_intake_switches(self):
        self.assertEqual([], violations())


if __name__=='__main__': unittest.main()
