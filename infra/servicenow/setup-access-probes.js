// Repeatable owner-approved PDI access probes; no DIA business rules enabled.
(function(){
 // Dedicated API scopes are configured separately; never enable general Table API.
 [['DIA access probe - allowed','5fa6e32f93381310adc736befaba109b'],['DIA access probe - outside','']].forEach(function(a){
  var i=new GlideRecord('incident');i.addQuery('short_description',a[0]);i.query();
  if(!i.next()){i.initialize();i.setValue('short_description',a[0]);i.setValue('description','Synthetic PDI connector permission test only. Not a DIA investigation.');i.setValue('assignment_group',a[1]);i.setValue('state',2);i.setWorkflow(false);if(!i.insert())throw 'PROBE_CREATE_FAILED';}
  gs.print('DIA_PROBE '+i.getUniqueValue()+' '+i.getValue('number')+' '+a[0]);
 });
})();
