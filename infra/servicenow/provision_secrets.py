"""Create an in-memory webhook secret and secret-scoped reader grants only."""
import json
import secrets
import uuid
from pathlib import Path
import requests
from provision_identity import token, request, BASE

ROOT = Path(__file__).resolve().parents[2]
RECEIPT = ROOT / 'infra/servicenow/azure-resources.json'

def main():
    receipt = json.loads(RECEIPT.read_text())
    url = 'https://kv-dia-d5dd7d65.vault.azure.net/secrets/servicenow-webhook-secret'
    headers = {'Authorization': 'Bearer '+token('https://vault.azure.net')}
    response = requests.get(url+'?api-version=7.4', headers=headers, timeout=30)
    if response.status_code == 404:
        response = requests.put(url+'?api-version=7.4', headers=headers,
            json={'value': secrets.token_urlsafe(48), 'attributes': {'enabled': True},
                  'tags': {'purpose': 'dia-servicenow-webhook'}}, timeout=30)
    if not response.ok: raise RuntimeError('KEY_VAULT_HTTP_'+str(response.status_code))
    receipt['webhook_secret_id'] = response.json()['id']
    role = '/subscriptions/d5dd7d65-1b61-4025-b9f1-5f7b2f8d1ef9/providers/Microsoft.Authorization/roleDefinitions/4633458b-17de-408a-b874-0445c86b69e6'
    grants = []
    for name in ('servicenow-dia-client-id', 'servicenow-dia-client-secret', 'servicenow-webhook-secret'):
        scope = BASE+'/providers/Microsoft.KeyVault/vaults/kv-dia-d5dd7d65/secrets/'+name
        assignment = scope+'/providers/Microsoft.Authorization/roleAssignments/'+str(uuid.uuid5(uuid.NAMESPACE_URL, scope+receipt['identity']['principalId']))
        value = request('PUT', assignment+'?api-version=2022-04-01', {'properties': {
            'roleDefinitionId': role, 'principalId': receipt['identity']['principalId'], 'principalType': 'ServicePrincipal'}})
        check = request('GET', assignment+'?api-version=2022-04-01')['properties']
        if check['principalId'] != receipt['identity']['principalId'] or check['scope'].lower() != scope.lower():
            raise RuntimeError('GRANT_READBACK_MISMATCH')
        grants.append({'id': value['id'], 'scope': scope, 'role': 'Key Vault Secrets User'})
    receipt['secret_reader_grants'] = grants
    RECEIPT.write_text(json.dumps(receipt, indent=2)+'\n')
    print('Three secret-only reader grants verified; no secret values printed.')

if __name__ == '__main__': main()
