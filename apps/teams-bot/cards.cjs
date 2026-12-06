 'use strict';
const ui=require('../demo-kit/v4.js');
const safe=s=>ui.prose(s).replace(/\b[a-z][a-z0-9_]*\s*=\s*(?:true|false)\b/gi,'').replace(/\b(?=[a-f\d]*[a-f])[a-f\d]{9,}\b/gi,'').replace(/[{}]/g,'');
const text=(s,extra={})=>({type:'TextBlock',text:extra.fontType==='Monospace'?safe(s):safe(s).replace(/(?<![\w./:\-])\d{4,}(?![\w./:\-])/g,n=>Number(n)>=1900&&Number(n)<=2100?n:ui.fmt(Number(n))),wrap:true,...extra});
const submit=(title,data)=>({type:'Action.Submit',title,associatedInputs:'none',data});
const table=items=>({type:'Table',firstRowAsHeaders:true,showGridLines:false,columns:[{width:2},{width:1},{width:2}],rows:[
 {type:'TableRow',cells:['Layer','Value','Status'].map(s=>({type:'TableCell',items:[text(s,{weight:'Bolder'})]}))},
 ...items.map(n=>({type:'TableRow',style:n.state==='changed'?'attention':'default',cells:[n.layer,n.value==null?'\u2014':ui.fmt(n.value),({matches:'matches',changed:'changed here',carry:'carries the change'})[n.state]||'checked'].map(s=>({type:'TableCell',items:[text(s)]}))}))]});
