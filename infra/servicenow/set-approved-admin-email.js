// Owner-approved email-only change; no password, roles or MFA changes.
(function () {
  var u = new GlideRecord('sys_user');
  if (!u.get('6816f79cc0a8016401c5a33be04be441') || u.getValue('user_name') !== 'admin')
    throw new Error('Unexpected admin record');
  var before = u.getValue('email');
  if (before !== 'admin@example.com' && before !== 'leelamounika14@gmail.com')
    throw new Error('Unexpected prior email; refusing overwrite');
  u.setValue('email', 'leelamounika14@gmail.com');
  u.update();
  u.get('6816f79cc0a8016401c5a33be04be441');
  if (u.getValue('email') !== 'leelamounika14@gmail.com') throw new Error('Readback failed');
  gs.print('DIA_ADMIN_EMAIL ' + JSON.stringify({id: u.getUniqueValue(), before: before, after: u.getValue('email')}));
})();
