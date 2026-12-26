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


def build(*args, **kwargs):
    from .adapters.ticket_setup_cache import build as export
    return export(*args, **kwargs)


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


def require_readiness(manifest, receipt, *, runtime_pins, engine, now=None):
    """Reuse facts only under their original proof and unchanged setup contract.

    A new readiness receipt is still qualified and pinned to current code. This
    does not admit a ticket under an older engine or renew an observation.
    """
    from .estate_onboarding import require_ready
    source_engine=receipt.get('pins',{}).get('engine_hash')
    if (not isinstance(source_engine,str) or len(source_engine)!=64
            or any(c not in '0123456789abcdef' for c in source_engine)):
        raise ValueError('SETUP_REUSE_SOURCE_ENGINE_REQUIRED')
    require_ready(manifest,receipt,engine=engine)
    if receipt.get('runtime_pins')!=runtime_pins:
        raise ValueError('SETUP_REUSE_RUNTIME_PINS_CHANGED')
    require(receipt.get('ticket_setup'),graph_hash=runtime_pins['graph_snapshot_hash'],now=now)
    return source_engine


def prepared(native, route, selected):
    if not getattr(native, 'ticket_setup_cache', None):
        return False
    if route['kind'] != 'DAX':
        cached = native.ticket_setup_cache['routes'].get(next(
            key for key, value in native.routes.items() if value is route), {})
        if not selected <= set(cached.get('objects', {})):
            raise NeedsRescan('TICKET_SETUP_SELECTED_SCHEMA_MISSING')
    return True


def before_investigation(native):
    """Check cached route identities and supported workers without native I/O.

    Factory.setup prepares every object on the selected path before turn one;
    prepared() requires its schema in this same cache. Unrelated unqueryable
    objects do not become ticket prerequisites or gain query authority.
    """
    cache=getattr(native,'ticket_setup_cache',None)
    if not cache:raise NeedsRescan('TICKET_SETUP_NOT_QUALIFIED')
    for key,route in native.routes.items():
        if route['kind']=='DAX':continue
        config=route.get('config',native.config)
        reader=(config.get('sql',{}).get('auth',{}) if route['kind']=='SOURCE_SQL'
                else config.get('fabric',{}).get('sql_reader',{}))
        if reader.get('mode') not in ('managed_identity','federated_reader','key_vault_user_cache'):
            raise NeedsRescan('TICKET_SQL_GUARDED_WORKER_NOT_CONFIGURED')
        cached=cache['routes'].get(key,{})
        if not cached.get('database'):
            raise NeedsRescan('TICKET_SETUP_ROUTE_IDENTITY_MISSING')
