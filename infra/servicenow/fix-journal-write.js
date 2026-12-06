// Restrict repair to this task's PATCH operation. No permission changes.
(function () {
  var id = '7713d33f93f09310adc736befaba103a';
  var op = new GlideRecord('sys_ws_operation');
  if (!op.get(id) || op.getValue('web_service_definition') !== '77135bfb93f09310adc736befaba10c7' || op.getValue('http_method') !== 'PATCH') throw 'DIA_OPERATION_MISMATCH';
  var original = op.getValue('operation_script');
  var revised = original.replace(/i\.setValue\(k,\s*b\[k\]\);/g, "if(k==='comments'||k==='work_notes'){i.getElement(k).setJournalEntry(b[k]);}else{i.setValue(k,b[k]);}");
  if (original.indexOf('setJournalEntry') < 0) {
    if (revised === original) throw 'DIA_JOURNAL_PATTERN_MISSING';
    op.setValue('operation_script', revised);
    if (!op.update()) throw 'DIA_JOURNAL_UPDATE_FAILED';
  }
  var check = new GlideRecord('sys_ws_operation');
  if (!check.get(id) || check.getValue('operation_script').indexOf('setJournalEntry') < 0) throw 'DIA_JOURNAL_READBACK_FAILED';
  gs.print('DIA_JOURNAL_OPERATION_VERIFIED ' + id);
})();
