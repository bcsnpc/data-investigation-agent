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
