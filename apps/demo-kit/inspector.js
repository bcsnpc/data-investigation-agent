'use strict';
function metricValue(key,value){
 if(value===null||value===undefined)return 'Not recorded';
 if(typeof value==='object')return Object.entries(value).map(([k,n])=>`${k}: ${n}`).join(' / ')||'Not recorded';
 if(key==='cost_microdollars')return '$'+(value/1000000).toFixed(6);
 return typeof value==='number'?value.toLocaleString('en-US',{maximumFractionDigits:3}):String(value);
}
function eventDirection(a,b){return a>b?'back':a===b?'self':'forward';}
function evidenceLabels(data){const out=new Map();for(const e of data.events||[])for(const id of e.evidence_ids||[])if(!out.has(id))out.set(id,'E'+(out.size+1));for(const id of Object.keys(data.evidence||{}))if(!out.has(id))out.set(id,'E'+(out.size+1));return out;}
function addedEvidence(s,data){const before=new Set(data.events.slice(0,data.events.indexOf(s.events[0])).flatMap(e=>e.evidence_ids||[]));return [...new Set([...s.events,...s.bookkeeping].flatMap(e=>e.evidence_ids||[]))].filter(id=>!before.has(id));}
function groupCapture(data){
 const stages=['Understand','Find the visual','Investigate','Check','Answer'].map(name=>({name,steps:[]})),steps=[],unassigned=[],calls=new Map(),queries=new Map();let active=null,stage=0,turn=null;
 function add(e,kind,role){active={index:steps.length,stage,turn:stage===2?turn:null,kind,role,events:[e],bookkeeping:[]};steps.push(active);stages[stage].steps.push(active);return active;}
 for(const e of data.events||[]){const d=e.detail||{},type=e.captured_event;
  if(type==='REASONING_REQUEST'){const role=d.role;const s={Intake:0,Screenshot:0,Investigator:2,Evaluator:3,Repair:3}[role];if(s===undefined){unassigned.push(e);active=null;continue;}stage=s;turn=d.turn??null;calls.set(role+':'+d.turn,add(e,'ai',role));}
  else if(type==='REASONING_RESPONSE'){const owner=calls.get(d.role+':'+d.turn);if(owner)owner.events.push(e);else unassigned.push(e);}
  else if(['DEMO_INTAKE','GUIDED_INTAKE_ADMISSION'].includes(type)){stage=1;add(e,'code','Orchestrator');}
  else if(type==='GUIDED_TEXT_CHECKED'){stage=0;add(e,'code','Intake check');}
  else if(type==='QUERY_DISPATCH'||type==='QUERY_RESULT'){const id=d.id;let owner=id&&queries.get(id);if(!owner){owner=add(e,'data',e.destination==='Orchestrator'?e.origin:e.destination);if(id)queries.set(id,owner);}else owner.events.push(e);}
  else if(type==='DELIVERY_EVALUATION_CLASSIFIED'){stage=3;add(e,'code','Checks');}
  else if(/(?:investigator-result|^result$)/.test(type)){stage=4;add(e,'code','Delivery');}
  else if(type==='DEMO_EVIDENCE_READ'&&d.query?.id&&queries.has(d.query.id))queries.get(d.query.id).bookkeeping.push(e);
  else if(type==='DEMO_EVIDENCE_READ'&&(d.definitions?.length||d.rejected_tool||d.error_type))add(e,'code',d.definitions?.length?'Definition':'Tool check');
  else if(active)active.bookkeeping.push(e);else unassigned.push(e);
 }
 return {stages,steps,unassigned};
}
function describeStep(s){const e=s.events[0],d=e.detail||{},type=e.captured_event;let sentence='Read the recorded step.',value='';
 if(s.kind==='ai'){sentence={Intake:'Read the ticket.',Screenshot:'Read the screenshot.',Investigator:'Plan the next investigation step.',Evaluator:'Review the draft against the evidence.',Repair:'Repair the flagged draft.'}[s.role];value=d.model||'';}
 else if(s.kind==='data'){const q=s.events.find(x=>x.captured_event==='QUERY_RESULT')?.detail;const layer=/^(native:|query:|case-evidence:)/.test(s.role||'')?null:s.role;sentence=(q?'Read':'Query')+(layer?' '+String(layer).replaceAll('_',' '):' the data source')+'.';if(q?.error||q?.error_type||q?.status==='ERROR')value=/timeout/i.test(q.error_type||'')?'Timed out':'Read failed';else if(q?.rows?.length===1&&Object.values(q.rows[0]||{}).length===1){const v=Object.values(q.rows[0])[0];value=typeof v==='number'||typeof v==='string'&&/^-?\d+(\.\d+)?$/.test(v)?Number(v).toLocaleString('en-US'):'';}else if(q?.row_count!=null)value=q.row_count+(q.row_count===1?' row':' rows');}
 else if(type==='DEMO_INTAKE'){sentence=Object.keys(d.target_names||{}).length?'Selected the report target.':'Recorded the intake result.';value=Object.values(d.target_names||{}).filter(v=>typeof v==='string'&&!/^(native:|query:)/.test(v)).slice(0,2).join(' · ');}
 else if(type==='GUIDED_INTAKE_ADMISSION')sentence='Checked the target selection.';
 else if(type==='GUIDED_TEXT_CHECKED')sentence='Checked the supplied ticket fields.';
 else if(type==='DELIVERY_EVALUATION_CLASSIFIED'){sentence='Checked the draft for delivery.';value=d.blocking_failures?.length?'Blocking findings':d.advisory_failures?.length?'Advisory findings only':d.approved===true?'Accepted':'Not recorded';}
 else if(s.role==='Definition'){sentence='Read the recorded definition.';value=d.definitions.length+' definition'+(d.definitions.length===1?'':'s');}
 else if(s.role==='Tool check')sentence='Checked a requested tool action.';
 else if(s.stage===4){sentence='Prepared the final answer.';value=typeof d.status==='string'?d.status.replaceAll('_',' '):'';}
 return {sentence,value};
}
if(typeof module!=='undefined')module.exports={metricValue,eventDirection,groupCapture,evidenceLabels,describeStep,addedEvidence};
(()=>{
if(typeof document==='undefined')return;
const $=id=>document.getElementById(id),node=(tag,text,cls)=>{const n=document.createElement(tag);if(text!==undefined)n.textContent=String(text);if(cls)n.className=cls;return n;};let data,groups,labels,index=0,clock=null;
function show(v,p){if(v==null){p.append(node('p','Not recorded'));return;}if(Array.isArray(v)){for(const item of v){const d=node('details');d.append(node('summary','Recorded item'));show(item,d);p.append(d);}return;}if(typeof v==='object'){const dl=node('dl');for(const [k,x]of Object.entries(v)){dl.append(node('dt',k.replaceAll('_',' ')));const dd=node('dd');if(x&&typeof x==='object')show(x,dd);else dd.append(node(/text|source|query|excerpt/.test(k)?'pre':'span',x??'Not recorded'));dl.append(dd);}p.append(dl);return;}p.append(node('p',v));}
function tab(name){for(const n of ['happened','why','code']){$(n).hidden=n!==name;$('tab-'+n).setAttribute('aria-selected',String(n===name));$('tab-'+n).classList.toggle('active',n===name);}}
function select(n){if(!groups.steps.length)return;index=Math.max(0,Math.min(n,groups.steps.length-1));const s=groups.steps[index],desc=describeStep(s);$('position').textContent=`${index+1} / ${groups.steps.length} steps`;$('detail-role').textContent=s.role+(s.turn!==null?' · Turn '+s.turn:'');$('detail-title').textContent=desc.sentence;document.querySelectorAll('.st').forEach(x=>x.classList.toggle('sel',Number(x.dataset.index)===index));for(const id of ['happened','why','code'])$(id).replaceChildren();
 const all=[...s.events,...s.bookkeeping];
 function record(e,p){p.append(node('p',e.offset_seconds==null?'Time not recorded':e.offset_seconds.toFixed(3)+' s from worker start'));if(s.stage===4)p.append(node('p','The full answer is available under View raw result.'));else show(e.detail,p);p.append(node('small','Capture: '+e.pointer));}
 s.events.forEach(e=>record(e,$('happened')));
 if(s.bookkeeping.length){const d=node('details');d.append(node('summary',s.bookkeeping.length+' supporting records'),node('p','Associated by query ID where recorded; otherwise by capture sequence. This does not establish a causal handoff.'));s.bookkeeping.forEach(e=>record(e,d));$('happened').append(d);}
 const ids=[...new Set(all.flatMap(e=>e.evidence_ids||[]))];for(const id of ids){const d=node('details');d.append(node('summary',labels.get(id)||'Evidence'),node('p',id));show(data.evidence?.[id]??'Not recorded',d);$('happened').append(d);}
 const reasons=all.filter(e=>e.reason);if(reasons.length)reasons.forEach(e=>show(e.reason,$('why')));else $('why').append(node('p','Not recorded'));
 const seen=new Set();for(const e of all){if(!e.code)continue;const c=e.code;if(seen.has(c.url))continue;seen.add(c.url);const a=node('a',`${c.file} · ${c.function} · lines ${c.start}–${c.end}`);a.href=c.url;a.target='_blank';a.rel='noopener';$('code').append(a,node('pre',c.source),node('p','Image source commit: '+c.commit));}if(!seen.size)$('code').append(node('p','Code mapping not available'));
 if(s.stage===4){for(const x of data.answer_map?.numbers||[])$('happened').append(node('p',metricValue('number',x.number)+' · '+x.evidence_ids.map(id=>labels.get(id)).join(', ')+' · '+x.status));for(const x of data.answer_map?.arithmetic_checks||[])$('happened').append(node('p',x.expression+' · '+x.status));}
}
function pause(){clearTimeout(clock);clock=null;$('play').textContent='Play';}
function tick(){if(index>=groups.steps.length-1){pause();return;}select(index+1);document.querySelector('.st.sel')?.scrollIntoView({block:'nearest'});clock=setTimeout(tick,1000/Number($('speed').value));}
function render(v){data=v;groups=groupCapture(v);labels=evidenceLabels(v);$('state').textContent='Saved capture / no investigation is running in this view.';for(const [k,val]of Object.entries(v.summary||{})){if(k==='timing')continue;const box=node('div',undefined,'stat');box.append(node('span',k==='cost_microdollars'?'AI cost (USD)':k.replaceAll('_',' ')),node('b',metricValue(k,val)));$('summary').append(box);}
 groups.stages.forEach((stage,i)=>{const card=node('section',undefined,'stage'),head=node('div',undefined,'sh');head.append(node('span',i+1,'n'),node('h2',stage.name));card.append(head);const body=node('div',undefined,'sb flow');let turn=Symbol(),parent=body;
 const req=stage.steps.flatMap(s=>s.events).find(e=>e.captured_event==='REASONING_REQUEST');if(req){const d=req.detail;body.append(node('div',`Orchestrator → ${d.role}: ${d.ticket_fields_in_call?.length??'Not recorded'} recorded ticket field sets; ${d.context_references?.length??'Not recorded'} recorded context references.`,'handoff'));}
 for(const s of stage.steps){if(i===2&&s.turn!==turn){turn=s.turn;parent=node('div',undefined,'turn');parent.append(node('h3',turn===null?'Turn not recorded':'Investigator turn '+turn));body.append(parent);}const desc=describeStep(s),b=node('button',undefined,'st');b.dataset.index=s.index;b.append(node('span',s.kind==='data'?'Data source':s.role,'tag '+s.kind));const text=node('span',desc.sentence,'t');if(desc.value)text.append(node('small',desc.value,'v'));const ids=addedEvidence(s,v);if(ids.length)text.append(node('small',ids.map(id=>labels.get(id)).join(' · ')));b.append(text);b.onclick=()=>{pause();select(s.index);};parent.append(b);}if(!stage.steps.length)body.append(node('p','No separate stage events recorded.'));card.append(body);$('steps').append(card);});
 show(v.limitations,$('limits'));if(groups.unassigned.length){const b=node('button',groups.unassigned.length+' records without an owning step');b.onclick=()=>{tab('happened');$('happened').replaceChildren();$('detail-title').textContent='Unassigned capture records';groups.unassigned.forEach(e=>show(e,$('happened')));};$('limits').append(b);}$('raw-result').textContent=JSON.stringify(v.answer,null,2);tab('happened');select(0);
}
for(const name of ['happened','why','code'])$('tab-'+name).onclick=()=>tab(name);
$('previous').onclick=()=>{pause();select(index-1);};$('next').onclick=()=>{pause();select(index+1);};$('play').onclick=()=>{if(clock)pause();else{$('play').textContent='Pause';clock=setTimeout(tick,1000/Number($('speed').value));}};
const id=new URLSearchParams(location.search).get('investigation');if(!/^[0-9a-f]{32}$/.test(id||'')){$('state').textContent='Open Behind the scenes from a saved investigation.';return;}$('back').href='/?investigation='+id;
fetch('/v1/investigations/'+id+'/inspector',{credentials:'same-origin'}).then(async r=>{if(!r.ok)throw Error(r.status===401?'Sign in to inspect this run.':r.status===403?'This account cannot inspect this run.':'The finished capture is not available.');return r.json();}).then(render).catch(e=>{$('state').textContent=e.message;});
})();
