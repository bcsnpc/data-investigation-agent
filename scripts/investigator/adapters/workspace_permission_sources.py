"""Validate operator-observed native IAM metadata, never infer an absent grant."""
from datetime import datetime,timezone
from ..estate_graph_contract import digest


def workspaces(manifest):
    return sorted({row['asset_id'].removeprefix('fabric://').split('/')[0]
                   for row in manifest.get('layers',[])+manifest.get('resources',[])
                   if row.get('asset_id','').startswith('fabric://')})


def principals(value):
    if isinstance(value,dict):
        result={value['principal_id']} if isinstance(value.get('principal_id'),str) else set()
        for child in value.values():result.update(principals(child))
        return result
    if isinstance(value,list):return set().union(*(principals(child) for child in value)) if value else set()
    return set()


def observe(manifest,*,fetch,audited_principals,memberships=None):
    """Collect through the caller's existing IAM authority, not a fallback reader.

    fetch is the caller's metered, authorized GET transport. API failures must
    raise; no failed item can become an empty, complete access inventory.
    """
    from urllib.parse import urlencode,urlsplit
    def pages(path,key):
        result=[];seen=set()
        while path:
            if path in seen or len(seen)>=100:raise ValueError('WORKSPACE_PERMISSION_PAGINATION_INVALID')
            seen.add(path)
            if path.startswith('https://'):
                url=urlsplit(path)
                if url.scheme!='https' or url.netloc!='api.fabric.microsoft.com' or not url.path.startswith('/v1/'):
                    raise ValueError('WORKSPACE_PERMISSION_CONTINUATION_LEAVES_PROVIDER')
            elif not path.startswith(('workspaces/','admin/workspaces/')):
                raise ValueError('WORKSPACE_PERMISSION_PATH_INVALID')
            value=fetch(path)
            if not isinstance(value,dict) or not isinstance(value.get(key),list):raise ValueError('WORKSPACE_PERMISSION_NATIVE_RESPONSE_REQUIRED')
            result.extend(value[key])
            if len(result)>10000:raise ValueError('WORKSPACE_PERMISSION_METADATA_BOUND')
            path=value.get('continuationUri')
        return result
    receipt={'manifest_hash':digest(manifest),'observed_at':datetime.now(timezone.utc).isoformat(),
             'audited_principals':sorted(set(audited_principals)),'memberships':memberships or {},'workspaces':[]}
    for workspace in workspaces(manifest):
        assignments=pages('workspaces/'+workspace+'/roleAssignments','value')
        items=pages('workspaces/'+workspace+'/items','value');access=[]
        for item in items:
            suffix='?'+urlencode({'type':item['type']}) if item['type'] in ('Report','Dashboard','SemanticModel','App','Dataflow','PaginatedReport') else ''
            details=pages('admin/workspaces/'+workspace+'/items/'+item['id']+'/users'+suffix,'accessDetails')
            access.append({'item':item['id'],'type':item['type'],'access':details,'pagination_complete':True})
        receipt['workspaces'].append({'workspace':workspace,'assignments':assignments,'item_access':access,
                                      'pagination_complete':True,'item_access_complete':True})
    return receipt


def check(manifest,receipt,*,now=None):
    """An effective item permission alone does not identify its grant origin.

    The IAM observer uses its own existing authority. It is never substituted
    for the investigation reader, and this function cannot alter permissions.
    """
    expected=workspaces(manifest)
    if not expected:return {'status':'PASS','workspaces':[],'findings':[]}
    failed={'status':'FAIL','reason':'WORKSPACE_PERMISSION_SOURCES_UNVERIFIED'}
    if not isinstance(receipt,dict) or receipt.get('manifest_hash')!=digest(manifest):return failed
    try:
        observed=datetime.fromisoformat(receipt['observed_at'].replace('Z','+00:00'))
        age=((now or datetime.now(timezone.utc))-observed).total_seconds()
        if not 0<=age<=600:return failed
        identities=set(receipt['audited_principals'])
        if not principals(manifest)<=identities:return failed
        rows=receipt['workspaces']
        if len(rows)!=len(expected) or sorted(row['workspace'] for row in rows)!=expected:return failed
    except (KeyError,TypeError,ValueError):return failed
    findings=[];unverified=[]
    for row in rows:
        if row.get('pagination_complete') is not True or row.get('item_access_complete') is not True:return failed
        declared={a['asset_id'].removeprefix('fabric://').split('/')[1] for a in manifest.get('layers',[])+manifest.get('resources',[])
                  if a.get('asset_id','').startswith('fabric://'+row['workspace']+'/')}
        if not declared<={item['item'] for item in row.get('item_access',[])}:return failed
        for assignment in row.get('assignments',[]):
            principal=assignment['principal'];role=assignment['role']
            if role not in ('Viewer','Contributor','Member','Admin'):return failed
            if role=='Viewer':continue
            if principal['id'] in identities:
                findings.append({'workspace':row['workspace'],'permission':role,'source_status':'RECORDED',
                    'source':{'kind':'direct workspace assignment','assignment_id':assignment['id'],
                              'principal_id':principal['id'],'principal_type':principal['type']}})
            elif principal['type'] in ('Group','EntireTenant'):
                # Effective directory membership has to be observed, not assumed.
                matches=identities if principal['type']=='EntireTenant' else receipt.get('memberships',{}).get(principal['id'])
                if matches is None:unverified.append({'workspace':row['workspace'],'principal_id':principal['id'],'role':role})
                elif identities.intersection(matches):
                    findings.append({'workspace':row['workspace'],'permission':role,'source_status':'RECORDED',
                        'source':{'kind':'public' if principal['type']=='EntireTenant' else 'group',
                                  'principal_id':principal['id'],'assignment_id':assignment['id'],
                                  'via_principals':sorted(identities.intersection(matches))}})
        for item in row.get('item_access',[]):
            if item.get('pagination_complete') is not True:return failed
            for access in item.get('access',[]):
                principal=access['principal'];detail=access['itemAccessDetails']
                permissions=(detail.get('permissions') or [])+(detail.get('additionalPermissions') or [])
                if principal['id'] not in identities and principal['type'] not in ('Group','EntireTenant'):continue
                for permission in permissions:
                    if permission in ('Read','Explore','ReadAll','ReadData','ViewOutput'):continue
                    # New provider permissions are not silently treated as reads.
                    findings.append({'workspace':row['workspace'],'item':item['item'],'permission':permission,
                        'source_status':'UNVERIFIED','effective_principal_id':principal['id'],
                        'reason':'ITEM_ACCESS_API_RECORDS_EFFECTIVE_PERMISSION_NOT_GRANT_ORIGIN'})
    return {'status':'FAIL' if findings or unverified else 'PASS',
            'reason':'WORKSPACE_WRITE_OR_UNVERIFIED_PERMISSION' if findings or unverified else 'NATIVE_PERMISSION_INVENTORY_CHECKED',
            'workspaces':expected,'findings':findings,'unverified_memberships':unverified}
