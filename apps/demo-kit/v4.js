/* Display-only scope labels. Query purpose alone never proves ticket coverage. */
(function(root){
 function canonical(value){
  if(Array.isArray(value))return '['+value.map(canonical).join(',')+']';
  if(value&&typeof value==='object')return '{'+Object.keys(value).sort().map(k=>JSON.stringify(k)+':'+canonical(value[k])).join(',')+'}';
  return JSON.stringify(value);
 }
 function scopeLabel(query,scope){
  const proof=query&&query.scope_evidence;
  if(scope&&proof&&proof.verified===true&&proof.target===scope.target&&proof.measure===scope.measure&&
     proof.target&&proof.measure&&Array.isArray(proof.filters)&&Array.isArray(scope.filters)&&
     canonical(proof.filters)===canonical(scope.filters)&&canonical(proof.ask_back_choice)===canonical(scope.ask_back_choice))
   return 'Selected report scope';
  const text=(query&&query.text||'').trim();
  if(/^EVALUATE\s+ROW\(\s*"(?:[^"]|"")*"\s*,\s*(?:'(?:[^']|'')+'|[A-Za-z_][A-Za-z0-9_]*)?\s*\[(?:[^\]]|\]\])*\]\s*\)\s*$/i.test(text))
   return 'Unfiltered model total';
  return 'Model result (filter scope not confirmed)';
 }
 root.diaScopeLabel=scopeLabel;
 if(typeof module!=='undefined')module.exports=scopeLabel;
})(typeof globalThis!=='undefined'?globalThis:this);

