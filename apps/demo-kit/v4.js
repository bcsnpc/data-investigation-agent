'use strict';
(function(){
const ROLES=['Source app','Bronze','Silver','Build step','Gold','Model','Report'];
const fmt=n=>Number(n).toLocaleString('en-US',{maximumFractionDigits:4});
const clean=s=>String(s??'').replace(/\b(?:native|query|case-evidence):[^\s,;()]+/gi,'').replace(/\b[0-9a-f]{8}-[0-9a-f-]{27,}\b|\b(?=[0-9a-f]*[a-f])[0-9a-f]{9,}\b/gi,'').replace(/[_ ](?=[0-9a-f]{6,8}\b)(?=[0-9a-f]*[a-f])[0-9a-f]{6,8}\b/gi,'').replace(/[{}]/g,'').replace(/\b([a-z]+)_([a-z_]+)\b/gi,(_,a,b)=>a+' '+b.replaceAll('_',' ')).replace(/\s+/g,' ').trim();
const choiceName=s=>String(s??'').replace(/\b[0-9a-f]{8}-[0-9a-f-]{27,}\b|\b(?=[0-9a-f]*[a-f])[0-9a-f]{9,}\b/gi,'').replace(/[{}]/g,'').trim();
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
function sentence(e){if(e.sentence)return clean(e.sentence);const p=e.phase;
 if(p==='Query')return e.error_class?'The read failed ('+clean(e.error_class)+').':'Finished a read-only check.';
 const templates={'Ticket':'Read the submitted question.','Understand':'Read the question and supplied comparison.','Pick target':'Found the target visual and its recorded scope.','Path':'Loaded the declared upstream path.','Query started':'Started a read-only check.','Planning started':'Working out the next check.','Planning finished':'Finished planning the next check.','Definition':'Read the recorded definition.','Checks':'Recorded the proof check.','Verdict':'Prepared the answer from the checked evidence.','Heartbeat':'The runner is still working.','Question':'Waiting for your answer.','Assumption':clean(e.value)};
 if(templates[p])return templates[p];console.info('DIA untemplated event',p);return 'Working…';}
function sections(result){const exact=result.display?.conclusion; if(exact&&typeof exact==='object')return {lead:exact.direct_answer||'',calculation:exact.calculation_explanation||'',limits:(exact.undecided||[]).join(' '),routing:exact.routing||'',technical:result.display?.technical||''}; const raw=result.explanation||result.display?.business||'',head=raw.split(/\nVerdict class:/i)[0];const take=(start,end)=>{const m=raw.match(start);return m?raw.slice(m.index+m[0].length).split(end)[0].trim():'';};return {lead:head,calculation:take(/How it is calculated:\s*/i,/Could not decide:|Routing:/i),limits:take(/Could not decide:\s*/i,/Routing:/i),routing:take(/Routing:\s*/i,/\n/),technical:result.display?.technical||(typeof result.handoff==='string'?result.handoff:'')};}
function nodeStates(graph,qs,active,reported){const vs=values(qs,reported),source=vs['Source app']?.value;return (graph?.nodes||[]).map(n=>{const reads=qs.filter(q=>q.asset_ids?.includes(n.asset_id));const exact=reads.map(q=>({q,m:metric(q,reported)})).find(x=>x.m&&x.m.rank>=1);let state='unchecked',value=null,reason='not checked yet';if(exact){value=exact.m.value;state=source==null?'checked':value===source?'matches':'changed';reason=source==null?'value read':state==='matches'?'matches the source':'differs from source';}else if(reads.length){state='checked';reason='read completed';}if(active&&active.asset_ids?.includes(n.asset_id)){state='checking';reason='being checked';}return {...n,state,value,reason};});}
const Export={clean,fmt,metric,values,sentence,sections,nodeStates};globalThis.DiaV4=Export;if(typeof module!=='undefined')module.exports=Export;if(typeof document==='undefined')return;
const $=id=>document.getElementById(id),el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n;};
let tickets=[],health={},selected=null,activeCase=null,lastResult=null,view=null,events=[],timer=null,actionAt=Date.now(),current='Working…',seen=0,reported=null,graph={nodes:[],edges:[]},queries=[],targetFound=false,pollGeneration=0,lastCasePath=null,submitGeneration=0;
const RUN_KEY='dia.demo.last-investigation';
function stopPolling(){pollGeneration++;clearInterval(timer);timer=null;}
function remember(path){lastCasePath=path;try{localStorage.setItem(RUN_KEY,path);}catch(_){}}
function retainedPath(){try{return lastCasePath||localStorage.getItem(RUN_KEY);}catch(_){return lastCasePath;}}
function showCase(){ $('composeview').hidden=true;$('estate-list').hidden=true;$('caseview').hidden=false; }
function openCase(path){if(!/^\/v1\/investigations\/[0-9a-f]{32}$/.test(path||''))return;const id=path.split('/').pop();if(activeCase?.case_id!==id||lastResult)reset();showCase();$('reference').textContent='DIA-'+id.slice(0,8);remember(path);history.replaceState(null,'','#'+id);return follow(path);}
const stamp=at=>at?new Date(at).toLocaleTimeString('en-US',{hour12:false}):'';
const post=(name,text,cls='')=>{const p=el('div','post '+cls),av=el('div','av '+(name==='DIA'?'d':'u'),name==='DIA'?'DIA':health.initials||'');const content=el('div');content.append(el('div','who',name),el('p','',clean(text)));p.append(av,content);$('posts').append(p);return content;};
let following=true;
window.addEventListener('wheel',e=>{if(e.deltaY<0)following=false;},{passive:true});
window.addEventListener('keydown',e=>{if(['PageUp','Home','ArrowUp'].includes(e.key)&&!['INPUT','TEXTAREA'].includes(e.target.tagName))following=false;});
window.addEventListener('scroll',()=>{if(document.documentElement.scrollHeight-innerHeight-scrollY<160)following=true;},{passive:true});
function scroll(){if(following){$('posts').lastElementChild?.scrollIntoView({block:'end',behavior:'auto'});$('latest').hidden=true;}else $('latest').hidden=false;}
$('latest').onclick=()=>{following=true;scroll();};
function live(){if(activeCase?.status==='CLARIFYING'||lastResult)return;let node=$('live');if(!node){node=el('div','live');node.id='live';node.append(el('span','spin'));const text=el('div');text.append(el('span','',''),el('small'));node.append(text);$('posts').append(node);}const age=Math.floor((Date.now()-actionAt)/1000);node.children[1].children[0].textContent=age>=60?'Still working: waiting for '+current:current;node.querySelector('small').textContent='for '+age+'s · still working';}
function details(d){const out=el('div');if(d.object)out.append(el('h3','',clean(d.object)));const meta=[d.kind,d.duration_seconds!=null?fmt(d.duration_seconds)+' s':null,d.read_only?'read-only':null].filter(Boolean).join(' · ');out.append(el('p','',meta));if(d.text){const pre=el('pre');pre.textContent=d.text;out.append(pre);}if(d.error_class)out.append(el('p','error',clean(d.error_class)+(d.error?' — '+clean(d.error):'')));if(d.next)out.append(el('p','',clean(d.next)));if(Array.isArray(d.rows)&&d.rows.length){const table=el('table'),keys=Object.keys(d.rows[0]||{}),tr=el('tr');keys.forEach(k=>tr.append(el('th','',clean(k))));table.append(tr);for(const row of d.rows.slice(0,5)){const tr=el('tr');keys.forEach(k=>tr.append(el('td','',typeof row[k]==='number'?fmt(row[k]):clean(row[k]))));table.append(tr);}out.append(table);}if(d.row_count!=null)out.append(el('p','',fmt(d.row_count)+' result rows (up to 5 shown)'));return out;}
function openDetail(d){$('detail-body').replaceChildren(...(d.parts||[d]).map(details));$('detail').showModal();}
function tag(d){const b=el('button','tag',d.kind||'definition');b.type='button';b.onclick=()=>openDetail(d);return b;}
function progress(){
 const labels=['Understand','Find the visual','Trace layers','Check proof','Answer'];
 const phase=events.at(-1)?.phase;
 let index=lastResult?4:events.some(e=>e.phase==='Checks')?3:queries.length||events.some(e=>e.phase==='Query started')?2:targetFound?1:0;
 const host=$('progress');host.replaceChildren();labels.forEach((label,i)=>{const item=el('span','phase '+(i<index?'complete':i===index?'current':''),label);if(i===index)item.setAttribute('aria-current','step');host.append(item);});
 host.setAttribute('aria-label',activeCase?.status==='CLARIFYING'?'Waiting for your answer':'Investigation progress');
}
function draw(){progress();
 if(!targetFound)return;$('graph').hidden=false;
 const pending=[...events].reverse().find(e=>e.phase==='Query started'&&!queries.some(q=>q.id===e.evidence_id));
 const ns=nodeStates(graph,queries,pending?.detail,reported),vs=values(queries,reported),source=vs['Source app']?.value;
 const groups=new Map();for(const n of ns){const key=n.layer||'Other recorded object';if(!groups.has(key))groups.set(key,[]);groups.get(key).push(n);}
 const order=[...groups.keys()].sort((a,b)=>Math.min(...a.split('/').map(x=>ROLES.indexOf(x.trim())<0?99:ROLES.indexOf(x.trim())))-Math.min(...b.split('/').map(x=>ROLES.indexOf(x.trim())<0?99:ROLES.indexOf(x.trim()))));
 $('graph').replaceChildren();const boxes=new Map();
 for(const name of order){const members=groups.get(name),box=el('div','gnode');box.dataset.layer=name;
  const recreated=name==='Report'&&members.some(n=>n.kind==='VISUAL')&&vs.Model!=null;const read=members.some(n=>['checked','matches','changed'].includes(n.state));const value=recreated?vs.Model.value:vs[name]?.value,checking=members.some(n=>n.state==='checking');box.dataset.state=checking?'checking':value==null?(read?'checked':'unchecked'):source==null?'checked':value===source?'matches':'changed';
  box.append(el('small','layer-name',clean(name)),el('div','val',value==null?'\u2014':fmt(value)));
  const objects=el('details','node-objects');objects.append(el('summary','',members.length+' recorded object'+(members.length===1?'':'s')));for(const n of members){objects.append(el('div','object',clean(n.label)));}box.append(objects);
  box.append(el('small','',checking?'being checked':recreated?'recreated via model':value==null?(read?'read completed; no comparable total':'not checked yet'):source==null?'value read':value===source?'matches the source':'differs from source'));
  boxes.set(name,box);$('graph').append(box);
 }
 $('links').replaceChildren();const links=[];const seenLinks=new Set();
 for(const edge of graph.edges||[]){const a=ns.find(n=>n.id===edge.source),b=ns.find(n=>n.id===edge.target);if(!a||!b||a.layer===b.layer)continue;
  const key=b.layer+'>'+a.layer;if(seenLinks.has(key))continue;seenLinks.add(key);links.push({from:b.layer,to:a.layer,traced:true});
 }
 for(const name of order){if(!links.some(e=>e.from===name||e.to===name))$('links').append(el('div','unknown',clean(name)+' \u2014 not traced'));}
 if(boxes.has('Source app')&&boxes.has('Bronze')&&!links.some(e=>e.from==='Source app'&&e.to==='Bronze'))links.push({from:'Source app',to:'Bronze',traced:false});
 const dependencies=el('details','dependencies');dependencies.append(el('summary','','Recorded connections'));
 for(const link of links){dependencies.append(el('div',link.traced?'connection':'connection unknown',clean(link.from)+' ? '+clean(link.to)+(link.traced?'':' ? not traced')));}
 $('links').append(dependencies);

}
function showEvents(all,display){events=all;view=display||view;if(view?.graph)graph=view.graph;
 for(let ix=seen;ix<all.length;ix++){const e=all[ix];if(e.phase==='Heartbeat')continue;if(['Query started','Query'].includes(e.phase)){for(const id of e.detail?.asset_ids||[]){if(!graph.nodes.some(n=>n.asset_id===id)&&graph.objects?.[id])graph.nodes.push({...graph.objects[id]});}}if(e.phase==='Path'&&e.graph)graph=e.graph;if(e.phase==='Pick target')targetFound=true;if(e.phase==='Understand'&&e.value?.reported_figure?.value!=null)reported=Number(e.value.reported_figure.value);if(e.phase==='Query'){
 const d=view?.queries?.find(q=>q.id===e.evidence_id)||{id:e.evidence_id,layer:e.layer_name||graph.layers?.[e.layer]||e.layer,object:e.object,text:e.query,rows:e.value,duration_seconds:e.duration_seconds,error_class:e.error_class,asset_ids:e.detail?.asset_ids||[],status:e.detail?.status,read_only:true,kind:/EVALUATE|DEFINE/i.test(e.query||'')?'DAX':'SQL'};
 if(!queries.some(q=>q.id===d.id))queries.push(Array.isArray(e.value)?{...d,result:{rows:e.value}}:d);
 }
 const text=sentence(e),line=el('div','step '+(/Planning|retry/i.test(e.phase)?'think':e.phase==='Finding'?'hit':''));line.append(el('span','dot'));const content=el('div');content.append(el('span','tm',stamp(e.at)),document.createTextNode(text));const d=e.definition||(e.phase==='Query started'?{kind:/EVALUATE|DEFINE/i.test(e.query||'')?'DAX':'SQL',text:e.query,object:(e.detail?.asset_ids||[]).map(id=>graph.objects?.[id]?.label).filter(Boolean).join(' / ')||e.object,read_only:true}:view?.queries?.find(q=>q.id===e.evidence_id)||(e.phase==='Query'?queries.at(-1):null));if(d)content.append(tag(d));if(e.phase==='Pick target'&&view?.target_definitions?.length)content.append(tag({kind:'definition',parts:view.target_definitions}));line.append(content);$('live')?.remove();$('posts').append(line);current=['Query','Planning finished','Definition','Finding','Checks'].includes(e.phase)?'the next recorded action':text;actionAt=Date.now();
 }seen=all.length;draw();if(activeCase?.status==='RUNNING'||activeCase?.mode==='REPLAY'&&!lastResult){live();scroll();}}
function raw(){const b=new Blob([JSON.stringify(lastResult,null,2)],{type:'application/json'}),u=URL.createObjectURL(b);window.open(u,'_blank','noopener');setTimeout(()=>URL.revokeObjectURL(u),60000);}
function finish(result,state){lastResult=result;view=result.display||view;queries=(view?.queries||result.evidence||queries).map(q=>{const full=(result.evidence||[]).find(x=>x.id===q.id);return full?.result?{...q,result:full.result}:q;});if(view?.graph)graph=view.graph;draw();$('live')?.remove();clearInterval(timer);const s=sections(result),verdict=clean(result.verdict||'Unresolved');$('statustx').textContent=state.status==='INTERRUPTED'?'Interrupted':verdict==='Deviation'?'Deviation found':verdict;$('status').className='status done';$('status').dataset.verdict=verdict;if(s.routing)$('assignee').textContent='Assigned to '+clean(s.routing);
 const activity=[...$('posts').querySelectorAll(':scope > .step')];if(activity.length){const history=el('details','activity-history'),summary=el('summary','',activity.length+' recorded updates ? view activity');history.append(summary,...activity);$('posts').append(history);}
 const content=post('DIA',''),answer=el('div','answer');answer.append(el('div','v',verdict));const sentences=clean(s.lead).split(/(?<=[.!?])\s+/);if(sentences.length)answer.append(el('h2','',sentences.slice(0,1).join(' ')));if(sentences.length>1)answer.append(el('p','',sentences.slice(1).join(' ')));
 const vs=values(queries,reported),a=vs['Source app']?.value,b=vs.Model?.value;if(a!=null&&b!=null){const math=fmt(b)+' − '+fmt(a)+' = '+fmt(b-a)+' gap';answer.append(el('p','sum',math));const same=ROLES.filter(r=>vs[r]?.value===a),different=ROLES.find(r=>vs[r]&&vs[r].value!==a);$('lede').textContent=(same.length?same.join(', ')+' show '+fmt(a)+'. ':'')+(different?different+' shows '+fmt(vs[different].value)+', a difference of '+fmt(vs[different].value-a)+'.':math);}
 if(s.calculation){answer.append(el('h3','','How the number is calculated'),el('p','',clean(s.calculation)));}if(s.routing)answer.append(el('p','','Send to: '+clean(s.routing)));if(s.limits){answer.append(el('h3','','What DIA could not confirm'),el('p','',clean(s.limits)));}
 const dev=el('details','dev');dev.id='developers';dev.open=verdict==='Unresolved'||/business/i.test(s.routing);dev.append(el('summary','','For developers'));const body=el('div','devb');body.append(el('h5','','Path traced'));for(const n of nodeStates(graph,queries,null,reported))body.append(el('p','',clean(n.layer)+' · '+clean(n.label)+(n.value!=null?': '+fmt(n.value):'')));const defs=view?.definitions||[];if(a!=null&&b!=null){body.append(el('h5','','Proof'),el('p','',fmt(b)+' - '+fmt(a)+' = '+fmt(b-a)+' gap'));for(const name of ROLES){if(vs[name])body.append(el('p','',name+': '+fmt(vs[name].value)));}}if(defs.length){body.append(el('h5','','Cause in the code'));defs.forEach(d=>body.append(details(d)));}if(s.technical){body.append(el('h5','','Engineer handoff'));if(typeof s.technical==='string')body.append(el('p','',clean(s.technical)));else{if(s.technical.cause)body.append(el('p','',clean(s.technical.cause)));for(const q of s.technical.qualifications||[])body.append(el('p','',clean(q)));if(typeof s.technical.stopping_point==='string')body.append(el('p','',clean(s.technical.stopping_point)));for(const item of s.technical.next_checks||[]){if(typeof item==='string'&&/^\s*(?:SELECT|WITH|EVALUATE|DESCRIBE|SHOW)\b/i.test(item)){body.append(el('h5','','Suggested, not run by DIA'));const code=el('pre');code.textContent=item;body.append(code);}}}}for(const [name,check]of Object.entries(view?.proof_checks||{})){body.append(el('h5','','Proof check: '+clean(name)),el('p','',(check.passed?'Passed. ':'Issue recorded. ')+clean(check.reason)));}if(s.limits)body.append(el('h5','','Not established'),el('p','',clean(s.limits)));body.append(el('h5','','Run'));const cost=result.conversation_cost_microdollars??result.cost?.charged_microdollars,start=state.started_at;const run=[$('reference').textContent,start?'started '+new Date(start).toISOString()+' UTC':null,result.wall_seconds!=null?fmt(result.wall_seconds)+' s':null,fmt(queries.length)+' queries','0 writes',result.model_calls!=null?fmt(result.model_calls)+' AI calls':null,cost!=null?'$'+(cost/1e6).toFixed(4):null,(view?.image_tag||(state.mode==='LIVE'?health.image_tag:null))].filter(Boolean).join(' · ');body.append(el('p','',run));const copy=el('button','copy','Copy handoff for engineer');copy.onclick=async()=>{const text=[...body.children].filter(n=>!['BUTTON','A'].includes(n.tagName)).map(n=>n.tagName==='H5'?'## '+n.innerText:n.innerText).join('\n\n');const reads=queries.map(q=>['### '+(q.object||q.layer||q.kind),q.duration_seconds!=null?fmt(q.duration_seconds)+' s':'',q.text||''].filter(Boolean).join('\n')).join('\n\n');await navigator.clipboard.writeText(text+'\n\n## Queries run\n\n'+reads);copy.textContent='Copied handoff';};body.append(copy);const link=el('a','quiet','raw');link.href='#';link.onclick=e=>{e.preventDefault();raw();};body.append(link);dev.append(body);answer.append(dev);content.append(answer);$('evidence-section').hidden=false;$('evidence').replaceChildren();for(const q of [...queries,...defs]){const d=el('details','evrow'),sum=el('summary');sum.append(el('span','l',clean(q.layer||q.kind)),el('span','',clean(q.object||q.purpose||q.kind)),el('span','r',q.error_class?clean(q.error_class):q.row_count!=null?fmt(q.row_count)+' rows':''));d.append(sum,details(q));$('evidence').append(d);}$('thread').scrollTop=content.parentElement.offsetTop-$('thread').offsetTop;}
async function api(path,body){const response=await fetch(path,{method:body?'POST':'GET',headers:body?{'Content-Type':'application/json','X-DIA-Demo':'1'}:{},body:body?JSON.stringify(body):undefined});const value=await response.json();if(!response.ok){const error=Error(value.error==='DEMO_RUN_ACTIVE_OR_UNCERTAIN_RECONCILE_FIRST'?'Another run is active or awaiting reconciliation. Return to Investigations to view it.':value.error||'Request failed');error.status=response.status;throw error;}return value;}
function ask(state){
 $('live')?.remove();$('statustx').textContent='Waiting for your answer';
 const q=state.question,old=$('ask');if(old?.dataset.question===q.id)return;if(old)old.closest('.post')?.remove();
 const box=post('DIA',q.text),ask=el('div','ask');ask.id='ask';ask.dataset.question=q.id;
 const form=el('form'),answers={},error=el('p','error'),sending=el('p','');error.setAttribute('role','alert');sending.setAttribute('role','status');let busy=false;
 const send=async(text)=>{
  if(busy)return;busy=true;error.textContent='';sending.textContent='Sending your answer...';
  form.querySelectorAll('button,input').forEach(n=>n.disabled=true);
  try{await reply(state,{...answers},text);}
  catch(e){error.textContent=clean(e.message);sending.textContent='';busy=false;form.querySelectorAll('button,input').forEach(n=>n.disabled=false);}
 };
 for(const field of q.fields||[]){const options=el('div');options.setAttribute('role','radiogroup');options.setAttribute('aria-label',clean(field.label||field.field));for(const c of field.choices){
  const btn=el('button','opt',choiceName(c.name)+(c.detail?' — '+clean(c.detail):''));btn.type='button';btn.setAttribute('aria-pressed','false');btn.setAttribute('role','radio');btn.setAttribute('aria-checked','false');
  btn.onclick=()=>{if(busy)return;answers[field.field]=c.id;options.querySelectorAll('button').forEach(n=>{n.setAttribute('aria-pressed',String(n===btn));n.setAttribute('aria-checked',String(n===btn));});sending.textContent='Selected. Click Send answer to continue.';};options.append(btn);
 }options.onkeydown=e=>{if(!['ArrowDown','ArrowUp','ArrowLeft','ArrowRight'].includes(e.key))return;e.preventDefault();const choices=[...options.querySelectorAll('button')],i=choices.indexOf(document.activeElement),next=choices[(i+(['ArrowDown','ArrowRight'].includes(e.key)?1:-1)+choices.length)%choices.length];next.focus();next.click();};form.append(options);}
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
 remember(response.status_url);void follow(response.status_url);
}
async function follow(path){
 stopPolling();const generation=pollGeneration;remember(path);timer=setInterval(live,1000);
 while(generation===pollGeneration){
  let s;try{s=await api(path);}catch(e){if(generation!==pollGeneration)return;if(!$('poll-error')){const message=post('DIA',e.status===404||e.status===403?'This saved investigation is not available in this session.':'Could not refresh the investigation status. Retrying; the run has not been submitted again.');message.id='poll-error';}if(e.status===404||e.status===403){clearInterval(timer);timer=null;$('live')?.remove();return;}current='the investigation status';live();await new Promise(r=>setTimeout(r,2000));continue;}
  if(generation!==pollGeneration)return;$('poll-error')?.closest('.post')?.remove();activeCase=s;
  if(['RUNNING','RESUMING'].includes(s.status)){$('statustx').textContent='Investigating';if(!timer)timer=setInterval(live,1000);}
  if(s.ticket){$('title').textContent=clean(s.ticket.text).slice(0,110);if(!$('posts').children.length){const history=s.conversation?.length?s.conversation:[{role:'user',text:s.ticket.text}];for(const message of history)post(message.role==='user'?(health.principal||'You'):'DIA',message.text);}}
  $('mode-badge').textContent=s.mode==='REPLAY'?'Replay':'Live';
  if(s.mode==='REPLAY'){const all=s.progress||[];view=s.display||view;for(let n=1;n<=all.length;n++){if(generation!==pollGeneration)return;showEvents(all.slice(0,n),view);await new Promise(r=>setTimeout(r,160));}}
  else showEvents(s.progress||[],s.display);
  if(generation!==pollGeneration)return;
  if(s.status==='CLARIFYING'){ask(s);clearInterval(timer);timer=null;await new Promise(r=>setTimeout(r,2000));continue;}
  $('ask')?.closest('.post')?.remove();
  if(!['RUNNING','RESUMING'].includes(s.status)){clearInterval(timer);timer=null;const result=await api(s.result_url);if(generation!==pollGeneration)return;finish(result,s);return;}
  await new Promise(r=>setTimeout(r,1000));
 }
}
function reset(){following=true;$('latest').hidden=true;$('progress').replaceChildren();stopPolling();activeCase=null;lastResult=null;view=null;events=[];seen=0;queries=[];targetFound=false;graph={nodes:[],edges:[]};reported=null;$('posts').replaceChildren();$('graph').hidden=true;$('evidence-section').hidden=true;$('links').replaceChildren();$('lede').textContent='The path appears once DIA finds the report visual behind your number.';}
$('close-detail').onclick=()=>$('detail').close();$('newbtn').onclick=()=>{stopPolling();$('text').value='';$('caseview').hidden=true;$('composeview').hidden=false;$('estate-list').hidden=true;history.replaceState(null,'','#new');};$('nav-investigations').onclick=e=>{e.preventDefault();const path=retainedPath();if(path)void openCase(path);else $('newbtn').click();};$('nav-estates').onclick=e=>{e.preventDefault();stopPolling();history.replaceState(null,'','#estates');$('estate-list').hidden=false;$('caseview').hidden=true;$('composeview').hidden=true;$('estate-list').replaceChildren(el('h1','','Estates'));for(const estate of [...new Set(tickets.map(t=>t.request.estate_id))])$('estate-list').append(el('p','',clean(estate)));};$('examples').onclick=()=>$('templates').hidden=!$('templates').hidden;
$('ticket-form').onsubmit=async e=>{
 e.preventDefault();const submission=++submitGeneration;$('submit').disabled=true;
 try{
  reset();const navigation=pollGeneration,text=$('text').value,exact=tickets.find(t=>t.request.text===text);
  const estate=exact?.request.estate_id||health.default_estate,body={...(exact?.request||{}),text,estate_id:estate,requester:health.principal||'demo-presenter',mode:location.hash==='#replay'?'replay':'live'};
  const r=await api('/v1/investigations',body);
  if(submission!==submitGeneration)return;remember(r.status_url);
  if(navigation!==pollGeneration)return;
  showCase();$('reference').textContent='DIA-'+r.case_id.slice(0,8);$('raised').textContent='Raised by '+(health.principal||'You');history.replaceState(null,'','#'+r.case_id);$('submit').disabled=false;await follow(r.status_url);
 }catch(e){if(submission===submitGeneration)$('error').textContent=clean(e.message);}
 finally{if(submission===submitGeneration)$('submit').disabled=false;}
};
(async()=>{health=await api('/v1/health');tickets=await api('/tickets.json');$('initials').textContent=health.initials||'';$('caller').textContent=health.principal?'Raised as '+health.principal:'';$('mode-note').textContent=location.hash==='#replay'?'Replay · saved evidence · no live queries':'';for(const t of tickets){const button=el('button','',clean(t.label||t.id));button.type='button';button.dataset.ticket=t.id;button.onclick=()=>{$('text').value=t.request.text;$('templates').hidden=true;};$('templates').append(button);}if(/^#[0-9a-f]{32}$/.test(location.hash)){const id=location.hash.slice(1);$('composeview').hidden=true;$('caseview').hidden=false;$('reference').textContent='DIA-'+id.slice(0,8);await openCase('/v1/investigations/'+id);}else if(location.hash==='#estates'){$('nav-estates').click();}else if(!['#new','#replay'].includes(location.hash)&&retainedPath()){await openCase(retainedPath());}})().catch(e=>{$('error').textContent=clean(e.message);});
})();
