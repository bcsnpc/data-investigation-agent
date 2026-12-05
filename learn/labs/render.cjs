'use strict';
// Lab-only cage: imports production renderers; forbids network, writes and child processes.
void process.stdout;void process.stderr;
const deny=()=>{throw Error('LAB_IO_FORBIDDEN')};
const modules=['net','tls','http','https','http2','dns','dgram','child_process'].map(name=>require(name));
for(const m of modules){for(const k of Object.keys(m))if(typeof m[k]==='function')try{m[k]=deny}catch{}
}
global.fetch=deny;global.WebSocket=deny;
const fs=require('fs');for(const k of Object.keys(fs))if(/^(write|append|truncate|unlink|rm|mkdir|rename|copy|link|symlink|chmod|chown|utimes|createWrite)/i.test(k))try{fs[k]=deny}catch{}
for(const k of Object.keys(fs.promises))if(/^(write|append|truncate|unlink|rm|mkdir|rename|copy|link|symlink|chmod|chown|utimes)/i.test(k))fs.promises[k]=deny;
for(const name of ['open','openSync']){const original=fs[name];fs[name]=function(path,flags,...args){if(flags!=='r'&&flags!==0)deny();return original.call(fs,path,flags,...args)}}
const originalOpen=fs.promises.open;fs.promises.open=function(path,flags,...args){if(flags!=='r'&&flags!==0)deny();return originalOpen.call(fs.promises,path,flags,...args)};
const assert=require('assert/strict');const state={case_id:'learning-replay',mode:'REPLAY',saved_date:'2026-12-01'};
const result=JSON.parse(fs.readFileSync(require('path').join(__dirname,'../data/render-result.json'),'utf8'));
const teams=require('../../apps/teams-bot/cards.cjs').card(state,result,'https://example.invalid/saved');
const snow=require('../../apps/servicenow-connector/render.cjs').final(state,result,'https://example.invalid/saved');
assert.equal(teams.type,'AdaptiveCard');assert.ok(JSON.stringify(teams).includes('Replay'));assert.ok(snow.customer.includes('Saved answer'));
console.log('Real Teams renderer: AdaptiveCard, labelled Replay');
console.log('Real ServiceNow renderer: customer and engineer notes, labelled Saved answer');
console.log('Both consume the saved result; no send, API request or AI call');
