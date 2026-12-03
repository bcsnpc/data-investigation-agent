"""Offline checks for native outbound signing and credential handling."""
import base64
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]

@unittest.skipUnless((ROOT/'infra/servicenow/DIAChannelOutbound.js').exists(), 'Native setup is excluded from the engine image')
class OutboundTests(unittest.TestCase):
    def test_native_mac_binary_conversion_matches_every_byte(self):
        script = (ROOT/'infra/servicenow/DIAChannelOutbound.js').read_text()
        data = bytes(range(256))
        code = 'var Class={create:function(){return function(){}}};\n'+script
        code += '\nconsole.log(new DIAChannelOutbound().hex('+json.dumps(base64.b64encode(data).decode())+'));'
        result = subprocess.run(['node','-e',code],capture_output=True,text=True,check=True)
        self.assertEqual(result.stdout.strip(),data.hex())

    def test_runtime_tls_uses_verified_certificate_bundle(self):
        source=(ROOT/'apps/servicenow-connector/runtime.py').read_text()
        self.assertIn("sslmode='verify-full', sslrootcert=certifi.where()",source)

    def test_outbound_paused_by_default_and_credential_is_referenced(self):
        source=(ROOT/'infra/servicenow/DIAChannelOutbound.js').read_text()
        self.assertIn("gs.getProperty('dia.servicenow.enabled', 'false')",source)
        self.assertIn('getCredentialByID',source)
        self.assertNotIn('gs.print',source)
        self.assertIn("journal.getValue('element') !== 'comments'",source)
        self.assertIn('context.actor_id !== caller.getUniqueValue()',source)

if __name__=='__main__': unittest.main()
