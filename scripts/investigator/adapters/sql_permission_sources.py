"""Own-session security metadata only; never estate data or proposed SQL."""

QUERY = """SELECT TOP (501) record_kind,principal_id,principal_name,principal_type,
permission_name,permission_state,scope_class,scope_name,via_id,via_name
FROM (
SELECT 'TOKEN' AS record_kind,t.principal_id,t.name COLLATE DATABASE_DEFAULT AS principal_name,
COALESCE(p.type_desc COLLATE DATABASE_DEFAULT,t.type COLLATE DATABASE_DEFAULT) AS principal_type,CAST(NULL AS nvarchar(128)) AS permission_name,
CAST(NULL AS nvarchar(60)) AS permission_state,CAST(NULL AS nvarchar(60)) AS scope_class,
CAST(NULL AS nvarchar(256)) AS scope_name,CAST(NULL AS int) AS via_id,
CAST(NULL AS nvarchar(256)) AS via_name
FROM sys.user_token AS t LEFT JOIN sys.database_principals AS p ON p.principal_id=t.principal_id
UNION ALL
SELECT 'GRANT',t.principal_id,t.name COLLATE DATABASE_DEFAULT,p.type_desc COLLATE DATABASE_DEFAULT,
d.permission_name COLLATE DATABASE_DEFAULT,d.state_desc COLLATE DATABASE_DEFAULT,d.class_desc COLLATE DATABASE_DEFAULT,
CASE WHEN d.class=0 THEN DB_NAME() WHEN d.class=3 THEN SCHEMA_NAME(d.major_id)
ELSE QUOTENAME(OBJECT_SCHEMA_NAME(d.major_id))+'.'+QUOTENAME(OBJECT_NAME(d.major_id)) END COLLATE DATABASE_DEFAULT,NULL,NULL
FROM sys.database_permissions AS d JOIN sys.user_token AS t ON t.principal_id=d.grantee_principal_id
JOIN sys.database_principals AS p ON p.principal_id=t.principal_id
WHERE ? IS NULL OR d.class=0 OR d.class=3 AND d.major_id=SCHEMA_ID(OBJECT_SCHEMA_NAME(OBJECT_ID(?)))
OR d.class=1 AND d.major_id=OBJECT_ID(?)
UNION ALL
SELECT 'MEMBERSHIP',r.principal_id,r.name COLLATE DATABASE_DEFAULT,r.type_desc COLLATE DATABASE_DEFAULT,
NULL,NULL,NULL,NULL,m.member_principal_id,p.name COLLATE DATABASE_DEFAULT
FROM sys.database_role_members AS m JOIN sys.database_principals AS r ON r.principal_id=m.role_principal_id
JOIN sys.database_principals AS p ON p.principal_id=m.member_principal_id
WHERE m.member_principal_id IN (SELECT principal_id FROM sys.user_token)
AND m.role_principal_id IN (SELECT principal_id FROM sys.user_token)
UNION ALL
SELECT 'OBJECT_OWNER',p.principal_id,p.name COLLATE DATABASE_DEFAULT,p.type_desc COLLATE DATABASE_DEFAULT,
'CONTROL','IMPLICIT_OWNERSHIP','OBJECT_OR_COLUMN',
(QUOTENAME(s.name)+'.'+QUOTENAME(o.name)) COLLATE DATABASE_DEFAULT,NULL,NULL
FROM sys.objects AS o JOIN sys.schemas AS s ON s.schema_id=o.schema_id
JOIN sys.database_principals AS p ON p.principal_id=COALESCE(o.principal_id,s.principal_id)
WHERE (? IS NULL OR o.object_id=OBJECT_ID(?)) AND p.principal_id IN (SELECT principal_id FROM sys.user_token)
UNION ALL
SELECT 'SCHEMA_OWNER',p.principal_id,p.name COLLATE DATABASE_DEFAULT,p.type_desc COLLATE DATABASE_DEFAULT,
'CONTROL','IMPLICIT_OWNERSHIP','SCHEMA',s.name COLLATE DATABASE_DEFAULT,NULL,NULL
FROM sys.schemas AS s JOIN sys.database_principals AS p ON p.principal_id=s.principal_id
WHERE p.principal_id IN (SELECT principal_id FROM sys.user_token)
UNION ALL
SELECT 'DATABASE_OWNER',p.principal_id,p.name COLLATE DATABASE_DEFAULT,p.type_desc COLLATE DATABASE_DEFAULT,
'CONTROL','IMPLICIT_OWNERSHIP','DATABASE',DB_NAME() COLLATE DATABASE_DEFAULT,NULL,NULL
FROM sys.database_principals AS p WHERE p.name='dbo'
AND p.principal_id IN (SELECT principal_id FROM sys.user_token)
UNION ALL
SELECT 'ROLE_SCHEMA_OWNER',p.principal_id,p.name COLLATE DATABASE_DEFAULT,p.type_desc COLLATE DATABASE_DEFAULT,
'CONTROL','IMPLICIT_OWNERSHIP','SCHEMA',s.name COLLATE DATABASE_DEFAULT,NULL,NULL
FROM sys.schemas AS s JOIN sys.database_principals AS p ON p.principal_id=s.principal_id
WHERE p.type='R'
UNION ALL
SELECT 'ROLE_READ_CAPABILITY',p.principal_id,p.name COLLATE DATABASE_DEFAULT,p.type_desc COLLATE DATABASE_DEFAULT,
'SELECT','GRANT',NULL,NULL,NULL,NULL
FROM sys.database_principals AS p WHERE p.type='R' AND EXISTS (
SELECT 1 FROM sys.database_permissions AS d WHERE d.grantee_principal_id=p.principal_id
AND d.permission_name='SELECT' AND d.state IN ('G','W'))
UNION ALL
SELECT 'ROLE_PARENT',p.principal_id,p.name COLLATE DATABASE_DEFAULT,p.type_desc COLLATE DATABASE_DEFAULT,
NULL,NULL,NULL,NULL,r.principal_id,r.name COLLATE DATABASE_DEFAULT
FROM sys.database_role_members AS m JOIN sys.database_principals AS p ON p.principal_id=m.member_principal_id
JOIN sys.database_principals AS r ON r.principal_id=m.role_principal_id WHERE p.type='R'
UNION ALL
SELECT 'TEMPORAL_HISTORY',USER_ID(),USER_NAME() COLLATE DATABASE_DEFAULT,'DATABASE_USER',
'INSERT','SYSTEM_VERSIONING_ON','OBJECT',
(QUOTENAME(s.name)+'.'+QUOTENAME(t.name)) COLLATE DATABASE_DEFAULT,c.object_id,
(QUOTENAME(SCHEMA_NAME(c.schema_id))+'.'+QUOTENAME(c.name)) COLLATE DATABASE_DEFAULT
FROM sys.tables t JOIN sys.schemas s ON s.schema_id=t.schema_id
JOIN sys.tables c ON c.history_table_id=t.object_id
WHERE t.temporal_type=1 AND c.temporal_type=2
) AS sources ORDER BY record_kind,principal_id,permission_name,scope_class,scope_name"""

