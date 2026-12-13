// Owner-approved channel-only groups and incident taxonomy. Processing stays off.
(function () {
  function created(table, id, label) {
    var r = new GlideRecord(table);
    if (!r.get(id)) throw 'DIA_READBACK_FAILED';
    gs.print('DIA_CREATED ' + table + ' ' + id + ' ' + label);
  }
  ['DIA - Data Engineering', 'DIA - Business owner', 'DIA - Platform team'].forEach(function (name) {
    var g = new GlideRecord('sys_user_group'); g.addQuery('name', name); g.query();
    if (!g.next()) {
      g.initialize(); g.setValue('name', name); g.setValue('description', 'DIA PDI channel handoff group. No roles or members granted.');
      var id = g.insert(); if (!id) throw 'DIA_GROUP_CREATE_FAILED'; created('sys_user_group', id, name);
    } else gs.print('DIA_EXISTING sys_user_group ' + g.getUniqueValue() + ' ' + name);
  });
  var choices = [['category','dia_data_discrepancy','Data discrepancy',''],
    ['subcategory','dia_numbers','Numbers do not match','dia_data_discrepancy'],
    ['subcategory','dia_missing','Missing record','dia_data_discrepancy'],
    ['subcategory','dia_duplicates','Duplicates','dia_data_discrepancy'],
    ['subcategory','dia_stale','Stale data','dia_data_discrepancy'],
    ['subcategory','dia_other','Other','dia_data_discrepancy']];
  choices.forEach(function (v) {
    var c = new GlideRecord('sys_choice'); c.addQuery('name','incident');c.addQuery('element',v[0]);c.addQuery('value',v[1]);c.addQuery('language','en');c.query();
    if (!c.next()) {
      c.initialize();c.setValue('name','incident');c.setValue('element',v[0]);c.setValue('value',v[1]);c.setValue('label',v[2]);c.setValue('dependent_value',v[3]);c.setValue('language','en');c.setValue('inactive',false);
      var id = c.insert();if (!id) throw 'DIA_CHOICE_CREATE_FAILED';created('sys_choice',id,v[1]);
    } else gs.print('DIA_EXISTING sys_choice '+c.getUniqueValue()+' '+v[1]);
  });
  [['dia.servicenow.enabled','false','true|false'],['dia.servicenow.endpoint','','string']].forEach(function(v){
    var p=new GlideRecord('sys_properties');p.addQuery('name',v[0]);p.query();
    if(!p.next()){p.initialize();p.setValue('name',v[0]);p.setValue('type',v[2]);p.setValue('value',v[1]);p.setValue('description','DIA PDI connector setting. Task-owned.');var id=p.insert();if(!id)throw 'DIA_PROPERTY_CREATE_FAILED';created('sys_properties',id,v[0]);}
    else {if(v[0]==='dia.servicenow.enabled'&&p.getValue('value')!=='false')throw 'DIA_ALREADY_ENABLED_INSPECT_FIRST';gs.print('DIA_EXISTING sys_properties '+p.getUniqueValue()+' '+v[0]);}
  });
})();
