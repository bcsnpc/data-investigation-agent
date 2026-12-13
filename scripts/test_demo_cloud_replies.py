import json
import unittest
from unittest.mock import MagicMock
from investigator.demo_cloud_replies import send

class ReplyTests(unittest.TestCase):
    def test_only_restricted_function_and_connection_closed(self):
        connection = MagicMock()
        send(lambda: connection, 'a'*64, 'Inventory Health')
        sql, args = connection.cursor.return_value.__enter__.return_value.execute.call_args.args
        self.assertEqual(sql, 'SELECT dia_web.send_worker_reply(%s,%s)')
        self.assertEqual(json.loads(args[1]), {'question_key':'a'*64, 'text':'Inventory Health'})
        connection.commit.assert_called_once()
        connection.close.assert_called_once()

    def test_failure_rolls_back_without_retry(self):
        connection = MagicMock()
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.execute.side_effect = RuntimeError('DEMO_REPLY_ALREADY_RECORDED')
        with self.assertRaises(RuntimeError): send(lambda: connection, 'a'*64, 'Different')
        cursor.execute.assert_called_once()
        connection.rollback.assert_called_once()
        connection.close.assert_called_once()
        connection.commit.assert_not_called()

    def test_invalid_reply_never_connects(self):
        connect = MagicMock()
        for key, text in [(None,'x'), ('x'*64,'x'), ('a'*64,''), ('a'*64,'x'*4001)]:
            with self.assertRaises(ValueError): send(connect,key,text)
        connect.assert_not_called()

if __name__ == '__main__': unittest.main()
