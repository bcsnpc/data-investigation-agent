"""Fixed own-session permission control through the existing SQL worker."""
import json
import sys
from pathlib import Path


def is_write(permission):
    return (permission in ('INSERT','UPDATE','DELETE','EXECUTE','CONTROL','ALTER','TAKE OWNERSHIP','IMPERSONATE','SEND','RECEIVE')
            or permission.startswith(('CREATE ','ALTER ','IMPERSONATE ','ADMINISTER ','EXECUTE ')))


def read_role_schema_findings(records):
    """Schema ownership confers CONTROL even when the role is intended to read.

    Native role hierarchy is followed without recursive SQL, which is not
    supported by every configured SQL surface. No role-name word matching.
    """
    read_roles={r['principal_id'] for r in records if r['record_kind']=='ROLE_READ_CAPABILITY'
                or r['principal_type']=='DATABASE_ROLE' and r['principal_name']=='db_datareader'}
    parents={}
    for row in records:
        if row['record_kind']=='ROLE_PARENT':
            parents.setdefault(row['principal_id'],set()).add(row['via_id'])
            if row['via_name']=='db_datareader':read_roles.add(row['via_id'])
    findings=[]
    for row in records:
        if row['record_kind']!='ROLE_SCHEMA_OWNER':continue
        seen=set();pending=[row['principal_id']]
        while pending:
            role=pending.pop()
            if role in seen:continue
            seen.add(role);pending.extend(parents.get(role,()))
        if seen.intersection(read_roles):
            findings.append({'scope_class':'SCHEMA','scope_name':'['+row['scope_name'].replace(']',']]')+']',
                'permission_name':'SCHEMA_OWNERSHIP','reason':'READ_ROLE_OWNS_SCHEMA','source_status':'RECORDED',
                'sources':[{'kind':'role',**row}],'read_role_ids':sorted(seen.intersection(read_roles))})
    return findings


def explain(effective,sources):
    """Keep native sources; unknown inheritance is never guessed or called clean."""
    if effective.get('status') not in ('AVAILABLE','TRUNCATED') or sources.get('status') not in ('AVAILABLE','TRUNCATED'):
        return {'status':'UNVERIFIED','reason':'PERMISSION_METADATA_INCOMPLETE','effective':effective,'sources':sources}
    records=sources['records'];findings=[]
    exceptions=[{**f,'classification':'NON_BLOCKING','acceptance_reason':'Schema ownership is audit hygiene unless effective DIA authority or a failed layer read proves a blocking gap.'} for f in read_role_schema_findings(records)]
    history={r['scope_name']:r for r in records if r['record_kind']=='TEMPORAL_HISTORY' and r['permission_state']=='SYSTEM_VERSIONING_ON' and r['via_id'] is not None}
    for right in effective['rights']:
        if not is_write(right['permission_name']):continue
        if right['permission_name']=='INSERT' and right['scope_class']=='OBJECT' and right['scope_name'] in history:
            exceptions.append({**right,'reason':'SYSTEM_VERSIONED_HISTORY_INSERT','classification':'NON_BLOCKING',
                'acceptance_reason':'Native history table has an active system-versioned parent; SQL Server prohibits direct writes while versioning is ON.',
                'sources':[history[right['scope_name']]]})
            continue
        origins=[]
        for row in records:
            kind=row['record_kind'];name=row['principal_name']
            fixed=(kind=='TOKEN' and (name=='db_owner' or name=='db_datawriter' and right['permission_name'] in ('INSERT','UPDATE','DELETE')
                   or name in ('db_ddladmin','db_securityadmin','db_accessadmin') and right['permission_name'].startswith(('ALTER','CREATE','CONTROL','TAKE'))))
            schema='['+str(row['scope_name']).replace(']',']]')+']'
            scope=(row['scope_class']=='DATABASE' or row['scope_class']=='SCHEMA' and (right['scope_name']==schema or right['scope_name'].startswith(schema+'.'))
                   or row['scope_name']==right['scope_name'])
            grant=(kind in ('GRANT','OBJECT_OWNER','SCHEMA_OWNER','DATABASE_OWNER') and row['permission_state'] in ('GRANT','GRANT_WITH_GRANT_OPTION','IMPLICIT_OWNERSHIP')
                   and row['permission_name'] in (right['permission_name'],'CONTROL') and scope)
            if not (fixed or grant):continue
            source_kind=('public' if name=='public' else 'group' if row['principal_type']=='EXTERNAL_GROUP'
                         else 'role' if row['principal_type']=='DATABASE_ROLE' else 'ownership' if kind.endswith('_OWNER') else 'direct')
            origins.append({'kind':source_kind,**row})
        findings.append({**right,'sources':origins,'source_status':'RECORDED' if origins else 'UNVERIFIED'})
    for row in records:
        if row['record_kind']=='GRANT' and row['permission_state']=='GRANT_WITH_GRANT_OPTION' and not is_write(row['permission_name']):
            kind=('public' if row['principal_name']=='public' else 'group' if row['principal_type']=='EXTERNAL_GROUP'
                  else 'role' if row['principal_type']=='DATABASE_ROLE' else 'direct')
            findings.append({'scope_class':row['scope_class'],'scope_name':row['scope_name'],
                'permission_name':'GRANT OPTION '+row['permission_name'],'sources':[{'kind':kind,**row}],'source_status':'RECORDED'})
    complete=effective['status']=='AVAILABLE' and sources['status']=='AVAILABLE'
    return {'status':'WRITE_RIGHTS_FOUND' if findings else 'NO_WRITE_RIGHTS_FOUND' if complete else 'UNVERIFIED','findings':findings,'exceptions':exceptions,'complete':complete,
            'effective':effective,'sources':sources}


