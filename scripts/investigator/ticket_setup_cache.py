"""Qualified, graph-bound schema setup. Never caches query rows or credentials.

The cache is an installation-owned part of the readiness receipt. Its clock is
the original qualification observation, never the time a ticket reads it.
Native query permission guards still run under the current reader.
"""
from copy import deepcopy
from datetime import datetime, timezone
from .estate_graph_contract import digest

VERSION = 'ticket-setup/1'
from .admission_policy import ticket_setup_limits
FRESHNESS_SECONDS = ticket_setup_limits()[1]
MESSAGE = 'This estate needs re-scan before another investigation can start.'


class NeedsRescan(ValueError):
    def __init__(self, reason):
        self.reason = reason
        super().__init__(MESSAGE + ' (' + reason + ')')

    def run(self):
        return {'status':'BLOCKED','business':MESSAGE,'stop':'ESTATE_RESCAN_REQUIRED',
                'setup_reason':self.reason}


def binding(native):
    return digest({'configuration': {k:v for k,v in native.config.items() if k!='storage'}, 'routes': {
        key: {k: row.get(k) for k in ('kind', 'dialect', 'container', 'asset_ids')}
        for key, row in sorted(native.routes.items())}})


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
            'binding_hash': binding(native), 'routes': routes,
            'security_basis': 'QUALIFIED_READINESS_PLUS_CURRENT_NATIVE_QUERY_GUARDS'}


def require(cache, *, graph_hash, now=None):
    if not isinstance(cache, dict) or cache.get('version') != VERSION:
        raise NeedsRescan('TICKET_SETUP_NOT_QUALIFIED')
    if not graph_hash or cache.get('graph_hash') != graph_hash:
        raise NeedsRescan('TICKET_SETUP_GRAPH_CHANGED')
    if (cache.get('freshness_seconds') != ticket_setup_limits()[1]
            or cache.get('setup_limit') != ticket_setup_limits()[0]):
        raise NeedsRescan('TICKET_SETUP_FRESHNESS_INVALID')
    try:
        observed = datetime.fromisoformat(cache['observed_at'].replace('Z', '+00:00'))
        age = ((now or datetime.now(timezone.utc)) - observed).total_seconds()
    except (ValueError, TypeError, KeyError):
        raise NeedsRescan('TICKET_SETUP_OBSERVATION_INVALID') from None
    if not 0 <= age <= FRESHNESS_SECONDS:
        raise NeedsRescan('TICKET_SETUP_STALE')
    return cache


def install(native, cache, *, graph_hash, now=None):
    require(cache, graph_hash=graph_hash, now=now)
    if cache.get('binding_hash') != binding(native):
        raise NeedsRescan('TICKET_SETUP_READER_OR_ROUTE_CHANGED')
    for key, cached in cache['routes'].items():
        route = native.routes.get(key)
        if route is None or route['kind'] == 'DAX':
            raise NeedsRescan('TICKET_SETUP_ROUTE_CHANGED')
        if not set(cached['objects']) <= {o['id'] for o in route['objects']}:
            raise NeedsRescan('TICKET_SETUP_OBJECT_CHANGED')
        route['database'] = cached['database']
        for obj in route['objects']:
            if obj['id'] in cached['objects']:
                obj['metadata'].update(deepcopy(cached['objects'][obj['id']]))
    native.ticket_setup_cache = deepcopy(cache)


def prepared(native, route, selected):
    if not getattr(native, 'ticket_setup_cache', None):
        return False
    if route['kind'] != 'DAX':
        cached = native.ticket_setup_cache['routes'].get(next(
            key for key, value in native.routes.items() if value is route), {})
        if not selected <= set(cached.get('objects', {})):
            raise NeedsRescan('TICKET_SETUP_SELECTED_SCHEMA_MISSING')
    return True