function rows(q){
 const data=q.rows||q.result?.rows||[],columns=q.columns||q.result?.columns||[];if(!data.length)return [];
 return data.slice(0,5).map(row=>({type:'FactSet',facts:(Array.isArray(row)?row:Object.values(row)).map((v,i)=>({title:safe(typeof columns[i]==='string'?columns[i]:columns[i]?.name||Object.keys(row)[i]||'Value'),value:safe(typeof v==='number'?ui.fmt(v):String(v)).slice(0,600)}))}));
}
function card(state,result,link){
 const final=!!result,failed=['FAILED','STOPPED','CANCELLED','INTERRUPTED'].includes(state.status),body=[],actions=[];
 const mode=String(state.mode||'').toUpperCase(); const originalDate=state.saved_date||state.started_at; const date=originalDate&&!Number.isNaN(Date.parse(originalDate))?new Date(originalDate).toISOString().slice(0,10)+' (UTC)':originalDate||'date unavailable';
 body.push(text(mode==='REPLAY'?'Saved answer from '+date+' \u00b7 Replay':'Live',{isSubtle:true}));
 const d=result?.display||state.display||{},qs=d.queries||result?.evidence||[],trail=ui.numberTrail(d.graph||{},qs,undefined,d);
 const open={type:'Action.OpenUrl',title:'Open full investigation',url:link};
 if(final){
  result={...result,display:d};const verdict=result.verdict||'Unresolved',answer=ui.answerContent(result),sections=ui.sections(result);
  const nodes=d.graph?.nodes||[], report=nodes.find(n=>n.kind==='REPORT'),visual=nodes.find(n=>n.kind==='VISUAL');
  body.push({type:'Container',style:/deviation/i.test(verdict)?'attention':/as designed/i.test(verdict)?'good':'default',items:[text(verdict,{size:'Large',weight:'Bolder'})]});
  const statedReport=String(state.ticket?.text||'').match(/^(?:In|On)\s+(.+?)(?:,| on the)/i)?.[1]; if(report||visual||statedReport)body.push(text([report?.label||statedReport,visual?.label].filter(Boolean).join(' \u203a ')));
  const filters=d.filters||state.ticket?.filters||String(state.ticket?.text||'').match(/\b(?:select(?:ed)?|with)\s+(.+?)(?:\. |$)/i)?.[1];if(typeof filters==='string'&&filters)body.push(text(filters,{isSubtle:true}));
  const sentences=ui.sentenceParts(answer.lead.join(' '));if(sentences.length)body.push(text(sentences.slice(0,2).join(' '),{size:'Medium',weight:'Bolder'}));if(sentences[2])body.push(text(sentences[2]));
  const comparison=ui.comparisonSummary(d.graph||{},qs);
  if(comparison.comparable){const a=comparison.source.value,b=comparison.model.value;body.push({type:'ColumnSet',columns:[['Report',b],['Compared',a],['Gap',b-a]].map(([label,v])=>({type:'Column',width:'stretch',items:[text(label,{isSubtle:true}),text(ui.fmt(v),{size:'Large',weight:'Bolder',color:label==='Gap'?'Attention':'Default'})]}))});}
  if(trail.items.length)body.push(table(trail.items));
  if(sections.routing)body.push(text('Sent to '+ui.routing(sections.routing)));
  if(answer.limits.length)body.push(text(answer.limits.join(' '),{isSubtle:true}));
  const evidence=qs.slice(0,12).map(q=>({type:'Container',separator:true,items:[text([q.layer,q.object].filter(Boolean).join(' \u00b7 '),{weight:'Bolder'}),text(q.executed_text||q.query||q.text||'Read-only check',{fontType:'Monospace'}),...rows(q)]}));
  const steps=(state.progress||[]).slice(-20).map(e=>text(ui.sentence(e)));
  for(const [label,id,items] of [['Show evidence','evidence',evidence],['Show steps','steps',steps]])if(items.length)body.push({type:'ActionSet',actions:[{type:'Action.ToggleVisibility',title:label,targetElements:[id]}]},{type:'Container',id,isVisible:false,items});
  actions.push(open);
  const handoff=safe(typeof result.handoff==='string'?result.handoff:sections.technical||answer.lead.join(' '));
  if(handoff)actions.push({type:'Action.ShowCard',title:'Copy handoff',card:{type:'AdaptiveCard',version:'1.5',body:[text('Select the handoff below and copy. Teams does not offer a portable clipboard action.',{isSubtle:true}),text(handoff.slice(0,6000))]}});
 }else if(failed){body.push(text(state.status==='STOPPED'?'Investigation stopped.':'The investigation did not finish.',{size:'Large',weight:'Bolder'}),text('This is not an answer to your question. The capture is retained.'));actions.push(open);}
 else if(state.question){
  body.push(text('Waiting for your answer',{isSubtle:true}),text(state.question.text,{weight:'Bolder',size:'Medium'}),text('Choose the exact report below. Selecting a button sends your answer immediately.',{isSubtle:true}));
  const seen=new Set();let count=0; const words=String(state.ticket?.text||'').toLowerCase(); const common=new Set(['report','page','visual','the','and','of','for','model','table']);
  for(const field of state.question.fields||[])for(const choice of field.choices||[]){
   if(choice.matched===false||choice.matches_user_words===false)continue; const tokens=safe(choice.name).toLowerCase().match(/[a-z]{3,}/g)||[]; if(!words||!tokens.some(t=>!common.has(t)&&words.includes(t)))continue;
   const detail=[choice.detail,choice.workspace,choice.page,choice.last_refreshed&&'refreshed '+choice.last_refreshed].filter(Boolean).join(' \u00b7 ');
   const key=field.field+':'+choice.id;if(seen.has(key))continue;seen.add(key);if(count++>=4)continue;
   const name=String(choice.name).replace(/[\r\n]/g,' ').trim();
   const label=name+(detail?' \u00b7 '+String(detail):'')+' \u00b7 Option '+count;
   body.push({type:'ActionSet',actions:[submit(label.slice(0,180),{action:'reply',case_id:state.case_id,question_id:state.question.id,answers:{[field.field]:choice.id}})]});
  }
  body.push({type:'ActionSet',actions:[{type:'Action.ToggleVisibility',title:'Something else',targetElements:['other']}]},
    {type:'Container',id:'other',isVisible:false,items:[{type:'Input.Text',id:'reply_text',placeholder:'Explain in your own words',isMultiline:true,maxLength:2000},{type:'ActionSet',actions:[{type:'Action.Submit',title:'Send answer',data:{action:'reply',case_id:state.case_id,question_id:state.question.id,answers:{}}}]}]},
    {type:'Container',separator:true,items:[{type:'ActionSet',actions:[open]}]});
 }else{
  const phases={'Ticket':0,'Understand':0,'Pick target':1,'Path':2,'Query':2,'Query started':2,'Definition':2,'Finding':3,'Checks':3,'Verdict':4};
  const events=state.progress||[],phase=events.filter(e=>phases[e.phase]!=null).at(-1)?.phase,step=phases[phase]??0;
  body.push(text('Investigating',{size:'Large',weight:'Bolder'}),{type:'ColumnSet',columns:['Understand','Find visual','Trace layers','Check proof','Answer'].map((s,i)=>({type:'Column',width:'stretch',items:[text(s,{weight:i===step?'Bolder':'Default',color:i===step?'Accent':'Default'})]}))},
    text(events.filter(e=>e.phase!=='Heartbeat').length?ui.sentence(events.filter(e=>e.phase!=='Heartbeat').at(-1)):'Checking admission and preparing the investigation.',{weight:'Bolder'}),text('Updates automatically while this investigation runs. No need to submit again.',{isSubtle:true}));
  if(state.elapsed_seconds!=null)body.push(text(ui.fmt(state.elapsed_seconds)+' seconds elapsed',{isSubtle:true}));
  const recent=events.filter(e=>!['Heartbeat','Planning started','Planning finished'].includes(e.phase)).slice(-3);
  if(recent.length)body.push({type:'Container',separator:true,items:[text('Latest checks',{weight:'Bolder'}),...recent.map(e=>text(ui.sentence(e)))]});
  if(trail.items.length)body.push(table(trail.items));actions.push(submit('Refresh status',{action:'status'}),open);
 }
 let value={type:'AdaptiveCard',version:'1.5',body,actions};
 if(Buffer.byteLength(JSON.stringify(value))>24000){value.actions=actions.filter(a=>a.type!=='Action.ShowCard');value.body=body.filter(x=>!['evidence','steps'].includes(x.id)&&!(x.type==='ActionSet'&&x.actions?.some(a=>a.type==='Action.ToggleVisibility')));}
 if(Buffer.byteLength(JSON.stringify(value))>24000)value={type:'AdaptiveCard',version:'1.5',body:[body[0],text('Open the full investigation for the complete answer.')],actions:[open]};
 return value;
}
module.exports={card};
if(require.main===module){let s='';process.stdin.on('data',c=>s+=c);process.stdin.on('end',()=>{const x=JSON.parse(s);console.info=()=>{};process.stdout.write(JSON.stringify(card(x.state,x.result,x.link)));});}
