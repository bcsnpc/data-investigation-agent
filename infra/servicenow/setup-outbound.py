"""Generate repeatable native setup from versioned code; contains no secrets."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]

def build():
    include = (ROOT/'infra/servicenow/DIAChannelOutbound.js').read_text()
    records = [
      ('sys_properties','name','dia.servicenow.credential', {'name':'dia.servicenow.credential','value':'9bbad7bb93349310adc736befaba1020','type':'string'}),
      ('sys_properties','name','dia.servicenow.routing_groups', {'name':'dia.servicenow.routing_groups','value':'62f813f793349310adc736befaba1021,6ef813f793349310adc736befaba1025,eef813f793349310adc736befaba1028','type':'string'}),
      ('sys_script_include','name','DIAChannelOutbound', {'name':'DIAChannelOutbound','api_name':'global.DIAChannelOutbound','active':True,'client_callable':False,'script':include}),
      ('sys_rest_message','name','DIA intake', {'name':'DIA intake','rest_endpoint':'https://dia-servicenow-connector.invalid','authentication_type':'no_authentication'}),
      ('sysevent_register','event_name','dia.servicenow.dispatch', {'event_name':'dia.servicenow.dispatch','table':'incident','description':'DIA asynchronous channel dispatch; no investigation logic'}),
      ('sysevent_script_action','name','DIA asynchronous dispatch', {'name':'DIA asynchronous dispatch','event_name':'dia.servicenow.dispatch','active':True,'script':"try { new DIAChannelOutbound().event(current,event); } catch(error) { current.work_notes='DIA channel could not confirm delivery after bounded retries. No automatic replacement investigation will be started; Platform team must reconcile delivery.';current.assignment_group='eef813f793349310adc736befaba1028';current.state='2';current.update();gs.error('DIA channel delivery requires reconciliation for incident '+current.getUniqueValue()); }"}),
      ('sys_script','name','DIA queue new incident', {'name':'DIA queue new incident','collection':'incident','active':True,'advanced':True,'when':'after','action_insert':True,'action_update':True,'order':100,
       'condition':"gs.getProperty('dia.servicenow.enabled','false') === 'true' && gs.getUserName() !== 'dia.integration' && current.assignment_group == '5fa6e32f93381310adc736befaba109b' && (current.operation() === 'insert' || current.assignment_group.changes())",
       'script':"gs.eventQueue('dia.servicenow.dispatch',current,'new',JSON.stringify({actor_id:gs.getUserID(),actor_username:gs.getUserName(),original_group:previous ? String(previous.assignment_group) : ''}));"}),
      ('sys_script','name','DIA queue caller journal', {'name':'DIA queue caller journal','collection':'sys_journal_field','active':True,'advanced':True,'when':'after','action_insert':True,'action_update':False,'order':100,
       'condition':"gs.getProperty('dia.servicenow.enabled','false') === 'true' && current.element == 'comments' && current.sys_created_by != 'dia.integration'",
       'script':"(function(){var i=new GlideRecord('incident');if(!i.get(String(current.element_id)) || i.assignment_group != '5fa6e32f93381310adc736befaba109b' || i.state != '3')return;var u=new GlideRecord('sys_user');u.addQuery('user_name',String(current.sys_created_by));u.query();if(!u.next() || u.getUniqueValue()!=String(i.caller_id))return;gs.eventQueue('dia.servicenow.dispatch',i,'reply',JSON.stringify({actor_id:u.getUniqueValue(),actor_username:u.getValue('user_name'),journal_id:current.getUniqueValue()}));})();"}),
      ('sysauto_script','name','DIA connector wakeup', {'name':'DIA connector wakeup','active':False,'run_type':'periodically','run_period':'1970-01-01 00:01:00','script':'new DIAChannelOutbound().tick();'})]
    script = "(function(){var records="+json.dumps(records)+"; records.forEach(function(v){var r=new GlideRecord(v[0]);r.addQuery(v[1],v[2]);r.query();var existed=r.next();if(!existed)r.initialize();Object.keys(v[3]).forEach(function(k){if(!r.isValidField(k))throw 'DIA_UNKNOWN_FIELD_'+v[0]+'.'+k;r.setValue(k,v[3][k]);});var id=existed?r.update():r.insert();if(!id || !r.get(id))throw 'DIA_SAVE_FAILED';Object.keys(v[3]).forEach(function(k){var expected=typeof v[3][k]==='boolean'?(v[3][k]?'1':'0'):String(v[3][k]);if(String(r.getValue(k)||'')!==expected)throw 'DIA_FIELD_READBACK_'+k;});gs.print('DIA_CREATED '+v[0]+' '+id+' '+v[2]);});var parent=new GlideRecord('sys_rest_message');parent.get('name','DIA intake');var m=new GlideRecord('sys_rest_message_fn');m.addQuery('rest_message',parent.getUniqueValue());m.addQuery('function_name','post');m.query();var exists=m.next();if(!exists)m.initialize();m.setValue('rest_message',parent.getUniqueValue());m.setValue('function_name','post');m.setValue('http_method','post');m.setValue('rest_endpoint','https://dia-servicenow-connector.invalid');var mid=exists?m.update():m.insert();if(!mid||!m.get(mid))throw 'DIA_METHOD_READBACK';gs.print('DIA_CREATED sys_rest_message_fn '+mid+' post');})();"
    return script

if __name__ == '__main__':
    (ROOT/'.local/servicenow/setup-outbound.generated.js').write_text(build())
