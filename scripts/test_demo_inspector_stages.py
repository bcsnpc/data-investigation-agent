import json,subprocess,unittest,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class InspectorStages(unittest.TestCase):
 def run_js(self,events):
  if not shutil.which('node'):self.skipTest('Node not installed')
  code="const m=require('./apps/demo-kit/inspector.js');let d=JSON.parse(process.argv[1]);let g=m.groupCapture(d);console.log(JSON.stringify({g,labels:[...m.evidenceLabels(d)],descriptions:g.steps.map(m.describeStep),added:g.steps.map(s=>m.addedEvidence(s,d))}))"
  return json.loads(subprocess.check_output(['node','-e',code,json.dumps({'events':events,'evidence':{'extra':{}}})],cwd=ROOT,text=True))
 def e(self,t,**d):return {'captured_event':t,'detail':d,'evidence_ids':['e-'+t],'pointer':t}
 def test_actual_turns_query_pair_and_all_records_accounted(self):
  es=[self.e('REASONING_REQUEST',role='Investigator',turn=4),self.e('REASONING_RESPONSE',role='Investigator',turn=4),self.e('QUERY_DISPATCH',id='q'),self.e('QUERY_RESULT',id='q',rows=[{'sum':42}],row_count=1),self.e('DEMO_EVIDENCE_READ',query={'id':'q'}),self.e('REASONING_REQUEST',role='Investigator',turn=7),self.e('STATE_WRITE')]
  r=self.run_js(es);g=r['g'];self.assertEqual([s['turn'] for s in g['steps']],[4,4,7]);self.assertEqual(len(g['steps'][1]['events']),2);self.assertEqual(len(g['steps'][1]['bookkeeping']),1)
  self.assertEqual(sum(len(s['events'])+len(s['bookkeeping']) for s in g['steps'])+len(g['unassigned']),len(es));self.assertEqual(r['descriptions'][1]['value'],'42')
 def test_unknown_role_not_invented_and_labels_stable(self):
  r=self.run_js([self.e('REASONING_REQUEST',role='Unknown',turn=1),self.e('STATE_WRITE')]);self.assertEqual(len(r['g']['steps']),0);self.assertEqual(len(r['g']['unassigned']),2);self.assertEqual([x[1] for x in r['labels']],['E1','E2','E3'])
 def test_advisory_is_not_blocking_and_null_rows_not_zero(self):
  r=self.run_js([self.e('DELIVERY_EVALUATION_CLASSIFIED',approved=False,blocking_failures=[],advisory_failures=['claims']),self.e('QUERY_RESULT',id='q',row_count=None,rows=[])]);self.assertEqual(r['descriptions'][0]['value'],'Advisory findings only');self.assertEqual(r['descriptions'][1]['value'],'')
 def test_native_layer_ids_never_leak_into_step_sentence(self):
  r=self.run_js([self.e('QUERY_RESULT',id='q',layer='native:abcd123456789',rows=[])]);self.assertNotIn('native:',r['descriptions'][0]['sentence'])
 def test_timeout_is_visible_without_exposing_engine_error(self):
  r=self.run_js([self.e('QUERY_RESULT',id='q',status='ERROR',error_type='TimeoutError',row_count=None,rows=[])]);self.assertEqual(r['descriptions'][0]['value'],'Timed out')
 def test_steps_show_only_new_evidence_not_repeated_running_list(self):
  a=self.e('REASONING_REQUEST',role='Investigator',turn=1);b=self.e('QUERY_RESULT',id='q');a['evidence_ids']=['first'];b['evidence_ids']=['first','second'];r=self.run_js([a,b]);self.assertEqual(r['added'],[['first'],['second']])
 def test_no_lanes_or_full_answer_in_main_template(self):
  html=(ROOT/'apps/demo-kit/behind-scenes.html').read_text(encoding='utf-8-sig');self.assertNotIn('id="sequence"',html);self.assertIn('View raw result',html);self.assertEqual(html.count('role="tab"'),3)
if __name__=='__main__':unittest.main()
