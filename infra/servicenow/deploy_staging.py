"""Deploy only disabled connector / zero-traffic web staging. Never promote."""
import argparse
import copy
import json
import re
from pathlib import Path
from provision_identity import request, BASE

ROOT=Path(__file__).resolve().parents[2]
HOST='dia-demo-web---servicenow-staging.ashymoss-7544b38a.southcentralus.azurecontainerapps.io'
PORTAL='https://dia-demo-web.ashymoss-7544b38a.southcentralus.azurecontainerapps.io'

def main():
    p=argparse.ArgumentParser();p.add_argument('kind',choices=['connector','web']);p.add_argument('--image',required=True)
    args=p.parse_args()
    expected='dia-servicenow-connector' if args.kind=='connector' else 'dia-servicenow-web'
    if not re.fullmatch(r'ghcr.io/bcsnpc/data-investigation-agent/'+expected+r'@sha256:[0-9a-f]{64}',args.image):
        raise ValueError('IMMUTABLE_CHANNEL_IMAGE_REQUIRED')
    resources=json.loads((ROOT/'infra/servicenow/azure-resources.json').read_text())
    routing=json.loads((ROOT/'infra/servicenow/routing.json').read_text())
    users=list(routing['callers'].values())
    name='dia-servicenow-connector' if args.kind=='connector' else 'dia-demo-web'
    path=BASE+'/providers/Microsoft.App/containerApps/'+name
    if args.kind=='connector':
        settings={**routing,'instance':'https://dev463539.service-now.com','states':{'in_progress':'2','awaiting_caller':'3','resolved':'6'},
          'estate':'practice-fixture','portal_url':PORTAL,'api_url':'https://'+HOST,
          'api_scope':'api://'+resources['application']['appId']+'/.default',
          'identity_client_id':resources['identity']['clientId'],'vault_url':'https://kv-dia-d5dd7d65.vault.azure.net',
          'db_host':'pg-dia-d5dd7d65.postgres.database.azure.com','db_name':'investigator','db_user':'dia-servicenow-connector','enabled':False}
        payload={'location':'southcentralus','identity':{'type':'UserAssigned','userAssignedIdentities':{resources['identity']['id']:{}}},
          'properties':{'environmentId':BASE+'/providers/Microsoft.App/managedEnvironments/cae-dia-platform','workloadProfileName':'Consumption',
          'configuration':{'activeRevisionsMode':'Single','ingress':{'external':True,'targetPort':8080,'transport':'auto','allowInsecure':False}},
          'template':{'containers':[{'name':'connector','image':args.image,'env':[{'name':'DIA_SERVICENOW_SETTINGS','value':json.dumps(settings)}],
             'resources':{'cpu':0.25,'memory':'0.5Gi'}}],'scale':{'minReplicas':0,'maxReplicas':1,'rules':[{'name':'http','http':{'metadata':{'concurrentRequests':'5'}}}]}}}}
        result=request('PUT',path+'?api-version=2024-03-01',payload)
    else:
        app=request('GET',path+'?api-version=2024-03-01')
        traffic=app['properties']['configuration']['ingress']['traffic']
        live=[r for r in traffic if r.get('weight')==100]
        if len(live)!=1 or live[0]['revisionName']!='dia-demo-web--portal-budget70': raise RuntimeError('LIVE_REVISION_CHANGED_REVIEW_FIRST')
        live_revision=request('GET',path+'/revisions/'+live[0]['revisionName']+'?api-version=2024-03-01')
        template=copy.deepcopy(live_revision['properties']['template'])
        container=template['containers'][0]
        setting=next(e for e in container['env'] if e['name']=='DIA_WEB_SETTINGS')
        settings=json.loads(setting['value'])
        settings['servicenow_service']={'tenant':resources['identity']['tenantId'],'principal_id':resources['identity']['principalId'],
            'client_id':resources['identity']['clientId'],'audience':resources['application']['appId'],'users':users}
        settings['additional_hosts']=list(dict.fromkeys(settings.get('additional_hosts',[])+[HOST]))
        setting['value']=json.dumps(settings);container['image']=args.image
        template['revisionSuffix']='servicenow-'+args.image[-10:]
        configuration=copy.deepcopy(app['properties']['configuration']);configuration['activeRevisionsMode']='Multiple'
        # Preserve the complete existing traffic list. Unlisted new revision receives zero.
        result=request('PATCH',path+'?api-version=2024-03-01',{'properties':{'configuration':configuration,'template':template}})
        (ROOT/'.local/servicenow/staging-rollback.json').write_text(json.dumps({'traffic':traffic,'live_revision':live[0]['revisionName']},indent=2))
    if 'properties' not in result:
        result=request('GET',path+'?api-version=2024-03-01')
    receipt={'resource':path,'image':args.image,'provisioning_state':result['properties'].get('provisioningState'),
        'latest_revision':result['properties'].get('latestRevisionName'),'processing_enabled':False,'traffic_promoted':False}
    (ROOT/('.local/servicenow/'+args.kind+'-deployment.json')).write_text(json.dumps(receipt,indent=2))
    print(json.dumps(receipt))

if __name__=='__main__':main()
