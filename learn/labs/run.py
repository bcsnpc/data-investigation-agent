"""Run a single safe lab, a bounded learning shard, or every core lab."""
import argparse,contextlib,io,json,logging,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'learn'));sys.path.insert(0,str(ROOT/'learn/labs'))
from course import MODULES

def entries():
    return {f'{m:02d}_{u:02d}':{'title':unit[1],'selector':unit[2],'module':title}
       for m,(_,title,_,units) in enumerate(MODULES,1) for u,unit in enumerate(units,1)}

def execute(identity,exercise=False):
    from engine import test,special
    item=entries()[identity];selector=item['selector'];out=io.StringIO();started=time.perf_counter()
    with contextlib.redirect_stdout(out):
        print('Lab '+identity+': '+item['title'])
        print('Mode: offline; in-memory ports; no estate/provider connection')
        if selector.startswith('@'):special(selector[1:],exercise)
        else:
            if exercise:
                # A second real negative control, not invented output or a live request.
                controls={
                  '01':'test_round23_reasoning.LoopTests.test_budget_stop_not_mistaken_for_empty_query',
                  '02':'test_investigator_harness.HarnessTests.test_submit_failure_retains_safe_diagnostics_and_never_repeats_start',
                  '03':'test_servicenow_channel.ServiceIdentityTests.test_no_teams_state_stop_or_other_caller',
                  '04':'test_admission_policy.AdmissionPolicyTests.test_reserved_estate_message',
                  '05':'test_demo_v4.PauseTests.test_timeout_uses_recorded_candidate_and_emits_assumption',
                  '06':'test_round23_reasoning.ProviderTests.test_provider_failure_keeps_charge_uncertain',
                  '07':'test_round23_intake_queries.IntakeTests.test_wrong_report_page_or_visual_never_substituted',
                  '08':'test_round23_intake_queries.QueryTests.test_ast_red_team',
                  '09':'test_delivery_references.ReferenceTests.test_failed_query_still_cannot_support_a_successful_finding',
                  '10':'test_slim_delivery_evaluator.SlimEvaluatorTests.test_wrong_question_two_retries_then_safe_handoff_even_with_advisory_flag',
                  '11':'test_estate_graph_static.StaticTests.test_repeated_unsupported_m_partitions_keep_both_original_locations',
                  '12':'test_estate_manifest.ManifestTests.test_closed_keys_missing_roles_audits_scopes_and_references_fail_named',
                  '13':'test_demo_inspector.InspectorTests.test_sensitive_values_never_reach_projection',
                  '14':'test_round23_reasoning.LoopTests.test_unknown_pending_request_is_not_reissued_on_resume',
                  '15':'test_demo_saved_replay.SavedRetryTests.test_other_scope_never_reuses_a_saved_response',
                  '16':'test_saved_target_delivery.SavedTargetDeliveryTests.test_scope_changes_refuse_reuse',
                  '17':'test_no_ticket_hardcoding.NoTicketHardcodingTests.test_estate_answer_guard_checks_nested_fields_not_only_known_totals'}
                selector=controls[identity[:2]]
            count=test(selector)
            print('Real assertion: '+selector)
            print(str(count)+' test passed; expected rejection assertions are successes')
        print('PASS - $0; no live AI, estate read or filesystem write')
    return {'id':identity,'exercise':exercise,'seconds':round(time.perf_counter()-started,6),'output':out.getvalue(),'status':'PASS'}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('lab',nargs='?');parser.add_argument('--list',action='store_true');parser.add_argument('--all',action='store_true');parser.add_argument('--exercise',action='store_true');parser.add_argument('--json',action='store_true');args=parser.parse_args(argv)
    items=entries()
    if args.list:
        for key,v in items.items():print(key+'  '+v['title'])
        return 0
    if not args.all and args.lab not in items:parser.error('Choose a lab ID from --list')
    from safety import install,counts
    install();logging.disable(logging.CRITICAL)
    import hashlib
    hashes=json.loads((ROOT/'learn/data/runtime-hashes.json').read_text(encoding='utf-8'))
    for name,expected in hashes.items():
        actual=hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
        if actual!=expected:raise RuntimeError('PINNED_LAB_SOURCE_CHANGED: '+name)
    results=[]
    for key in items if args.all else [args.lab]:
        try:results.append(execute(key,args.exercise))
        except Exception as exc:
            import traceback
            results.append({'id':key,'status':'FAIL','error':str(exc),'hint':'Check the pinned source, dependencies and lab-only I/O restrictions. Never enable live access to make a lab pass.','trace':traceback.format_exc()})
    if args.json:print(json.dumps({'labs':results,'denied_attempts':counts,'actual_network_calls':0,'actual_filesystem_writes':0},ensure_ascii=True))
    else:
        for r in results:print(r.get('output',r.get('error','')+'\n'+r.get('hint','')))
    return 0 if all(r['status']=='PASS' for r in results) else 1
if __name__=='__main__':raise SystemExit(main())
