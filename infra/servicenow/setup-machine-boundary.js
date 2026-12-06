// Historical experiment only. Kept inactive; dedicated REST scopes replace it.
// Restrict only the task-created machine user. Policy template is inactive so
// existing API clients and authentication methods remain unchanged.
(function(){
 var policy=new GlideRecord('sys_api_access_policy');policy.addQuery('name','DIA machine Table API boundary');policy.query();
 if(!policy.next()){policy.initialize();policy.setValue('name','DIA machine Table API boundary');policy.setValue('active',false);policy.setValue('apply_global',false);policy.setValue('api','Table API');policy.setValue('api_path','now/table');policy.setValue('apply_all_methods',true);policy.setValue('apply_all_resources',true);policy.setValue('apply_all_versions',true);policy.setValue('apply_all_tables',false);policy.setValue('api_tablename','incident,sys_attachment');if(!policy.insert())throw 'DIA_POLICY_FAILED';}
 var control=new GlideRecord('sys_security_machine_identity_access_control');control.addQuery('name','DIA incident and attachment boundary');control.query();
 if(!control.next()){control.initialize();control.setValue('name','DIA incident and attachment boundary');control.setValue('description','Task-owned boundary for dia.integration only.');control.setValue('active',false);control.setValue('rest_api_policy',policy.getUniqueValue());control.setValue('tables','incident,sys_attachment');control.setValue('include_child_tables',false);if(!control.insert())throw 'DIA_CONTROL_FAILED';}
 var binding=new GlideRecord('sys_security_machine_identity_access_config');binding.addQuery('user','36c6a72393381310adc736befaba109f');binding.query();
 if(binding.next()){if(binding.getValue('machine_identity_access_control')!==control.getUniqueValue())throw 'DIA_EXISTING_BINDING';}
 else{binding.initialize();binding.setValue('user','36c6a72393381310adc736befaba109f');binding.setValue('machine_identity_access_control',control.getUniqueValue());if(!binding.insert())throw 'DIA_BINDING_FAILED';}
 gs.print('DIA_BOUNDARY policy='+policy.getUniqueValue()+' control='+control.getUniqueValue()+' binding='+binding.getUniqueValue());
})();
