import json,shutil,subprocess,unittest
from pathlib import Path


@unittest.skipUnless(shutil.which('node'),'Node is required for the real display helper')
class ScopeDisplayTests(unittest.TestCase):
    def test_combined_checked_layer_and_multirow_evidence_are_not_lost(self):
        path=Path(__file__).resolve().parents[1]/'apps/demo-kit/v4.js'
        js="const d=require("+json.dumps(str(path))+"),a=require('assert');const t=d.numberTrail({nodes:[]},[{layer:'Silver / Gold',object:'shared table',rows:[{id:1},{id:2}]}]);a.equal(t.items.length,1);a.equal(t.items[0].layer,'Silver / Gold');a.equal(t.items[0].value,null);a.equal(t.items[0].evidenceRows,2);a.match(t.summary,/no total is inferred/);"
        subprocess.check_call(['node','-e',js])
    def label(self,q,scope=None):
        path=Path(__file__).resolve().parents[1]/'apps/demo-kit/scope-label.js'
        js='const label=require('+json.dumps(str(path))+');process.stdout.write(label('+json.dumps(q)+','+json.dumps(scope)+'));'
        return subprocess.check_output(['node','-e',js],text=True)
    def test_unfiltered_recreation_never_becomes_selected_scope(self):
        self.assertEqual(self.label({'purpose':'recreate','text':'EVALUATE ROW("value",[Quantity])'}),'Unfiltered model total')
    def test_query_with_filter_is_not_proof_it_has_the_right_filters(self):
        self.assertIn('not confirmed',self.label({'text':'EVALUATE CALCULATETABLE(ROW("value",[Quantity]), Other[key]=1)'}))
    def test_production_trail_never_copies_unfiltered_model_value_to_report(self):
        script=Path(__file__).resolve().parents[1]/'apps/demo-kit/v4.js'
        js="const d=require("+json.dumps(str(script))+"),a=require('assert'); const g={nodes:[{id:'m',asset_id:'metric',kind:'MEASURE',label:'Count'},{id:'v',kind:'VISUAL',label:'Count card'}],edges:[{source:'v',target:'m'}]}; const q={layer:'Model',purpose:'recreate',asset_ids:['metric'],text:'EVALUATE ROW(\"value\",[Count])',result:{rows:[{value:23}]}};let t=d.numberTrail(g,[q],null,{});a.equal(t.items.find(x=>x.layer==='Report'),undefined);a.equal(t.items.find(x=>x.layer==='Model').scopeLabel,'Unfiltered model total');t=d.numberTrail(g,[q],3,{});a.equal(t.items.find(x=>x.layer==='Report').value,3);a.equal(t.items.find(x=>x.layer==='Report').scopeLabel,'Reported by user');"
        subprocess.check_call(['node','-e',js])

    def test_copied_choice_objects_compare_by_content(self):
        from copy import deepcopy
        scope={'target':'visual','measure':'quantity','filters':[],
               'ask_back_choice':{'report':'report','page':'page','visual':'visual'}}
        self.assertEqual(self.label({'scope_evidence':{'verified':True,**deepcopy(scope)}},scope),'Selected report scope')
        changed=deepcopy(scope);changed['ask_back_choice']['page']='different'
        self.assertIn('not confirmed',self.label({'scope_evidence':{'verified':True,**changed}},scope))

    def test_exact_target_measure_filters_and_ask_back_required(self):
        scope={'target':'visual','measure':'quantity','filters':[{'column':'region','values':['West']}],'ask_back_choice':'chosen-visual'}
        proof={'verified':True,**scope}
        self.assertEqual(self.label({'scope_evidence':proof},scope),'Selected report scope')
        for field,value in [('target','other'),('measure','other'),('filters',[]),('ask_back_choice','other')]:
            self.assertIn('not confirmed',self.label({'scope_evidence':{**proof,field:value}},scope))

class ScopePatchTests(unittest.TestCase):
    def test_only_known_deployed_label_is_patched(self):
        from patch_scope_display import patch
        original="el('p','','Selected report scope: '+(b===null?'BLANK':fmt(b))+'.')"
        changed=patch(original,'/* helper */')
        self.assertIn('diaScopeLabel(comparison.model.query)',changed)
        with self.assertRaises(ValueError):patch('unknown portal version','helper')
        with self.assertRaises(ValueError):patch(original+original,'helper')

if __name__=='__main__':unittest.main()
