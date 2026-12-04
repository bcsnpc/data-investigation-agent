import hashlib
import json
import unittest
from unittest.mock import Mock
from investigator.adapters.demo_cloud_captures import Captures

class CaptureTests(unittest.TestCase):
    def test_import_requires_exact_hash(self):
        transport=Mock();transport.capture.return_value=b'{"id":"original"}'
        reader=Captures(transport)
        raw=transport.capture.return_value;sha=hashlib.sha256(raw).hexdigest()
        self.assertEqual(reader.saved_case(sha+'@demo-kit/runner/import/original.json'),{'id':'original'})
        with self.assertRaises(Exception):reader.saved_case('a'*64+'@demo-kit/runner/import/original.json')
        transport.start.assert_not_called()

    def test_listing_cannot_escape_its_run(self):
        transport=Mock();transport.list_captures.return_value=b'<EnumerationResults><Blobs><Blob><Name>demo-kit/runner/other/00000001-progress.json</Name></Blob></Blobs></EnumerationResults>'
        with self.assertRaises(ValueError):Captures(transport).progress('current')
        transport.capture.assert_not_called()

if __name__=='__main__':unittest.main()
