"""Display-only regressions: no providers, engine, estate or HTTP calls."""
import json
import subprocess
import unittest
from pathlib import Path

class DisplayTests(unittest.TestCase):
    def test_plain_templates_and_layer_states(self):
        source=Path(__file__).resolve().parents[1]/'apps/demo-kit/demo.js'
        script=r"""
const assert=require('node:assert/strict'),d=require(SOURCE);
const q=(layer,text,rows)=>({layer,text,result:{rows}});
let rows=[q('ordersops','SELECT SUM(CAST([units] AS bigint)) FROM app.rows',[{total:7661}]),q('warehouse_gold_e1b8e1','SELECT SUM([units]) FROM dbo.rows',[{total:8765}]),q('warehouse_silver_e1b8e1','SELECT SUM([units]) FROM dbo.rows',[{total:7661}]),q('warehouse_silver_e1b8e1','SELECT SUM([units]) FROM dbo.rows WHERE product_id=7',[{total:1104}]),q('warehouse_gold_e1b8e1','SELECT COUNT(*) AS duplicated FROM dbo.rows',[{duplicated:46}])];
let b=d.boxes(rows,null);assert.equal(b.Gold.value,8765);assert.equal(b.Silver.value,7661);assert.equal(b.Gold.changed,true);assert.equal(b.Bronze.checked,false);assert.equal(b.Report.checked,false);
assert.equal(d.boxes(rows.slice(0,1),null).Gold.checked,false);assert.equal(d.queryView(q('ordersops','SELECT SUM(units) FROM app.rows',[{total:null}])).metric,null);
assert.equal(d.boxes([rows[0],rows[3]],null).Silver.changed,false);
let payments=[{amount_cents:193926},{amount_cents:-193926},{amount_cents:193926}];b=d.boxes([q('hn_billing','SELECT * FROM app.payment',payments),q('hn_dw','SELECT * FROM dbo.payment',payments)],null);assert.equal(b.Gold.value,1939.26);assert.equal(b['Source app'].value,1939.26);assert.equal(b.Silver.checked,false);assert.equal(b.Model.checked,false);
b=d.boxes([q('ordersops','SELECT * FROM app.rows',[]),q('Application load fixture 20261003','EVALUATE FILTER(table,x=1)',[])],null);assert.equal(b.Model.value,0);assert.equal(b['Source app'].value,0);
b=d.boxes([q('ordersops','SELECT * FROM app.rows',[{units:19},{units:17}])],17);assert.equal(b['Source app'].value,17);
assert.equal(d.clean('Inventory Health e1b8e1'),'Inventory Health');assert.equal(d.clean('query:abcdef123456789:1 native:abcdef123456789 movement_id'), 'movement id');assert.equal(d.clean('HNA-000000113'),'HNA-000000113');assert.equal(d.clean('INSURANCE 193926 cents'),'INSURANCE 193,926 cents');assert.equal(d.fmt(8765),'8,765');
assert.match(d.sentence({phase:'Query',layer:'ordersops',value:null,error:'Timeout'},null),/Timed out, will retry/);
let logs=0;const prior=console.info;console.info=()=>logs++;assert.equal(d.sentence({phase:'new-phase'}),'Working\u2026');assert.equal(logs,1);console.info=prior;
const x=d.summary({explanation:'The number is unchanged. It is read directly.\nHow it is calculated: units is copied.\nCould not decide: Aligned versions are unproven.\nRouting: engineer'},d.boxes([],null));assert.match(x.calculation.join(' '),/copied/);assert.match(x.limits.join(' '),/unproven/);assert.equal(x.routing,'Data engineer');
""".replace('SOURCE',json.dumps(str(source)))
        result=subprocess.run(['node','-e',script],capture_output=True,text=True)
        self.assertEqual(result.returncode,0,result.stderr)

    def test_unsafe_values_are_text_not_html_and_raw_is_explicit(self):
        root=Path(__file__).resolve().parents[1]/'apps/demo-kit'
        js=(root/'demo.js').read_text(encoding='utf8')
        self.assertNotIn('innerHTML',js)
        self.assertIn("new Blob([JSON.stringify(lastResult,null,2)]",js)
        self.assertIn(".textContent=q.text",js)
        self.assertNotIn('JSON.stringify(e.value)',js)
        for label in ['Understand','Find the visual','Trace layers','Check proof','Answer','Show raw JSON']:
            self.assertIn(label,(root/'index.html').read_text(encoding='utf8'))

if __name__=='__main__':unittest.main()
