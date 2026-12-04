"""Remove only recorded connector resources. Never run during setup."""
import argparse
import json
from pathlib import Path
from provision_identity import request, BASE

ROOT=Path(__file__).resolve().parents[2]

def main():
    p=argparse.ArgumentParser();p.add_argument('--processing-disabled',action='store_true');args=p.parse_args()
    if not args.processing_disabled: raise RuntimeError('Disable native outbound processing first')
    r=json.loads((ROOT/'infra/servicenow/azure-resources.json').read_text())
    # Exact task-owned app only. No portal, worker, estate, role or shared vault deletion.
    app=BASE+'/providers/Microsoft.App/containerApps/dia-servicenow-connector'
    request('DELETE',app+'?api-version=2024-03-01')
    for grant in r.get('secret_reader_grants',[]):
        if '/vaults/kv-dia-d5dd7d65/secrets/servicenow-' not in grant['scope']:
            raise RuntimeError('Unexpected grant scope')
        request('DELETE',grant['id']+'?api-version=2022-04-01')
    import subprocess,sys
    subprocess.run([sys.executable,str(ROOT/'infra/servicenow/provision_state.py'),'--remove'],check=True)
    request('DELETE','/v1.0/servicePrincipals/'+r['identity']['principalId']+'/appRoleAssignments/'+r['api_assignment'],graph=True)
    request('DELETE',r['identity']['id']+'?api-version=2023-01-31')
    request('DELETE','/v1.0/applications/'+r['application']['id'],graph=True)
    print('Removed only connector app, own grants, state and identity; portal untouched.')

if __name__=='__main__':main()
