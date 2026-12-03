"""Provision only the approved connector's own application and managed identity.

No portal settings, traffic, existing identity, estate or ServiceNow writes.
Run from repository root with the already signed-in Azure owner CLI.
"""
import json
import subprocess
import uuid
from pathlib import Path
import requests

SUB = 'd5dd7d65-1b61-4025-b9f1-5f7b2f8d1ef9'
BASE = '/subscriptions/'+SUB+'/resourceGroups/rg-dia-platform'
OUT = Path('infra/servicenow/azure-resources.json')
AZ = Path('.local/azure-cli-env/Scripts/python.exe')
receipt = json.loads(OUT.read_text()) if OUT.exists() else {}


def token(resource):
    result = subprocess.run([str(AZ),'-m','azure.cli','account','get-access-token',
        '--resource',resource,'-o','json'],capture_output=True,check=True)
    return json.loads(result.stdout)['accessToken']


def request(method, path, body=None, *, graph=False):
    origin = 'https://graph.microsoft.com' if graph else 'https://management.azure.com'
    r = requests.request(method,origin+path,json=body,
        headers={'Authorization':'Bearer '+token(origin+'/' )},timeout=60)
    if not r.ok: raise RuntimeError('PROVISION_HTTP_'+str(r.status_code))
    return r.json() if r.content else {}


def save(): OUT.write_text(json.dumps(receipt,indent=2)+'\n')


def main():
    if 'application' not in receipt:
        found=request('GET',"/v1.0/applications?$filter=displayName%20eq%20'dia-servicenow-connector'&$select=id",graph=True)
        if found['value']: raise RuntimeError('UNRECORDED_APPLICATION_INSPECT_FIRST')
        role=str(uuid.uuid4())
        app=request('POST','/v1.0/applications',{'displayName':'dia-servicenow-connector',
            'signInAudience':'AzureADMyOrg','api':{'requestedAccessTokenVersion':2},
            'appRoles':[{'id':role,'allowedMemberTypes':['Application'],'description':'DIA API for configured ServiceNow callers only',
                         'displayName':'DIA service access','isEnabled':True,'value':'DIA.Invoke'}]},graph=True)
        receipt['application']={k:app[k] for k in ('id','appId')};receipt['role_id']=role;save()
    app=receipt['application']
    if not receipt.get('audience_configured'):
        request('PATCH','/v1.0/applications/'+app['id'],{'identifierUris':['api://'+app['appId']]},graph=True)
        receipt['audience_configured']=True;save()
    if 'service_principal' not in receipt:
        value=request('POST','/v1.0/servicePrincipals',{'appId':app['appId'],'appRoleAssignmentRequired':True},graph=True)
        receipt['service_principal']=value['id'];save()
    if 'identity' not in receipt:
        resource=BASE+'/providers/Microsoft.ManagedIdentity/userAssignedIdentities/dia-servicenow-connector'
        value=request('PUT',resource+'?api-version=2023-01-31',{'location':'southcentralus'})
        receipt['identity']={'id':value['id'],**value['properties']};save()
    mi=receipt['identity']
    if 'api_assignment' not in receipt:
        value=request('POST','/v1.0/servicePrincipals/'+mi['principalId']+'/appRoleAssignments',
            {'principalId':mi['principalId'],'resourceId':receipt['service_principal'],'appRoleId':receipt['role_id']},graph=True)
        receipt['api_assignment']=value['id'];save()
    print('Connector identity and its own API audience recorded; portal unchanged.')


if __name__=='__main__': main()
