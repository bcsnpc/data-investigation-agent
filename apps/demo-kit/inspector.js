'use strict';
function metricValue(key,value){
 if(value===null||value===undefined)return 'Not recorded';
 if(typeof value==='object')return Object.entries(value).map(([k,n])=>`${k}: ${n}`).join(' / ')||'Not recorded';
 if(key==='cost_microdollars')return '$'+(value/1000000).toFixed(6);
 return typeof value==='number'?value.toLocaleString('en-US',{maximumFractionDigits:3}):String(value);
}
function eventDirection(a,b){return a>b?'back':a===b?'self':'forward';}
if(typeof module!=='undefined')module.exports={metricValue,eventDirection};
(()=>{
if(typeof document==='undefined')return;
const $=id=>document.getElementById(id),node=(tag,text)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=String(text);return n;};
let data,index=0,clock=null;
function show(value,parent){
 if(value===undefined||value===null)return;
 if(Array.isArray(value)){for(const item of value){const d=node('details'),s=node('summary',typeof item==='object'?(item.id||item.name||item.type||'Recorded item'):item);d.append(s);if(typeof item==='object')show(item,d);parent.append(d);}return;}
 if(typeof value==='object'){const dl=node('dl');for(const [key,v] of Object.entries(value)){dl.append(node('dt',(key==='cost_microdollars'?'AI cost (USD)':key.replaceAll('_',' '))));const dd=node('dd');if(v&&typeof v==='object')show(v,dd);else dd.append(node(/text|source|query|excerpt/.test(key)?'pre':'span',v??'Not recorded'));dl.append(dd);}parent.append(dl);return;}
 parent.append(node('p',value));
}
function select(n){if(!data.events.length)return;index=Math.max(0,Math.min(n,data.events.length-1));const e=data.events[index];$('position').textContent=`${index+1} / ${data.events.length} captured events`;
 for(const row of document.querySelectorAll('.event-row'))row.classList.toggle('active',Number(row.dataset.index)===index);
 document.querySelector(`.event-row[data-index="${index}"]`)?.scrollIntoView({block:'nearest',inline:'nearest'});
 for(const id of ['happened','code','why','evidence'])$(id).replaceChildren();
 $('happened').append(node('h3',e.label),node('p',`${e.origin}  ->  ${e.destination}`),node('p',e.offset_seconds===null?'Time offset not recorded':`${e.offset_seconds.toFixed(3)} s from worker start`));show(e.detail,$('happened'));$('happened').append(node('p','Capture: '+e.pointer));
 if(e.code){const a=node('a',`${e.code.file}  /  ${e.code.function}  /  lines ${e.code.start}-${e.code.end}`);a.href=e.code.url;a.target='_blank';a.rel='noopener';$('code').append(a,node('pre',e.code.source),node('p','Image source commit: '+e.code.commit));}else $('code').append(node('p','code mapping not available'));
 show(e.reason||'No separate decision reason was recorded for this event.',$('why'));
 for(const id of e.evidence_ids){const d=node('details');d.className='evidence-item'+(!data.events[index-1]?.evidence_ids.includes(id)?' new':'');d.append(node('summary',id));show(data.evidence[id],d);$('evidence').append(d);}
}
function pause(){clearTimeout(clock);clock=null;$('play').textContent='Play';}
function tick(){if(index>=data.events.length-1){pause();return;}select(index+1);clock=setTimeout(tick,1000/Number($('speed').value));}
function render(v){data=v;$('state').textContent='Saved capture  /  no investigation is running in this view.';for(const [key,val]of Object.entries(v.summary||{})){if(key==='timing')continue;const box=node('div');box.className='metric';box.append(node('strong',(key==='cost_microdollars'?'AI cost (USD)':key.replaceAll('_',' '))),node('div',metricValue(key,val)));$('summary').append(box);}
 const seq=$('sequence');seq.style.setProperty('--lanes',v.lanes.length);const head=node('div');head.className='lane-head';v.lanes.forEach(x=>head.append(node('span',x)));seq.append(head);
 v.events.forEach((e,i)=>{const row=node('div');row.className='event-row '+e.style;row.dataset.index=i;const button=node('button',(e.offset_seconds===null?'-':e.offset_seconds.toFixed(1)+'s')+'  /  '+e.label);const a=v.lanes.indexOf(e.origin),b=v.lanes.indexOf(e.destination);button.dataset.direction=eventDirection(a,b);button.title=e.origin+' -> '+e.destination;button.style.gridColumn=`${Math.min(a,b)+1} / ${Math.max(a,b)+2}`;button.onclick=()=>{pause();select(i);};row.append(button);seq.append(row);});
 const answer=$('answer-content');if(v.answer?.business)answer.append(node('p',v.answer.business));
const table=node('table'),tr=node('tr');['Recorded number','Evidence','Support'].forEach(x=>tr.append(node('th',x)));table.append(tr);
for(const item of v.answer_map?.numbers||[]){const row=node('tr');row.append(node('td',item.number.toLocaleString()));const refs=node('td');for(const id of item.evidence_ids){const b=node('button',id.slice(0,24)+'?');b.title=id;b.onclick=()=>{const n=data.events.findIndex(e=>e.detail.id===id||e.detail.query?.id===id);if(n>=0){pause();select(n);$('happened').scrollIntoView({block:'start'});}};refs.append(b);}row.append(refs,node('td',item.status));table.append(row);}answer.append(table,node('p',v.answer_map?.qualification||''));
for(const check of v.answer_map?.arithmetic_checks||[])answer.append(node('p',check.expression+' / '+check.status));
const detail=node('details');detail.append(node('summary','Recorded conclusion and evaluator findings'));show(v.answer,detail);answer.append(detail);
const library=node('details');library.append(node('summary','Exact-image source reference library (not additional execution events)'));for(const ref of v.source_reference_library||[]){const d=node('details');d.append(node('summary',ref.function));const a=node('a',ref.file);a.href=ref.url;d.append(a,node('pre',ref.source));library.append(d);}$('limits').append(library);
show(v.limitations,$('limits'));if(Object.keys(v.unrendered_event_counts||{}).length){const d=node('details');d.append(node('summary','Additional recorded event categories'));show(v.unrendered_event_counts,d);$('limits').append(d);}select(0);
}
$('previous').onclick=()=>{pause();select(index-1);};$('next').onclick=()=>{pause();select(index+1);};$('play').onclick=()=>{if(clock)pause();else{$('play').textContent='Pause';clock=setTimeout(tick,1000/Number($('speed').value));}};
const id=new URLSearchParams(location.search).get('investigation');if(!/^[0-9a-f]{32}$/.test(id||'')){$('state').textContent='Open Behind the scenes from a saved investigation.';return;}$('back').href='/?investigation='+id;
fetch('/v1/investigations/'+id+'/inspector',{credentials:'same-origin'}).then(async r=>{if(!r.ok)throw Error(r.status===401?'Sign in to inspect this run.':r.status===403?'This account cannot inspect this run.':'The finished capture is not available.');return r.json();}).then(render).catch(e=>{$('state').textContent=e.message;});
})();
