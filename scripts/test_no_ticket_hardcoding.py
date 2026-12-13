"""Build guard: fixture identifiers/expected totals cannot enter runtime policy."""
import unittest
from audit_ticket_literals import violations,estate_answer_fields


class NoTicketHardcodingTests(unittest.TestCase):
    def test_runtime_has_no_ticket_literals_or_saved_intake_switches(self):
        self.assertEqual([], violations())

    def test_estate_answer_guard_checks_nested_fields_not_only_known_totals(self):
        self.assertEqual(['/installation/fixture_states','/layers/0/expected_answer'],estate_answer_fields(
            {'installation':{'fixture_states':[]},'layers':[{'expected_answer':'an unknown new answer'}]}))
        self.assertEqual([],estate_answer_fields({'layers':{'source':{'objects':['sql/server/database/table']}}}))


if __name__=='__main__': unittest.main()
