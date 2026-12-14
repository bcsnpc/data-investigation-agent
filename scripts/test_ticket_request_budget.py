import unittest
from unittest.mock import Mock
from investigator.ticket_request_budget import TicketRequests, SETUP_LIMIT
from investigator.usage_governance import UsageHold
from investigator.physical_reads import scope, _scope


class TicketBudgetTests(unittest.TestCase):
    def budget(self):
        self.shared=[]
        def governed(operation):
            self.shared.append('reserved')
            return operation()
        return TicketRequests(governed,40)

    def test_security_and_metadata_cannot_consume_query_slots(self):
        budget=self.budget()
        for _ in range(SETUP_LIMIT):budget.physical('metadata_read',lambda:None)
        with budget.investigation():
            for _ in range(40):budget.physical('sql_quantity',lambda:None)
        self.assertEqual(budget.used,{'setup':SETUP_LIMIT,'investigation':40})
        self.assertEqual(len(self.shared),SETUP_LIMIT+40)
        with self.assertRaisesRegex(UsageHold,'GUIDED_PHYSICAL_CAP_REACHED'):
            budget.query('DAX',lambda:self.fail('must not dispatch'))

    def test_setup_cannot_borrow_query_allowance(self):
        budget=self.budget()
        for _ in range(SETUP_LIMIT):budget.physical('sql_object_permissions',lambda:None)
        with self.assertRaisesRegex(UsageHold,'ESTATE_SETUP_ALLOWANCE'):
            budget.physical('sql_database_permissions',lambda:self.fail('must not dispatch'))
        self.assertEqual(budget.used['investigation'],0)

    def test_real_sql_protocol_separates_permission_and_quantity_commands(self):
        import json,sys,tempfile
        from pathlib import Path
        from investigator.physical_reads import run
        budget=self.budget()
        with tempfile.TemporaryDirectory() as folder:
            child=Path(folder)/'native_protocol.py'
            child.write_text('''import json,sys
json.loads(sys.stdin.readline())
for kind in ('sql_identity','sql_database_permissions','sql_object_permissions','sql_quantity'):
 print(json.dumps({'physical_read':'REQUEST','kind':kind}),flush=True)
 assert sys.stdin.readline().strip()=='ALLOW'
 print(json.dumps({'physical_read':'DONE','kind':kind,'status':'AVAILABLE'}),flush=True)
print(json.dumps({'status':'AVAILABLE'}),flush=True)
''')
            result=budget.query('SOURCE_SQL',lambda:run([sys.executable,str(child)],input='{}',timeout=5))
        self.assertEqual(json.loads(result.stdout)['status'],'AVAILABLE')
        self.assertEqual(budget.used,{'setup':3,'investigation':1})
        self.assertEqual(len(self.shared),4)

    def test_failed_connection_is_reserved_before_any_child_command(self):
        budget=self.budget()
        def connect():raise ConnectionError('connection failed before identity')
        with self.assertRaises(ConnectionError):budget.query('SOURCE_SQL',connect)
        self.assertEqual(budget.used,{'setup':0,'investigation':1})
        self.assertEqual(self.shared,['reserved'])

    def test_failure_is_charged_and_phase_does_not_leak(self):
        budget=self.budget()
        def fail():raise RuntimeError('native query failed')
        with self.assertRaises(RuntimeError):budget.query('DAX',fail)
        budget.physical('sql_quantity',lambda:None)  # A setup catalog command.
        self.assertEqual(budget.used,{'setup':1,'investigation':1})

    def test_existing_protocol_default_keeps_first_reservation(self):
        with scope(lambda *args:None):self.assertTrue(_scope.get()['first'])

    def test_each_lane_uses_its_own_shared_governed_meter(self):
        query,setup=Mock(side_effect=lambda op:op()),Mock(side_effect=lambda op:op())
        budget=TicketRequests(query,40,setup_meter=setup)
        budget.physical('sql_database_permissions',lambda:None)
        budget.query('DAX',lambda:None)
        self.assertEqual(query.call_count,1);self.assertEqual(setup.call_count,1)


if __name__=='__main__':unittest.main()
