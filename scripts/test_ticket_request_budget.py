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

    def test_connection_retries_use_original_investigation_cap_not_setup(self):
        budget=self.budget()
        with budget.investigation():
            for _ in range(40):budget.physical('sql_connection_retry',lambda:None)
            with self.assertRaisesRegex(UsageHold,'GUIDED_PHYSICAL_CAP_REACHED'):
                budget.physical('sql_connection_retry',lambda:self.fail('must not retry'))
        self.assertEqual(budget.used,{'setup':0,'investigation':40})

    def test_current_history_and_security_http_use_investigation_not_setup(self):
        from metadata_auth import MetadataHttp
        budget=self.budget();tokens=Mock();tokens.get_token.return_value='memory-only-token'
        http=MetadataHttp(tokens,meter=budget.evidence)
        http._send=Mock(return_value={'status_code':200,'text':{'value':[]}})
        for _ in range(40):http('workspaces/synthetic/items/synthetic/connections')
        with self.assertRaisesRegex(UsageHold,'GUIDED_PHYSICAL_CAP_REACHED'):
            http('workspaces/synthetic/items/synthetic/connections')
        self.assertEqual(http._send.call_count,40)
        self.assertEqual(budget.used,{'setup':0,'investigation':40})

    def test_repeated_guarded_queries_and_connection_retries_leave_setup_untouched(self):
        import json,sys,tempfile
        from pathlib import Path
        from types import SimpleNamespace
        from unittest.mock import patch
        from investigator.physical_reads import run,guard_scope
        from test_managed_sql_worker import AUTH
        budget=self.budget()
        script='''import json,sys
from types import SimpleNamespace
sys.path.insert(0, REAL_SCRIPTS)
import managed_sql_worker as worker
payload=json.loads(sys.stdin.readline())
assert payload['guarded_query_batch'] is True
sys.modules['investigator.live_gateway']=SimpleNamespace(authorize_sql_payload=lambda p:p,authorize_sql_control=lambda *a:None)
class Cursor:
 def execute(self,query,*args):
  assert 'THROW 51001' in query and 'THROW 51002' in query
  self.rows=[('reader','synthetic')];self.first=True
 def fetchone(self):return self.rows.pop(0) if self.rows else None
 def nextset(self):
  if self.first:
   self.first=False;self.rows=[(7,)];self.description=[('value',int)];return True
  return False
 def close(self):pass
class Connection:
 def cursor(self):return Cursor()
 def close(self):pass
tokens=SimpleNamespace(get_token=lambda *args:'memory-only-token')
result=worker.execute(payload,connect=lambda *args,**kw:Connection(),tokens=tokens,
 protocol=worker.Protocol(True))
print(json.dumps(result),flush=True)
'''.replace('REAL_SCRIPTS',repr(str(Path(__file__).resolve().parent)))
        payload={'server':'synthetic.database.windows.net','database':'synthetic','authentication':AUTH,
                 'query':'SELECT value FROM dbo.synthetic','require_read_only':True,
                 'read_only_objects':['dbo.synthetic'],'max_rows':2,'result_columns':['value']}
        gateway=SimpleNamespace(_network_unlocked=lambda:None,authorize_sql_payload=lambda p:p,authorize_sql_control=lambda *a:None)
        with tempfile.TemporaryDirectory() as folder,patch.dict(sys.modules,{'investigator.live_gateway':gateway}),guard_scope(lambda _:None):
            child=Path(folder)/'managed_sql_worker.py';child.write_text(script)
            for _ in range(7):
                result=budget.query('SOURCE_SQL',lambda:run([sys.executable,str(child)],
                    input=json.dumps(payload),timeout=10))
                self.assertTrue(json.loads(result.stdout)['read_only_verified'])
            for _ in range(2):budget.query('DAX',lambda:None)
            with budget.investigation():
                for _ in range(2):budget.physical('sql_connection_retry',lambda:None)
        self.assertEqual(budget.used,{'setup':0,'investigation':11})
        self.assertEqual(len(self.shared),11)


if __name__=='__main__':unittest.main()
