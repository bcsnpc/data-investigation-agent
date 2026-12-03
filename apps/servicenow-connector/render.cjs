'use strict';
const ui = require('../demo-kit/v4.js');
const plain = s => ui.prose(s).replace(/\b[a-z][a-z0-9_]*\s*=\s*(?:true|false)\b/gi, '')
  .replace(/\[\/?code\]/gi, '').replace(/<[^>]*>/g, '').trim();
function bound(s) { if (s.length > 12000) throw new Error('JOURNAL_BOUND'); return s; }
function final(state, result, link) {
  const d=result.display||{}, sections=ui.sections(result), answer=ui.answerContent(result);
  const verdict=String(result.verdict||result.classification||'UNRESOLVED').toUpperCase().replaceAll(' ','_');
  const label=({DEVIATION:'Deviation',AS_DESIGNED:'As designed',UNRESOLVED:'Unresolved'})[verdict]||'Unresolved';
  const route=ui.routing(sections.routing), queries=d.queries||result.evidence||[];
  const trail=ui.numberTrail(d.graph||{},queries,null,d);
  const saved=String(state.mode).toUpperCase()==='REPLAY'?'Saved answer'+(state.saved_date?' from '+plain(state.saved_date):'')+'\n':'';
  const customer=[saved+label,ui.sentences(answer.lead.join(' '),3),route&&'Next step: '+route,link].filter(Boolean).join('\n');
  const evidence=queries.slice(0,10).map(q=>[plain(q.layer),plain(q.check||q.object),
    q.error_class?plain(q.error_class):q.result?.rows||q.rows?`${(q.result?.rows||q.rows).length} returned rows`:null].filter(Boolean).join(' | '));
  const lines=[saved+label,...trail.items.map(n=>[n.layer,n.value==null?'':ui.fmt(n.value),
    ({matches:'matches',changed:'changed here',carry:'carries the change'})[n.state]||'checked'].join(' | ')),
    ...answer.lead.map(plain),...evidence,...answer.allLimits.map(plain)];
  if(state.elapsed_seconds!=null)lines.push(ui.fmt(state.elapsed_seconds)+' seconds');
  if(d.cost_usd!=null)lines.push('$'+ui.fmt(d.cost_usd));
  if(queries.length)lines.push(ui.plural(queries.length,'query'));
  lines.push(link);
  return {verdict,routing:route,customer:bound(customer),engineer:bound(lines.join('\n')),cost:d.cost_usd??null};
}
function question(q) {
  const rows=[plain(q.text)];let index=0;
  for(const f of q.fields||[])for(const c of f.choices||[]){
    // Names are selection labels, not prose: keep distinguishing native suffixes.
    const name=ui.technical(c.name).replace(/[\r\n]/g,' ').replace(/\[\/?code\]|<[^>]*>/gi,'');
    rows.push(++index+'. '+name+(c.detail?' — '+plain(c.detail):''));
  }
  rows.push('Reply with a number, or reply in your own words.');return bound(rows.join('\n'));
}
module.exports={final,question,progress:e=>plain(ui.sentence(e))};
if(require.main===module){let data='';process.stdin.on('data',c=>data+=c);process.stdin.on('end',()=>{
  const p=JSON.parse(data);console.info=()=>{};process.stdout.write(JSON.stringify(module.exports[p.method](...p.args)));
});}
