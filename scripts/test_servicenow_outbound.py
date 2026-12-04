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

    def test_transport_retries_same_payload_but_does_not_retry_client_rejection(self):
        source=(ROOT/'infra/servicenow/DIAChannelOutbound.js').read_text()
        harness="""
var Class={create:function(){return function(){}}}, sent=[], clientFailure=false;
var gs={getProperty:function(k){return k==='dia.servicenow.enabled'?'true':k==='dia.servicenow.endpoint'?'https://dia-servicenow-connector.example.azurecontainerapps.io':'credential-id';}};
var sn_cc={StandardCredentialsProvider:function(){this.getCredentialByID=function(){return {getAttribute:function(){return 'synthetic-key-for-offline-test-only';}};};}};
var GlideDateTime=function(){this.getNumericValue=function(){return 1700000000000;};};
var GlideStringUtil={base64Encode:function(x){return Buffer.from(x).toString('base64');}};
var GlideCertificateEncryption=function(){this.generateMac=function(){return 'AA==';};};
var sn_ws={RESTMessageV2:function(){this.headers={};this.setEndpoint=function(){};this.setHttpTimeout=function(){};this.setRequestHeader=function(k,v){this.headers[k]=v;};this.setRequestBody=function(v){this.body=v;};this.execute=function(){sent.push(JSON.stringify({body:this.body,headers:this.headers}));return {getStatusCode:function(){return clientFailure?401:sent.length<3?503:202;}};};}};
"""
        code=harness+source+"""
new DIAChannelOutbound().send('/api/servicenow/events',{event_id:'unchanged'});
if(sent.length!==3 || new Set(sent).size!==1)throw Error('Retry changed event or exceeded bound');
sent=[];clientFailure=true;
try{new DIAChannelOutbound().send('/api/servicenow/events',{event_id:'unchanged'});}catch(e){}
if(sent.length!==1)throw Error('Retried an authentication rejection');
console.log('PASS');
"""
        result=subprocess.run(['node','-e',code],capture_output=True,text=True,check=True)
        self.assertEqual(result.stdout.strip(),'PASS')

if __name__=='__main__': unittest.main()