COLUMNS = ('record_kind','principal_id','principal_name','principal_type','permission_name',
           'permission_state','scope_class','scope_name','via_id','via_name')
KINDS = frozenset(('TOKEN','GRANT','MEMBERSHIP','OBJECT_OWNER','SCHEMA_OWNER','DATABASE_OWNER',
                   'ROLE_SCHEMA_OWNER','ROLE_READ_CAPABILITY','ROLE_PARENT','TEMPORAL_HISTORY'))

# This control is operator-only and accepts no proposed query or data object.
# A database reader can see metadata for objects on which it has permissions.
EFFECTIVE = """SELECT TOP (501) scope_class,scope_name,permission_name FROM (
SELECT 'DATABASE' AS scope_class,DB_NAME() COLLATE DATABASE_DEFAULT AS scope_name,
permission_name COLLATE DATABASE_DEFAULT AS permission_name
FROM sys.fn_my_permissions(NULL,'DATABASE')
WHERE permission_name NOT IN ('CONNECT','SELECT','VIEW DEFINITION','VIEW DATABASE STATE',
'VIEW DATABASE PERFORMANCE STATE','VIEW DATABASE SECURITY STATE','VIEW PERFORMANCE DEFINITION','VIEW SECURITY DEFINITION')
UNION ALL
SELECT 'SCHEMA',QUOTENAME(s.name) COLLATE DATABASE_DEFAULT,p.permission_name COLLATE DATABASE_DEFAULT
FROM sys.schemas AS s CROSS APPLY sys.fn_my_permissions(QUOTENAME(s.name),'SCHEMA') AS p
WHERE p.permission_name NOT IN ('SELECT','VIEW DEFINITION')
UNION ALL
SELECT 'OBJECT',(QUOTENAME(s.name)+'.'+QUOTENAME(o.name)) COLLATE DATABASE_DEFAULT,
p.permission_name COLLATE DATABASE_DEFAULT
FROM sys.objects AS o JOIN sys.schemas AS s ON s.schema_id=o.schema_id
CROSS APPLY sys.fn_my_permissions(QUOTENAME(s.name)+'.'+QUOTENAME(o.name),'OBJECT') AS p
WHERE o.is_ms_shipped=0 AND p.permission_name NOT IN ('SELECT','VIEW DEFINITION')
) AS effective ORDER BY scope_class,scope_name,permission_name"""


