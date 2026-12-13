"""Saved retry occurrences and citations must not collapse into the first error."""
import unittest
from demo_saved_replay import SavedNativeReads,saved_error

class SavedRetryTests(unittest.TestCase):
    def test_failure_then_success_is_consumed_once_in_recorded_order(self):
        rows=[{'id':'failed','layer':'m','text':'EVALUATE ROW("n",1)','asset_ids':['a'],'status':'ERROR','error_type':'TimeoutError','error':'timed out'},
              {'id':'retried','layer':'m','text':'EVALUATE ROW("n",1)','asset_ids':['a'],'status':'SUCCEEDED','result':{'rows':[{'n':1}]}}]
        saved=SavedNativeReads(rows);bound={'asset_ids':['a']}
        first=saved.take('m',{'id':'current1','text':rows[0]['text']},bound)
        self.assertEqual(first['id'],'failed');self.assertIsInstance(saved_error(first),TimeoutError)
        second=saved.take('m',{'id':'current2','text':rows[0]['text']},bound)
        self.assertEqual(second['result'],{'rows':[{'n':1}]})
        self.assertEqual(saved.correspondence,{'failed':'current1','retried':'current2'})
        with self.assertRaisesRegex(RuntimeError,'NOT_AVAILABLE'):saved.take('m',{'id':'extra','text':rows[0]['text']},bound)
        self.assertEqual(rows[0]['status'],'ERROR');self.assertEqual(rows[1]['status'],'SUCCEEDED')

    def test_other_scope_never_reuses_a_saved_response(self):
        saved=SavedNativeReads([{'id':'one','layer':'s','text':'SELECT x FROM a','asset_ids':['a']}])
        with self.assertRaisesRegex(RuntimeError,'NOT_AVAILABLE'):
            saved.take('s',{'id':'new','text':'SELECT x FROM b'},{'asset_ids':['b']})
        self.assertEqual(saved.used,[])

if __name__=='__main__':unittest.main()