'use strict';
(function(){
const ROLES=['Source app','Bronze','Silver','Build step','Gold','Model','Report'];
const fmt=n=>Number(n).toLocaleString('en-US',{maximumFractionDigits:4});
const hiddenText=/Verdict class|Findings per layer|Catalog bookkeeping|attestation|provenance|collector|observational snapshots/i;
const redact=s=>String(s??'').replace(/\b(?:native|query|case-evidence|fabric|sql):\S+/gi,'').replace(/\b[0-9a-f]{8}-[0-9a-f-]{27,}\b|\b(?=[0-9a-f]*[a-f])[0-9a-f]{9,}\b/gi,'').replace(/[{}]/g,'').replace(/"\s*:/g,':').trim();
const technical=s=>redact(s);
const clean=s=>redact(s).replace(/[_ ](?=[0-9a-f]{6,8}\b)(?=[0-9a-f]*[a-f])[0-9a-f]{6,8}\b/gi,'').replace(/\s+/g,' ').trim();
const prose=s=>String(s??'').split(/\n|(?<=[.!?])\s+/).filter(x=>!hiddenText.test(x)&&!/[{}]|"\s*:/.test(x)).map(clean).filter(Boolean).join(' ');
const sentenceParts=s=>prose(s).split(/(?<=[.!?])\s+/).filter(Boolean);
const sentences=(s,n=2)=>sentenceParts(s).slice(0,n).join(' ').trim();
const routing=s=>({ENGINEER:'Data Engineering',BUSINESS:'Business owner',BUSINESS_OWNER:'Business owner',PLATFORM:'Platform team',NONE:'No handoff'})[String(s).toUpperCase()]||clean(s).toLowerCase().replace(/\b\w/g,c=>c.toUpperCase());
const plural=(n,word)=>fmt(n)+' '+(Number(n)===1?word:word.endsWith('query')?word.slice(0,-1)+'ies':word+'s');
const choiceName=technical;
const norm=row=>Object.fromEntries(Object.entries(row||{}).map(([k,v])=>[k.replace(/.*\[([^\]]+)\]$/,'$1').replace(/[\[\]]/g,''),v]));
function metric(q,reported){
 const rows=(q.result?.rows??q.value??q.rows);if(!Array.isArray(rows)||q.error_class||q.status==='ERROR')return null;
 const data=rows.map(norm),r=data[0]||{},keys=Object.keys(r),sql=q.text??q.query??'';
 if(/sys\.|INFORMATION_SCHEMA|TMSCHEMA|INFO\.|FOR SYSTEM_TIME|MIN\(/i.test(sql))return null;
 if(!data.length)return {value:0,rank:1};
 if(keys.includes('amount_cents'))return {value:data.reduce((s,x)=>s+Number(x.amount_cents),0)/100,rank:4};
 if(keys.includes('units')&&reported!=null&&data.filter(x=>Number(x.units)===Number(reported)).length===1)return {value:Number(reported),rank:4};
 if(data.length!==1)return null;
 const sums=/SUM\s*\(/i.test(sql),grouped=/GROUP\s+BY|HAVING/i.test(sql);
 if(grouped)return null;
 const candidates=keys.filter(k=>r[k]!=null&&r[k]!==''&&Number.isFinite(Number(r[k])));
 if(candidates.length===1)return {value:Number(r[candidates[0]]),rank:sums?3:2};
 const declared=candidates.filter(k=>/total|quantity|collections|units/i.test(k)&&!/rows|count|distinct|product/i.test(k));
 if(declared.length===1)return {value:Number(r[declared[0]]),rank:3};
 const match=candidates.filter(k=>reported!=null&&Number(r[k])===Number(reported));
 return match.length===1?{value:Number(reported),rank:4}:null;
}
function values(qs,reported){const result={};for(const q of qs){const m=metric(q,reported);if(m&&(!result[q.layer]||result[q.layer].rank<m.rank))result[q.layer]={...m,query:q};}return result;}
function sentence(e){if(e.sentence)return sentences(e.sentence,1)||'Workingâ€¦';const p=e.phase;
 if(p==='Query')return e.error_class?'The read failed ('+clean(e.error_class)+').':'Finished a read-only check.';
 const templates={'Ticket':'Read the submitted question.','Understand':'Read the question and supplied comparison.','Pick target':'Found the target visual and its recorded scope.','Path':'Loaded the declared upstream path.','Query started':'Started a read-only check.','Planning started':'Working out the next check.','Planning finished':'Finished planning the next check.','Definition':'Read the recorded definition.','Checks':'Recorded the proof check.','Verdict':'Prepared the answer from the checked evidence.','Heartbeat':'The runner is still working.','Question':'Waiting for your answer.','Assumption':clean(e.value)};
 if(templates[p])return templates[p];console.info('DIA untemplated event',p);return 'Workingâ€¦';}
function sections(result){const exact=result.display?.conclusion; if(exact&&typeof exact==='object')return {lead:exact.direct_answer||'',calculation:exact.calculation_explanation||'',limits:(exact.undecided||[]).join(' '),routing:exact.routing||'',technical:result.display?.technical||''}; const raw=result.explanation||result.display?.business||'',head=raw.split(/\nVerdict class:/i)[0];const take=(start,end)=>{const m=raw.match(start);return m?raw.slice(m.index+m[0].length).split(end)[0].trim():'';};return {lead:head,calculation:take(/How it is calculated:\s*/i,/Could not decide:|Routing:/i),limits:take(/Could not decide:\s*/i,/Routing:/i),routing:take(/Routing:\s*/i,/\n/),technical:result.display?.technical||(typeof result.handoff==='string'?result.handoff:'')};}
function targetMeasure(g,qs=[]){
 const nodes=g?.nodes||[],measures=nodes.filter(n=>n.kind==='MEASURE'),visuals=nodes.filter(n=>n.kind==='VISUAL');
 const linked=measures.filter(m=>(g?.edges||[]).some(e=>visuals.some(v=>v.id===e.source)&&e.target===m.id));
 const recreated=measures.filter(m=>qs.some(q=>q.layer==='Model'&&q.purpose==='recreate'&&!q.error_class&&q.asset_ids?.includes(m.asset_id)));
 return linked.length===1?linked[0]:measures.length===1?measures[0]:recreated.length===1?recreated[0]:null;
}
function recreatedMetric(g,qs){
 const target=targetMeasure(g,qs);if(!target)return null;
 const keyName=k=>k.replace(/^.*\[|\]$/g,'').toLowerCase();
 for(const q of qs.filter(q=>q.layer==='Model'&&q.purpose==='recreate'&&!q.error_class)){
  const rows=q.result?.rows||q.rows||[];if(rows.length!==1)continue;
  let entry=Object.entries(rows[0]).find(([k])=>keyName(k)===target.label.toLowerCase());
  // A single output may be aliased, but only when this is the sole measure read.
  const readMeasures=(g?.nodes||[]).filter(n=>n.kind==='MEASURE'&&q.asset_ids?.includes(n.asset_id));
  if(!entry&&Object.keys(rows[0]).length===1&&readMeasures.length===1&&readMeasures[0]===target)entry=Object.entries(rows[0])[0];
  if(entry&&(entry[1]===null||typeof entry[1]==='number'||typeof entry[1]==='string'&&/^-?\d+(?:\.\d+)?(?:e[+-]?\d+)?$/i.test(entry[1])))return {value:entry[1]===null?null:Number(entry[1]),query:q,measure:target};
 }return null;
}
function comparisonSummary(g,qs,reported){
 const vs=values(qs,reported),recreated=recreatedMetric(g,qs),model=recreated||((g?.nodes||[]).some(n=>n.kind==='MEASURE')?null:vs.Model),source=vs['Source app'];
 const dates=q=>[...new Set((JSON.stringify([q?.text,q?.parameters||[]]).match(/\d{4}-\d{2}-\d{2}/g)||[]))].sort().join('|');
 const differs=source&&model&&(source.query.purpose==='record'&&model.query.purpose==='recreate'||dates(source.query)&&dates(model.query)&&dates(source.query)!==dates(model.query));
 return {source,model,comparable:!!source&&!!model&&source.value!=null&&model.value!=null&&!differs,scopeDiffers:!!differs};
}
function checkedLimitations(items,qs){
 return items.map(text=>{
  const layers=ROLES.filter(layer=>text.toLowerCase().includes(layer.toLowerCase()));
  const blanket=/(?:their |the )?field values (?:were )?not (?:fetched|read|returned|retrieved)/i.test(text);
  const reads=layers.map(layer=>qs.filter(q=>q.layer===layer&&!q.error_class&&(q.result?.rows||q.rows||[]).some(row=>Object.keys(row).length>1)));
  if(!blanket||!layers.length||reads.some(rows=>!rows.length))return text;
  return 'The original answer flags missing row details, but '+layers.join(' and ')+' returned fields in the captured queries (see Evidence and the original caveat in For developers).';
 });
}
function answerContent(result){const s=sections(result),d=result.display||{},qs=d.queries||result.evidence||[],vs=values(qs),a=vs['Source app']?.value,b=vs.Model?.value;
 const tokens=t=>String(t).match(/\b\d[\d,]*(?:\.\d+)?\b/g)||[];
 const supported=new Set(tokens(JSON.stringify([result.evidence||[],qs,d.definitions||[]])).map(x=>x.replaceAll(',','')));if(a!=null&&b!=null)supported.add(fmt(Math.abs(b-a)).replaceAll(',',''));
 const backed=t=>{const available=new Set(supported);for(const m of t.matchAll(/(\d[\d,]*)\s+(?:of|\/)\s+(?:the\s+)?(\d[\d,]*)/g)){const x=m[1].replaceAll(',',''),y=m[2].replaceAll(',','');if(supported.has(x)&&supported.has(y)&&Number(y))available.add(String(Number(x)/Number(y)));}return tokens(t).every(x=>{const plain=x.replaceAll(',','');if(available.has(plain))return true;const places=plain.split('.')[1]?.length;if(places==null)return false;return [...available].some(v=>Number(Number(v).toFixed(places))===Number(plain));});};
 const chunks=sentenceParts;
 const checked=checkedLimitations(d.conclusion?.undecided||[s.limits],qs);return {lead:chunks(s.lead).filter(backed).slice(0,4),limits:checked.flatMap(chunks).filter(backed).filter(t=>!/[a-z]+_[a-z_]+|=\s*(?:true|false)/i.test(t)).filter(t=>t.length<=240).slice(0,2),allLimits:(d.conclusion?.undecided||[s.limits]).map(prose).filter(Boolean)};
}
function nodeStates(graph,qs,active,reported){const vs=values(qs,reported),source=vs['Source app']?.value;return (graph?.nodes||[]).map(n=>{const reads=qs.filter(q=>q.asset_ids?.includes(n.asset_id));const exact=reads.map(q=>({q,m:metric(q,reported)})).find(x=>x.m&&x.m.rank>=1);let state='unchecked',value=null,reason='not checked yet';if(exact){value=exact.m.value;state=source==null?'checked':value===source?'matches':'changed';reason=source==null?'value read':state==='matches'?'matches the source':'differs from source';}else if(reads.length){state='checked';reason='read completed';}if(active&&active.asset_ids?.includes(n.asset_id)){state='checking';reason='being checked';}return {...n,state,value,reason};});}
function numberTrail(g,qs,reported,display={}){
 const eligible=qs.filter(q=>!['lookup','metadata'].includes(q.purpose));const vs=values(eligible,reported),nodes=g?.nodes||[],source=vs['Source app']?.value,items=[];const recreated=recreatedMetric(g,eligible);if(recreated)vs.Model=recreated;else if(targetMeasure(g,eligible)||(nodes.filter(n=>n.kind==='MEASURE').length>1))delete vs.Model;
 const layers=[...new Set([...ROLES,...qs.filter(q=>q.purpose!=='metadata').map(q=>q.layer).filter(Boolean)])].filter(x=>x!=='Build step'&&x!=='Report');
 const order=layer=>{const roles=layer.split(' / ').map(p=>ROLES.indexOf(p)).filter(i=>i>=0);return roles.length?Math.min(...roles):ROLES.length;};
 for(const layer of layers){const reads=qs.filter(q=>q.layer===layer&&q.purpose!=='metadata'&&!q.error_class&&q.status!=='FAILED');const fallback=reads.find(q=>(q.result?.rows||q.rows||[]).length);const v=vs[layer]||(fallback?{query:fallback,value:null,multirow:true}:null);if(!v)continue;const ids=v.query.asset_ids||[];let names;
 if(layer==='Model')names=v.measure?[v.measure.label]:nodes.filter(n=>n.kind==='MEASURE'&&ids.includes(n.asset_id)).map(n=>n.label);
 else names=[v.query.object].filter(Boolean);
 if(!names.length)names=nodes.filter(n=>ids.includes(n.asset_id)&&n.layer===layer).map(n=>n.full_name||n.label).filter(Boolean);
 if(!names.length)names=['Checked evidence'];
 const others=reads.filter(q=>v.multirow||metric(q,reported)?.value===v.value).flatMap(q=>layer==='Model'?nodes.filter(n=>n.kind==='MEASURE'&&q.asset_ids?.includes(n.asset_id)).map(n=>n.label):[q.object]).filter(Boolean);
 names=[...new Set(layer==='Model'&&v.measure?names:[...names,...others])];items.push({layer,name:names[0],others:names.slice(1),value:v.value,query:v.query,evidenceRows:v.multirow?(v.query.row_count??(v.query.result?.rows||v.query.rows||[]).length):undefined,...(layer==='Model'?{scopeLabel:diaScopeLabel(v.query,display.ticket_scope)}:{})});}
 const model=items.find(n=>n.layer==='Model'),visual=nodes.find(n=>n.kind==='VISUAL');if(model&&visual&&reported!=null&&Number.isFinite(Number(reported)))items.push({layer:'Report',name:visual.label,value:Number(reported),scopeLabel:'Reported by user'});
 items.sort((a,b)=>order(a.layer)-order(b.layer));const first=items.find(n=>source!=null&&n.value!=null&&n.value!==source);for(const n of items)n.state=source==null||n.value==null?'checked':n.value===source?'matches':n===first?'changed':'carry';
 const lead=display.conclusion?.direct_answer||'',changedName=first?.query?.object?.split(' / ').at(-1)?.replace(/^.*\./,'');const definition=(display.definitions||[]).find(d=>/\bjoin(?:s|ed|ing)?\b/i.test(lead)&&(/\bjoin\b/i.test(d.text||'')||(changedName&&String(d.text||'').includes(changedName)&&/\bwrite\b|\bINSERT\b|\bCREATE\b/i.test(d.text||''))));
 if(first&&definition&&nodes.some(n=>n.layer==='Build step')){const primary=new Set(items.flatMap(n=>n.query?.asset_ids||[])),changedNodes=new Set(nodes.filter(n=>first.query?.asset_ids?.includes(n.asset_id)).map(n=>n.id)),causeNodes=new Set((g.edges||[]).filter(e=>changedNodes.has(e.source)&&nodes.some(n=>n.id===e.target&&n.layer==='Build step')).map(e=>e.target)),sideIds=new Set((g.edges||[]).filter(e=>causeNodes.has(e.source)).map(e=>nodes.find(n=>n.id===e.target)?.asset_id));const side=eligible.filter(q=>q.asset_ids?.some(id=>!primary.has(id)&&sideIds.has(id))).map(q=>q.object?.split(' / ').at(-1)).filter(Boolean);items.push({layer:'Build step',name:definition.object,state:'changed',side:side.length?'joins '+[...new Set(side)].join(', '):'',definition});}
 items.sort((a,b)=>order(a.layer)-order(b.layer));const before=first?items.filter(n=>n.value!=null&&order(n.layer)<order(first.layer)&&n.value===source).at(-1):null;
 return {items,summary:first?(before?'Matches up to '+before.layer+'; changes at '+first.layer+'.':'Changes at '+first.layer+'.'):recreated?.value===null?'The model query returned blank; record lookups are shown separately.':items.some(n=>n.evidenceRows!=null)?'Checked layers include row-level evidence; no total is inferred from those rows.':source!=null&&items.length>1?'Checked totals match the source.':''};
}
function objectName(name){const last=clean(name).split(' / ').at(-1);return (/\.(?:py|sql|ipynb)$/i.test(last)?last:last.replace(/^.*\./,'')).replace(/[\[\]]/g,'');}
function drawerNodes(g,qs,reported,display={}){
 const trail=numberTrail(g,qs,reported,display),order=['Report','Model','Gold','Build step','Silver','Bronze','Source app'];
 const ns=nodeStates(g,qs,null,reported).filter(n=>n.layer==='Model'?['MEASURE','TABLE'].includes(n.kind):!['COLUMN','RELATIONSHIP'].includes(n.kind));
 const changed=trail.items.find(t=>t.state==='changed'&&t.query),changedIds=new Set(ns.filter(n=>changed?.query.asset_ids?.includes(n.asset_id)).map(n=>n.id)),causeIds=new Set((g.edges||[]).filter(e=>changedIds.has(e.source)).map(e=>e.target));const seen=new Set();return ns.filter(n=>{const k=[n.layer,n.kind,n.asset_id||n.full_name||n.label].join('|');if(seen.has(k))return false;seen.add(k);return true;}).sort((a,b)=>order.indexOf(a.layer)-order.indexOf(b.layer)||(a.kind==='MEASURE'?-1:b.kind==='MEASURE'?1:0)).map(n=>{
 let t=trail.items.find(t=>t.layer===n.layer&&(t.query?.asset_ids?.includes(n.asset_id)||n.kind==='VISUAL'||n.layer==='Build step'&&t.definition?.object===(n.full_name||n.label)));
 if(n.layer==='Model'){
  t=null;n.value=null;
  if(n.kind==='MEASURE')for(const q of qs.filter(q=>q.asset_ids?.includes(n.asset_id)&&!q.error_class)){
   const rows=q.result?.rows||q.rows||[];if(rows.length!==1)continue;
   const row=norm(rows[0]),key=Object.keys(row).find(k=>k.toLowerCase()===n.label.toLowerCase());
   if(key&& (row[key]===null||typeof row[key]==='number'||typeof row[key]==='string'&&/^-?\d+(?:\.\d+)?(?:e[+-]?\d+)?$/i.test(row[key]))){n.value=row[key]===null?null:Number(row[key]);n.state='checked';break;}
  }
  if(n.kind==='MEASURE'&&targetMeasure(g,qs)?.asset_id===n.asset_id)t=trail.items.find(x=>x.layer==='Model');
 }

 return {...n,state:n.layer==='Build step'&&(causeIds.has(n.id)||ns.filter(x=>x.layer==='Build step').length===1)&&trail.items.some(t=>t.layer==='Build step')?'changed':t?.state||n.state,value:t?t.value:n.value,reads:qs.filter(q=>q.asset_ids?.includes(n.asset_id)),title:n.layer==='Model'?'Model '+(n.kind==='MEASURE'?'measure':'table'):n.layer==='Report'?'Report visual':n.layer};});
}
const Export={targetMeasure,sentenceParts,recreatedMetric,comparisonSummary,checkedLimitations,objectName,drawerNodes,numberTrail,answerContent,technical,prose,sentences,routing,plural,clean,fmt,metric,values,sentence,sections,nodeStates};globalThis.DiaV4=Export;if(typeof module!=='undefined')module.exports=Export;if(typeof document==='undefined')return;
const $=id=>document.getElementById(id),el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n;};
let tickets=[],health={},selected=null,activeCase=null,lastResult=null,view=null,events=[],timer=null,actionAt=Date.now(),current='Workingâ€¦',seen=0,reported=null,graph={nodes:[],edges:[]},queries=[],targetFound=false,pollGeneration=0,lastCasePath=null,submitGeneration=0;
const RUN_KEY='dia.demo.last-investigation';
function stopPolling(){$('run-actions').hidden=true;pollGeneration++;clearInterval(timer);timer=null;}
function remember(path){lastCasePath=path;try{localStorage.setItem(RUN_KEY,path);}catch(_){}}
function retainedPath(){try{return lastCasePath||localStorage.getItem(RUN_KEY);}catch(_){return lastCasePath;}}
function showCase(){ $('case-list').hidden=true;$('composeview').hidden=true;$('estate-list').hidden=true;$('caseview').hidden=false; }
function inspectorLink(id){if(!/^[0-9a-f]{32}$/.test(id||''))return;let inspector=document.getElementById('behind-scenes-link');if(!inspector){inspector=document.createElement('a');inspector.id='behind-scenes-link';inspector.textContent='Behind the scenes';inspector.style.marginInlineStart='16px';$('reference').parentElement.append(inspector);}inspector.href='/behind-scenes.html?investigation='+encodeURIComponent(id);let trace=document.getElementById('run-trace-link');if(!trace){trace=document.createElement('a');trace.id='run-trace-link';trace.textContent='Run trace';trace.style.marginInlineStart='16px';$('reference').parentElement.append(trace);}trace.href='/run-trace.html?investigation='+encodeURIComponent(id);}
function openCase(path){if(!/^\/v1\/investigations\/[0-9a-f]{32}$/.test(path||''))return;const id=path.split('/').pop();if(activeCase?.case_id!==id||lastResult)reset();showCase();$('reference').textContent='DIA-'+id.slice(0,8);inspectorLink(id);remember(path);history.replaceState(null,'','#'+id);return follow(path);}
const stamp=at=>at?new Date(at).toLocaleTimeString('en-US',{hour12:false}):'';
const post=(name,text,cls='')=>{const row=el('div','post '+cls),body=el('div');body.append(el('div','who',clean(name)),el('p','',prose(text)));row.append(body);$('posts').append(row);return body;};
let following=true,lastScrollY=window.scrollY;
function clearReportChoice(){ $('report-routing')?.remove(); }
$('text').addEventListener('input',clearReportChoice);
window.addEventListener('wheel',e=>{if(e.deltaY<0)following=false;},{passive:true});
window.addEventListener('keydown',e=>{if(['PageUp','Home','ArrowUp'].includes(e.key)&&!['INPUT','TEXTAREA'].includes(e.target.tagName))following=false;});
window.addEventListener('scroll',()=>{const y=window.scrollY;if(y<lastScrollY)following=false;else if(y>lastScrollY&&document.documentElement.scrollHeight-innerHeight-y<=2)following=true;lastScrollY=y;},{passive:true});
function scroll(){if(following){$('posts').lastElementChild?.scrollIntoView({block:'end',behavior:'auto'});$('latest').hidden=true;}else $('latest').hidden=false;}
$('latest').onclick=()=>{following=true;scroll();};
function live(){if(activeCase?.status==='CLARIFYING'||lastResult)return;let node=$('live');if(!node){node=el('div','live');node.id='live';node.append(el('span','spin'));const text=el('div');text.append(el('span','',''),el('small'));node.append(text);$('posts').append(node);}const age=Math.floor((Date.now()-actionAt)/1000);node.children[1].children[0].textContent=age>=60?'Still working: waiting for '+current:current;node.querySelector('small').textContent='for '+age+'s Â· still working';$('current-action').textContent=node.children[1].children[0].textContent;$('elapsed').textContent=(activeCase?.elapsed_seconds!=null?fmt(activeCase.elapsed_seconds)+' s elapsed Â· ':'')+age+' s since last event';}
function details(d){const out=el('div','q');if(d.object)out.append(el('div','qh',technical(d.object)));out.append(el('div','qh',[d.kind,d.duration_seconds!=null?fmt(d.duration_seconds)+' s':null,d.read_only?'Read-only':null].filter(Boolean).join(' Â· ')));if(d.text){const pre=el('pre');pre.textContent=technical(d.text);out.append(pre);}if(d.error_class)out.append(el('p','error',prose(d.error_class+' '+(d.error||''))));if(d.next)out.append(el('p','',prose(d.next)));const rows=d.result?.rows||d.rows||[];if(Array.isArray(rows)&&rows.length){const table=el('table','rt'),keys=Object.keys(rows[0]),head=el('tr');keys.forEach(k=>head.append(el('th','',technical(k))));table.append(head);for(const row of rows.slice(0,5)){const tr=el('tr');keys.forEach(k=>tr.append(el('td','',typeof row[k]==='number'?fmt(row[k]):technical(row[k]))));table.append(tr);}out.append(table);}if(d.row_count!=null||rows.length)out.append(el('div','qr',plural(d.row_count??rows.length,'row')+(rows.length>5?' Â· first 5 shown':'')));return out;}
function openDetail(d){$('detail-body').replaceChildren(...(d.parts||[d]).map(details));$('detail').showModal();}
function tag(d){const wrap=el('details','tag'),sum=el('summary','',d.kind==='definition'?'Definition':d.kind||'Definition');wrap.append(sum,...(d.parts||[d]).map(details));return wrap;}
function tab(id){for(const b of document.querySelectorAll('[data-panel]')){const on=b.dataset.panel===id;b.classList.toggle('on',on);b.setAttribute('aria-selected',String(on));b.tabIndex=on?0:-1;$(b.dataset.panel).hidden=!on;}}
for(const b of document.querySelectorAll('[data-panel]')){b.onclick=()=>tab(b.dataset.panel);b.onkeydown=e=>{if(!['ArrowLeft','ArrowRight'].includes(e.key))return;e.preventDefault();const bs=[...document.querySelectorAll('[data-panel]')],next=bs[(bs.indexOf(b)+(e.key==='ArrowRight'?1:-1)+bs.length)%bs.length];next.click();next.focus();};}
function props(){const s=activeCase||{},r=lastResult||{},cost=r.conversation_cost_microdollars??r.cost?.charged_microdollars;
const entries=[['Status',$('statustx').textContent],['Verdict',r.verdict],['Requested by',s.ticket?.requester||health.principal],['Assigned to',r.display?.conclusion?.routing?routing(r.display.conclusion.routing):'DIA'],['Report',events.find(e=>e.phase==='Pick target')?.value?.report||view?.graph?.nodes?.find(n=>n.kind==='VISUAL')?.full_name],['Scope',view?.conclusion?.scope],['Duration',r.wall_seconds!=null?fmt(r.wall_seconds)+' s':s.elapsed_seconds!=null?fmt(s.elapsed_seconds)+' s':null],['Queries',queries.length?plural(queries.length,'read-only query'):null],['AI cost',cost!=null?'$'+(cost/1e6).toFixed(4):null]];
$('properties').replaceChildren();for(const [k,v] of entries){if(v==null||typeof v==='object'||v==='')continue;const row=el('div');row.append(el('dt','',k),el('dd','',prose(v)));$('properties').append(row);}}
function progress(){
 const labels=['Understand','Find the visual','Trace layers','Check proof','Answer'];
 const phase=events.at(-1)?.phase;
 let index=lastResult?4:events.some(e=>e.phase==='Checks')?3:queries.length||events.some(e=>e.phase==='Query started')?2:targetFound?1:0;
 const host=$('progress');host.replaceChildren();labels.forEach((label,i)=>{const item=el('span','phase '+(i<index?'complete':i===index?'current':''),label);if(i===index)item.setAttribute('aria-current','step');host.append(item);});
 host.setAttribute('aria-label',activeCase?.status==='CLARIFYING'?'Waiting for your answer':'Investigation progress');
}
function drawTrail(){const host=$('number-trail');host.replaceChildren();const t=numberTrail(graph,queries,reported,view||{});host.hidden=!t.items.length;const link=el('button','lineage-link','View full lineage');link.onclick=()=>openLineage();host.append(link);if(t.summary)host.append(el('p','trail-summary',t.summary));const row=el('div','trail-row');for(const n of t.items){const item=el('div','trail-item');item.dataset.layer=n.layer;const box=el('button','trail-box');box.type='button';box.onclick=()=>openLineage(n.layer);box.dataset.state=n.state;box.append(el('span','tile',n.layer==='Model'?'\u0192':n.layer==='Report'?'\u25a5':n.layer==='Build step'?'\u25a4':'\u25a6'),el('small','',n.layer));const name=el('div','object',(n.layer==='Model'||n.layer==='Report'?clean(n.name):objectName(n.name))+(n.others?.length?' +'+n.others.length:''));name.title=technical([n.name,...(n.others||[])].join('\n'));box.append(name);item.append(box);if(n.query&&n.value===null||n.value!=null){const value=el('div','trail-value',n.evidenceRows!=null?plural(n.evidenceRows,'evidence row'):n.value===null?'BLANK':fmt(n.value));value.dataset.state=n.state;item.append(value);}if(n.scopeLabel)item.append(el('div','trail-side',n.scopeLabel));if(n.side)item.append(el('div','trail-side',technical(n.side)));row.append(item);}host.append(row);}
let lineageFocus=null;
function closeLineage(){$('lineage-drawer').hidden=true;lineageFocus?.focus();}
function openLineage(layer){lineageFocus=document.activeElement;$('lineage-drawer').hidden=false;drawLineage();$('close-lineage').focus();if(layer){const box=[...$('graph').children].find(n=>n.dataset.layer===layer);box?.scrollIntoView({block:'start'});}else $('lineage-scroll').scrollTop=0;}
function drawLineage(){
 const host=$('graph'),scroll=$('lineage-scroll').scrollTop,opened=new Set([...host.querySelectorAll('details[open]')].map(d=>d.dataset.evidence));host.replaceChildren();host.hidden=false;
 const ns=drawerNodes(graph,queries,reported,view||{}),edges=graph.edges||[],primaryIds=new Set(numberTrail(graph,queries,reported,view||{}).items.flatMap(t=>t.query?.asset_ids||[])),branches=new Map();for(const step of ns.filter(n=>n.layer==='Build step')){const inputs=edges.filter(e=>e.source===step.id).map(e=>ns.find(n=>n.id===e.target)).filter(n=>n&&n.layer!=='Build step');if(inputs.some(n=>primaryIds.has(n.asset_id)))branches.set(step.id,inputs.filter(n=>!primaryIds.has(n.asset_id)));}const sideIds=new Set([...branches.values()].flat().map(n=>n.id)),main=ns.filter(n=>!sideIds.has(n.id));
 $('lede').textContent=numberTrail(graph,queries,reported,view||{}).summary;
 for(const [i,n]of main.entries()){
 const section=el('section','lineage-node');section.dataset.layer=n.layer;
 if(i){const previous=main[i-1],known=edges.some(e=>e.source===previous.id&&e.target===n.id||e.target===previous.id&&e.source===n.id);section.append(el('div',known?'vertical-link':'vertical-link unknown',known?'\u2193':'not traced'));}
 const box=el('div','trail-box');box.dataset.state=n.state;box.append(el('span','tile',n.kind==='MEASURE'?'\u0192':n.kind==='VISUAL'?'\u25a5':'\u25a6'),el('small','',n.title));const label=el('div','object',n.layer==='Model'||n.layer==='Report'?clean(n.label):objectName(n.label));label.title=technical(n.full_name||n.label);box.append(label);section.append(box);
 if(n.value!=null){const v=el('div','trail-value',fmt(n.value));v.dataset.state=n.state;section.append(v);}
 const evidence=(q,parent)=>{const detail=tag(q);detail.dataset.evidence=q.id||q.object+'|'+q.text;detail.open=opened.has(detail.dataset.evidence);parent.append(detail);};
 const inputs=branches.get(n.id)||[];if(inputs.length){const branch=el('div','side-inputs');branch.append(el('small','','Side inputs'));for(const input of inputs){const side=el('div','side-input');const label=el('div','',objectName(input.label));label.title=technical(input.full_name||input.label);side.append(label);for(const q of input.reads)evidence(q,side);branch.append(side);}section.append(branch);}
 for(const q of n.reads)evidence(q,section);
 for(const d of view?.definitions||[])if(d.object===(n.full_name||n.label))evidence(d,section);

 host.append(section);
 }
 $('lineage-scroll').scrollTop=scroll;
}
function draw(){progress();props();drawTrail();if(!$('lineage-drawer').hidden)drawLineage();}
$('close-lineage').onclick=closeLineage;document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!$('lineage-drawer').hidden){e.preventDefault();closeLineage();}});
let resizeFrame;window.addEventListener('resize',()=>{cancelAnimationFrame(resizeFrame);resizeFrame=requestAnimationFrame(()=>{if(targetFound)draw();});});
function showEvents(all,display){events=all;view=display||view;if(view?.graph)graph=view.graph;
 for(let ix=seen;ix<all.length;ix++){const e=all[ix];if(e.phase==='Heartbeat')continue;if(['Query started','Query'].includes(e.phase)){for(const id of e.detail?.asset_ids||[]){if(!graph.nodes.some(n=>n.asset_id===id)&&graph.objects?.[id])graph.nodes.push({...graph.objects[id]});}}if(e.phase==='Path'&&e.graph)graph=e.graph;if(e.phase==='Pick target')targetFound=true;if(e.phase==='Understand'&&e.value?.reported_figure?.value!=null)reported=Number(e.value.reported_figure.value);if(e.phase==='Query'){
 const d=view?.queries?.find(q=>q.id===e.evidence_id)||{id:e.evidence_id,layer:e.layer_name||graph.layers?.[e.layer]||e.layer,object:e.object,text:e.query,rows:e.value,duration_seconds:e.duration_seconds,error_class:e.error_class,asset_ids:e.detail?.asset_ids||[],status:e.detail?.status,read_only:true,kind:/EVALUATE|DEFINE/i.test(e.query||'')?'DAX':'SQL'};
 if(!queries.some(q=>q.id===d.id))queries.push(Array.isArray(e.value)?{...d,result:{rows:e.value}}:d);
 }
 const text=sentence(e),line=el('div','step '+(/Planning|retry/i.test(e.phase)?'think':e.phase==='Finding'?'hit':''));line.append(el('span','dot'));const content=el('div');content.append(el('span','tm',stamp(e.at)),document.createTextNode(text));const d=e.definition||(e.phase==='Query started'?{kind:/EVALUATE|DEFINE/i.test(e.query||'')?'DAX':'SQL',text:e.query,object:(e.detail?.asset_ids||[]).map(id=>graph.objects?.[id]?.label).filter(Boolean).join(' / ')||e.object,read_only:true}:view?.queries?.find(q=>q.id===e.evidence_id)||(e.phase==='Query'?queries.at(-1):null));if(d)content.append(tag(d));if(e.phase==='Pick target'&&view?.target_definitions?.length)content.append(tag({kind:'definition',parts:view.target_definitions}));line.append(content);$('live')?.remove();$('posts').append(line);current=['Query','Planning finished','Definition','Finding','Checks'].includes(e.phase)?'the next recorded action':text;actionAt=Date.now();
 }seen=all.length;draw();if(activeCase?.status==='RUNNING'||activeCase?.mode==='REPLAY'&&!lastResult){live();scroll();}}
function raw(){const b=new Blob([JSON.stringify(lastResult,null,2)],{type:'application/json'}),u=URL.createObjectURL(b);window.open(u,'_blank','noopener');setTimeout(()=>URL.revokeObjectURL(u),60000);}
function finish(result,state){lastResult=result;view=result.display||view;queries=(view?.queries||result.evidence||queries).map(q=>{const full=(result.evidence||[]).find(x=>x.id===q.id);return full?.result?{...q,result:full.result}:q;});if(view?.graph)graph=view.graph;targetFound=targetFound||!!graph.nodes?.length;draw();$('live')?.remove();clearInterval(timer);$('answer-current').hidden=true;$('progress').hidden=true;
 const s=sections(result),verdict=clean(result.verdict||'Unresolved');$('statustx').textContent=state.status==='INTERRUPTED'?'Interrupted':verdict;$('status').className='badge '+(verdict==='Deviation'?'b-dev':'b-neutral');$('status').querySelector('i').hidden=true;$('assignee').textContent=s.routing?'Routed to '+routing(s.routing):'';
 const defs=view?.definitions||[];$('answer-proof').textContent='Backed by '+plural(queries.length,'read-only query')+' and '+plural(defs.length,'definition');const answer=$('answer');const trail=$('number-trail');trail.parentElement!==answer||answer.parentElement.append(trail);answer.replaceChildren();answer.className='answer';const answerText=answerContent(result),lead=answerText.lead;if(lead.length)answer.append(el('h2','lead',lead.slice(0,2).join(' ')));if(lead.length>2)answer.append(el('p','',lead.slice(2,4).join(' ')));
 const comparison=comparisonSummary(graph,queries,reported),vs=values(queries,reported),a=comparison.source?.value,b=comparison.model?.value;if(comparison.comparable){const calc=el('div','calc');for(const [label,n]of [['Reported',b],['Compared',a],['Gap',b-a]]){const c=el('div');c.append(el('span','',label),el('b','',fmt(n)));calc.append(c);}answer.append(calc);const first=ROLES.find(r=>vs[r]&&vs[r].value!==a);$('lede').textContent=first?first+' shows '+fmt(vs[first].value)+'; source shows '+fmt(a)+'.':'Checked totals match the source.';}
 if(comparison.model&& !comparison.comparable){const c=el('div','scope-results');c.append(el('p','',diaScopeLabel(comparison.model.query,view?.ticket_scope)+': '+(b===null?'BLANK':fmt(b))+'.'));if(comparison.source)c.append(el('p','','Separate source lookup: '+fmt(a)+'. No numeric gap is shown for different or unestablished scopes.'));answer.append(c);}answer.append($('number-trail'));drawTrail();
 if(s.routing)answer.append(el('p','','Next step: '+routing(s.routing)));const limits=answerText.limits;if(limits.length){const dl=el('dl','kv2');dl.append(el('dt','','Not confirmed'),el('dd','',limits.slice(0,2).join(' ')));answer.append(dl);}
 const dev=el('div','devb');dev.id='developers';const add=(heading,text)=>{if(text){dev.append(el('h5','',heading),el('p','',prose(text)));}};dev.append(el('h5','','Path traced'));for(const n of nodeStates(graph,queries,null,reported))dev.append(el('p','',technical(n.layer+' Â· '+(n.full_name||n.label))+(n.value!=null?': '+fmt(n.value):'')));
 for(const d of view?.target_definitions||[])dev.append(details(d));if(defs.length){dev.append(el('h5','','Cause in the code'));defs.forEach(d=>dev.append(details(d)));}add('How the number is calculated',s.calculation);if(comparison.comparable)add('Proof',fmt(b)+' âˆ’ '+fmt(a)+' = '+fmt(b-a));add('Not established',answerText.allLimits.join(' '));for(const q of view?.technical?.qualifications||[])add('Qualification',q);
 const cost=result.conversation_cost_microdollars??result.cost?.charged_microdollars;add('Run',[$('reference').textContent,view?.image_tag||health.image_tag,state.started_at?new Date(state.started_at).toISOString():null,result.wall_seconds!=null?fmt(result.wall_seconds)+' s':null,plural(queries.length,'query'),plural(defs.length,'definition'),'0 writes',result.model_calls!=null?plural(result.model_calls,'AI call'):null,cost!=null?'$'+(cost/1e6).toFixed(4):null].filter(Boolean).join(' Â· '));
 const copy=el('button','btn copy','Copy handoff');copy.onclick=async()=>{await navigator.clipboard.writeText(dev.innerText+'\n\n## Queries run\n\n'+queries.map(q=>q.text||'').join('\n\n'));copy.textContent='Copied handoff';};const rawButton=el('button','btn','View raw result');rawButton.onclick=raw;dev.append(copy,rawButton);$('developer-content').replaceChildren(dev);
 $('evidence').replaceChildren();for(const q of [...queries,...defs]){const tr=el('tr'),check=el('td'),detail=el('details'),sum=el('summary','','View '+(q.kind||'definition'));detail.append(sum,details(q));check.append(detail);const rows=q.result?.rows||q.rows||[],value=metric(q,reported);let summary=q.error_class?prose(q.error_class):value?fmt(value.value):rows.length?rows.slice(0,2).map(r=>Object.entries(r).map(([k,v])=>technical(k)+' = '+technical(v)).join(', ')).join('; '):q.row_count!=null?plural(q.row_count,'row'):'';tr.append(el('td','',clean(q.layer||q.kind)),el('td','',technical(q.object||q.purpose||q.kind)),check,el('td','n'+(value&&a!=null&&value.value!==a?' bad':''),summary));$('evidence').append(tr);}$('evidence-count').textContent='('+queries.length+')';if(verdict==='Unresolved'||/business/i.test(s.routing))tab('developer-panel');props();saveCase(state);}
async function api(path,body){const response=await fetch(path,{method:body?'POST':'GET',headers:body?{'Content-Type':'application/json','X-DIA-Demo':'1'}:{},body:body?JSON.stringify(body):undefined});const value=await response.json();if(!response.ok){const error=Error(value.error==='DEMO_RUN_ACTIVE_OR_UNCERTAIN_RECONCILE_FIRST'?'Submission is blocked by an earlier launch. Open the investigation linked in the status banner: running investigations have a Stop run button; failed launches need reconciliation.':value.error==='RUNNER_PLATFORM_COST_OBSERVATION_STALE'?'The Azure cost check needs refreshing before a run can start. No investigation was launched.':value.error||'Request failed');error.status=response.status;throw error;}return value;}
function ask(state){
 $('live')?.remove();$('statustx').textContent='Waiting for your answer';$('status').className='badge b-wait';$('status').querySelector('i').hidden=true;$('current-action').textContent='Waiting for your answer';$('answer-current').querySelector('i').hidden=true;tab('activity-panel');props();
 const q=state.question,old=$('ask');if(old?.dataset.question===q.id)return;if(old)old.closest('.post')?.remove();
 const box=post('DIA',q.text),ask=el('div','ask');ask.id='ask';ask.dataset.question=q.id;
 const form=el('form'),answers={},error=el('p','error'),sending=el('p','');error.setAttribute('role','alert');sending.setAttribute('role','status');let busy=false;
 const send=async(text)=>{
  if(busy)return;busy=true;error.textContent='';sending.textContent='Sending your answer...';
  form.querySelectorAll('button,input').forEach(n=>n.disabled=true);
  try{await reply(state,{...answers},text);}
  catch(e){error.textContent=clean(e.message);sending.textContent='';busy=false;form.querySelectorAll('button,input').forEach(n=>n.disabled=false);}
 };
 for(const field of q.fields||[]){const options=el('div','choice-list');options.setAttribute('role','radiogroup');options.setAttribute('aria-label',clean(field.label||field.field));if(field.choices.length>8){const search=el('input');search.type='search';search.placeholder='Search '+field.field+' options';search.setAttribute('aria-label',search.placeholder);const count=el('p','','');search.oninput=()=>{let shown=0;for(const button of options.querySelectorAll('button')){button.hidden=!button.textContent.toLocaleLowerCase().includes(search.value.toLocaleLowerCase());if(!button.hidden)shown++;}count.textContent=shown+' of '+field.choices.length+' options';};form.append(search,count);}for(const c of field.choices){
  const btn=el('button','opt',choiceName(c.name)+(c.detail?' â€” '+clean(c.detail):''));btn.type='button';btn.setAttribute('aria-pressed','false');btn.setAttribute('role','radio');btn.setAttribute('aria-checked','false');
  btn.onclick=()=>{if(busy)return;answers[field.field]=c.id;options.querySelectorAll('button').forEach(n=>{n.setAttribute('aria-pressed',String(n===btn));n.setAttribute('aria-checked',String(n===btn));});sending.textContent='Selected. Click Send answer to continue.';};options.append(btn);
 }options.onkeydown=e=>{if(!['ArrowDown','ArrowUp','ArrowLeft','ArrowRight'].includes(e.key))return;e.preventDefault();const choices=[...options.querySelectorAll('button')].filter(b=>!b.hidden);if(!choices.length)return;const i=choices.indexOf(document.activeElement),next=choices[(i+(['ArrowDown','ArrowRight'].includes(e.key)?1:-1)+choices.length)%choices.length];next.focus();next.click();};form.append(options);}
 const inputLabel=el('label','','Or explain in your own words');inputLabel.htmlFor='reply-text';form.append(inputLabel);const input=el('input');input.id='reply-text';input.placeholder='Something else? Type your answer';input.setAttribute('aria-label','Your answer');form.append(input);
 const submit=el('button','','Send answer');submit.type='submit';form.append(submit);form.onsubmit=e=>{e.preventDefault();if(!input.value.trim()&&!(q.fields||[]).every(f=>answers[f.field])){error.textContent='Choose an option or type your answer first.';return;}void send(input.value);};ask.append(form,sending,error);box.append(ask);scroll();
}
async function reply(source,answers,text){
 // Bind the POST to the question the user actually saw, never to mutable polling state.
 const q=source.question,path='/v1/investigations/'+source.case_id;stopPolling();const generation=pollGeneration;
 let response;try{response=await api(source.reply_url,{question_id:q.id,answers,text});}
 catch(e){if(generation===pollGeneration)void follow(path);throw e;}
 if(generation!==pollGeneration)return;
 $('ask')?.remove();post(health.principal||'You',text||'Selected '+Object.values(answers).map(id=>q.fields.flatMap(f=>f.choices).find(c=>c.id===id)?.name).filter(Boolean).join(', '));
 actionAt=Date.now();current='Continuing the investigation';remember(response.status_url);void follow(response.status_url);
}
async function follow(path){
 stopPolling();const generation=pollGeneration;remember(path);timer=setInterval(live,1000);
 while(generation===pollGeneration){
  let s;try{s=await api(path);}catch(e){if(generation!==pollGeneration)return;if(!$('poll-error')){const message=post('DIA',e.status===404||e.status===403?'This saved investigation is not available in this session.':'Could not refresh the investigation status. Retrying; the run has not been submitted again.');message.id='poll-error';}if(e.status===404||e.status===403){clearInterval(timer);timer=null;$('live')?.remove();return;}current='the investigation status';live();await new Promise(r=>setTimeout(r,2000));continue;}
  if(generation!==pollGeneration)return;$('poll-error')?.closest('.post')?.remove();activeCase=s;inspectorLink(s.case_id);updateStop(s);saveCase(s);$('crumb-current').textContent='/ '+$('reference').textContent;$('case-meta').textContent=(s.ticket?.estate_id?' Â· '+clean(s.ticket.estate_id):'')+(s.started_at?' Â· opened '+new Date(s.started_at).toLocaleString():'');
  if(['RUNNING','RESUMING','STOPPING'].includes(s.status)){$('statustx').textContent=s.status==='STOPPING'?'Stopping - awaiting confirmation':'Investigating';$('status').className='badge b-run';$('status').querySelector('i').hidden=false;$('answer-current').hidden=false;$('answer-current').querySelector('i').hidden=false;if(!timer)timer=setInterval(live,1000);}
  if(s.ticket){$('title').textContent=caseTitles[s.case_id]||sentences(s.ticket.text,1)||clean(s.ticket.text);if(!$('posts').children.length){const history=s.conversation?.length?s.conversation:[{role:'user',text:s.ticket.text}];for(const message of history.filter(m=>!(s.status==='CLARIFYING'&&m.role!=='user'&&m.text===s.question?.text)))post(message.role==='user'?(health.principal||'You'):'DIA',message.text);}}
  $('mode-badge').textContent=s.mode==='REPLAY'?'Replay':'Live';
  if(s.mode==='REPLAY'){const all=s.progress||[];view=s.display||view;for(let n=1;n<=all.length;n++){if(generation!==pollGeneration)return;showEvents(all.slice(0,n),view);await new Promise(r=>setTimeout(r,160));}}
  else showEvents(s.progress||[],s.display);
  if(generation!==pollGeneration)return;
  if(s.status==='CLARIFYING'){ask(s);clearInterval(timer);timer=null;await new Promise(r=>setTimeout(r,2000));continue;}
  $('ask')?.closest('.post')?.remove();
  if(!['RUNNING','RESUMING','STOPPING'].includes(s.status)){clearInterval(timer);timer=null;const result=await api(s.result_url);if(generation!==pollGeneration)return;finish(result,s);return;}
  await new Promise(r=>setTimeout(r,1000));
 }
}
function reset(){actionAt=Date.now();current='Working?';tab('activity-panel');$('answer').parentElement.append($('number-trail'));$('number-trail').replaceChildren();$('number-trail').hidden=true;$('lineage-drawer').hidden=true;$('answer').replaceChildren();$('developer-content').replaceChildren();$('answer-proof').textContent='';$('answer-current').hidden=false;$('progress').hidden=false;$('status').querySelector('i').hidden=false;following=true;$('latest').hidden=true;$('progress').replaceChildren();stopPolling();activeCase=null;lastResult=null;view=null;events=[];seen=0;queries=[];targetFound=false;graph={nodes:[],edges:[]};reported=null;$('posts').replaceChildren();$('graph').hidden=true;$('evidence-section').hidden=true;$('lede').textContent='The path appears once DIA finds the report visual behind your number.';}
let exampleIndex=0,attachment=null;const caseTitles=JSON.parse(localStorage.getItem('dia.case-titles')||'{}');
function saveCase(s){if(!s.case_id)return;let saved=JSON.parse(localStorage.getItem('dia.case-list')||'{}');saved[s.case_id]={id:s.case_id,title:caseTitles[s.case_id]||sentences(s.ticket?.text,1),status:s.status,verdict:lastResult?.verdict,requester:s.ticket?.requester,opened:s.started_at,duration:s.elapsed_seconds};localStorage.setItem('dia.case-list',JSON.stringify(Object.fromEntries(Object.entries(saved).slice(-100))));}
let blockingRun=null,runStatusKnown=false;
function updateStop(s){
 const bar=$('run-actions');bar.hidden=!s?.case_id||$('caseview').hidden;if(bar.hidden)return;
 const live=s.mode==='LIVE',active=['RUNNING','RESUMING','CLARIFYING'].includes(s.status),pending=s.status==='STOPPING',held=blockingRun?.case_id===s.case_id;
 $('stop-run').hidden=false;$('stop-run').disabled=!live||pending||(!active&&!held);$('stop-run').textContent=pending?'Stopping...':'Stop investigation';
 $('retry-run').disabled=active||pending||!runStatusKnown||!!blockingRun;
 $('run-action-help').textContent=pending?'Stop requested. Waiting for Azure to confirm; do not retry yet.':active?'This investigation is active. Stop ends its worker; Check status refreshes this page.':held?'Tracking needs attention. Check status to reconnect, or Stop investigation to stop its recorded worker. Retry stays disabled until it ends.':!runStatusKnown?'Checking whether another worker is active...':'Retry opens this question for review. Submit starts a new run and can incur AI cost; this result stays saved.';
}
async function stopCase(id){
 if(!id||!confirm('Stop this investigation? Saved evidence and incurred costs will be kept.'))return;
 $('stop-run').disabled=true;
 try{await api('/v1/investigations/'+id+'/stop',{confirm:true});await openCase('/v1/investigations/'+id);}
 catch(error){$('run-action-help').textContent='Stop is not confirmed. Click Check status before trying anything else.';}
 await refreshRunStatus();
}
$('stop-run').onclick=()=>stopCase(activeCase?.case_id);
$('check-run').onclick=async()=>{const id=activeCase?.case_id;if(!id)return;$('check-run').disabled=true;try{await openCase('/v1/investigations/'+id);await refreshRunStatus();}finally{$('check-run').disabled=false;}};
$('retry-run').onclick=async()=>{
 const previous=activeCase;if(!previous?.ticket)return;await refreshRunStatus();
 if(!runStatusKnown||blockingRun||['RUNNING','RESUMING','CLARIFYING','STOPPING'].includes(previous.status)){updateStop(previous);return;}
 const ticket=previous.ticket;$('newbtn').click();$('text').value=ticket.text;$('ticket-estate').value=ticket.estate_id;
 const example=tickets.find(t=>t.request.text===ticket.text&&t.request.estate_id===ticket.estate_id);
 attachment=example?.request.screenshot||null;$('attachment-name').textContent=attachment?'Saved example screenshot':'';
 $('error').textContent='Review this retry, reattach any screenshot if needed, then Submit. Nothing has started yet.';$('text').focus();
};
let historyLoad=0,searchDelay=null;
const historyStatus=s=>({STOPPING:'Stopping - awaiting confirmation',RUNNING:'Running',RESUMING:'Resuming',CLARIFYING:'Waiting for your answer',COMPLETED:'Completed',FAILED:'Failed',INTERRUPTED:'Stopped',CANCELLED:'Cancelled'})[s]||s||'Unknown';
async function refreshRunStatus(){
 if(!health.history_shared)return;
 try{const state=await api('/v1/run-status'),b=state.blocking,banner=$('run-status-banner');blockingRun=b;runStatusKnown=true;updateStop(activeCase);banner.replaceChildren();banner.hidden=!b;if(!b)return;
 const label=b.state==='STOPPING'?'Stopping investigation - awaiting Azure confirmation':b.state==='RUNNING'?'Investigation running':b.state==='WAITING'?'Investigation waiting for your answer':'A previous run needs attention before another can start';
 banner.append(el('strong','',label));
 if(b.case_id&&/^[0-9a-f]{32}$/.test(b.case_id)){const link=el('button','btn sub','Open DIA-'+b.case_id.slice(0,8));link.onclick=()=>openCase('/v1/investigations/'+b.case_id);banner.append(link);const check=el('button','btn sub','Check status');check.onclick=async()=>{await openCase('/v1/investigations/'+b.case_id);await refreshRunStatus();};banner.append(check);if(b.state!=='STOPPING'){const stop=el('button','btn danger','Stop investigation');stop.onclick=()=>stopCase(b.case_id);banner.append(stop);}}
 if(b.state==='RECONCILIATION_REQUIRED')banner.append(el('span','','Its admission is still held; this does not mean the worker is running.'));
 }catch{runStatusKnown=false;updateStop(activeCase);const banner=$('run-status-banner');banner.hidden=false;banner.textContent='Run status is temporarily unavailable. Refresh before submitting another investigation.';}
}
async function listCases(){const load=++historyLoad;stopPolling();$('composeview').hidden=true;$('caseview').hidden=true;$('estate-list').hidden=true;$('case-list').hidden=false;history.replaceState(null,'','#list');$('history-count').textContent='Loading investigations?';
 let rows=Object.values(JSON.parse(localStorage.getItem('dia.case-list')||'{}'));
 if(health.history_shared){$('history-caption').textContent='Newest start time first. Status and verdict are separate. Reopening never runs a ticket again.';$('history-filters').hidden=false;const params=new URLSearchParams();for(const [key,id] of [['search','history-search'],['status','history-status'],['verdict','history-verdict'],['estate','history-estate'],['requester','history-requester']])if($(id).value.trim())params.set(key,$(id).value.trim());
 try{const answer=await api('/v1/investigations'+(params.size?'?'+params:''));if(load!==historyLoad||$('case-list').hidden)return;rows=answer.investigations.map(r=>({id:r.id,title:r.title,status:r.status,verdict:r.verdict,requester:r.requester_name,opened:r.started_at,duration:r.duration_seconds,estate:r.estate}));for(const [field,id] of [['verdict','history-verdict'],['estate','history-estate'],['requester','history-requester']])for(const value of new Set(rows.map(r=>r[field]).filter(Boolean)))if(![...$(id).options].some(o=>o.value===value))$(id).append(new Option(value,value));
 }catch{$('history-count').textContent='Could not load investigations. Try again; nothing was rerun.';return;}}
 rows.sort((a,b)=>(Date.parse(b.opened)||0)-(Date.parse(a.opened)||0)||b.id.localeCompare(a.id));$('case-rows').replaceChildren();
 for(const c of rows){const row=el('tr'),id=el('td'),button=el('button','btn sub','DIA-'+c.id.slice(0,8));button.onclick=()=>openCase('/v1/investigations/'+c.id);const copy=el('button','btn sub','Copy link');copy.onclick=async()=>{const link=new URL(location.pathname,location.origin);link.searchParams.set('investigation',c.id);try{await navigator.clipboard.writeText(link.href);copy.textContent='Copied';}catch{copy.textContent='Copy unavailable';}};id.append(button,copy);
 const status=el('td'),badge=el('span','history-status '+(['RUNNING','RESUMING'].includes(c.status)?'is-running':c.status==='CLARIFYING'?'is-waiting':c.status==='FAILED'?'is-failed':''),historyStatus(c.status));status.append(badge);
 row.append(id,el('td','',prose(c.title)),status,el('td','',prose(c.verdict||'?')),el('td','',health.estates?.find(e=>e.id===c.estate)?.name||c.estate||'?'),el('td','',prose(c.requester)),el('td','',c.opened?new Date(c.opened).toLocaleString():'Not recorded'),el('td','',c.duration!=null?fmt(c.duration)+' s':'?'));$('case-rows').append(row);}
 $('history-count').textContent=rows.length?rows.length+' investigation'+(rows.length===1?'':'s')+' shown (latest 100 maximum).':'No investigations match these filters.';void refreshRunStatus();
}
$('history-apply').onclick=()=>listCases();$('history-search').oninput=()=>{clearTimeout(searchDelay);searchDelay=setTimeout(()=>listCases(),350);};$('history-search').onkeydown=e=>{if(e.key==='Enter'){clearTimeout(searchDelay);listCases();}};
for(const id of ['history-status','history-verdict','history-estate','history-requester'])$(id).onchange=()=>listCases();
$('history-clear').onclick=()=>{for(const id of ['history-search','history-status','history-verdict','history-estate','history-requester'])$(id).value='';listCases();};
setInterval(()=>{if(document.hidden)return;void refreshRunStatus();if(!$('case-list').hidden&&!$('history-filters').contains(document.activeElement))void listCases();},15000);

async function attach(file){if(!file)return;attachment=null;if(!['image/png','image/jpeg'].includes(file.type)||file.size>700000){$('error').textContent='Choose a PNG or JPEG smaller than 700 KB.';return;}attachment=await new Promise((ok,no)=>{const r=new FileReader();r.onload=()=>ok(r.result.split(',')[1]);r.onerror=no;r.readAsDataURL(file);});$('attachment-name').textContent=file.name;}
$('screenshot').onchange=e=>attach(e.target.files[0]);$('dropzone').ondragover=e=>e.preventDefault();$('dropzone').ondrop=e=>{e.preventDefault();void attach(e.dataTransfer.files[0]);};
$('close-detail').onclick=()=>$('detail').close();$('newbtn').onclick=()=>{clearReportChoice();$('error').textContent='';stopPolling();$('summary').value='';$('ticket-estate').value='';attachment=null;$('attachment-name').textContent='';$('case-list').hidden=true;$('text').value='';$('caseview').hidden=true;$('composeview').hidden=false;$('estate-list').hidden=true;history.replaceState(null,'','#new');};$('nav-investigations').onclick=e=>{e.preventDefault();listCases();};$('nav-estates').onclick=e=>{e.preventDefault();stopPolling();history.replaceState(null,'','#estates');$('estate-list').hidden=false;$('caseview').hidden=true;$('composeview').hidden=true;$('estate-list').replaceChildren(el('h1','','Estates'));for(const estate of health.estates||[])$('estate-list').append(el('p','',estate.name||estate.id));};$('examples').onclick=()=>{if(!tickets.length)return;const t=tickets[exampleIndex++%tickets.length];$('text').value=t.request.text;};
$('ticket-form').onsubmit=async e=>{
 e.preventDefault();const submission=++submitGeneration;$('submit').disabled=true;
 try{
  const text=$('text').value,routing=DiaEstateRouting.resolve(text,tickets,health.estates||[],$('ticket-estate').value);
  if(!routing.estate){$('ticket-estate').focus();throw Error('Which estate is this question about? Choose an estate above before submitting.');}
  reset();const navigation=pollGeneration;
  const estate=routing.estate,body={text,estate_id:estate,requester:health.principal||'Unknown user',mode:location.hash==='#replay'?'replay':'live'};
  if(body.mode==='replay'){const saved=tickets.find(t=>t.saved_run_id===$('saved-run-choice')?.value);if(!saved)throw Error('Select a saved run to replay.');Object.assign(body,saved.request,{mode:'replay',saved_run_id:saved.saved_run_id,requester:health.principal||'Unknown user'});}
  if(attachment)body.screenshot=attachment;const r=await api('/v1/investigations',body);if($('summary').value.trim()){caseTitles[r.case_id]=$('summary').value.trim();localStorage.setItem('dia.case-titles',JSON.stringify(caseTitles));}
  if(submission!==submitGeneration)return;remember(r.status_url);
  if(navigation!==pollGeneration)return;
  showCase();$('reference').textContent='DIA-'+r.case_id.slice(0,8);$('raised').textContent='Raised by '+(health.principal||'You');history.replaceState(null,'','#'+r.case_id);$('submit').disabled=false;await follow(r.status_url);
 }catch(e){if(submission===submitGeneration){$('error').textContent=clean(e.message);void refreshRunStatus();}}
 finally{if(submission===submitGeneration)$('submit').disabled=false;}
};
(async()=>{const linked=new URLSearchParams(location.search).get('investigation');if(/^[0-9a-f]{32}$/.test(linked||''))history.replaceState(null,'',location.pathname+'#'+linked);health=await api('/v1/session');void refreshRunStatus();for(const estate of health.estates||[])$('ticket-estate').append(new Option(estate.name||estate.id,estate.id));tickets=await api('/tickets.json');if(location.hash==='#replay'){const label=el('label','','Saved run ? Replay');const select=el('select','input');select.id='saved-run-choice';select.append(new Option('Select a saved run',''));for(const t of tickets.filter(t=>t.saved_run_id))select.append(new Option(t.label||t.id,t.saved_run_id));select.onchange=()=>{const t=tickets.find(t=>t.saved_run_id===select.value);if(t){$('text').value=t.request.text;$('ticket-estate').value=t.request.estate_id;}};label.append(select);$('text').closest('.field').before(label);}$('initials').textContent=health.initials||'';$('caller').textContent=health.principal?'Requested by '+health.principal:'';$('mode-note').textContent=location.hash==='#replay'?'Replay Â· saved evidence Â· no live queries':'';for(const t of tickets){const button=el('button','',clean(t.label||t.id));button.type='button';button.dataset.ticket=t.id;button.onclick=()=>{$('text').value=t.request.text;$('templates').hidden=true;};$('templates').append(button);}if(location.hash==='#list'){listCases();}else if(/^#[0-9a-f]{32}$/.test(location.hash)){const id=location.hash.slice(1);$('composeview').hidden=true;$('caseview').hidden=false;$('reference').textContent='DIA-'+id.slice(0,8);await openCase('/v1/investigations/'+id);}else if(location.hash==='#estates'){$('nav-estates').click();}else if(!['#new','#replay'].includes(location.hash)&&retainedPath()){await openCase(retainedPath());}})().catch(e=>{{$('error').textContent=clean(e.message);void refreshRunStatus();}});
})();
