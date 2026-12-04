let estateNames={};
'use strict';
// Display aliases from estate layer objects and saved native bindings. HealthNet's shared warehouse is shown once, as Gold; no separate Silver read is claimed.
const LAYER_MAP={"native:2bace10c68be9c1798d1":"Silver","warehouse_silver_e1b8e1":"Silver","native:2d42754f9d02ac097d82":"Model","Warehouse Operations e1b8e1":"Model","native:4cae44c18700427b5bd6":"Gold","warehouse_gold_e1b8e1":"Gold","native:5f79ea32cda68657788b":"Bronze","warehouse_bronze_e1b8e1":"Bronze","native:9e3796a26d8d5c1a039e":"Source app","ordersops":"Source app","native:4caf47d120d4fd198ffe":"Model","Application load fixture 20261003":"Model","native:e95b94fd338e7086320f":"Bronze","round_two_bronze_20261003":"Bronze","native:0e7770275e6db5eddebf":"Model","HealthNet Revenue":"Model","HealthNet Productivity":"Model","native:7eaec748caebf09adb4d":"Model","native:31b178cc9e33b978f571":"Source app","hn_billing":"Source app","native:a4068522482ef6e8b929":"Bronze","hn_raw":"Bronze","native:c527de234b22a665f21c":"Source app","hn_clinical":"Source app","hn_dw":"Gold","native:970a2ee3db4caefad99d":"Gold"};

