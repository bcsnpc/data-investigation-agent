'use strict';
(() => {
const $=id=>document.getElementById(id), node=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=String(text);if(cls)n.className=cls;return n;};
let data, selected, tab=0, filter='all';const folded=new Set();
const tabs={ai:['What it planned','What it was sent','Raw API call','Code that ran'],query:['Code checks','Code that ran','AI query vs executed','Result'],checks:['Checks','Code that ran'],tool:['Tool call','Code that ran'],stage:['Summary','Code that ran']};
const fmt=n=>typeof n==='number'?n.toLocaleString('en-US',{maximumFractionDigits:2}):'Not recorded';
function pre(text){const p=node('pre',typeof text==='string'?text:'Not recorded');p.tabIndex=0;return p;}
function queryCode(text){
 const p=pre('');if(typeof text!=='string')return pre(text);
 const pattern=/('(?:''|[^'])*'|\b(?:SELECT|FROM|WHERE|AND|OR|AS|JOIN|LEFT|RIGHT|INNER|OUTER|ON|GROUP|BY|ORDER|HAVING|TOP|DISTINCT|SUM|COUNT|AVG|CAST|BETWEEN|IN|IS|NULL|EVALUATE|ROW|CALCULATE|FILTER|ALL|SUMMARIZECOLUMNS|TOPN|VAR|RETURN|DIVIDE)\b)/gi;
 let offset=0;for(const m of text.matchAll(pattern)){p.append(document.createTextNode(text.slice(offset,m.index)),node('span',m[0],m[0].startsWith("'")?'trace-string':'trace-keyword'));offset=m.index+m[0].length;}p.append(document.createTextNode(text.slice(offset)));return p;
}
function detail(label,child,open=false){const d=node('details');d.open=open;d.append(node('summary',label),child);return d;}
function fields(value,depth=0){
 if(value==null)return node('p','Not recorded','trace-note');
 if(typeof value==='string'&&/^[\s]*[\[{]/.test(value)){try{return fields(JSON.parse(value),depth+1);}catch{return node('span','Structured content could not be decoded; see Raw API call.');}}
 if(typeof value!=='object')return node('span',data?.labels?.[value]||value);
 if(Array.isArray(value)){const list=node('div');value.forEach((v,i)=>list.append(detail('Item '+(i+1),fields(v,depth+1),value.length<4)));return list;}
 const dl=node('dl',undefined,'trace-fields');
 Object.entries(value).forEach(([k,v])=>{const dd=node('dd');if(['query','query_text','text','executed_text','sql','dax'].includes(k)&&typeof v==='string')dd.append(queryCode(v));else dd.append(fields(v,depth+1));dl.append(node('dt',k.replaceAll('_',' ')),dd);});return dl;
}
function rows(result){
 if(!result||!Array.isArray(result.rows))return node('p','Result rows not recorded','trace-note');
 const box=node('div',undefined,'table-scroll'),t=node('table'),head=node('thead'),tr=node('tr');
 const columns=(result.columns||Object.keys(result.rows[0]||{})).map(c=>typeof c==='string'?c:c.name);
 columns.forEach(c=>{const th=node('th',c);th.scope='col';tr.append(th);});head.append(tr);t.append(head);const body=node('tbody');
 result.rows.slice(0,5).forEach(r=>{const line=node('tr');columns.forEach((c,i)=>line.append(node('td',Array.isArray(r)?r[i]:r[c])));body.append(line);});t.append(body);box.append(t,node('p',`Showing ${Math.min(result.rows.length,5)} of ${fmt(result.rows_total??result.rows.length)} rows`,'trace-note'));return box;
}
function code(excerpts){const box=node('div');if(!excerpts?.length)return node('p','Source at this run’s commit was not recorded. Current source is not substituted.','trace-note');
 excerpts.forEach(e=>{const card=node('section',undefined,'trace-card');card.append(node('h3',e.caption||e.function));const a=node('a',`${e.file} · lines ${e.start}–${e.end}`);a.href=e.url;a.target='_blank';a.rel='noopener';card.append(a);const p=pre('');e.source.split('\n').forEach((s,i)=>{const line=node('span',undefined,'trace-code-line'+(e.highlight?.includes(e.start+i)?' marked':''));line.append(node('b',e.start+i),document.createTextNode(s));p.append(line);});card.append(p);box.append(card);});return box;}
function renderPanel(){const s=data.steps.find(s=>s.id===selected);if(!s)return;const names=tabs[s.kind]||tabs.stage;tab=Math.min(tab,names.length-1);$('kind').textContent=s.kind==='ai'?'AI call':s.kind;$('step-title').textContent=s.label;$('timing').textContent=`Started ${fmt(s.offset)} s · Took ${fmt(s.duration)} s`;
 $('tabs').replaceChildren();names.forEach((name,i)=>{const b=node('button',name);b.id='tab-'+i;b.type='button';b.role='tab';b.setAttribute('aria-selected',String(i===tab));b.setAttribute('aria-controls','content');b.tabIndex=i===tab?0:-1;b.onclick=()=>{tab=i;renderPanel();$('tab-'+i).focus();};b.onkeydown=e=>{if(['ArrowLeft','ArrowRight','Home','End'].includes(e.key)){e.preventDefault();tab=e.key==='Home'?0:e.key==='End'?names.length-1:(i+(e.key==='ArrowRight'?1:names.length-1))%names.length;renderPanel();$('tab-'+tab).focus();}};$('tabs').append(b);});
 const c=$('content');c.replaceChildren();c.setAttribute('aria-labelledby','tab-'+tab);const d=s.detail||{},name=names[tab];
 if(name==='Code that ran')c.append(code(d.excerpts));
 else if(name==='What it planned'){
  (d.response?.content||[]).filter(b=>b.type==='text').forEach(b=>c.append(node('h3',"Model’s note"),node('p',b.text)));
  c.append(node('p',d.response?`Planned ${(d.plans||[]).length} tool calls`:'Model response not recorded'));
  (d.plans||[]).forEach((p,i)=>{const card=node('section',undefined,'trace-card');card.append(node('h3',`${p.call.name} · call ${i+1}`),fields(p.call.input));if(p.result)card.append(detail('Tool result returned to the model',fields(parseContent(p.result.content))));c.append(card);});
 }else if(name==='What it was sent'){
  c.append(node('p',`${d.delta?.earlier_count||0} earlier messages`,'trace-note'));
  if(d.delta?.prefix_changed)c.append(node('p','The earlier prefix changed; changed entries are included.'));
  c.append(fields(d.delta?.new),detail('Tools offered',fields(d.request?.tools)),detail('System instructions — compare with earlier calls',fields(d.request?.system)));
 }else if(name==='Raw API call'){
  c.append(node('p',`${d.request_origin||'Captured API body'} · secret protection and five-row previews apply.`,'trace-note'),detail('Request body',pre(JSON.stringify(d.request??null,null,2)),true),detail('Response',pre(JSON.stringify(d.response??null,null,2)),true));
 }else if(name==='Code checks'){
  c.append(node('p','Gate order is inferred from the recorded outcome; unknown failures remain not recorded.','trace-note'));
  (d.gates||[]).forEach((g,i)=>{const card=node('section',undefined,'trace-card');card.append(node('h3',`${i+1}. ${g.name} — ${g.status}`));if(g.reason)card.append(node('p',g.reason));c.append(card);});
 }else if(name==='AI query vs executed'){
  c.append(node('h3','AI query'),queryCode(d.query?.text),node('h3','Executed query'));
  const p=pre('');(d.diff||[]).forEach(x=>{if(x.kind==='equal')p.append(document.createTextNode(x.after));else{if(x.before)p.append(node('del',x.before));if(x.after)p.append(node('ins',x.after));}});c.append(p);
 }else if(name==='Result')c.append(fields(d.metadata),rows(d.query?.result));
 else if(name==='Tool call')c.append(fields(d.call?.input),detail('Tool result',fields(parseContent(d.tool_result?.content)),true));
 else if(name==='Checks'){
 (d.checks||[]).forEach(check=>{const card=node('section',undefined,'trace-card');card.append(node('h3',(check.name||check.check||'Check')+' - '+(check.status||'Not recorded')));if(check.reason)card.append(node('p',check.reason));if(typeof check.blocking==='boolean')card.append(node('p',check.blocking?'Blocking check':'Advisory check','trace-note'));if(check.details)card.append(detail('Check details',fields(check.details)));c.append(card);});
 if(d.metadata)c.append(fields(d.metadata));c.append(d.tool_result?detail('Rejected tool result',fields(d.tool_result),true):node('p','Tool result pairing not recorded for this check.','trace-note'));
 }
 else{c.append(fields(d.metadata||d.message));if(s.id==='run')c.append(detail('View raw result',pre(JSON.stringify(data.raw_result??{},null,2))));}
 history.replaceState(null,'',location.pathname+location.search+'#step-'+encodeURIComponent(selected)+'/'+tab);
}
function parseContent(v){if(typeof v==='string'){try{return JSON.parse(v);}catch{return v;}}return v;}
function visible(){return data.steps.filter(s=>{let p=s.parent;while(p){if(folded.has(p))return false;p=data.steps.find(x=>x.id===p)?.parent;}return filter==='all'||s.kind===filter||s.kind==='stage';});}
function renderTree(){const list=visible();$('trace-tree').replaceChildren();const total=data.stats.total_seconds||Math.max(1,...data.steps.map(s=>(s.offset||0)+(s.duration||0)));
 list.forEach(s=>{const row=node('div',undefined,'trace-row');row.role='treeitem';row.dataset.id=s.id;row.tabIndex=s.id===selected?0:-1;row.setAttribute('aria-selected',String(s.id===selected));let level=1,p=s.parent;while(p){level++;p=data.steps.find(x=>x.id===p)?.parent;}row.setAttribute('aria-level',String(level));const has=data.steps.some(x=>x.parent===s.id);if(has)row.setAttribute('aria-expanded',String(!folded.has(s.id)));
 const name=node('div',undefined,'trace-name');name.style.paddingLeft=Math.min(level-1,4)*12+'px';if(has){const f=node('button',folded.has(s.id)?'\u25b8':'\u25be','trace-fold');f.tabIndex=-1;f.setAttribute('aria-label',(folded.has(s.id)?'Expand ':'Collapse ')+s.label);f.onclick=e=>{e.stopPropagation();toggle(s.id);};name.append(f);}const failed=['FAIL','ERROR'].includes(s.status);const icon=node('span',failed?'\u00d7':s.kind==='ai'?'AI':s.kind==='query'?'Q':'\u2713','trace-icon '+s.kind+(failed?' failed':''));icon.setAttribute('aria-hidden','true');if(s.kind!=='stage')name.append(icon);name.append(node('span',s.label,'trace-label'));const key=s.kind==='ai'?s.detail?.usage?.input_tokens:s.kind==='query'?s.detail?.metadata?.target:s.duration;if(key!=null)name.append(node('span',typeof key==='number'?fmt(key)+(s.kind==='ai'?' in':' s'):key,'trace-key'));name.title=s.label;
 const bar=node('div',undefined,'trace-bar '+s.kind+(s.status==='FAIL'||s.status==='ERROR'?' failed':''));if(s.offset!=null&&s.duration!=null){const fill=node('span');fill.style.left=Math.min(99,s.offset/total*100)+'%';fill.style.width=Math.min(100-s.offset/total*100,Math.max(.5,s.duration/total*100))+'%';bar.append(fill);}bar.title=fmt(s.duration)+' seconds';row.append(name,bar);row.onclick=()=>select(s.id);row.onkeydown=e=>{let index=list.indexOf(s);if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();select(list[Math.max(0,Math.min(list.length-1,index+(e.key==='ArrowDown'?1:-1)))].id,true);}else if(e.key==='ArrowRight'){e.preventDefault();folded.delete(s.id);renderTree();focusRow(s.id);}else if(e.key==='ArrowLeft'){e.preventDefault();if(has&&!folded.has(s.id))toggle(s.id);else if(s.parent)select(s.parent,true);}else if(e.key==='Enter'){e.preventDefault();select(s.id);}};$('trace-tree').append(row);});
}
function focusRow(id){$('trace-tree').querySelector(`[data-id="${CSS.escape(id)}"]`)?.focus();}
function toggle(id){folded.has(id)?folded.delete(id):folded.add(id);renderTree();focusRow(id);}
function select(id,focus=false){selected=id;tab=0;renderTree();renderPanel();if(focus)focusRow(id);}
function load(value){performance.mark('trace-start');data=value;$('state').hidden=true;$('layout').hidden=false;$('ticket').textContent=data.ticket||'Saved run';$('verdict').hidden=!data.verdict&&!data.in_progress;$('verdict').textContent=data.in_progress?'In progress':data.verdict||'';$('limitations').textContent=(data.limitations||[]).join(' ')||'Read-only saved capture. No investigation runs from this page.';$('stats').replaceChildren();Object.entries(data.stats||{}).filter(([k])=>k!=='allowed').forEach(([k,v])=>{const chip=node('span');chip.append(node('b',typeof v==='string'?v:fmt(v)),document.createTextNode(' '+({total_seconds:'s total',ai_calls:'AI calls',queries:`queries (${fmt(data.stats.allowed)} allowed)`,drafts:'drafts',input_tokens:'tokens in',channel:'channel'}[k]||k)));$('stats').append(chip);});$('ruler').textContent=data.stats.total_seconds!=null?`0 s — ${fmt(data.stats.total_seconds/2)} s — ${fmt(data.stats.total_seconds)} s`:'Timing not recorded';const hash=decodeURIComponent(location.hash.slice(6)).split('/');selected=data.steps.some(s=>s.id===hash[0])?hash[0]:data.steps.find(s=>s.kind==='ai'&&s.label==='AI plan')?.id||data.steps.find(s=>s.kind==='ai')?.id||'run';tab=Number(hash[1])||0;const parent=data.steps.find(s=>s.id===selected)?.parent;data.steps.filter(s=>s.kind==='stage'&&s.id!=='run'&&s.id!==parent).forEach(s=>folded.add(s.id));renderTree();renderPanel();performance.mark('trace-ready');performance.measure('trace-render','trace-start','trace-ready');}
 document.querySelectorAll('[data-filter]').forEach(b=>b.onclick=()=>{filter=b.dataset.filter;document.querySelectorAll('[data-filter]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));const list=visible();if(!list.some(s=>s.id===selected)&&list.length){selected=list[0].id;tab=0;renderPanel();}renderTree();});
 $('theme').onclick=()=>{const dark=document.documentElement.dataset.theme!=='dark';document.documentElement.dataset.theme=dark?'dark':'light';$('theme').textContent=dark?'Light theme':'Dark theme';};
 const investigation=new URLSearchParams(location.search).get('investigation');$('run-link').href='/?investigation='+encodeURIComponent(investigation||'');
 if(!/^[a-f0-9]{32}$/.test(investigation||'')){$('state').textContent='Choose a saved investigation to view its trace.';return;}
 fetch('/v1/investigations/'+investigation+'/trace',{credentials:'same-origin',cache:'no-store'}).then(async r=>{if(!r.ok)throw new Error(r.status===401?'Sign in to view this run trace.':r.status===403?'You do not have access to this run.':r.status===404?'This saved run was not found.':'The retained capture is unavailable.');return r.json();}).then(load).catch(e=>{$('state').textContent=e.message;if(e.message.startsWith('Sign in')){const a=node('a','Sign in');a.href='/.auth/login/aad?post_login_redirect_uri='+encodeURIComponent(location.pathname+location.search);$('state').append(node('br'),a);}});
})();

