"""Emit native teardown for the signed-in classic UI. Does not execute it."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
records=json.loads((ROOT/'infra/servicenow/created-objects.json').read_text())['objects']
# Preserve synthetic incident journals/attachments as evidence, and the shared
# client-credentials feature property until its other consumers are reviewed.
skip={'incident','sys_attachment'}
records=[r for r in records if r['table'] not in skip and r['sys_id']!='7c6463ef93f41310adc736befaba1083']
priority={'sysauto_script':0,'sys_script':1,'sysevent_script_action':2,'sysevent_register':3,
 'sys_rest_message_fn':4,'sys_rest_message':5,'sys_script_include':6,'sys_api_access_scope':7,
 'sys_security_acl_role':8,'sys_security_acl':9,'sys_ws_operation':10,'sys_ws_definition':11,
 'sys_user_has_role':12,'sys_user_role':13,'oauth_entity':14,'sys_auth_scope':15,'sys_user':16,
 'sys_user_group':17,'sys_properties':18,'basic_auth_credentials':19}
records.sort(key=lambda r:priority.get(r['table'],7))
script="""// Native setup teardown. Review before running in classic Scripts Background.
// Retains incident/attachment evidence and the shared OAuth feature property.
(function(){
gs.setProperty('dia.servicenow.enabled','false');
if(gs.getProperty('dia.servicenow.enabled')!=='false')throw 'DIA_DISABLE_FAILED';
var records=RECORDS;
records.forEach(function(v){
 var r=new GlideRecord(v.table);if(!r.get(v.sys_id))return;
 if(v.table==='sys_user_group'){var i=new GlideRecord('incident');i.addQuery('assignment_group',v.sys_id);i.setLimit(1);i.query();if(i.hasNext())throw 'DIA_REASSIGN_INCIDENTS_BEFORE_GROUP_REMOVAL';}
 if(!r.deleteRecord())throw 'DIA_DELETE_FAILED_'+v.table;
 if(r.get(v.sys_id))throw 'DIA_DELETE_READBACK_FAILED';
 gs.print('DIA_REMOVED '+v.table+' '+v.sys_id);
});
})();
""".replace('RECORDS',json.dumps([{'table':r['table'],'sys_id':r['sys_id']} for r in records]))
target=ROOT/'.local/servicenow/teardown-native.js';target.write_text(script)
print('Prepared native teardown, not executed: '+str(target))
