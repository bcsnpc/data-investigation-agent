import io
import json
import unittest
from unittest.mock import Mock, patch
from investigator import physical_reads
from investigator.adapters.sql_permission_sources import COLUMNS, read, validate_result


class ProvenanceTests(unittest.TestCase):
    def test_bounded_own_token_role_and_grant_metadata(self):
        row=('GRANT',7,'reader-group','EXTERNAL_GROUP','INSERT','GRANT','SCHEMA','app',None,None)
        cursor=Mock()
        cursor.fetchone.side_effect=[row,None]
        cursor.nextset.return_value=False
        result=read(cursor,'[app].[entries]')
        self.assertEqual(result['status'],'AVAILABLE')
        self.assertEqual(result['records'][0]['principal_type'],'EXTERNAL_GROUP')
        self.assertEqual(result['records'][0]['scope_name'],'app')
        self.assertEqual(validate_result(result),result)
        self.assertEqual(cursor.execute.call_args.args[1:],('[app].[entries]',)*3)
        self.assertNotIn('FROM [app].[entries]',cursor.execute.call_args.args[0])
        self.assertEqual(validate_result({'status':'AVAILABLE','records':[{**dict(zip(COLUMNS,row)),'token':'private'}]})['status'],'UNAVAILABLE')

    def test_driver_failure_is_not_printed(self):
        cursor=Mock();cursor.execute.side_effect=RuntimeError('private-token-and-connection-string')
        result=read(cursor,None)
        self.assertEqual(result['status'],'UNAVAILABLE')
        self.assertNotIn('private',json.dumps(result))

    def test_failed_guard_allows_one_metered_metadata_read_and_never_caches_success(self):
        messages=[
            {'physical_read':'REQUEST','kind':'sql_object_permissions','cache_guard':True,'object':'app.entries'},
            {'physical_read':'DONE','kind':'sql_object_permissions','status':'REFUSED','guard_passed':False},
            {'physical_read':'REQUEST','kind':'metadata_read'},
            {'physical_read':'DONE','kind':'metadata_read','status':'AVAILABLE'},
            {'error':'ManagedSqlReadFailed'},
        ]
        child=Mock(stdin=io.StringIO(),stdout=io.StringIO(''.join(json.dumps(m)+'\n' for m in messages)))
        child.wait.return_value=1;child.poll.return_value=1
        meters=[];cached=[]
        def meter(kind,call):meters.append(kind);return call()
        with physical_reads.scope(meter),physical_reads.guard_scope(cached.append),patch('investigator.live_gateway._network_unlocked'),patch('investigator.tape_worker.popen',return_value=child):
            result=physical_reads.run(['worker'],input=json.dumps({'read_only_objects':['app.entries']}),timeout=2)
        self.assertEqual(json.loads(result.stdout),{'error':'ManagedSqlReadFailed'})
        self.assertEqual(meters,['metadata_read'])
        self.assertEqual(cached,[])

    def test_data_query_after_refused_guard_is_denied(self):
        messages=[
            {'physical_read':'REQUEST','kind':'sql_object_permissions','cache_guard':True,'object':'app.entries'},
            {'physical_read':'DONE','kind':'sql_object_permissions','status':'REFUSED','guard_passed':False},
            {'physical_read':'REQUEST','kind':'sql_quantity'},
        ]
        child=Mock(stdin=io.StringIO(),stdout=io.StringIO(''.join(json.dumps(m)+'\n' for m in messages)))
        child.wait.return_value=1;child.poll.return_value=1
        with physical_reads.scope(lambda kind,call:call()),patch('investigator.live_gateway._network_unlocked'),patch('investigator.tape_worker.popen',return_value=child):
            with self.assertRaisesRegex(ValueError,'Only one permission-source metadata read'):
                physical_reads.run(['worker'],input=json.dumps({'read_only_objects':['app.entries']}),timeout=2)


if __name__=='__main__':unittest.main()
