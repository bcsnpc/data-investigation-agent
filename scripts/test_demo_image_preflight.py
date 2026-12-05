import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from demo_image_preflight import run


class PreflightTests(unittest.TestCase):
    def test_saved_replies_and_config_check_with_sockets_disabled(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            def ref(name,value):
                raw=json.dumps(value).encode();(root/name).write_bytes(raw)
                return {'path':name,'sha256':hashlib.sha256(raw).hexdigest()}
            case=ref('case.json',{'id':'saved','outcome':{},'records':[],'catalog':{'nodes':[]}})
            config=ref('config.json',{});discovery=ref('discovery.json',{})
            (root/'index.json').write_text(json.dumps({'cases':[case],'configurations':[{'id':'example','config':config,'discovery':discovery}]}))
            def replay(*args,**kwargs):
                import socket
                with socket.socket() as connection:
                    with self.assertRaisesRegex(RuntimeError,'NETWORK_FORBIDDEN'):connection.connect(('example.test',443))
                return dict(status='REPLAY_FINISHED',before='ANSWERED',after='ANSWERED')
            with patch('demo_saved_replay.replay',side_effect=replay),patch('investigator.estate_config.command',return_value=0):
                result=run(root)
            self.assertEqual(result['status'],'PASS');self.assertEqual(result['live_model_calls'],0)
            case['sha256']='0'*64
            (root/'index.json').write_text(json.dumps({'cases':[case],'configurations':[]}))
            with self.assertRaisesRegex(ValueError,'HASH_DIFFERS'):run(root)


if __name__=='__main__':unittest.main()
