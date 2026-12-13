// Owner-approved PDI-only ACL setup. Run in classic Scripts - Background.
// Idempotent by task-owned description; never edits pre-existing ACLs.
(function () {
  var user = '36c6a72393381310adc736befaba109f';
  var role = 'c327636f93381310adc736befaba1071';
  var group = '5fa6e32f93381310adc736befaba109b';
  var u = new GlideRecord('sys_user');
  var r = new GlideRecord('sys_user_role');
  if (!u.get(user) || u.getValue('user_name') !== 'dia.integration' ||
      !r.get(role) || r.getValue('name') !== 'dia_integration') throw 'DIA_IDENTITY_MISMATCH';
  var prefix = "gs.getUserID() === '" + user + "' && gs.hasRole('dia_integration')";
  var read = 'answer = ' + prefix + " && current.getValue('assignment_group') === '" + group + "';";
  var write = "answer = false; if (" + prefix + ") { var original = new GlideRecord('incident'); if (original.get(current.getUniqueValue())) answer = original.getValue('assignment_group') === '" + group + "'; }";
  var attachment = "answer = false; if (" + prefix + " && current.getValue('table_name') === 'incident') { var parentIncident = new GlideRecord('incident'); if (parentIncident.get(current.getValue('table_sys_id'))) answer = parentIncident.getValue('assignment_group') === '" + group + "'; }";
  var plans = [['incident','read',read],['incident.*','read',read],['incident','write',write],
    ['incident.comments','write',write],['incident.work_notes','write',write],
    ['incident.state','write',write],['incident.assignment_group','write',write],
    ['sys_attachment','read',attachment],['sys_attachment.*','read',attachment]];
  plans.forEach(function(p) {
    var description = 'DIA ServiceNow connector: ' + p[0] + ' ' + p[1];
    var a = new GlideRecord('sys_security_acl'); a.addQuery('description',description); a.query();
    var id;
    if (a.next()) {
      if (a.getValue('name') !== p[0] || a.getValue('operation') !== p[1] || a.getValue('script') !== p[2]) throw 'DIA_EXISTING_ACL_MISMATCH';
      id = a.getUniqueValue();
    } else {
      a.initialize(); a.setValue('name',p[0]); a.setValue('type','record'); a.setValue('operation',p[1]);
      a.setValue('active',true); a.setValue('advanced',true);
      a.setValue('admin_overrides',true); a.setValue('description',description); a.setValue('script',p[2]);
      id=a.insert(); if (!id) throw 'DIA_ACL_INSERT_FAILED';
    }
    var ar = new GlideRecord('sys_security_acl_role'); ar.addQuery('sys_security_acl',id); ar.addQuery('sys_user_role',role); ar.query();
    if (!ar.next()) { ar.initialize(); ar.setValue('sys_security_acl',id); ar.setValue('sys_user_role',role); if (!ar.insert()) throw 'DIA_ROLE_INSERT_FAILED'; }
    var check=new GlideRecord('sys_security_acl'); if (!check.get(id) || check.getValue('script') !== p[2]) throw 'DIA_READBACK_FAILED';
    gs.print('DIA_ACL ' + id + ' ' + p[0] + ' ' + p[1] + ' role=' + ar.getUniqueValue());
  });
})();
