// Global server-side Script Include. Credential material is never logged.
var DIAChannelOutbound = Class.create();
DIAChannelOutbound.prototype = {
  initialize: function () {},
  hex: function (base64) {
    var alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/', bits = 0, value = 0, out = '';
    for (var i = 0; i < base64.length; i++) {
      var n = alphabet.indexOf(base64.charAt(i)); if (n < 0) continue;
      value = (value << 6) | n; bits += 6;
      if (bits >= 8) { bits -= 8; var b = (value >> bits) & 255; out += ('0' + b.toString(16)).slice(-2); }
    }
    return out;
  },
  send: function (path, payload) {
    if (gs.getProperty('dia.servicenow.enabled', 'false') !== 'true') return;
    var endpoint = gs.getProperty('dia.servicenow.endpoint', '');
    if (!/^https:\/\/dia-servicenow-connector\.[a-z0-9.-]+\.azurecontainerapps\.io$/.test(endpoint)) throw 'DIA_ENDPOINT_INVALID';
    var credential = new sn_cc.StandardCredentialsProvider().getCredentialByID(gs.getProperty('dia.servicenow.credential', ''));
    if (!credential) throw 'DIA_CREDENTIAL_MISSING';
    var secret = credential.getAttribute('password');
    if (!secret || secret.length < 32) throw 'DIA_CREDENTIAL_INVALID';
    var body = JSON.stringify(payload), stamp = String(Math.floor(new GlideDateTime().getNumericValue() / 1000));
    var mac = new GlideCertificateEncryption().generateMac(GlideStringUtil.base64Encode(secret), 'HmacSHA256', stamp + '\n' + body);
    var message = new sn_ws.RESTMessageV2('DIA intake', 'post');
    message.setEndpoint(endpoint + path); message.setHttpTimeout(145000);
    message.setRequestHeader('Content-Type', 'application/json');
    message.setRequestHeader('X-DIA-Timestamp', stamp); message.setRequestHeader('X-DIA-Signature', this.hex(mac));
    message.setRequestBody(body);
    var status = 0;
    for (var attempt = 0; attempt < 3; attempt++) {
      try { status = message.execute().getStatusCode(); if (status === 202) return; }
      catch (error) { status = 0; }
      // Retry only transport/server failures, retaining the identical event ID.
      if (status >= 400 && status < 500) break;
    }
    throw 'DIA_CHANNEL_HTTP_' + status;
  },
  event: function (current, event) {
    if (gs.getProperty('dia.servicenow.enabled', 'false') !== 'true') return;
    var context = JSON.parse(String(event.parm2)), kind = String(event.parm1);
    if (context.actor_username === 'dia.integration') return;
    var caller = current.caller_id.getRefRecord(); if (!caller.isValidRecord()) return;
    var payload = {event_id: String(event.sys_id), kind: kind, incident_id: current.getUniqueValue(),
      number: current.getValue('number'), caller_id: caller.getUniqueValue(), caller_name: caller.getDisplayValue(),
      caller_email: caller.getValue('email'), actor_id: context.actor_id, actor_username: context.actor_username,
      assignment_group: current.getValue('assignment_group')};
    if (kind === 'reply') {
      var journal = new GlideRecord('sys_journal_field');
      if (!journal.get(context.journal_id) || journal.getValue('element_id') !== current.getUniqueValue() ||
          journal.getValue('element') !== 'comments' || context.actor_id !== caller.getUniqueValue()) return;
      payload.text = journal.getValue('value');
    } else {
      if (payload.assignment_group !== '5fa6e32f93381310adc736befaba109b') return;
      payload.short_description = current.getValue('short_description') || '';
      payload.description = current.getValue('description') || ''; payload.category = current.getValue('category') || '';
      payload.original_group = context.original_group || '';
      var a = new GlideRecord('sys_attachment'); a.addQuery('table_name','incident'); a.addQuery('table_sys_id',current.getUniqueValue()); a.setLimit(1); a.query(); payload.attachments = a.hasNext();
    }
    this.send('/api/servicenow/events', payload);
  },
  tick: function () { this.send('/api/servicenow/tick', {tick_id: gs.generateGUID()}); },
  type: 'DIAChannelOutbound'
};
