import json
import unittest
from unittest.mock import Mock
from investigator.adapters.demo_cloud_transport import CloudTransport, input_role_condition


class TransportTests(unittest.TestCase):
    def test_stop_is_execution_specific_and_accepts_empty_202(self):
        self.session.request.return_value.status_code=202
        self.assertTrue(self.transport.stop('job-test-123')['accepted'])
        method,url=self.session.request.call_args.args
        self.assertEqual(method,'POST')
        self.assertIn('/jobs/job-test/executions/job-test-123/stop?',url)
        with self.assertRaises(ValueError):self.transport.stop('../job-dia-graph-scan')
    def setUp(self):
        self.credential = Mock()
        self.credential.get_token.return_value.token = 'never-log-token'
        self.session = Mock()
        self.session.request.return_value.status_code = 201
        self.session.request.return_value.json.return_value = {'name': 'job-test-123'}
        self.transport = CloudTransport(credential=self.credential, session=self.session,
            job_resource='/subscriptions/1234/resourceGroups/test/providers/Microsoft.App/jobs/job-test', account='testaccount')

    def test_existing_template_passes_unchanged_and_status_is_job_scoped(self):
        template = {'containers': [{'image': 'example@sha256:' + 'a'*64}]}
        self.assertEqual(self.transport.start(template), {'name': 'job-test-123'})
        self.assertIs(self.session.request.call_args.kwargs['json'], template)
        self.transport.status('job-test-123')
        self.assertIn('/jobs/job-test/executions/job-test-123?', self.session.request.call_args.args[1])
        with self.assertRaises(ValueError): self.transport.status('../another-job')

    def test_execution_lists_read_only_and_exact_job_scope(self):
        self.session.request.return_value.json.return_value={'value':[]}
        self.assertEqual(self.transport.executions('job-dia-graph-scan'),[])
        args=self.session.request.call_args.args
        self.assertEqual(args[0],'GET')
        self.assertIn('/jobs/job-dia-graph-scan/executions?',args[1])
        with self.assertRaises(ValueError):self.transport.executions('other')
        self.session.request.return_value.json.return_value={'value':[],'nextLink':'more'}
        with self.assertRaisesRegex(ValueError,'INCOMPLETE'):self.transport.executions('job-test')

    def test_input_has_only_approved_fields_and_atomic_create_headers(self):
        result = self.transport.create_input('a'*32, text='Why is the card blank?', config_reference='sha256:'+'b'*64)
        call = self.session.request.call_args
        self.assertEqual(set(json.loads(call.kwargs['data'])), {'text', 'config_reference'})
        self.assertEqual(call.kwargs['headers']['If-None-Match'], '*')
        self.assertEqual(call.kwargs['headers']['x-ms-blob-type'], 'BlockBlob')
        self.assertNotIn('x-ms-tags', call.kwargs['headers'])
        self.assertIn('/captures/demo-kit/inputs/', result['url'])
        with self.assertRaises(ValueError):
            self.transport.create_input('a'*32, text='ticket', config_reference='https://untrusted/config')

    def test_real_upload_preserves_validated_continuation_without_resetting_limits(self):
        from investigator.ticket_continuation import from_capture
        body={'status':'NEEDS_INPUT','question':{'text':'Which field?'},
              'ticket_request_budget':{'used':{'setup':2,'investigation':7}},
              'timing':{'active_ticket_seconds':123},'physical_requests':9}
        continuation=from_capture(body,request_key='saved-run',answer='The overview')
        result=self.transport.create_input('a'*32,text='Question',
            config_reference='sha256:'+'b'*64,continuation=continuation)
        payload=json.loads(self.session.request.call_args.kwargs['data'])
        self.assertEqual(payload['continuation'],continuation)
        self.assertEqual(payload['continuation']['requests']['investigation'],7)
        self.assertIn('/captures/demo-kit/inputs/',result['url'])

    def test_invalid_continuation_never_uploads(self):
        with self.assertRaises(ValueError):
            self.transport.create_input('a'*32,text='Question',
                config_reference='sha256:'+'b'*64,continuation={'requests':{}})
        self.session.request.assert_not_called()

    def test_failure_does_not_leak_body_or_retry_uncertain_submission(self):
        self.session.request.side_effect = RuntimeError('secret in exception')
        with self.assertRaisesRegex(RuntimeError, '^CLOUD_TRANSPORT_UNCERTAIN$'):
            self.transport.start({})
        self.assertEqual(self.session.request.call_count, 1)

    def test_capture_outside_runner_prefix_refused(self):
        for path in ('demo-kit/inputs/a', 'demo-kit/runner/../secret', 'another/a'):
            with self.assertRaises(ValueError): self.transport.capture(path)
        self.session.request.assert_not_called()

    def test_role_condition_excludes_untagged_append(self):
        condition = input_role_condition()
        self.assertIn("AND SubOperationMatches{'Blob.Write.WithTagHeaders'}", condition)
        self.assertIn("StringLike 'demo-kit/inputs/*'", condition)
        self.assertNotIn(' OR ', condition)


if __name__ == '__main__': unittest.main()