def audit(cursor):
    """Whole-database own-session effective rights; no application data values."""
    try:
        cursor.execute(EFFECTIVE)
        rights=[]
        while True:
            row=cursor.fetchone()
            if row is None:break
            if len(rights)==500:return {'status':'TRUNCATED','rights':rights}
            if len(row)!=3 or any(not isinstance(v,str) or len(v)>512 or any(c in v for c in '\r\n\0') for v in row):
                return {'status':'UNAVAILABLE','reason':'PERMISSION_METADATA_SHAPE_INVALID'}
            rights.append(dict(zip(('scope_class','scope_name','permission_name'),row)))
        if cursor.nextset():return {'status':'UNAVAILABLE','reason':'PERMISSION_METADATA_EXTRA_RESULT'}
        return {'status':'AVAILABLE','rights':rights}
    except Exception:
        return {'status':'UNAVAILABLE','reason':'EFFECTIVE_PERMISSION_METADATA_NOT_READABLE'}


def validate_result(value):
    if not isinstance(value,dict) or value.get('status') not in ('AVAILABLE','TRUNCATED','UNAVAILABLE'):
        return {'status':'UNAVAILABLE','reason':'PERMISSION_METADATA_SHAPE_INVALID'}
    if value['status']=='UNAVAILABLE':
        reasons={'PERMISSION_METADATA_SHAPE_INVALID','PERMISSION_METADATA_EXTRA_RESULT',
                 'PERMISSION_SOURCE_METADATA_NOT_READABLE','PERMISSION_SOURCE_COLLECTION_REFUSED'}
        result={'status':'UNAVAILABLE','reason':value.get('reason') if value.get('reason') in reasons else 'PERMISSION_SOURCE_METADATA_NOT_READABLE'}
        import re
        if isinstance(value.get('sqlstate'),str) and re.fullmatch(r'[A-Z0-9]{5}',value['sqlstate']):result['sqlstate']=value['sqlstate']
        if type(value.get('sql_error_number')) is int and -2147483648<=value['sql_error_number']<=2147483647:result['sql_error_number']=value['sql_error_number']
        return result
    records=value.get('records')
    if not isinstance(records,list) or len(records)>500:
        return {'status':'UNAVAILABLE','reason':'PERMISSION_METADATA_SHAPE_INVALID'}
    for record in records:
        if not isinstance(record,dict) or set(record)!=set(COLUMNS) or record['record_kind'] not in KINDS:
            return {'status':'UNAVAILABLE','reason':'PERMISSION_METADATA_SHAPE_INVALID'}
        if any(v is not None and (not isinstance(v,(str,int)) or isinstance(v,bool) or
               isinstance(v,str) and (len(v)>256 or any(c in v for c in '\r\n\0')))
               for v in record.values()):
            return {'status':'UNAVAILABLE','reason':'PERMISSION_METADATA_SHAPE_INVALID'}
    return {'status':value['status'],'records':[dict(r) for r in records]}


def read(cursor, obj):
    """A refused guard stays refused even if provenance cannot be collected."""
    try:
        cursor.execute(QUERY, obj, obj, obj, obj, obj)
        records = []
        while True:
            row = cursor.fetchone()
            if row is None:
                break
            if len(records) == 500:
                return {'status':'TRUNCATED','records':records}
            if len(row) != len(COLUMNS) or row[0] not in KINDS:
                return {'status':'UNAVAILABLE','reason':'PERMISSION_METADATA_SHAPE_INVALID'}
            record = dict(zip(COLUMNS,row))
            if any(value is not None and (not isinstance(value,(str,int)) or
                   isinstance(value,str) and (len(value)>256 or any(c in value for c in '\r\n\0')))
                   for value in record.values()):
                return {'status':'UNAVAILABLE','reason':'PERMISSION_METADATA_SHAPE_INVALID'}
            records.append(record)
        if cursor.nextset():
            return {'status':'UNAVAILABLE','reason':'PERMISSION_METADATA_EXTRA_RESULT'}
        return {'status':'AVAILABLE','records':records}
    except Exception as error:
        import re
        result={'status':'UNAVAILABLE','reason':'PERMISSION_SOURCE_METADATA_NOT_READABLE'}
        args=getattr(error,'args',())
        if args and isinstance(args[0],str) and re.fullmatch(r'[A-Z0-9]{5}',args[0]):result['sqlstate']=args[0]
        numbers=re.findall(r'\((-?\d{1,10})\)',str(args[1])) if len(args)>1 else []
        if numbers and -2147483648<=int(numbers[-1])<=2147483647:result['sql_error_number']=int(numbers[-1])
        return result
