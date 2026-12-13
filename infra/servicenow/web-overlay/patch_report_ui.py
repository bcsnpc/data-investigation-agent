"""Narrow patch against the immutable, qualified portal assets; fail on drift."""
from pathlib import Path


def patch(root):
    script = root / 'v4.js'
    value = script.read_text(encoding='utf8')
    old = "const text=$('text').value,routing=DiaEstateRouting.resolve(text,tickets,health.estates||[],$('ticket-estate').value);\n  if(!routing.estate){$('ticket-estate').focus();throw Error('Which estate is this question about? Choose an estate above before submitting.');}"
    new = """const text=$('text').value;
  let box=$('report-routing');
  const selection=box?.dataset.text===text?(box.querySelector('select')?.value||''):'';
  const selectedSaved=location.hash==='#replay'?tickets.find(t=>t.saved_run_id===$('saved-run-choice')?.value):null;
  if(location.hash==='#replay'&&!selectedSaved)throw Error('Select a saved run to replay.');
  const resolved=selectedSaved?{estate_id:selectedSaved.request.estate_id}:await api('/v1/resolve-report',{text,selection});
  if(resolved.admission_error && location.hash!=='#replay')throw Error(resolved.admission_error);
  if(!resolved.estate_id){
   if(!box){box=el('div','field');box.id='report-routing';$('text').closest('.field').after(box);}
   box.dataset.text=text;box.replaceChildren();
   const label=el('label','',resolved.question);label.htmlFor='report-choice';box.append(label);
   const select=el('select','input');select.id='report-choice';select.append(new Option('Choose a report',''));
   for(const c of resolved.choices||[])select.append(new Option(c.name+' — '+c.detail,c.id));
   box.append(select);select.focus();throw Error('Choose the report above, or add its name to your question, then Submit. Nothing has started yet.');
  }
  box?.remove();
  const routing={estate:resolved.estate_id,exact:null};"""
    if value.count(old) != 1: raise ValueError('PORTAL_ROUTING_PATCH_BASE_CHANGED')
    value = value.replace(old, new)
    needle = 'if(attachment)body.screenshot=attachment;'
    if value.count(needle) != 1: raise ValueError('PORTAL_SUBMIT_PATCH_BASE_CHANGED')
    value = value.replace(needle, "if(resolved.report)body.report=resolved.report;" + needle)
    script.write_text(value, encoding='utf8')
    html = root / 'index.html'
    value = html.read_text(encoding='utf8')
    needle = '<div class="field"><label for="ticket-estate">Estate</label>'
    if value.count(needle)==0 and value.count('<div class="field" hidden><label for="ticket-estate">Estate</label>')==1:return
    if value.count(needle) != 1: raise ValueError('PORTAL_FORM_PATCH_BASE_CHANGED')
    html.write_text(value.replace(needle, '<div class="field" hidden><label for="ticket-estate">Estate</label>'), encoding='utf8')


if __name__ == '__main__':
    patch(Path('/app/apps/demo-kit'))
