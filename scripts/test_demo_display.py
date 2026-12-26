"""Display-only regressions: no providers, engine, estate or HTTP calls."""
import json
import subprocess
import unittest
from pathlib import Path

class DisplayTests(unittest.TestCase):
    def test_layer_bindings_follow_captured_metadata_and_reset_between_estates(self):
        root=Path(__file__).resolve().parents[1]
        script=r"""
const a=require('node:assert/strict'),legacy=require(LEGACY),v5=require(V5);
a.equal(legacy.role('ordersops'),'Check');
legacy.setLayerBindings({layers:{'unfamiliar-reader':'Source app','another-reader':'Gold'}});
a.equal(legacy.role('unfamiliar-reader'),'Source app');a.equal(legacy.role('another-reader'),'Gold');
const q=(layer)=>({layer,text:'SELECT SUM(amount)',result:{rows:[{total:23}]}});
a.equal(legacy.boxes([q('unfamiliar-reader')],null)['Source app'].value,23);
legacy.setLayerBindings({layers:{'another-reader':'Bronze'}});
a.equal(legacy.role('another-reader'),'Bronze');a.equal(legacy.role('unfamiliar-reader'),'Check');
const graph={nodes:[]},query={...q('Gold'),object:'arbitrary_database / other_schema.changed_name',asset_ids:['renamed']};
const trail=v5.numberTrail(graph,[query],null,{});a.equal(trail.items[0].layer,'Gold');a.equal(trail.items[0].value,23);
""".replace('LEGACY',json.dumps(str(root/'apps/demo-kit/demo.js'))).replace('V5',json.dumps(str(root/'apps/demo-kit/v4.js')))
        result=subprocess.run(['node','-e',script],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_saved_ratio_display_uses_visual_binding_and_preserves_decimals(self):
        root=Path(__file__).resolve().parents[1]
        script=r"""
const a=require('node:assert/strict'),d=require(SOURCE),p=require(FIXTURE);
const trail=d.numberTrail(p.graph,p.queries,null,p);
a.deepEqual(trail.items.map(x=>[x.layer,x.name,x.value]),[['Model','Inbound Fraction',0.6174496644295302]]);
const drawer=d.drawerNodes(p.graph,p.queries,null,p);a.equal(drawer.find(x=>x.label==='Handled Quantity').value,149);a.equal(drawer.find(x=>x.label==='Inbound Quantity').value,92);a.equal(drawer.find(x=>x.label==='Inbound Fraction').value,0.6174496644295302);
const answer=d.answerContent({display:p}).lead.join(' ');
a.match(answer,/92 of the 149/);a.match(answer,/0.6174/);a.match(answer,/0.62/);a.match(answer,/0.67.*6 of 9/);
a.equal(d.sentences('The share is 0.62 for this selection. Next sentence.',1),'The share is 0.62 for this selection.');
p.queries[1].rows[0]['[Inbound Fraction]']=null;
a.equal(d.recreatedMetric(p.graph,p.queries).value,null);
delete p.queries[1].rows[0]['[Inbound Fraction]'];
a.equal(d.recreatedMetric(p.graph,p.queries),null);
// Keep the checked model layer, without substituting a different measure's value.
let checked=d.numberTrail(p.graph,p.queries).items;
a.equal(checked.length,1);a.equal(checked[0].layer,'Model');a.equal(checked[0].value,null);a.ok(checked[0].evidenceRows>0);
a.equal(d.comparisonSummary(p.graph,p.queries).model,null);
p.graph.edges=[];checked=d.numberTrail(p.graph,p.queries).items;a.equal(checked.length,1);a.equal(checked[0].value,null);
a.deepEqual(d.answerContent({display:{conclusion:{direct_answer:'Unproven 0.99.'},queries:[]}}).lead,[]);
""".replace('SOURCE',json.dumps(str(root/'apps/demo-kit/v4.js'))).replace('FIXTURE',json.dumps(str(root/'tests/fixtures/demo-receipt-share-display.json')))
        result=subprocess.run(['node','-e',script],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_selected_blank_does_not_become_record_value_or_zero_gap(self):
        source=Path(__file__).resolve().parents[1]/'apps/demo-kit/v4.js'
        script=r"""
const assert=require('node:assert/strict'),d=require(SOURCE);
const graph={nodes:[{kind:'MEASURE',layer:'Model',label:'Volume',asset_id:'measure'},{kind:'VISUAL',layer:'Report',label:'Volume card'}]};
const qs=[{layer:'Source app',purpose:'record',object:'app.events',text:'SELECT * FROM events',result:{rows:[{units:9,event_day:'2030-04-03'}]}},
{layer:'Model',purpose:'recreate',asset_ids:['measure'],text:'EVALUATE ROW(...)',result:{rows:[{'[Volume]':null,'[Volume_anyday]':9}]}},
{layer:'Model',purpose:'compare',asset_ids:['measure'],text:'EVALUATE ROW(...)',result:{rows:[{'[Other_scope]':9}]}}];
const c=d.comparisonSummary(graph,qs);assert.equal(c.model.value,null);assert.equal(c.comparable,false);
const t=d.numberTrail(graph,qs);assert.equal(t.items.find(x=>x.layer==='Model').value,null);assert.equal(t.items.find(x=>x.layer==='Report'),undefined);assert.match(t.summary,/blank/);
const original='Bronze and Silver field values were not fetched.';
const rows=['Bronze','Silver'].map(layer=>({layer,result:{rows:[{quantity:9,day:'2030-04-03'}]}}));
assert.match(d.checkedLimitations([original],rows)[0],/original answer flags/);
assert.equal(d.checkedLimitations(['The payer field was not fetched.'],rows)[0],'The payer field was not fetched.');
assert.equal(d.checkedLimitations([original],rows.slice(0,1))[0],original);
""".replace('SOURCE',json.dumps(str(source)))
        result=subprocess.run(['node','-e',script],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_plain_templates_and_layer_states(self):
        source=Path(__file__).resolve().parents[1]/'apps/demo-kit/demo.js'
        script=r"""
const assert=require('node:assert/strict'),d=require(SOURCE);
d.setLayerBindings({layers:{'ordersops':'Source app','warehouse_gold_e1b8e1':'Gold','warehouse_silver_e1b8e1':'Silver','hn_dw':'Gold','hn_billing':'Source app','Application load fixture 20261003':'Model'}});
const q=(layer,text,rows)=>({layer,text,result:{rows}});
let rows=[q('ordersops','SELECT SUM(CAST([units] AS bigint)) FROM app.rows',[{total:7661}]),q('warehouse_gold_e1b8e1','SELECT SUM([units]) FROM dbo.rows',[{total:8765}]),q('warehouse_silver_e1b8e1','SELECT SUM([units]) FROM dbo.rows',[{total:7661}]),q('warehouse_silver_e1b8e1','SELECT SUM([units]) FROM dbo.rows WHERE product_id=7',[{total:1104}]),q('warehouse_gold_e1b8e1','SELECT COUNT(*) AS duplicated FROM dbo.rows',[{duplicated:46}])];
let b=d.boxes(rows,null);assert.equal(b.Gold.value,8765);assert.equal(b.Silver.value,7661);assert.equal(b.Gold.changed,true);assert.equal(b.Bronze.checked,false);assert.equal(b.Report.checked,false);
const pairs=q('hn_dw','SELECT COUNT(DISTINCT mpi_patient_id), COUNT(DISTINCT patient_id) FROM dbo.mart_encounter',[{distinct_mpi:57764,distinct_patient_id:58332,rows_observed:249575,null_mpi:0}]);const diag=q('hn_dw','SELECT COUNT(*) FROM dbo.mart_encounter WHERE patient_id<>mpi_patient_id',[{merged_patient_ids:577}]);assert.equal(d.boxes([pairs,diag],57764).Gold.value,57764);assert.match(d.queryView(diag).title,/merged patient/);assert.doesNotMatch(d.queryView(diag).title,/movement/);assert.match(d.queryView(pairs,57764).result,/58,332/);
assert.equal(d.boxes(rows.slice(0,1),null).Gold.checked,false);assert.equal(d.queryView(q('ordersops','SELECT SUM(units) FROM app.rows',[{total:null}])).metric,null);
assert.equal(d.boxes([rows[0],rows[3]],null).Silver.changed,false);
let payments=[{amount_cents:193926},{amount_cents:-193926},{amount_cents:193926}];b=d.boxes([q('hn_billing','SELECT * FROM app.payment',payments),q('hn_dw','SELECT * FROM dbo.payment',payments)],null);assert.equal(b.Gold.value,1939.26);assert.equal(b['Source app'].value,1939.26);assert.equal(b.Silver.checked,false);assert.equal(b.Model.checked,false);
b=d.boxes([q('ordersops','SELECT * FROM app.rows',[]),q('Application load fixture 20261003','EVALUATE FILTER(table,x=1)',[])],null);assert.equal(b.Model.value,0);assert.equal(b['Source app'].value,0);
b=d.boxes([q('ordersops','SELECT * FROM app.rows',[{units:19},{units:17}])],17);assert.equal(b['Source app'].value,17);
assert.equal(d.clean('Inventory Health e1b8e1'),'Inventory Health');assert.equal(d.clean('query:abcdef123456789:1 native:abcdef123456789 movement_id'), 'movement id');assert.equal(d.clean('HNA-000000113'),'HNA-000000113');assert.equal(d.clean('Movement 900099'),'Movement 900099');assert.equal(d.clean('INSURANCE 193926 cents'),'INSURANCE 193,926 cents');assert.equal(d.fmt(8765),'8,765');
assert.match(d.sentence({phase:'Query',layer:'ordersops',value:null,error:'Timeout'},null),/Timed out, will retry/);
let logs=0;const prior=console.info;console.info=()=>logs++;assert.equal(d.sentence({phase:'new-phase'}),'Working\u2026');assert.equal(logs,1);console.info=prior;
const x=d.summary({explanation:'The number is unchanged. It is read directly.\nHow it is calculated: units is copied.\nCould not decide: Aligned versions are unproven.\nRouting: engineer'},d.boxes([],null));assert.match(x.calculation.join(' '),/copied/);assert.match(x.limits.join(' '),/unproven/);assert.equal(x.routing,'Data engineer');
""".replace('SOURCE',json.dumps(str(source)))
        result=subprocess.run(['node','-e',script],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_lineage_drawer_and_compact_limitations(self):
        source=Path(__file__).resolve().parents[1]/'apps/demo-kit/v4.js'
        script=r"""
const assert=require('node:assert/strict'),d=require(SOURCE);
assert.equal(d.objectName('warehouse gold / dbo.movement_values'),'movement_values');
const nodes=[{id:'v',layer:'Report',kind:'VISUAL',label:'Movement Units'},{id:'m',layer:'Model',kind:'MEASURE',label:'Handled Quantity'},{id:'t',layer:'Model',kind:'TABLE',label:'Activity'},{id:'c',layer:'Model',kind:'COLUMN',label:'movement_id'},{id:'u',layer:'Model',label:'product_name'},{id:'g',layer:'Gold',kind:'TABLE',label:'dbo.movement_values'}];
assert.deepEqual(d.drawerNodes({nodes,edges:[]},[],null).map(n=>n.id),['v','m','t','g']);
const result={display:{conclusion:{undecided:['established=false.','coverage_complete=true.','The date could not be confirmed.','The earlier version was unavailable.','Another limitation.']}}};
const text=d.answerContent(result);assert.equal(text.limits.length,2);assert.doesNotMatch(text.limits.join(' '),/=true|=false|[a-z]+_[a-z]+/);assert.match(text.allLimits.join(' '),/established=false/);
""".replace('SOURCE',json.dumps(str(source)))
        result=subprocess.run(['node','-e',script],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_number_trail_excludes_fields_and_side_inputs(self):
        source=Path(__file__).resolve().parents[1]/'apps/demo-kit/v4.js'
        script=r"""
const assert=require('node:assert/strict'),d=require(SOURCE);
const q=(layer,object,value,ids,purpose='compare')=>({layer,object,purpose,text:'SELECT SUM(amount)',asset_ids:ids,result:{rows:[{total:value}]}});
const graph={nodes:[{layer:'Model',kind:'MEASURE',asset_id:'measure',label:'Net total'},{layer:'Model',kind:'COLUMN',asset_id:'field',label:'category'},{layer:'Report',kind:'VISUAL',label:'Net card'},{layer:'Build step',kind:'QUERY_STEP',label:'Build'}]};
const qs=[q('Source app','source.transactions',10,['source']),q('Silver','silver.transactions',10,['silver']),q('Gold','gold.transactions',12,['gold']),q('Model','Model / category / Net total',12,['measure','field'],'recreate'),q('Silver','silver.lookup',99,['lookup'],'lookup')];
const view={conclusion:{direct_answer:'The join duplicates transactions.'},definitions:[{object:'build.sql',text:'SELECT * FROM transactions JOIN rates ON transactions.key=rates.key'}]};
const t=d.numberTrail(graph,qs,12,view);assert.equal(t.items.length,6);assert.equal(t.items.find(x=>x.layer==='Model').name,'Net total');assert.equal(t.items.find(x=>x.layer==='Report').name,'Net card');assert.equal(t.items.find(x=>x.layer==='Silver').value,10);assert.equal(t.items.find(x=>x.layer==='Gold').state,'changed');assert.equal(t.items.find(x=>x.layer==='Model').state,'carry');assert.equal(t.items.find(x=>x.layer==='Build step').state,'changed');assert.equal(t.items.find(x=>x.layer==='Source app').state,'matches');assert(!t.items.some(x=>x.name==='category'||x.name==='silver.lookup'));assert.equal(d.numberTrail(graph,[],12,{}).items.length,0);view.definitions=[{object:'load.py',text:"valued.write.save('transactions')"}];assert(d.numberTrail(graph,qs,12,view).items.some(x=>x.layer==='Build step'));graph.nodes.push({id:'gold',asset_id:'gold',layer:'Gold'},{id:'build',layer:'Build step'},{id:'rates',asset_id:'rates',layer:'Silver'});graph.edges=[{source:'gold',target:'build'},{source:'build',target:'rates'}];qs.push({layer:'Silver',object:'silver.rates',purpose:'compare',asset_ids:['rates'],text:'SELECT * FROM rates',result:{rows:[{version:1},{version:2}]}});assert.equal(d.numberTrail(graph,qs,12,view).items.find(x=>x.layer==='Build step').side,'joins silver.rates');view.definitions=[];assert(!d.numberTrail(graph,qs,12,view).items.some(x=>x.layer==='Build step'));
""".replace('SOURCE',json.dumps(str(source)))
        result=subprocess.run(['node','-e',script],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_kept_new_questions_are_persisted_without_answer_or_saved_intake(self):
        root=Path(__file__).resolve().parents[1]
        entries=json.loads((root/'demo/new-questions.json').read_bytes())
        result=json.loads((root/'docs/demo-new-questions-results.json').read_bytes())
        self.assertEqual({x['id'] for x in entries},{x['id'] for x in result['rows'] if x['kept']})
        self.assertEqual(len(entries),3)
        for row in entries:
            self.assertEqual(row['group'],'New questions')
            self.assertEqual(set(row),{'id','group','label','request'})
            self.assertEqual(set(row['request']),{'estate_id','mode','requester','text'})
            self.assertNotRegex(row['request']['text'],r'\b(?:dbo|app)\.|native:|query:|_')
            self.assertEqual(row['request']['mode'],'replay')

    def test_unsafe_values_are_text_not_html_and_raw_is_explicit(self):
        root=Path(__file__).resolve().parents[1]/'apps/demo-kit'
        js=(root/'demo.js').read_text(encoding='utf8')
        self.assertNotIn('innerHTML',js)
        self.assertIn("new Blob([JSON.stringify(lastResult,null,2)]",js)
        self.assertIn(".textContent=q.text",js)
        self.assertNotIn('JSON.stringify(e.value)',js)
        self.assertIn("document.createElement('optgroup')",js)
        self.assertIn("g.label=clean(t.group)",js)
        # The active v5 entry point renders steps and the explicit raw button dynamically.
        html=(root/'index.html').read_text(encoding='utf8')
        active=(root/'v4.js').read_text(encoding='utf8')
        self.assertIn('src="/v4.js"',html)
        self.assertNotIn('innerHTML',active)
        self.assertIn('new Blob([JSON.stringify(lastResult,null,2)]',active)
        for label in ['Understand','Find the visual','Trace layers','Check proof','Answer','View raw result']:
            self.assertIn(label,active)

if __name__=='__main__':unittest.main()
