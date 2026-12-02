'use strict';
// Reuse the portal projection. This module does not interpret evidence or call AI.
const ui=require('../demo-kit/v4.js');
const text=(s,extra={})=>({type:'TextBlock',text:ui.prose(s).replace(/\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b/gi,x=>x.replaceAll('_',' ')),wrap:true,...extra});
function card(state, result, link){
 const final=!!result, failed=['FAILED','STOPPED','CANCELLED'].includes(state.status);
 const body=[text(state.mode==='REPLAY'?'Replay':'Live',{isSubtle:true})];
 const actions=[{type:'Action.OpenUrl',title:'Open full investigation',url:link}];
 if(final){
  result={...result,display:result.display||state.display};
  const verdict=result.verdict||'Unresolved', d=result.display||{}, answer=ui.answerContent(result), sections=ui.sections(result);
  body.push(text(verdict,{weight:'Bolder',color:verdict==='Deviation'?'Attention':verdict==='As designed'?'Good':'Default'}));
  const lead=ui.sentences(answer.lead.join(' '),2);if(lead)body.push(text(lead));
  const qs=d.queries||result.evidence||[], trail=ui.numberTrail(d.graph||{},qs,undefined,d);
  // Only the shared portal projection selects values; no new calculation rules.
  const comparison=ui.comparisonSummary(d.graph||{},qs),a=comparison.source?.value,b=comparison.model?.value;
  if(comparison.comparable)body.push(text(`Reported ${ui.fmt(b)} · Compared ${ui.fmt(a)} · Gap ${ui.fmt(b-a)}`));
  for(const item of trail.items){
   const mark=item.state==='matches'?'✓ match':item.state==='changed'?'changed here':'';
   body.push(text([item.layer,item.value==null?'':ui.fmt(item.value),mark].filter(Boolean).join(' · ')));
  }
  if(sections.routing)body.push(text('Next step: '+ui.routing(sections.routing)));
  if(verdict==='Unresolved'||/business/i.test(sections.routing))for(const line of answer.limits)body.push(text(line));
  // Teams has no portable clipboard action. Show selectable handoff text, not a fake copy operation.
  const handoff=typeof result.handoff==='string'?ui.prose(result.handoff):lead;
  if(handoff)actions.push({type:'Action.ShowCard',title:'Copy handoff',card:{type:'AdaptiveCard',body:[text('Select this text to copy it.'),text(handoff.slice(0,7000))]}});
 }else if(failed){body.push(text(state.status==='STOPPED'?'Investigation stopped.':'The investigation did not finish. Open the portal for its retained capture.'));}
 else if(state.question){
  body.push(text('Waiting for your answer',{weight:'Bolder'}),text(state.question.text));
  for(const field of state.question.fields||[]){
   for(const choice of (field.choices||[]).slice(0,4-actions.filter(a=>a.type==='Action.Submit').length))actions.push({type:'Action.Submit',title:ui.clean(choice.name).slice(0,90),associatedInputs:'none',data:{action:'reply',case_id:state.case_id,question_id:state.question.id,answers:{[field.field]:choice.id}}});
   for(const choice of (field.choices||[]).slice(0,4))if(choice.detail)body.push(text(ui.clean(choice.name)+': '+ui.clean(choice.detail)));
  }
  body.push({type:'Input.Text',id:'reply_text',placeholder:'Or explain in your own words',isMultiline:true,maxLength:2000});
  actions.push({type:'Action.Submit',title:'Send answer',data:{action:'reply',case_id:state.case_id,question_id:state.question.id,answers:{}}});
 }else{
  const phases={'Ticket':0,'Understand':0,'Pick target':1,'Path':2,'Query':2,'Query started':2,'Definition':2,'Finding':3,'Checks':3,'Verdict':4};
  const phase=(state.progress||[]).filter(e=>phases[e.phase]!=null).at(-1)?.phase;
  const step=phases[phase]??0;
  body.push(text('Investigating',{weight:'Bolder'}),{type:'RichTextBlock',inlines:['Understand','Find the visual','Trace layers','Check proof','Answer'].map((t,i)=>({type:'TextRun',text:(i?' → ':'')+t,weight:i===step?'Bolder':'Default',color:i===step?'Accent':'Default'}))});
  const events=state.progress||[];if(events.length)body.push(text(ui.sentence(events.at(-1))));
  const d=state.display||{}, qs=d.queries||[];
  for(const item of ui.numberTrail(d.graph||{},qs,undefined,d).items)body.push(text(item.layer+(item.value==null?'':' · '+ui.fmt(item.value))));
 }
 let value={type:'AdaptiveCard',version:'1.5',body,actions};
 // Conservative bound below the bot-message maximum; remove optional copy panel first.
 if(Buffer.byteLength(JSON.stringify(value))>24000)value.actions=actions.filter(a=>a.type!=='Action.ShowCard');
 if(Buffer.byteLength(JSON.stringify(value))>24000)value={type:'AdaptiveCard',version:'1.5',body:[body[0],text('Open the full investigation to read the complete answer.')],actions:[actions[0]]};
 return value;
}
module.exports={card};
if(require.main===module){let s='';process.stdin.on('data',c=>s+=c);process.stdin.on('end',()=>{const x=JSON.parse(s);console.info=()=>{};process.stdout.write(JSON.stringify(card(x.state,x.result,x.link)));});}
