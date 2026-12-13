'use strict';
const ui = require('../demo-kit/v4.js');
const plain = s => ui.prose(s).replace(/\b[a-z][a-z0-9_]*\s*=\s*(?:true|false)\b/gi, '')
  .replace(/\[\/?code\]/gi, '').replace(/<[^>]*>/g, '').trim();
function bound(s) { if (s.length > 12000) throw new Error('JOURNAL_BOUND'); return s; }
function queryResult(q) {
  if(q.error_class) return plain(q.error_class);
  const rows=q.result?.rows??q.rows;
  if(!Array.isArray(rows)) return q.row_count!=null?ui.plural(q.row_count,'row'):'';
  // Preserve declared column labels and actual values; never select the first
  // numeric cell as if it were necessarily the investigated measure.
  const shown=rows.slice(0,2).map(row=>Object.entries(row).map(([key,value])=>
    plain(ui.technical(key))+' = '+(value===null?'NULL':typeof value==='boolean'?(value?'Yes':'No'):
      /^(true|false)$/i.test(String(value))?(/^true$/i.test(String(value))?'Yes':'No'):
      typeof value==='number'?ui.fmt(value):plain(ui.technical(value)))
  ).join(', ')).join('; ');
  return [shown,ui.plural(q.row_count??rows.length,'row')+(rows.length>2?' (first 2 shown)':'')].filter(Boolean).join(' · ');
}
function final(state, result, link) {
  const d=result.display||{}, sections=ui.sections(result), answer=ui.answerContent(result);
  const micro=result.conversation_cost_microdollars??result.cost?.charged_microdollars;
  const recorded=micro!=null?micro/1000000:d.cost_usd;
  const cost=typeof recorded==='number'&&Number.isFinite(recorded)&&recorded>=0?recorded:null;
  const verdict=String(result.verdict||result.classification||'UNRESOLVED').toUpperCase().replaceAll(' ','_');
  const label=({DEVIATION:'Deviation',AS_DESIGNED:'As designed',UNRESOLVED:'Unresolved'})[verdict]||'Unresolved';
  const route=ui.routing(sections.routing), queries=d.queries||result.evidence||[];
  const trail=ui.numberTrail(d.graph||{},queries,null,d);
  const saved=String(state.mode).toUpperCase()==='REPLAY'?'Saved answer'+(state.saved_date?' from '+plain(state.saved_date):'')+'\n':'';
  const customer=[saved+label,ui.sentences(answer.lead.join(' '),3),route&&'Next step: '+route,link].filter(Boolean).join('\n');
  const evidence=queries.slice(0,10).map(q=>[plain(q.layer),plain(q.check||q.object),
    queryResult(q)].filter(Boolean).join(' | '));
  const lines=[saved+label,...trail.items.map(n=>[n.layer,n.value==null?'':ui.fmt(n.value),
    ({matches:'matches',changed:'changed here',carry:'carries the change'})[n.state]||'checked'].join(' | ')),
    ...answer.lead.map(plain),...evidence,...answer.allLimits.map(plain)];
  if(state.elapsed_seconds!=null)lines.push(ui.fmt(state.elapsed_seconds)+' seconds');
  if(cost!=null)lines.push('$'+cost.toFixed(6));
  if(queries.length)lines.push(ui.plural(queries.length,'query'));
  lines.push(link);
  return {verdict,routing:route,customer:bound(customer),engineer:bound(lines.join('\n')),cost};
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
