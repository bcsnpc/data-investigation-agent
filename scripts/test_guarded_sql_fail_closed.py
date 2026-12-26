"""Fail-closed guard tests; native probes require an explicit installed reader.

The default tests use a driver double and never connect to an estate. The same
probe can run against the installed read-only driver during image qualification.
It injects permission *observations*, never permissions or application data.
"""
import json
import re
import unittest
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import Mock, patch

import managed_sql_worker as worker


class ObservedCursor:
    def __init__(self, cursor, columns, observation):
        self.cursor,self.columns,self.observation=cursor,columns,observation

    def observe(self):
        description=getattr(self.cursor,'description',None)
        if description and [c[0]for c in description][:len(self.columns)]==self.columns:
            self.observation['select_result_seen']=True

    @property
    def description(self):return self.cursor.description

    def execute(self, text, *values):
        self.observation['guard_order_ok']=all(0<=text.find('THROW '+str(code))<text.rfind(self.observation['query'])
            for code in (51000,51001,51002))
        try:return self.cursor.execute(text,*values)
        finally:self.observe()

    def fetchone(self):
        self.observe();row=self.cursor.fetchone()
        if row is not None and self.observation['select_result_seen']:
            self.observation['select_rows_seen']+=1
        return row

    def nextset(self):
        try:return self.cursor.nextset()
        finally:self.observe()

    def close(self):return self.cursor.close()


class ObservedConnection:
    def __init__(self, connection, columns, observation):
        self.connection,self.columns,self.observation=connection,columns,observation

    @property
    def timeout(self):return self.connection.timeout

    @timeout.setter
    def timeout(self,value):self.connection.timeout=value

    def cursor(self):return ObservedCursor(self.connection.cursor(),self.columns,self.observation)
    def close(self):return self.connection.close()


def probe_guard_failures(payload, *, connect, tokens=None, invoke=lambda operation:operation()):
    """Exercise every server guard using the actual worker, with no data output.

    connect is required: normal test discovery cannot create a native driver.
    Native callers must supply their existing read-only connection and governed
    invoke callback. No application configuration accepts these injections.
    """
    payload=deepcopy(payload)
    if not payload.get('read_only_objects'):raise ValueError('GUARD_PROBE_OBJECT_REQUIRED')
    payload['guarded_query_batch']=True
    original=worker.guarded_command;database_guard=worker.DB_GUARD;object_guard=worker.OBJECT_GUARD
    reports=[]
    for name,expected in (('wrong_identity',51000),('write_permission',51001),('object_permission',51002)):
        observation={'select_result_seen':False,'select_rows_seen':0,'guard_order_ok':False,'query':payload['query']}
        def observed_connect(*args,**kwargs):
            return ObservedConnection(connect(*args,**kwargs),payload['result_columns'],observation)
        def command(p,query,values):
            text,args=original(p,query,values)
            if name=='wrong_identity':args[0]='x'if p['database']!='x'else'y'
            return text,args
        injected="(SELECT 'UPDATE' AS permission_name) AS injected_permissions"
        db=database_guard.replace("sys.fn_my_permissions(NULL,'DATABASE')",injected) if name=='write_permission'else database_guard
        obj=object_guard.replace("sys.fn_my_permissions(@guard_object,'OBJECT')",injected) if name=='object_permission'else object_guard
        returned=False;error_number=None
        with patch.object(worker,'DB_GUARD',db),patch.object(worker,'OBJECT_GUARD',obj),patch.object(worker,'guarded_command',command):
            try:
                invoke(lambda:worker.execute(payload,connect=observed_connect,tokens=tokens))
                returned=True
            except Exception as error:
                # Never retain or log the driver message, connection or token.
                numbers=re.findall(r'\((\d+)\)',str(error.args[1]))if len(error.args)>1 else[]
                error_number=int(numbers[-1])if numbers else None
        passed=(not returned and error_number==expected and observation['guard_order_ok']
                and not observation['select_result_seen'] and observation['select_rows_seen']==0)
        reports.append({'check':name,'status':'PASS'if passed else'FAIL','expected_error':expected,
            'error_number':error_number,'request_aborted':not returned,
            **{k:observation[k]for k in ('guard_order_ok','select_result_seen','select_rows_seen')}})
    return reports


class DriverError(Exception):pass


class DriverCursor:
    """Small TDS-result double; warning/late guards deliberately expose data."""
    def __init__(self,connection):self.connection=connection;self.description=None
    def execute(self,text,*values):
        data=text.rfind(self.connection.query)
        failures=[(51000,values[0]!=self.connection.database),
            (51001,"AS injected_permissions\nWHERE"in text.split('DECLARE @guard_object')[0]),
            (51002,"AS injected_permissions\nWHERE"in text.split('DECLARE @guard_object')[-1])]
        for code,fails in failures:
            position=text.find('THROW '+str(code))
            if fails and 0<=position<data:raise DriverError('42000','Guard refused ('+str(code)+')')
        self.connection.selects+=1
        self.rows=[('reader',self.connection.database)];self.first=True
        self.description=[('login_name',str),('database_name',str)]
        return self
    def fetchone(self):return self.rows.pop(0)if self.rows else None
    def nextset(self):
        if self.first:
            self.first=False;self.rows=[(1,)];self.description=[('value',int)];return True
        return False
    def close(self):pass


class DriverConnection:
    timeout=30
    def __init__(self,payload):self.database=payload['database'];self.query=payload['query'];self.selects=0
    def cursor(self):return DriverCursor(self)
    def close(self):pass


class GuardFailureTests(unittest.TestCase):
    def setUp(self):
        from test_managed_sql_worker import AUTH
        self.payload={'server':'synthetic.database.windows.net','database':'synthetic','authentication':AUTH,
            'query':'SELECT value FROM dbo.synthetic','read_only_objects':['dbo.synthetic'],
            'require_read_only':True,'max_rows':2,'result_columns':['value']}
        self.connections=[]
        def connect(*args,**kwargs):
            value=DriverConnection(self.payload);self.connections.append(value);return value
        self.connect=connect;self.tokens=Mock();self.tokens.get_token.return_value='memory-only-token'
        self.gateway=patch.dict('sys.modules',{'investigator.live_gateway':SimpleNamespace(
            authorize_sql_payload=lambda p:p,authorize_sql_control=lambda *a:None)})
        self.gateway.start();self.addCleanup(self.gateway.stop)

    def test_each_safety_failure_aborts_without_select_or_rows(self):
        reports=probe_guard_failures(self.payload,connect=self.connect,tokens=self.tokens)
        self.assertEqual(len(reports),3)
        for report in reports:
            with self.subTest(check=report['check']):
                self.assertEqual(report['status'],'PASS',report)
                self.assertTrue(report['request_aborted']);self.assertFalse(report['select_result_seen'])
                self.assertEqual(report['select_rows_seen'],0)
        self.assertEqual(sum(c.selects for c in self.connections),0)
        self.assertNotIn('memory-only-token',json.dumps(reports))

    def test_warning_only_checks_are_not_accepted_as_fail_closed(self):
        original=worker.guarded_command
        def warning(p,q,v):
            text,args=original(p,q,v)
            return re.sub(r"THROW 5100[0-2], '[^']+', 1;","PRINT 'warning';",text),args
        with patch.object(worker,'guarded_command',warning):
            reports=probe_guard_failures(self.payload,connect=self.connect,tokens=self.tokens)
        self.assertTrue(all(r['status']=='FAIL'for r in reports))
        self.assertEqual(sum(c.selects for c in self.connections),3)


if __name__=='__main__':unittest.main()
