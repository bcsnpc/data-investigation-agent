// Replace only task-created broad Table API mappings with dedicated routes.
(function(){
 ['9c774b7793b09310adc736befaba1036','cc3297bb93f09310adc736befaba104e'].forEach(function(id){var x=new GlideRecord('sys_api_access_scope');if(!x.get(id)||x.getValue('auth_scope')!=='b8e7cfb793b09310adc736befaba10b0')throw 'DIA_SCOPE_MISMATCH';x.setValue('active',false);x.update();});
 var c=new GlideRecord('sys_security_machine_identity_access_control');if(!c.get('75a257fb93f09310adc736befaba10a1')||c.getValue('name')!=='DIA incident and attachment boundary')throw 'DIA_BOUNDARY_MISMATCH';c.setValue('active',false);c.update();
 [['GET','DIA incident channel','global/dia_channel'],['PATCH','DIA incident channel','global/dia_channel'],['GET','Attachment API','now/attachment']].forEach(function(p){
  var n='DIA dedicated '+p[1]+' '+p[0];var a=new GlideRecord('sys_api_access_scope');a.addQuery('name',n);a.query();
  if(!a.next()){a.initialize();a.setValue('name',n);a.setValue('api',p[1]);a.setValue('api_path',p[2]);a.setValue('http_method',p[0]);a.setValue('apply_all_methods',false);a.setValue('apply_all_versions',true);a.setValue('apply_all_resources',true);a.setValue('disable_client_restriction',true);a.setValue('auth_scope','b8e7cfb793b09310adc736befaba10b0');a.setValue('active',true);if(!a.insert())throw 'DIA_SCOPE_INSERT_FAILED';}
  gs.print('DIA_SCOPE '+a.getUniqueValue()+' '+n);
 });
})();