def run(server,database,reader):
    from .vault_user_cache import credential
    from ..physical_reads import run as physical_run
    from .sql_permission_sources import validate_result
    auth=credential(reader)
    payload={'server':server,'database':database,'authentication':auth,'control_mode':'PERMISSION_AUDIT'}
    worker=Path(__file__).resolve().parents[2]/'managed_sql_worker.py'
    completed=physical_run([sys.executable,str(worker)],input=json.dumps(payload),timeout=120,
                           capture_output=True,text=True,encoding='utf-8')
    try:value=json.loads(completed.stdout)
    except (ValueError,TypeError):return {'status':'UNVERIFIED','reason':'PERMISSION_AUDIT_RESPONSE_UNAVAILABLE'}
    if completed.returncode or value.get('status')!='PERMISSION_AUDIT' or value.get('database_name')!=database:
        result={'status':'UNVERIFIED','reason':'PERMISSION_AUDIT_RESPONSE_UNAVAILABLE'}
        if value.get('stage') in ('setup','token','connect','query','unknown'):result['stage']=value['stage']
        if type(value.get('error_number')) is int:result['sql_error_number']=value['error_number']
        if value.get('error_kind') in ('SqlException','InvalidOperationException'):result['error_kind']=value['error_kind']
        return result
    effective=value.get('effective',{})
    if not isinstance(effective,dict) or not isinstance(effective.get('rights',[]),list) or len(effective.get('rights',[]))>500:
        return {'status':'UNVERIFIED','reason':'PERMISSION_AUDIT_RESPONSE_INVALID'}
    for row in effective.get('rights',[]):
        if not isinstance(row,dict) or set(row)!={'scope_class','scope_name','permission_name'} or any(not isinstance(v,str) or len(v)>512 for v in row.values()):
            return {'status':'UNVERIFIED','reason':'PERMISSION_AUDIT_RESPONSE_INVALID'}
    return {**explain(effective,validate_result(value.get('sources'))),
            'identity':{'mode':auth['mode'],'tenant_id':auth['tenant_id'],'principal_id':auth['principal_id']}}
