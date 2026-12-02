/* Portal routing only: no inference about an investigation's answer. */
(function(root){
 const normalize=value=>String(value||'').normalize('NFKC').replace(/\s+/g,' ').trim().toLowerCase();
 function resolve(text,tickets,estates,selected=''){
  const normalized=normalize(text), installed=new Set(estates.map(e=>e.id));
  const exact=tickets.filter(t=>normalize(t.request.text)===normalized&&installed.has(t.request.estate_id));
  const matches=new Set(exact.map(t=>t.request.estate_id));
  const words=' '+normalized.replace(/[^\p{L}\p{N}]+/gu,' ')+' ';
  for(const e of estates)for(const alias of [e.id,e.name]){
   const phrase=normalize(alias).replace(/[^\p{L}\p{N}]+/gu,' ').trim();
   if(phrase&&words.includes(' '+phrase+' '))matches.add(e.id);
  }
  if(selected&&!installed.has(selected))throw Error('Choose an available estate.');
  if(selected&&matches.size===1&&!matches.has(selected))throw Error('The question names a different estate. Please check the estate selection.');
  const estate=selected||(matches.size===1?[...matches][0]:estates.length===1?estates[0].id:null);
  if(!estate)return {estate:null,exact:null};
  return {estate,exact:exact.find(t=>t.request.estate_id===estate)||null};
 }
 root.DiaEstateRouting={resolve};
 if(typeof module!=='undefined')module.exports=root.DiaEstateRouting;
})(globalThis);
