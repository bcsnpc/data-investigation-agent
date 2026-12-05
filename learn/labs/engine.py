"""Run exact pinned tests or lab-only orchestration with in-memory ports."""
from copy import deepcopy
import hashlib,importlib,io,json,sys,unittest
from pathlib import Path
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'scripts'))

def test(selector):
    suite=unittest.defaultTestLoader.loadTestsFromName(selector)
    stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=0).run(suite)
    if not result.wasSuccessful() or result.skipped:raise AssertionError(selector+'\n'+stream.getvalue())
    return result.testsRun

def recorded(exercise=False):
    from test_round23_reasoning import LoopTests,tool
    from test_round23_text_resolver import Tests,proposal
    from investigator.delivery_evaluator import evaluate
    from test_slim_delivery_evaluator import checks
    saved=json.loads((ROOT/'learn/data/recorded-flow.json').read_text(encoding='utf-8'))
    intake=Tests();intake.setUp();intake.model.complete.return_value=saved['intake_response']
    admitted=intake.resolver().resolve(saved['ticket'])
    assert admitted['status']=='READY'
    print('1. Intake role: recorded response -> real Resolver -> READY')
    from investigator.grounded_answers import finding
    fixture=LoopTests();loop=fixture.assemble([],validator=finding);fixture.execute.return_value={'rows':[[950]]}
    loop.context['intake']=admitted
    responses=deepcopy(saved['investigator_responses'])
    if exercise:responses.insert(0,tool('run_sql',{'layer':'gold','query':'DELETE FROM dbo.Items','purpose':'recreate'}))
    def complete(**kwargs):
        response=responses.pop(0)
        # Saved reference marker is bound to the real evidence created by this execution.
        if response['content'][0]['name']=='submit_finding':
            response['content'][0]['input']['evidence_ids']=[loop.queries.records[0]['id']]
        print('   Investigator turn '+str(fixture.model.complete.call_count)+': '+response['content'][0]['name'])
        return response
    fixture.model.complete.side_effect=complete
    result=loop.run()
    assert result['status']=='ANSWERED';assert fixture.execute.call_count==1
    assert not responses
    print('2. Queries: real compiler; one fake data read; repeated query reused')
    assert '950' in result['business']
    print('3. Delivery: real grounded finding binds the query citation and number; partial finding retained')
    reviewer=Mock();reviewer.complete.return_value=saved['evaluator_response']
    review=evaluate(reviewer,{})
    assert review['approved']
    print('4. Evaluator role: recorded response -> real evaluator -> approved')
    print('5. Finish: ANSWERED; '+str(result['model_calls'])+' recorded Investigator calls; zero provider calls')
    print('Scope: core role/tool orchestration, not cloud startup or a live accuracy score')


