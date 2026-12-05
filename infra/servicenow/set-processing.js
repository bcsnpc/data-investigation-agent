// Run in classic Scripts Background only after the staged and main checks pass.
// Set enabled=false to pause. No incident or permission changes.
(function () {
  var enabled = false;
  var endpoint = 'https://dia-servicenow-connector.ashymoss-7544b38a.southcentralus.azurecontainerapps.io';
  gs.setProperty('dia.servicenow.endpoint', endpoint);
  gs.setProperty('dia.servicenow.enabled', String(enabled));
  var schedule = new GlideRecord('sysauto_script');
  if (!schedule.get('832b57fb93349310adc736befaba1098')) throw 'DIA_SCHEDULE_MISSING';
  schedule.setValue('active', enabled); schedule.update();
  if (!schedule.get('832b57fb93349310adc736befaba1098') ||
      schedule.getValue('active') !== (enabled ? '1' : '0') ||
      gs.getProperty('dia.servicenow.endpoint') !== endpoint ||
      gs.getProperty('dia.servicenow.enabled') !== String(enabled)) throw 'DIA_SWITCH_READBACK_FAILED';
  gs.print('DIA_PROCESSING ' + enabled + ' endpoint=' + endpoint + ' schedule=' + schedule.getValue('active'));
})();
