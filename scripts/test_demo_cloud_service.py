import json
from pathlib import Path
import tempfile
from threading import RLock
import unittest
from unittest.mock import Mock
from investigator.demo_cloud_service import CloudService

class SharedHistoryTests(unittest.TestCase):
    def test_failed_tracking_with_native_reference_reconnects_without_resubmitting(self):
        with tempfile.TemporaryDirectory() as folder:
            service=CloudService.__new__(CloudService)
            service.root=Path(folder);service.lock=RLock();service.history=Mock()
            identity='a'*32
            service.history.get.return_value={'id':identity,'estate':'practice','status':'FAILED','result_reference':'native:'+'b'*32}
            stale={'id':identity,'estate_id':'practice','requester':'Owner','status':'FAILED','events':[]}
            (service.root/(identity+'.json')).write_text(json.dumps(stale))
            service.read_saved_case=Mock(return_value={**stale,'status':'RUNNING'})
            service.live_runner=Mock()
            self.assertEqual(service.get(identity,'Owner',{'practice'})['status'],'RUNNING')
            service.read_saved_case.assert_called_once()
            service.live_runner.run.assert_not_called()

    def test_shared_reopen_uses_saved_capture_without_runner(self):
        with tempfile.TemporaryDirectory() as folder:
            service=CloudService.__new__(CloudService)
            service.root=Path(folder);service.lock=RLock();service.history=Mock()
            identity='a'*32
            service.history.get.return_value={'id':identity,'estate':'practice','status':'COMPLETED'}
            saved={'id':identity,'estate_id':'practice','requester':'First user','status':'COMPLETED','result':{'verdict':'AS_DESIGNED'},'events':[]}
            service.read_saved_case=Mock(return_value=saved)
            service.live_runner=Mock()
            self.assertEqual(service.get(identity,'Second user',{'practice'}),saved)
            self.assertEqual(service.get(identity,'Second user',{'practice'}),saved)
            service.read_saved_case.assert_called_once()
            service.live_runner.assert_not_called()
            service.live_runner.run.assert_not_called()

    def test_wrong_estate_or_capture_binding_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            service=CloudService.__new__(CloudService)
            service.root=Path(folder);service.lock=RLock();service.history=Mock()
            service.history.get.return_value={'id':'a'*32,'estate':'practice','status':'COMPLETED'}
            service.read_saved_case=Mock(return_value={'id':'b'*32,'estate_id':'practice'})
            with self.assertRaises(KeyError):service.get('a'*32,'Owner',{'other'})
            service.read_saved_case.assert_not_called()
            with self.assertRaises(ValueError):service.get('a'*32,'Owner',{'practice'})

if __name__=='__main__':unittest.main()