def special(name,exercise=False):
    from test_round23_intake_queries import QueryTests
    if name=='recorded':return recorded(exercise)
    if name=='dax':
        test('test_round23_intake_queries.QueryTests.test_dax_evaluate_define_var_define_measure')
        test('test_round23_intake_queries.QueryTests.test_dax_rejects_ddl_external_refs_and_multiple_evaluates')
        print('DAX: declared measures accepted; unknown objects, DDL and multiple EVALUATE rejected')
    elif name=='sql_reject':
        test('test_round23_intake_queries.QueryTests.test_sql_is_bound_and_forced_limit')
        test('test_round23_intake_queries.QueryTests.test_ast_red_team')
        print('SQL: bound SELECT accepted; UPDATE, INTO, EXEC and unbound objects rejected')
    elif name=='query_error':
        test('test_round23_intake_queries.QueryTests.test_error_is_visible_two_corrections_then_continue_elsewhere')
        print('Query failure retained; bounded corrections exercised; no estate read')
    elif name=='evidence':
        from investigator.ai_investigation import Investigator
        e=object.__new__(Investigator);e.state={'evidence':{}}
        value={'tool':'synthetic_read','result':{'rows':[{'quantity':7}]}}
        a=e.evidence(value);b=e.evidence(deepcopy(value));assert a==b
        value['result']['rows'][0]['quantity']=8;assert e.evidence(value)!=a
        assert e.state['evidence'][a]['result']['rows'][0]['quantity']==7
        print('Same evidence -> same digest; changed content -> different ID; original retained')
        test('test_delivery_references.ReferenceTests.test_failed_query_still_cannot_support_a_successful_finding')
        print('Citation check: a failed query cannot prove a successful finding')
    elif name=='scan':
        from test_estate_graph_static import StaticTests
        f=StaticTests();saved=json.loads((ROOT/'learn/data/estate-snapshot.json').read_text(encoding='utf-8'))
        graph=f.build(saved)
        assert graph['nodes'] and graph['edges']
        print('Saved synthetic snapshot -> '+str(len(graph['nodes']))+' nodes, '+str(len(graph['edges']))+' edges')
        print('Native definitions retained in memory; no scanner HTTP or current permission claim')
        test('test_estate_graph_static.StaticTests.test_repeated_unsupported_m_partitions_keep_both_original_locations')
        print('Unsupported lineage stays UNKNOWN with its original location')
    elif name=='shard':
        from cloud_offline_worker import partition
        entries=['test_admission_policy.AdmissionPolicyTests.test_normal_has_no_content_input','test_admission_policy.AdmissionPolicyTests.test_reserved_estate_message','test_admission_policy.AdmissionPolicyTests.test_replay_requires_selection','test_admission_policy.AdmissionPolicyTests.test_budget_config_validation']
        chosen=partition(entries,1 if exercise else 0,2)
        for item in chosen:test(item)
        print('Real partition() -> learning shard '+str(1 if exercise else 0)+' of 2 -> '+str(len(chosen))+' tests passed')
        print('This bounded learning shard is not the full eight-shard image gate')
    elif name=='safety':
        import socket,subprocess,shutil
        from safety import LabDenied,renderer_command,audit
        command=[shutil.which('node'),str(ROOT/'learn/labs/render.cjs')]
        assert renderer_command(command) and renderer_command(subprocess.list2cmdline(command))
        assert not renderer_command(command+['extra'])
        assert not renderer_command([command[0],str(ROOT/'another.cjs')])
        # Exercise the Linux launch event without spawning a process.
        audit('os.posix_spawn',(command[0],command,{}))
        for operation in (lambda:socket.getaddrinfo('example.invalid',443),lambda:open(ROOT/'learn/forbidden.tmp','w'),lambda:subprocess.run(['not-a-real-command'])):
            try:operation()
            except LabDenied:pass
            else:raise AssertionError('I/O escaped the lab cage')
        print('Network, filesystem writes and arbitrary child processes refused before action')
    elif name=='hardcoding':
        import audit_ticket_literals as audit
        from unittest.mock import patch
        inventory=json.loads((ROOT/'learn/data/inventory.json').read_text(encoding='utf-8'))
        paths=[Path(x['file']) for x in inventory['files'] if Path(x['file']).suffix in ('.py','.js','.cjs','.json')]
        paths += list((ROOT/'config/estates').glob('*.json'))
        paths=[p.relative_to(ROOT) if p.is_absolute() else p for p in paths]
        with patch.object(audit,'files',return_value=iter(paths)): assert not audit.violations()
        print('Real literal and structural guard passed; file discovery supplied from pinned inventory')
    elif name=='render':
        import subprocess,shutil
        executable=shutil.which('node');assert executable,'Node 24 required for the isolated renderer lab'
        result=subprocess.run([executable,str(ROOT/'learn/labs/render.cjs')],capture_output=True,text=True,encoding='utf-8',timeout=20)
        if result.returncode:raise AssertionError(result.stderr)
        print(result.stdout.strip())
    else:raise ValueError(name)
