import unittest
from unittest.mock import Mock
from investigator.demo_cloud_history import History, summary


class HistoryTests(unittest.TestCase):
    def test_teams_spend_includes_all_rows_and_uncertain_attempts(self):
        connection=Mock();cursor=Mock();cursor.fetchone.return_value=(8100000,)
        connection.cursor.return_value.__enter__=Mock(return_value=cursor)
        connection.cursor.return_value.__exit__=Mock(return_value=False)
        self.assertEqual(History(lambda:connection).teams_test_spend('owner'),8100000)
        sql,args=cursor.execute.call_args.args
        self.assertNotIn('LIMIT',sql)
        self.assertIn("'FAILED'",sql)
        self.assertEqual(args,('owner',))
        connection.close.assert_called_once()
    def test_failed_import_with_null_conclusion_stays_unresolved(self):
        row=summary(dict(id='a'*32,estate_id='practice',status='FAILED',
                         result={'verdict':'Unresolved','display':{'conclusion':None}}),imported=True)
        self.assertIsNone(row['routing'])
        self.assertEqual(row['verdict'],'Unresolved')

    def test_summary_keeps_original_date_and_excludes_large_evidence(self):
        case=dict(id='a'*32,estate_id='practice',status='COMPLETED',requester='demo-presenter',
                  started_at='2026-12-01T01:02:03Z', request={'text':'Question'},
                  result={'evidence':[{'text':'SELECT secret-free data'}]})
        row=summary(case,imported=True)
        self.assertEqual(row['requester_name'],'Prasad')
        self.assertEqual(row['started_at'],case['started_at'])
        self.assertNotIn('evidence',row)
        self.assertEqual(row['query_count'],1)

    def test_save_upserts_and_closes_short_lived_connection(self):
        connection=Mock(); cursor=Mock(); connection.cursor.return_value.__enter__=Mock(return_value=cursor)
        connection.cursor.return_value.__exit__=Mock(return_value=False)
        history=History(lambda:connection)
        history.save(summary(dict(id='a'*32,estate_id='practice',status='RUNNING')))
        self.assertIn('ON CONFLICT (id) DO UPDATE',cursor.execute.call_args.args[0])
        connection.commit.assert_called_once();connection.close.assert_called_once()

    def test_search_is_parameterized_and_page_bounded(self):
        connection=Mock(); cursor=Mock();cursor.fetchall.return_value=[]
        connection.cursor.return_value.__enter__=Mock(return_value=cursor)
        connection.cursor.return_value.__exit__=Mock(return_value=False)
        history=History(lambda:connection)
        self.assertEqual(history.list(search="'; DROP TABLE x;--",estate='practice'),[])
        self.assertNotIn('DROP TABLE',cursor.execute.call_args.args[0])
        sql=cursor.execute.call_args.args[0]
        self.assertIn('::timestamptz DESC NULLS LAST',sql)
        for field in ('id','title','ticket_text','estate','requester_name'):
            self.assertIn('lower('+field+') LIKE',sql)
        connection.close.assert_called_once()
        with self.assertRaises(ValueError):history.list(limit=1000)

    def test_search_accepts_display_id_and_status_without_sql_interpolation(self):
        connection=Mock();cursor=Mock();cursor.fetchall.return_value=[]
        connection.cursor.return_value.__enter__=Mock(return_value=cursor)
        connection.cursor.return_value.__exit__=Mock(return_value=False)
        History(lambda:connection).list(search=' DIA-ABC12345 ',status='RUNNING')
        sql,args=cursor.execute.call_args.args
        self.assertEqual(args[:5],('%abc12345%',)*5)
        self.assertIn('status=%s',sql)
        self.assertEqual(args[-2: ],('RUNNING',100))

    def test_get_is_bound_and_missing_row_fails_without_a_run(self):
        connection = Mock(); cursor = Mock();cursor.fetchone.return_value=None
        connection.cursor.return_value.__enter__=Mock(return_value=cursor)
        connection.cursor.return_value.__exit__=Mock(return_value=False)
        history=History(lambda:connection)
        with self.assertRaises(KeyError):history.get('a'*32)
        self.assertEqual(cursor.execute.call_args.args[1], ('a'*32,))
        connection.close.assert_called_once()


if __name__ == '__main__':unittest.main()
