import io
import json
import sys
from types import SimpleNamespace
import unittest
import sqlite3
from unittest.mock import Mock, patch

import managed_sql_worker as worker

AUTH={'mode':'managed_identity','client_id':'11111111-1111-1111-1111-111111111111',
      'principal_id':'22222222-2222-2222-2222-222222222222','tenant_id':'33333333-3333-3333-3333-333333333333'}


class Cursor:
    def __init__(self, permission=0, rows=None, extra=False):
        self.permission=permission; self.quantity=rows if rows is not None else [(7,)]
        self.calls=[]; self.extra=extra; self.quantity_active=False
    def execute(self, query, *values):
        self.calls.append((query,values)); self.quantity_active=False
        if query == worker.IDENTITY: self.rows=[('reader','synthetic')]
        elif 'fn_my_permissions' in query: self.rows=[(self.permission,)]
        else:
            self.rows=list(self.quantity); self.quantity_active=True
            self.description=[('value',int)]
            if '__surface_identity' in query:
                self.description += [(key,str) for key in ('__surface_identity','__surface_object','__surface_engine')]
        return self
    def fetchone(self):return self.rows.pop(0) if self.rows else None
    def nextset(self):return self.extra and self.quantity_active
    def close(self):pass


class Tests(unittest.TestCase):
    def setUp(self):
        self.payload={'server':'synthetic.database.windows.net','database':'synthetic','authentication':AUTH,
                      'query':'SELECT value FROM dbo.synthetic','read_only_objects':['dbo.synthetic'],
                      'max_rows':2,'result_columns':['value']}
        self.admit=Mock(side_effect=lambda value:{**value,'require_read_only':True})
        self.control=Mock()
        self.gateway=patch.dict(sys.modules,{'investigator.live_gateway':SimpleNamespace(
            authorize_sql_payload=self.admit,authorize_sql_control=self.control)})
        self.gateway.start();self.addCleanup(self.gateway.stop)
        self.tokens=Mock();self.tokens.get_token.return_value='memory-token'

    def run_worker(self, cursor=None, **kwargs):
        self.cursor=cursor or Cursor()
        self.connection=Mock();self.connection.cursor.return_value=self.cursor
        self.connect=Mock(return_value=self.connection)
        return worker.execute(self.payload,connect=self.connect,tokens=self.tokens,**kwargs)

    def test_constant_connectivity_read_keeps_identity_and_database_guards(self):
        self.payload.update(query='SELECT 1 AS value', read_only_objects=[])
        result = self.run_worker(Cursor(rows=[(1,)]))
        self.assertEqual(result['rows'], [{'value': '1'}])
        self.assertIn(worker.DB_GUARD, [q for q, _ in self.cursor.calls])
        with self.assertRaises(worker.ReadOnlyGuardRefused):
            self.run_worker(Cursor(permission=1))
        for query in ('SELECT value FROM dbo.synthetic', 'SELECT 1; UPDATE dbo.synthetic SET value=1', 'SELECT 1 INTO dbo.synthetic'):
            self.payload['query'] = query
            with self.assertRaisesRegex(ValueError, 'object guards required'):
                self.run_worker()

    def test_four_physical_requests_guards_and_memory_only_token(self):
        sink=io.StringIO()
        result=self.run_worker(protocol=worker.Protocol(True,io.StringIO('ALLOW\n'*4),sink))
        events=[json.loads(row) for row in sink.getvalue().splitlines()]
        self.assertEqual([e['kind'] for e in events if e['physical_read']=='REQUEST'],
                         ['sql_identity','sql_database_permissions','sql_object_permissions','sql_quantity'])
        self.assertTrue(result['read_only_verified']);self.assertEqual(result['rows'],[{'value':'7'}])
        self.assertNotIn('memory-token',sink.getvalue()+json.dumps(result))
        self.assertIn('ApplicationIntent=ReadOnly',self.connect.call_args.args[0])
        self.assertEqual(self.connect.call_args.kwargs['attrs_before'][101],1)
        self.assertEqual(self.connection.timeout,30)
        self.connection.close.assert_called_once()

    def test_guarded_ticket_command_has_one_round_trip_and_all_existing_predicates(self):
        class BatchCursor(Cursor):
            def execute(self,query,*values):
                self.calls.append((query,values))
                self.rows=[('reader','synthetic')];self.first=True
                return self
            def nextset(self):
                if self.first:
                    self.first=False;self.rows=[(7,)];self.description=[('value',int)]
                    return True
                return False
        self.payload['guarded_query_batch']=True
        sink=io.StringIO();cursor=BatchCursor()
        result=self.run_worker(cursor,protocol=worker.Protocol(True,io.StringIO('ALLOW\n'),sink))
        self.assertEqual(result['rows'],[{'value':'7'}])
        self.assertTrue(result['read_only_verified'])
        self.assertEqual(len(cursor.calls),1)
        text,args=cursor.calls[0]
        self.assertEqual(args,('synthetic','dbo.synthetic'))
        # Database identity is exact even on a case-insensitive SQL database.
        self.assertIn('DB_NAME() IS NULL',text)
        self.assertIn('CONVERT(varbinary(256), DB_NAME())',text)
        self.assertNotIn('dbo.synthetic',text.split(worker.IDENTITY)[0])
        self.assertIn(worker.DB_GUARD.replace('SELECT COUNT(*), MIN(permission_name)','SELECT 1'),text)
        self.assertIn(worker.OBJECT_GUARD.split('\n',1)[1].replace('SELECT COUNT(*), MIN(permission_name)','SELECT 1'),text)
        self.assertLess(text.index('THROW 51002'),text.index(worker.IDENTITY))
        self.assertLess(text.index(worker.IDENTITY),text.index(self.payload['query']))
        self.assertEqual([e['kind']for e in map(json.loads,sink.getvalue().splitlines())
                          if e['physical_read']=='REQUEST'],['sql_quantity'])

    def test_guarded_command_permission_refusal_never_returns_data(self):
        class DeniedCursor(Cursor):
            def execute(self,query,*values):
                self.calls.append((query,values))
                raise RuntimeError('42000','DIA_SQL_OBJECT_PERMISSION_REFUSED (51002)')
        self.payload['guarded_query_batch']=True
        with self.assertRaises(RuntimeError):self.run_worker(DeniedCursor())
        self.assertEqual(len(self.cursor.calls),1)
        # Native checks are in the command before the user statement, not
        # deferred until the client has already received the result rows.
        text,_=self.cursor.calls[0]
        self.assertLess(text.index('THROW 51002'),text.index(self.payload['query']))

    def test_established_guard_reuse_issues_only_identity_and_quantity(self):
        self.run_worker(protocol=worker.Protocol(True,io.StringIO('ALLOW\nREUSE\nREUSE\nALLOW\n'),io.StringIO()))
        self.assertEqual(len(self.cursor.calls),2)

    def test_permissions_refuse_before_quantity(self):
        with self.assertRaisesRegex(worker.ReadOnlyGuardRefused,'permission guard')as rejected:
            self.run_worker(Cursor(permission=1))
        from investigator.adapters.sql_permission_sources import QUERY
        self.assertEqual([q for q,_ in self.cursor.calls],[worker.IDENTITY,worker.DB_GUARD,QUERY])
        self.assertEqual(rejected.exception.details['guard'],'sql_database_permissions')
        self.assertEqual(rejected.exception.details['principal'],'reader')
        self.assertEqual(rejected.exception.details['unexpected_permission_count'],1)

    def test_permission_audit_is_a_fixed_metadata_control_not_a_data_query(self):
        from investigator.adapters.sql_permission_sources import EFFECTIVE,QUERY
        class AuditCursor(Cursor):
            def execute(self,query,*values):
                self.calls.append((query,values));self.quantity_active=False
                if query==worker.IDENTITY:self.rows=[('reader','synthetic')]
                elif query==EFFECTIVE:self.rows=[('OBJECT','[dbo].[Entries]','INSERT')]
                elif query==QUERY:self.rows=[('GRANT',7,'application','EXTERNAL_USER','INSERT','GRANT','OBJECT_OR_COLUMN','[dbo].[Entries]',None,None)]
                else:raise AssertionError('Application query was attempted')
                return self
        self.payload={'server':'synthetic.database.windows.net','database':'synthetic','authentication':AUTH,'control_mode':'PERMISSION_AUDIT'}
        result=self.run_worker(AuditCursor())
        self.assertEqual(result['status'],'PERMISSION_AUDIT')
        self.assertEqual(result['effective']['rights'][0]['permission_name'],'INSERT')
        self.assertEqual([q for q,_ in self.cursor.calls],[worker.IDENTITY,EFFECTIVE,QUERY])
        self.control.assert_called_once_with('synthetic.database.windows.net','synthetic','PERMISSION_AUDIT')
        self.tokens.reset_mock()
        self.payload['query']='SELECT private_value FROM dbo.Entries'
        with self.assertRaisesRegex(ValueError,'accepts no query'):
            self.run_worker(AuditCursor())
        self.tokens.get_token.assert_not_called()

    def test_view_definition_children_are_read_metadata_but_writes_and_unknowns_still_refuse(self):
        with sqlite3.connect(':memory:')as db:
            db.execute('CREATE TABLE native_permissions(permission_name TEXT)')
            predicate=worker.DB_GUARD.replace("sys.fn_my_permissions(NULL,'DATABASE')",'native_permissions')
            db.executemany('INSERT INTO native_permissions VALUES(?)',[(p,)for p in ('CONNECT','SELECT','VIEW DEFINITION','VIEW SECURITY DEFINITION','VIEW PERFORMANCE DEFINITION')])
            self.assertEqual(db.execute(predicate).fetchone()[0],0)
            for permission in ('INSERT','UPDATE','DELETE','EXECUTE','CONTROL','ALTER ANY USER','IMPERSONATE ANY USER','CREATE TABLE','TAKE OWNERSHIP','VIEW UNKNOWN FUTURE DEFINITION'):
                with self.subTest(permission=permission):
                    db.execute('INSERT INTO native_permissions VALUES(?)',(permission,))
                    self.assertEqual(db.execute(predicate).fetchone()[0],1)
                    db.execute('DELETE FROM native_permissions WHERE permission_name=?',(permission,))

    def test_guard_refusal_retains_safe_identity_count_and_stage_without_driver_text(self):
        source=io.StringIO(json.dumps(self.payload)+'\n');sink=io.StringIO()
        def fail(payload,**kwargs):
            kwargs['progress']['stage']='query'
            raise worker.ReadOnlyGuardRefused('sql_database_permissions','declared-reader','synthetic',(2,))
        with patch.object(sys,'stdin',source),patch.object(sys,'stdout',sink),patch.object(worker,'execute',side_effect=fail):
            self.assertEqual(worker.main(),1)
        result=json.loads(sink.getvalue());self.assertEqual(result['stage'],'query');self.assertEqual(result['read_only_guard']['principal'],'declared-reader');self.assertEqual(result['read_only_guard']['unexpected_permission_count'],2)
        self.assertNotIn('query',result['read_only_guard']);self.assertNotIn('token',sink.getvalue());self.assertNotIn('connection_string',sink.getvalue())

    def test_guard_permission_label_is_closed_and_never_runtime_text(self):
        for text in ('VIEW CHANGE TRACKING','UPDATE'):
            error=worker.ReadOnlyGuardRefused('sql_object_permissions','reader','synthetic',(1,text))
            self.assertEqual(error.details['unexpected_permission'],text)
        error=worker.ReadOnlyGuardRefused('sql_object_permissions','reader','synthetic',(1,'private-runtime-value'))
        self.assertNotIn('unexpected_permission',error.details)

    def test_gateway_refusal_precedes_token_and_connection(self):
        self.admit.side_effect=ValueError('Denied')
        with self.assertRaisesRegex(ValueError,'Denied'):self.run_worker()
        self.tokens.get_token.assert_not_called();self.connect.assert_not_called()

    def test_unmetered_still_establishes_all_guards(self):
        self.run_worker();self.assertEqual(len(self.cursor.calls),4)

    def test_no_row_or_extra_result_overflow(self):
        for cursor in (Cursor(rows=[(1,),(2,),(3,)]), Cursor(extra=True)):
            with self.assertRaises(ValueError):self.run_worker(cursor)

    def test_fabric_surface_is_query_bound_and_empty_is_not_attested(self):
        self.payload['surface_kind']='FABRIC_SQL'
        result=self.run_worker(Cursor(rows=[(7,'reader','synthetic','Microsoft SQL Azure')]))
        self.assertEqual(result['surface_report']['identity'],'reader')
        self.assertEqual(result['surface_report_binding'],'VALUE_QUERY')
        self.assertIsNone(self.run_worker(Cursor(rows=[]))['surface_report'])
        with self.assertRaisesRegex(ValueError,'binding'):
            self.run_worker(Cursor(rows=[(7,'reader','other','Microsoft SQL Azure')]))

    def test_controls_are_separate_from_quantities(self):
        self.payload['control_mode']='PREWARM'
        self.assertEqual(self.run_worker()['status'],'CONNECTED')
        self.control.assert_called_once();self.admit.assert_not_called()
        self.connection.cursor.assert_not_called()

    def test_parameter_values_are_bound_not_formatted(self):
        query,args=worker.bind_parameters("SELECT '@p0', [@p0], @@VERSION WHERE x=@p0 OR y=@p0",[
            {'name':'@p0','value':"x';DROP TABLE sensitive--"}])
        self.assertEqual(query,"SELECT '@p0', [@p0], @@VERSION WHERE x=? OR y=?")
        self.assertEqual(len(args),2)
        with self.assertRaises(ValueError):worker.bind_parameters('SELECT @missing',[])

    def test_connection_string_rejects_host_injection(self):
        self.payload['server']='synthetic;UID=admin'
        with self.assertRaises(ValueError):self.run_worker()
        self.tokens.get_token.assert_not_called()

    def test_retained_error_has_stage_errno_and_no_driver_body(self):
        source=io.StringIO(json.dumps(self.payload)+'\n');sink=io.StringIO()
        def fail(payload, **kwargs):
            kwargs['progress']['stage']='connect'
            raise RuntimeError('28000','Private connection details (18456)')
        with patch.object(sys,'stdin',source),patch.object(sys,'stdout',sink),patch.object(worker,'execute',side_effect=fail):
            self.assertEqual(worker.main(),1)
        result=json.loads(sink.getvalue())
        self.assertEqual(result['stage'],'connect');self.assertEqual(result['error_number'],18456)
        self.assertEqual(result['sqlstate'],'28000');self.assertNotIn('Private',sink.getvalue())


if __name__=='__main__':unittest.main()
