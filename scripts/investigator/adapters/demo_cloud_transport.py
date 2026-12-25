"""Cloud-only transport for the existing runner; no investigation implementation.

Credentials are injected or obtained from the app's managed identity. No CLI
session, account key, SAS or provider credential is used by this adapter.
"""
import base64
import hashlib
import json
import re
from urllib.parse import quote


class CloudTransport:
    def __init__(self, *, credential, session, job_resource, account, container='captures'):
        if not re.fullmatch(r'/subscriptions/[0-9a-f-]+/resourceGroups/[\w-]+/providers/Microsoft.App/jobs/[\w-]+', job_resource):
            raise ValueError('JOB_RESOURCE_REQUIRED')
        if not re.fullmatch('[a-z0-9]{3,24}', account):
            raise ValueError('STORAGE_ACCOUNT_REQUIRED')
        if container not in ('captures', 'dia-inputs'):
            raise ValueError('INPUT_CONTAINER_NOT_APPROVED')
        self.credential, self.session = credential, session
        self.job, self.account, self.container = job_resource, account, container

    @classmethod
    def managed_identity(cls, *, client_id, **kwargs):
        from azure.identity import ManagedIdentityCredential
        import requests
        return cls(credential=ManagedIdentityCredential(client_id=client_id),
                   session=requests.Session(), **kwargs)

    def _request(self, method, url, scope, **kwargs):
        token = self.credential.get_token(scope).token
        headers = dict(kwargs.pop('headers', {}), Authorization='Bearer ' + token)
        # Never include response text, headers, URL query strings or credentials
        # in exceptions. In particular, never retry an uncertain job submission.
        try:
            response = self.session.request(method, url, headers=headers, timeout=(10, 90), **kwargs)
        except Exception:
            raise RuntimeError('CLOUD_TRANSPORT_UNCERTAIN') from None
        if response.status_code >= 400:
            raise RuntimeError('CLOUD_HTTP_' + str(response.status_code))
        return response

    def job_definition(self):
        return self._arm('GET', '')

    def start(self, execution_template):
        """Accept the existing runner's already validated execution template."""
        return self._arm('POST', '/start', json=execution_template)

    def executions(self, job_name):
        allowed=(self.job.rsplit('/',1)[-1], 'job-dia-graph-scan')
        if job_name not in allowed:raise ValueError('CLOUD_EXECUTION_LIST_SCOPE_REFUSED')
        resource=self.job.rsplit('/',1)[0]+'/'+job_name
        response=self._request('GET','https://management.azure.com'+resource+'/executions?api-version=2024-03-01',
            'https://management.azure.com/.default')
        value=response.json()
        if value.get('nextLink'):raise ValueError('CLOUD_EXECUTION_LIST_INCOMPLETE')
        return value['value']

    def status(self, execution_name):
        if not re.fullmatch('[a-zA-Z0-9-]{1,100}', execution_name):
            raise ValueError('EXECUTION_NAME_INVALID')
        return self._arm('GET', '/executions/' + execution_name)

    def stop(self, execution_name):
        if not re.fullmatch('[a-zA-Z0-9-]{1,100}', execution_name):
            raise ValueError('EXECUTION_NAME_INVALID')
        # Named execution only. Never use the job-wide stop endpoint.
        response=self._request('POST','https://management.azure.com'+self.job+
            '/executions/'+execution_name+'/stop?api-version=2025-07-01',
            'https://management.azure.com/.default')
        return {'accepted':response.status_code in (200,202)}

    def _arm(self, method, suffix, **kwargs):
        response = self._request(method, 'https://management.azure.com' + self.job + suffix + '?api-version=2024-03-01',
                                 'https://management.azure.com/.default', **kwargs)
        return response.json()

    def create_input(self, identity, *, text, config_reference, screenshot=None, continuation=None):
        if not re.fullmatch('[0-9a-f]{32}', identity):
            raise ValueError('INPUT_ID_INVALID')
        if not isinstance(text, str) or not 0 < len(text) <= 150000:
            raise ValueError('INPUT_TEXT_BOUND')
        # Only immutable, locally admitted config IDs, never arbitrary URLs or
        # mutable caller-provided configuration documents.
        if not re.fullmatch('sha256:[0-9a-f]{64}', config_reference):
            raise ValueError('IMMUTABLE_CONFIG_REFERENCE_REQUIRED')
        payload = dict(text=text, config_reference=config_reference)
        if continuation is not None:
            from ..ticket_continuation import validate
            payload['continuation'] = validate(continuation)
        if screenshot is not None:
            if not isinstance(screenshot, str) or len(screenshot) > 12000000:
                raise ValueError('SCREENSHOT_BOUND')
            try:
                decoded = base64.b64decode(screenshot, validate=True)
            except ValueError:
                raise ValueError('SCREENSHOT_ENCODING') from None
            if not decoded.startswith((b'\x89PNG\r\n\x1a\n', b'\xff\xd8\xff')):
                raise ValueError('SCREENSHOT_FORMAT')
            payload['screenshot'] = screenshot
        raw = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf8')
        path = 'demo-kit/inputs/' + identity + '.json'
        url = f'https://{self.account}.blob.core.windows.net/{self.container}/{path}'
        self._request('PUT', url, 'https://storage.azure.com/.default', data=raw, headers={
            'x-ms-version': '2023-11-03', 'x-ms-blob-type': 'BlockBlob',
            'If-None-Match': '*',
            'Content-Type': 'application/json; charset=utf-8',
            'Content-MD5': base64.b64encode(hashlib.md5(raw).digest()).decode('ascii')})
        return dict(url=url, sha256=hashlib.sha256(raw).hexdigest(), size=len(raw))

    def capture(self, path):
        if not path.startswith('demo-kit/runner/') or any(x in path for x in ('..', '?', '#', '\\')):
            raise ValueError('CAPTURE_PATH_NOT_APPROVED')
        url = f'https://{self.account}.blob.core.windows.net/captures/' + quote(path, safe='/')
        return self._request('GET', url, 'https://storage.azure.com/.default',
                             headers={'x-ms-version': '2023-11-03'}).content

    def list_captures(self, prefix):
        if not prefix.startswith('demo-kit/runner/') or any(x in prefix for x in ('..', '?', '#', '\\')):
            raise ValueError('CAPTURE_PATH_NOT_APPROVED')
        url = f'https://{self.account}.blob.core.windows.net/captures?restype=container&comp=list&prefix=' + quote(prefix, safe='')
        return self._request('GET', url, 'https://storage.azure.com/.default',
                             headers={'x-ms-version':'2023-11-03'}).content


def input_role_condition():
    """No unconditional grant: only create-capable operations in the input path.

    Blob.Write.WithTagHeaders excludes Append Block, which otherwise shares the
    add/action permission. Overwrite requires write, absent from the role.
    """
    return """(ActionMatches{'Microsoft.Storage/storageAccounts/blobServices/containers/blobs/add/action'}
AND SubOperationMatches{'Blob.Write.WithTagHeaders'}
AND @Resource[Microsoft.Storage/storageAccounts/blobServices/containers/blobs:path] StringLike 'demo-kit/inputs/*')"""


def capture_role_condition():
    return """(ActionMatches{'Microsoft.Storage/storageAccounts/blobServices/containers/blobs/read'}
AND ((SubOperationMatches{'Blob.List'}
AND @Request[Microsoft.Storage/storageAccounts/blobServices/containers/blobs:prefix] StringLike 'demo-kit/runner/*')
OR (!(SubOperationMatches{'Blob.List'})
AND @Resource[Microsoft.Storage/storageAccounts/blobServices/containers/blobs:path] StringLike 'demo-kit/runner/*')))"""
