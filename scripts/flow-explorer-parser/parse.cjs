// Parse, never execute, repository JavaScript. Input arrives over stdin.
const acorn=require('acorn');
let input='';process.stdin.setEncoding('utf8');process.stdin.on('data',s=>input+=s);
process.stdin.on('end',()=>{
 const {source,symbol}=JSON.parse(input),tree=acorn.parse(source,{ecmaVersion:'latest',sourceType:'script',locations:true,allowHashBang:true});
 const found=[];
 function visit(node){
  if(!node||typeof node!=='object')return;
  if(node.type==='FunctionDeclaration'&&node.id?.name===symbol)found.push(node);
  if(node.type==='VariableDeclarator'&&node.id?.name===symbol&&['ArrowFunctionExpression','FunctionExpression'].includes(node.init?.type))found.push(node);
  for(const [k,v]of Object.entries(node)){if(k==='loc')continue;if(Array.isArray(v))v.forEach(visit);else if(v&&typeof v==='object')visit(v)}
 }
 visit(tree);if(found.length!==1)throw Error('Unresolved/ambiguous JavaScript symbol: '+symbol);
 const n=found[0],highlight=new Set([n.loc.start.line]);
 function mark(x){if(!x||typeof x!=='object')return;if(['ReturnStatement','ThrowStatement'].includes(x.type))highlight.add(x.loc.start.line);for(const [k,v]of Object.entries(x)){if(k==='loc')continue;if(Array.isArray(v))v.forEach(mark);else if(v&&typeof v==='object')mark(v)}}mark(n);
 console.log(JSON.stringify({start:n.loc.start.line,end:n.loc.end.line,highlight:[...highlight].sort((a,b)=>a-b)}));
});