(function(){
const ROLES=['Source app','Bronze','Silver','Gold','Model','Report'];
const fmt=n=>Number.isFinite(Number(n))?Number(n).toLocaleString('en-US',{maximumFractionDigits:4}):'Not recorded';
const clean=s=>String(s??'').replace(/dropDuplicates\(\)/g,'removing duplicate rows').replace(/\b(?:query|native):[^\s,;()]+/gi,'').replace(/\b[0-9a-f]{9,}\b/gi,x=>/[a-f]/i.test(x)||x.length>=32?'':x).replace(/(?:_|\s)([0-9a-f]{6,8})\b/gi,(m,x)=>/[a-f]/i.test(x)?'':m).replace(/_\d{8}\b/g,'').replace(/\baddr\d+\b/g,'').replace(/\(\s*\)/g,'').replace(/\[|\]/g,' ').replace(/`/g,'').replace(/\b([a-z]+)_([a-z_]+)\b/gi,(_,a,b)=>a+' '+b.replaceAll('_',' ')).replaceAll('_',' ').replace(/[{}]/g,'').replace(/(?<![\w-])\d{4,}(?:\.\d+)?(?![\w-])/g,(x,offset,whole)=>/(?:movement|account|record|product|warehouse|id)\s*$/i.test(whole.slice(0,offset))?x:fmt(x)).replace(/\s+/g,' ').trim();
const role=s=>LAYER_MAP[s]|| (ROLES.includes(s)?s:'Check');
const norm=o=>Object.fromEntries(Object.entries(o).map(([k,v])=>[k.replace(/.*\[([^\]]+)\]$/,'$1').replace(/[\[\]]/g,''),v]));
function queryView(q,reported){
 const rows=(q.result?.rows??q.value); const sql=q.text??q.query??''; const layer=role(q.layer);
 if(!Array.isArray(rows))return {layer,title:'Read the requested data',result:'Read failed; no value confirmed',failed:true};
 const data=rows.map(norm);const first=data[0]||{};const keys=Object.keys(first);let title='Check records in the selected scope',result=`${fmt(data.length)} records returned`,metric=null,kind='rows';
 const catalog=/\bsys\.|INFORMATION_SCHEMA|INFO\.|TMSCHEMA/i.test(sql);
 if(catalog){title='Check available table metadata';result='Metadata read';kind='metadata'}
 else if(keys.some(k=>/earliest.*from/i.test(k))){title='Check the earliest retained history';result='History available from '+String(Object.values(first).find(v=>/^20\d\d-/.test(String(v)))||'an unrecorded date').slice(0,19);kind='metadata'}
 else if(data.length===1&&keys.length===1&&first[keys[0]]!=null&&first[keys[0]]!==''&&Number.isFinite(Number(first[keys[0]]))){
  metric=Number(first[keys[0]]);result=fmt(metric);kind='scalar';title=/COUNT\s*\(/i.test(sql)?'Count matching records':/SUM\s*\(/i.test(sql)||/EVALUATE\s+ROW/i.test(sql)?'Read the scoped total':'Read the requested value';
  if(/WHERE|GROUP BY|HAVING/i.test(sql)&&/SUM\s*\(/i.test(sql)){kind='subset';title='Check the contributing units'}
  if(/duplicated|merged|^null_/i.test(keys[0])){kind='diagnostic';title=/merged/i.test(keys[0])?'Count links to merged patient identities':/^null_/i.test(keys[0])?'Count records without a person identity':'Count repeated records'}
 }
 else if(data.length===1&&keys.length>1&&keys.every(k=>first[k]!=null&&Number.isFinite(Number(first[k])))){
  title='Compare the requested counts';const label=k=>/masked.*mrn/i.test(k)?'Masked record codes':/null.*mpi/i.test(k)?'Missing person identities':/unique.*patient|distinct.*mpi/i.test(k)?'Unique people':/patient.*id/i.test(k)?'Patient numbers':/visits|rows/i.test(k)?'Visit rows':clean(k);
  result=keys.map(k=>label(k)+': '+fmt(first[k])).join('; ');const matching=reported==null?[]:keys.filter(k=>Number(first[k])===Number(reported));if(matching.length===1)metric=Number(reported);kind='comparison';
 }
 else if(keys.includes('rate_rows')){title='Check products with multiple rates';result=data.map(x=>'Product '+fmt(x.product_id)+': '+fmt(x.rate_rows)+' rates').join('; ');kind='diagnostic'}
 else if(keys.includes('amount_cents')){title='Check signed payment records';metric=data.reduce((a,x)=>a+Number(x.amount_cents),0)/100;result=`${fmt(data.length)} payments; net ${fmt(metric)}`;kind='payments'}
 else if(keys.includes('units')){title='Check movement records';const matches=data.filter(x=>Number(x.units)===Number(reported));if(reported!=null&&matches.length===1){metric=Number(reported);result=`${fmt(data.length)} records; one has ${fmt(metric)} units`;kind='record'} }
 if(!data.length&&!catalog){metric=0;kind='empty';result='0 matching records'}
 return {layer,title,result,metric,kind,failed:false};
}
function boxes(queries,reported){
 const state=Object.fromEntries(ROLES.map(x=>[x,{label:x,checked:false,value:null,note:'not checked yet',changed:false}]));
 for(const q of queries){const v=queryView(q,reported);if(v.failed||v.layer==='Check'||v.kind==='metadata')continue;const b=state[v.layer];b.checked=true;if(v.metric!=null&&!['subset','diagnostic'].includes(v.kind)){const rank=v.metric===reported&&reported!=null?4:['payments','record'].includes(v.kind)||/SUM\s*\(/i.test(q.text??q.query??'')?3:1;if(b.rank!=null&&rank<b.rank)continue;b.rank=rank;b.value=v.metric;b.note=v.kind==='empty'?'matching records':v.kind==='payments'?'signed net':v.kind==='record'?'units in selected record':'value read'}else if(b.value==null)b.note=v.result;}
 // Only full comparable totals marked changed by the existing result projection may identify a split.
 const source=state['Source app'].value;
 const fullSums=queries.filter(q=>!/WHERE|GROUP BY|HAVING/i.test(q.text??q.query??'')).map(q=>({q,v:queryView(q,reported),column:/SUM\s*\(\s*(?:CAST\s*\()?\[?(\w+)/i.exec(q.text??q.query??'')?.[1]?.toLowerCase()}));
 const ref=fullSums.find(x=>x.v.layer==='Source app'&&x.column&&x.v.metric!=null);
 const split=ref&&ROLES.map(name=>fullSums.find(x=>x.v.layer===name&&x.column===ref.column&&x.v.metric!==ref.v.metric)).find(Boolean);
 const changed=split?.q||queries.find(q=>q.changed&&role(q.layer)!=='Source app');
 if(changed&&source!=null){const b=state[role(changed.layer)];if(b.value!=null&&b.value!==source){b.changed=true;b.note='changed here'}}
 return state;
}
function sentence(e,reported){
 if(e.phase==='Query'){const v=queryView(e,reported);if(v.failed)return /timeout|timed? out/i.test(JSON.stringify(e))?'Timed out, will retry.':'The read did not return a value; checking the remaining evidence.';return `${v.title}: ${v.result}.`;}
 if(e.phase==='Understand')return 'Read the question and the supplied comparison.';
 if(e.phase==='Pick target')return e.value?.visual?'Found '+clean(e.value.visual)+' on '+clean(e.value.page||e.value.report)+'.':'Resolved the selected report and visual.';
 if(e.phase==='Checks')return 'Recorded the evidence checks and answer limitations.';
 if(e.phase==='Verdict')return 'Prepared the answer from the checked evidence.';
 console.info('DIA display: untemplated event',e.phase,e.label);return 'Working\u2026';
}
function summary(value,states){
 const raw=value.explanation||'';const lead=raw.split(/\nVerdict class:/i)[0];let sentences=clean(lead).split(/(?<=[.!?])\s+/);let explanation=sentences.slice(0,3).join(' ');let headline=sentences[0]||'Investigation completed within the checked scope.';
 if(headline.length>140)headline=clean(value.verdict)+': '+(ROLES.find(x=>states[x].changed)||'checked evidence');
 const calculation=(raw.split(/How it is calculated:\s*/i)[1]||'').split(/Could not decide:|Routing:/i)[0];const limits=(raw.split(/Could not decide:\s*/i)[1]||'').split(/Routing:/i)[0];
 const lists=s=>s.split(/;|\n|(?<=[.!?])\s+(?=[A-Z])/).map(clean).filter(x=>x.length>12&&!/^Numbers:|^Checked:/i.test(x)).slice(0,5);
 const routing=/Routing:\s*([^\n]+)/i.exec(raw)?.[1]||'engineer';
 const a=states['Source app'].value,b=states.Model.value;const firstChange=ROLES.find(x=>states[x].changed);headline=firstChange?'The number changes in '+firstChange:a===0&&b===0?'No matching record in the checked layers':value.verdict==='As designed'&&/no duplication|distinct payment/i.test(lead)?'Distinct payments, no added duplicates':value.verdict==='As designed'&&/\bMPI\b|master patient/i.test(raw)?'Records and people are counted differently':value.verdict==='As designed'&&/units/i.test(lead)&&a!=null&&a===b?fmt(a)+' units, copied unchanged':clean(value.verdict)+': the checked evidence';let math=a!=null&&b!=null?`${fmt(b)} \u2212 ${fmt(a)} = ${fmt(b-a)} gap`:'A comparable report and source pair was not confirmed.';
 if(a==null&&value.verdict==='As designed'&&/\bMPI\b|master patient/i.test(raw)){
  for(const q of value.evidence||[]){for(const rawRow of q.result?.rows||[]){const row=norm(rawRow),pk=Object.keys(row).find(k=>/^distinct_patient_id$|^patient_ids$/i.test(k)),mk=Object.keys(row).find(k=>/^unique_patients$|^unique_people$|^distinct_mpi$/i.test(k));if(pk&&mk){math=`${fmt(row[pk])} \u2212 ${fmt(row[mk])} = ${fmt(Number(row[pk])-Number(row[mk]))} fewer identities after merging`;break}}}
 }
 const changed=ROLES.find(x=>states[x].changed);if(changed)math+=' = extra units at '+changed;
 else if(a!=null&&b===a)math+=' \u00b7 no difference in the checked value';
 return {headline,explanation,calculation:lists(calculation),limits:lists(limits),routing:/business/i.test(routing)?'Business owner':'Data engineer',math};
}
const Display={clean,role,fmt,queryView,boxes,sentence,summary};globalThis.DiaDisplay=Display;if(typeof module!=='undefined')module.exports=Display;if(typeof document==='undefined')return;
const $=id=>document.getElementById(id);const put=(id,s)=>$(id).textContent=s;const el=(tag,cls,text)=>{const n=document.createElement(tag);if(cls)n.className=cls;if(text!=null)n.textContent=text;return n};
let activeCase=null,activeQuestion=null;
let tickets=[],selected=null,timer=null,events=[],queries=[],reported=null,target={},started=Date.now(),lastResult=null,eventTimes=new Map();
const phaseIndex={Understand:0,'Pick target':1,Query:2,Checks:3,Verdict:4};
function steps(index,done=false){[...$('steps').children].forEach((n,i)=>{n.className='step'+(i<index||done?' done':i===index?' now':'');n.setAttribute('aria-current',i===index&&!done?'step':'false')})}
function layers(state){$('trace').replaceChildren();for(const name of ROLES){const v=state[name],box=el('div','layer '+(!v.checked?'pending':v.changed?'broke':'same'));box.dataset.layer=name;box.dataset.state=!v.checked?'unchecked':v.changed?'changed':'checked';box.append(el('div','n',name),el('div','v',v.value==null?'\u2014':fmt(v.value)),el('div','s',v.note));$('trace').append(box)}}
function ticketCard(body){put('submitted-question',clean(body.text||'The original question is not available in this tab. Reopen the ticket from the demo selector.'));put('estate-chip',estateNames[body.estate_id]||body.estate_id||'Estate not recorded');put('mode-badge',body.mode==='replay'?'Replay':'Live');put('report-chip','Report: '+(target.report?clean(target.report):'finding the visual'));}
function progress(all){events=all;queries=all.filter(e=>e.phase==='Query');for(const e of all){if(e.phase==='Understand'&&e.value?.reported_figure?.value!=null)reported=Number(e.value.reported_figure.value);if(e.phase==='Pick target'&&e.value?.report){target=e.value;put('report-chip','Report: '+clean(target.report))}}
 const phase=all.length?phaseIndex[all.at(-1).phase]??0:0;steps(phase);layers(boxes(queries,reported));$('progress').replaceChildren();
 for(let i=all.length-1;i>=0;i--){const e=all[i],li=el('li');if(!eventTimes.has(i))eventTimes.set(i,Math.floor((Date.now()-started)/1000));const t=e.at?new Date(e.at).toLocaleTimeString('en-US',{hour12:false,hour:'2-digit',minute:'2-digit',second:'2-digit'}):Math.floor(eventTimes.get(i)/60)+':'+String(eventTimes.get(i)%60).padStart(2,'0');li.title=e.at?'Captured query time':'Time observed in this view';li.append(el('time','t',t),el('span','l',role(e.layer)==='Check'?clean(e.phase):role(e.layer)),el('span','',sentence(e,reported)));$('progress').append(li)}
}
function list(id,rows,fallback){$(id).replaceChildren(...(rows.length?rows:[fallback]).map(s=>el('li','',s)))}
function result(value){lastResult=value;$('result').hidden=false;const stopped=['INTERRUPTED','FAILED','HELD'].includes(value.status);if(!stopped)steps(4,true);put('case-state',stopped?'Stopped before completion':'Answered');const marked=new Set((value.layer_trace||[]).filter(x=>x.changed).map(x=>x.evidence_id));const qs=(value.evidence||[]).map(q=>({...q,changed:marked.has(q.id)}));const state=boxes(qs,reported);layers(state);const view=summary(value,state);put('verdict',clean(value.verdict||'Unresolved'));$('verdict-card').className='card verdict '+(stopped?'interrupted':value.verdict==='Deviation'?'deviation':value.verdict==='As designed'?'consistent':'interrupted');put('headline',view.headline);put('explanation',view.explanation);put('math',view.math);list('calculation',view.calculation,'No calculation definition was confirmed.');list('limitations',view.limits,'No additional limitation was recorded; the answer remains scoped to the checks shown.');put('routing',view.routing);$('evidence').replaceChildren();
 qs.forEach((q,i)=>{const v=queryView(q,reported),tr=el('tr');tr.append(el('td','',String(i+1)),el('td','',v.layer));const check=el('td','',v.title),details=el('details'),pre=el('pre');details.append(el('summary','',/EVALUATE|DEFINE/i.test(q.text||'')?'Show DAX':'Show SQL'));pre.textContent=q.text||'Query text not recorded';details.append(pre);check.append(details);tr.append(check,el('td',v.failed?'err':'num',v.result));$('evidence').append(tr)});
 const dollars=value.conversation_cost_microdollars??value.cost?.charged_microdollars;put('metrics',`Time ${value.wall_seconds==null?'not recorded':Math.floor(value.wall_seconds/60)+' min '+Math.round(value.wall_seconds%60)+' s'} \u00b7 AI cost ${dollars==null?'not recorded':'$'+(dollars/1e6).toFixed(4)} \u00b7 ${value.model_calls??'unrecorded'} AI calls \u00b7 ${qs.length} queries \u00b7 0 writes`);
}
async function api(path,body){const response=await fetch(path,{method:body?'POST':'GET',headers:body?{'Content-Type':'application/json','X-DIA-Demo':'1'}:{},body:body?JSON.stringify(body):undefined});const value=await response.json();if(!response.ok)throw Error(value.error||'API request failed');return value}
async function init(){const h=await api('/v1/health');estateNames=Object.fromEntries((h.estates||[]).map(e=>[e.id,e.name]));put('health',h.live_enabled?'Live runner ready \u00b7 read-only':'Replay ready \u00b7 read-only');if(!h.live_enabled||location.hash==='#replay')$('mode').value='replay';tickets=await api('/tickets.json');const groups=new Map();for(const t of tickets){const o=el('option','',clean(t.label||'Demo ticket'));o.value=t.id;if(t.group){if(!groups.has(t.group)){const g=document.createElement('optgroup');g.label=clean(t.group);groups.set(t.group,g);$('presets').append(g)}groups.get(t.group).append(o)}else $('presets').append(o)}layers(boxes([],null));steps(0);}
$('presets').onchange=()=>{selected=tickets.find(t=>t.id===$('presets').value)||null;if(selected){$('text').value=selected.request.text}};
$('raw-link').onclick=e=>{e.preventDefault();const b=new Blob([JSON.stringify(lastResult,null,2)],{type:'application/json'}),u=URL.createObjectURL(b);window.open(u,'_blank','noopener');setTimeout(()=>URL.revokeObjectURL(u),60000)};
function conversation(state){
 const rows=state.conversation||[];
 $('conversation').replaceChildren();
 if(!rows.length)$('conversation').append(el('p','conversation-empty',state.mode==='REPLAY'?'Saved replay: the original question and captured checks are shown below.':'DIA is reading your question.'));
 if(rows.length){for(const message of rows){const box=el('div','message '+(message.role==='user'?'user':'assistant'));box.append(el('strong','',message.role==='user'?'You':'DIA'),el('span','',clean(message.text)));$('conversation').append(box)}}
 $('reply-form').hidden=state.status!=='CLARIFYING';
 put('case-state',state.status==='CLARIFYING'?'Waiting for your reply':state.status==='RUNNING'?'Investigating':state.status==='INTERRUPTED'?'Stopped before completion':state.status==='COMPLETED'?'Answered':state.status);
 if(state.status==='CLARIFYING'){
  activeQuestion=state.question;activeCase=state;clearInterval(timer);$('result').hidden=true;put('clarifying-question',clean(activeQuestion.text));$('reply-choices').replaceChildren();
  for(const field of activeQuestion.fields||[]){const label=el('label','',field.field[0].toUpperCase()+field.field.slice(1));const select=el('select');select.dataset.field=field.field;select.required=true;const empty=el('option','','Choose '+field.field);empty.value='';select.append(empty);for(const choice of field.choices){const option=el('option','',choice.name);option.value=choice.id;select.append(option)}label.append(select);$('reply-choices').append(label)}
  $('free-reply-label').hidden=Boolean(activeQuestion.fields?.length);$('reply-text').required=!activeQuestion.fields?.length;$('reply-text').value='';$('reply-submit').disabled=false;put('reply-error','');
 }
}
function clock(){clearInterval(timer);timer=setInterval(()=>{const s=Math.floor((Date.now()-started)/1000);put('elapsed',`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`)},1000)}
async function follow(path,mode){
 let state;
 do{state=await api(path);activeCase=state;if(mode==='live')progress(state.progress||[]);conversation(state);if(['RUNNING','RESUMING'].includes(state.status))await new Promise(r=>setTimeout(r,2000))}while(['RUNNING','RESUMING'].includes(state.status));
 if(state.status==='CLARIFYING')return;
 if(mode==='replay'){const es=state.progress||[],speed=Number($('speed').value);for(let n=1;n<=es.length;n++){if(n>1){const gap=(Date.parse(es[n-1].at)-Date.parse(es[n-2].at))/speed;await new Promise(r=>setTimeout(r,Number.isFinite(gap)?Math.max(0,gap):1000/speed))}progress(es.slice(0,n))}}
 result(await api(state.result_url));if(state.status==='FAILED')put('error','The run stopped. Its captured evidence is retained.');
}
$('reply-form').onsubmit=async event=>{event.preventDefault();if(!activeCase||!activeQuestion)return;$('reply-submit').disabled=true;put('reply-error','');const answers={};for(const select of $('reply-choices').querySelectorAll('select'))answers[select.dataset.field]=select.value;
 try{const response=await api(activeCase.reply_url,{question_id:activeQuestion.id,answers,text:$('reply-text').value});$('reply-form').hidden=true;clock();await follow(response.status_url,'live')}
 catch(e){put('reply-error',e.message);$('reply-submit').disabled=false}finally{clearInterval(timer)}};
$('ticket-form').onsubmit=async event=>{event.preventDefault();$('submit').disabled=true;$('result').hidden=true;$('reply-form').hidden=true;put('error','');reported=null;target={};lastResult=null;eventTimes=new Map();progress([]);started=Date.now();clock();
 try{const mode=$('mode').value;const body={text:$('text').value,estate_id:$('estate').value,requester:'demo-presenter',mode};if(mode==='replay'){if(!selected?.saved_run_id)throw Error('Select a saved run to replay.');Object.assign(body,selected.request,{saved_run_id:selected.saved_run_id,mode:'replay',requester:'demo-presenter'});}ticketCard(body);$('composer').open=false;const file=$('screenshot').files[0];if(file){if(file.size>700000)throw Error('Screenshot must be under 700 KB');body.screenshot=await new Promise((resolve,reject)=>{const r=new FileReader();r.onload=()=>resolve(r.result.split(',')[1]);r.onerror=reject;r.readAsDataURL(file)})}const admitted=await api('/v1/investigations',body);sessionStorage.setItem('dia-demo-ticket-'+admitted.case_id,JSON.stringify({text:body.text,estate_id:body.estate_id,mode:body.mode}));history.replaceState(null,'','#'+admitted.case_id);await follow(admitted.status_url,mode)}
 catch(e){console.error('DIA display request failed',e);put('error','The investigation could not finish. Its case is retained; check before resubmitting.')}finally{clearInterval(timer);$('submit').disabled=false}};
init().then(async()=>{if(/^#[0-9a-f]{32}$/.test(location.hash)){const path='/v1/investigations/'+location.hash.slice(1),s=await api(path);const remembered=JSON.parse(sessionStorage.getItem('dia-demo-ticket-'+location.hash.slice(1))||'{}');ticketCard({...remembered,mode:s.mode==='REPLAY'?'replay':'live'});progress(s.progress||[]);conversation(s);if(s.status!=='CLARIFYING')await follow(path,s.mode==='REPLAY'?'replay':'live')}}).catch(()=>put('error','API unavailable. Use the backup recording.'));

})();
