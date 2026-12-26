"""Native schema and endpoint export from retained Microsoft metadata."""
from copy import deepcopy
from datetime import datetime, timezone
from ..admission_policy import ticket_setup_limits
from ..ticket_setup_cache import VERSION,FRESHNESS_SECONDS,NeedsRescan,binding


def reader_scope_binding(native):
    """Credential versions are not schema, identity or data-route authority."""
    from types import SimpleNamespace
    from .managed_identity import validate_secret_reference
    def public_scope(value):
        if isinstance(value,dict):
            if set(value)=={'vault_url','secret_name','secret_version','identity'}:
                validate_secret_reference(value)
                return {k:public_scope(v) for k,v in value.items() if k!='secret_version'}
            return {k:public_scope(v)for k,v in value.items()}
        if isinstance(value,list):return [public_scope(v)for v in value]
        return value
    return binding(SimpleNamespace(config=public_scope(native.config),routes=native.routes))


def require_guarded_worker(route,configuration):
    config=route.get('config',configuration)
    reader=(config.get('sql',{}).get('auth',{}) if route['kind']=='SOURCE_SQL'
            else config.get('fabric',{}).get('sql_reader',{}))
    if reader.get('mode') not in ('managed_identity','federated_reader','key_vault_user_cache'):
        raise NeedsRescan('TICKET_SQL_GUARDED_WORKER_NOT_CONFIGURED')


def retained_columns(native, obj):
    columns = obj['metadata'].get('columns')
    if columns:
        return deepcopy(columns)
    columns = [deepcopy(a['metadata']) for a in native.assets.values()
            if a.get('parent_id') == obj['id']
            and a['kind'] in ('SqlColumn', 'LakehouseColumn', 'WarehouseColumn')]
    if columns:return columns
    proofs=[a['metadata'].get('proof',{}) for a in native.assets.values()
            if a['kind']=='GraphSchemaEvidence' and a.get('parent_id')==obj['id']
            and a['metadata'].get('scope')=='DECLARED_RETAINED_TABLE_ONLY']
    proofs=[p for p in proofs if p.get('kind')=='NATIVE_TARGET_CATALOG'
            and p.get('asset_id')==obj['id'] and p.get('schema')==obj['metadata'].get('schema_name')
            and p.get('table')==obj['metadata'].get('name')]
    return deepcopy(proofs[0].get('columns',[])) if len(proofs)==1 else []


def build(native, *, graph_hash, observed_at=None):
    """Export schemas/endpoint identities already observed by scan/onboarding."""
    routes = {}
    for key, route in native.routes.items():
        if route['kind'] == 'DAX':
            continue  # Semantic definitions already come from the pinned scan.
        database = route.get('database')
        if not database:
            container = native.assets[route['container']]
            props = container['metadata'].get('properties', {})
            if container['kind'] == 'Lakehouse':
                props = props.get('sqlEndpointProperties', {})
            workspace, item = container['id'].removeprefix('fabric://').split('/')
            endpoint_id = props.get('id') if container['kind'] == 'Lakehouse' else item
            endpoint = native.assets.get('fabric://' + workspace + '/' + str(endpoint_id))
            server = route['config']['fabric']['sql_reader']['server']
            if (not endpoint or endpoint['kind'] not in ('SQLEndpoint', 'Warehouse')
                    or props.get('connectionString') != server):
                raise NeedsRescan('RETAINED_ENDPOINT_NOT_ESTABLISHED')
            database = endpoint['name']
        objects = {}
        for obj in route['objects']:
            columns = retained_columns(native, obj)
            # Unknown schemas stay unknown. A selected object fails before AI;
            # an unrelated, unqueryable object does not confer query authority.
            if not columns or any(not c.get('name') or not c.get('data_type') for c in columns):
                continue
            objects[obj['id']] = {k: deepcopy(obj['metadata'][k]) for k in
                ('name', 'schema_name', 'type_desc') if k in obj['metadata']}
            objects[obj['id']]['columns'] = columns
        routes[key] = {'database': database, 'objects': objects}
    return {'version': VERSION, 'observed_at': observed_at or datetime.now(timezone.utc).isoformat(),
            'freshness_seconds': FRESHNESS_SECONDS, 'setup_limit':ticket_setup_limits()[0], 'graph_hash': graph_hash,
            'binding_hash': binding(native), 'reader_scope_hash': reader_scope_binding(native), 'routes': routes,
            'security_basis': 'QUALIFIED_READINESS_PLUS_CURRENT_NATIVE_QUERY_GUARDS'}

