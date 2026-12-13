"""Validated, secret-free connection configuration. Paths are repository-relative."""
import json
import re
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parents[1]


def keys(value, expected):
    if not isinstance(value, dict) or set(value) != set(expected):
        raise ValueError('Unexpected or missing configuration fields')


def text(value):
    if not isinstance(value, str) or not value.strip() or '\x00' in value:
        raise ValueError('Expected a nonempty configuration string')
    return value


WORKER_CONFIG_FIELDS = ('version', 'sql', 'fabric', 'storage', 'sql_connections')
WORKER_FABRIC_FIELDS = ('workspace_id', 'auth', 'native_reader', 'dax_transport', 'dax_transport_overrides')


def worker_configuration(config, request):
    """Closed consumer-owned projection; runtime/manifest fields never cross.

    A manifested native request must resolve inside a declared semantic layer.
    No global search or fallback to an undeclared layer.
    """
    import copy
    estate = config.get('_estate')
    if estate is not None:
        prefix = 'fabric://' + request['workspace'] + '/' + request['native_model_id'] + '/'
        layers = [row for row in estate['layers'] if row['role'] == 'SEMANTIC'
                  and (row['asset_id']==prefix[:-1] or row['asset_id'].startswith(prefix))]
        if not layers or any(not row['reachable'] for row in layers):
            raise ValueError('Native worker target lacks a reachable declared layer')
    projected = {key: copy.deepcopy(config[key]) for key in WORKER_CONFIG_FIELDS if key in config}
    projected['fabric'] = {key: copy.deepcopy(config['fabric'][key])
                           for key in WORKER_FABRIC_FIELDS if key in config['fabric']}
    from investigator.adapters.dax_transport import select
    projected['fabric'] = select(projected['fabric'], request['workspace'], request['native_model_id'])
    if 'dax_transport' in projected['fabric']:
        binding=projected['fabric']['dax_transport']
        model=request['native_model_id']
        if model not in binding['models']:raise ValueError('XMLA worker model outside configured bindings')
        binding['models']={model:binding['models'][model]}
    if estate is not None:
        reader = projected['fabric']['native_reader']
        from investigator.native_identity import allows
        if not allows(reader, request['workspace'], request['native_model_id']):
            raise ValueError('Native worker layer is outside reader scope')
        reader.pop('workspace_ids', None)
        reader['model_ids'] = [request['native_model_id']]
    return validate_config(projected)


def load_config(path):
    config = json.loads(Path(path).read_text(encoding='utf-8-sig'))
    return validate_config(config)


def validate_config(config):
    """Adapter projection validation without consulting another config file."""
    keys(config, [k for k in WORKER_CONFIG_FIELDS if k not in ('sql','sql_connections') or k in config] + [k for k in ('system_of_record','load_audits','source_delivery','layer_roles') if k in config])
    if 'layer_roles' in config:
        from investigator.layer_roles import declarations
        declarations(config['layer_roles'])
    if 'source_delivery' in config:
        from investigator.source_delivery import declaration
        declaration(config['source_delivery'])
    if 'load_audits' in config:
        from investigator.load_audits import declarations
        declarations(config['load_audits'])
    if 'system_of_record' in config:
        from investigator.system_of_record import declaration
        declaration(config['system_of_record'])
    if config['version'] != 1:
        raise ValueError('Unsupported configuration version')
    if 'sql_connections' in config:
        from investigator.adapters.sql_connections import validate_connections
        validate_connections(config)
    sql, fabric = config.get('sql'), config['fabric']
    from investigator.adapters.managed_identity import validate as managed_identity
    from investigator.adapters.vault_user_cache import MODE as USER_CACHE, FIELDS as USER_FIELDS, validate as user_cache, PBI, SQL
    from investigator.adapters.federated_reader import MODE as FEDERATED, FIELDS as FED_FIELDS, validate as federated
    if sql is not None:
        keys(sql, ['server', 'database', 'visibility_schema', 'auth'])
        if not re.fullmatch(r'[A-Za-z0-9.-]+', text(sql['server'])):
            raise ValueError('SQL server must be a hostname')
        text(sql['database']); text(sql['visibility_schema'])
        if sql['auth'].get('mode') == FEDERATED:
            keys(sql['auth'], FED_FIELDS | {'account'})
            federated({k:sql['auth'][k] for k in FED_FIELDS});text(sql['auth']['account'])
        elif sql['auth'].get('mode') == USER_CACHE:
            user_cache(sql['auth'])
            if sql['auth']['scope'] != SQL: raise ValueError('Source reader requires SQL audience')
        elif sql['auth'].get('mode') == 'managed_identity':
            keys(sql['auth'], ['mode', 'tenant_id', 'client_id', 'principal_id', 'account'])
            managed_identity({k:sql['auth'][k] for k in ('mode','tenant_id','client_id','principal_id')})
            text(sql['auth']['account'])
        else:
            keys(sql['auth'], ['mode', 'credential_file'] + (['account'] if 'account' in sql['auth'] else []))
            if 'account' in sql['auth']:
                if len(text(sql['auth']['account']))>128:raise ValueError('Source reader account exceeds bound')
            if sql['auth']['mode'] != 'dpapi_file':
                raise ValueError('Unsupported SQL authentication mode')
    optional = [k for k in ('native_reader', 'sql_session', 'sql_reader', 'xmla_client', 'dax_transport', 'dax_transport_overrides', 'refresh_timing_reader', 'snapshot_identity_reader', 'retained_endpoints') if k in fabric]
    keys(fabric, ['workspace_id', 'auth'] + optional)
    fabric['workspace_id'] = str(UUID(text(fabric['workspace_id'])))
    if fabric['auth'].get('mode') == FEDERATED:
        keys(fabric['auth'], FED_FIELDS | {'python'})
        credential=federated({k:fabric['auth'][k] for k in FED_FIELDS})
        reader=fabric.get('native_reader',{})
        if reader.get('mode')!=FEDERATED or any(reader.get(k)!=credential[k] for k in ('tenant_id','principal_id')):
            raise ValueError('Native federated reader binding differs')
    elif fabric['auth'].get('mode') == USER_CACHE:
        keys(fabric['auth'], USER_FIELDS | {'python'})
        credential = user_cache({k:fabric['auth'][k] for k in USER_FIELDS})
        if credential['scope'] != PBI:raise ValueError('Native reader audience differs')
        reader = fabric.get('native_reader', {})
        if reader.get('mode') != 'isolated_reader' or any(reader.get(k) != credential[k] for k in ('tenant_id','principal_id','account')):
            raise ValueError('Native cached reader binding differs')
    elif fabric['auth'].get('mode') == 'managed_identity':
        keys(fabric['auth'], ['mode', 'tenant_id', 'client_id', 'principal_id', 'python'])
        managed_identity({k:fabric['auth'][k] for k in ('mode','tenant_id','client_id','principal_id')})
    else:
        keys(fabric['auth'], ['mode', 'tenant_id', 'python'])
        if fabric['auth']['mode'] != 'fabric_cli':
            raise ValueError('Unsupported Fabric authentication mode')
        fabric['auth']['tenant_id'] = str(UUID(text(fabric['auth']['tenant_id'])))
    if 'retained_endpoints' in fabric:
        from investigator.adapters.retained_endpoints import validate as retained_endpoints
        retained_endpoints(fabric['retained_endpoints'])
    if 'native_reader' in fabric:
        from investigator.native_identity import profile
        profile(fabric['native_reader'])
        if fabric['native_reader']['tenant_id'] != fabric['auth']['tenant_id']:
            raise ValueError('Native reader and metadata tenant differ')
        if fabric['native_reader']['mode']=='managed_identity':
            if (fabric['auth']['mode']!='managed_identity' or
                    fabric['native_reader']['principal_id']!=fabric['auth']['principal_id']):
                raise ValueError('Native managed identity credential binding differs')
    if 'xmla_client' in fabric:
        # A second interface to the semantic surface, for specific failures only.
        keys(fabric['xmla_client'], ['library'])
        from fabric_sql_auth import profile_path
        profile_path(fabric['xmla_client']['library'])
        if 'native_reader' not in fabric:
            raise ValueError('XMLA failure detail requires the native reader identity')
    from investigator.adapters.dax_transport import validate_overrides
    validate_overrides(fabric)
    if 'dax_transport' in fabric:
        from investigator.adapters.xmla_query import validate
        validate(fabric['dax_transport'])
        if 'native_reader' not in fabric:
            raise ValueError('XMLA queries require the native reader identity')
        from investigator.native_identity import allows
        if fabric['dax_transport']['workspace_id'] != fabric['workspace_id'] or any(
                not allows(fabric['native_reader'],fabric['workspace_id'],model) for model in fabric['dax_transport']['models']):
            raise ValueError('XMLA bindings differ from the configured reader scope')
    if 'refresh_timing_reader' in fabric:
        from fabric_sql_auth import account_name,profile_path
        timing=fabric['refresh_timing_reader']
        keys(timing,['account','profile'])
        account_name(timing['account']);profile_path(timing['profile'])
        if any(timing['account'].casefold()==fabric.get(k,{}).get('account','').casefold() for k in ('native_reader','sql_reader')):
            raise ValueError('Optional refresh metadata identity must be distinct from the execution reader')
        if any(timing['profile']==fabric.get(k,{}).get('profile') for k in ('sql_reader','sql_session')):
            raise ValueError('Refresh metadata must use a separate identity profile')
    if 'snapshot_identity_reader' in fabric:
        from fabric_sql_auth import account_name,profile_path
        snapshot=fabric['snapshot_identity_reader']
        keys(snapshot,['account','profile'])
        account_name(snapshot['account']);profile_path(snapshot['profile'])
        if any(snapshot['account'].casefold()==fabric.get(k,{}).get('account','').casefold() for k in ('native_reader','sql_reader')):
            raise ValueError('Optional snapshot metadata identity must be distinct from the execution reader')
        if any(snapshot['profile']==fabric.get(k,{}).get('profile') for k in ('sql_reader','sql_session')):
            raise ValueError('Snapshot metadata must use a separate identity profile')
    for name in ('sql_session', 'sql_reader'):
        # Azure CLI SQL sessions: one account per isolated profile under .local/.
        if name in fabric:
            from fabric_sql_auth import account_name, profile_path
            section = fabric[name]
            if section.get('mode') == USER_CACHE:
                if name != 'sql_reader':raise ValueError('Cached identity is a reader, not a control session')
                keys(section, USER_FIELDS | {'server'})
                credential = user_cache({k:section[k] for k in USER_FIELDS})
                if credential['scope'] != SQL or credential['tenant_id'] != fabric['auth']['tenant_id']:
                    raise ValueError('SQL cached reader audience or tenant differs')
            elif section.get('mode') == FEDERATED:
                if name != 'sql_reader':raise ValueError('Federated identity is a reader, not a control session')
                keys(section, FED_FIELDS | {'account','server'})
                federated({k:section[k] for k in FED_FIELDS});text(section['account'])
                if section['tenant_id'] != fabric['auth']['tenant_id']:
                    raise ValueError('SQL federated reader tenant differs')
            elif section.get('mode') == 'managed_identity':
                if name != 'sql_reader':raise ValueError('Managed identity is a reader, not a control session')
                keys(section, ['mode', 'tenant_id', 'client_id', 'principal_id', 'account', 'server'])
                managed_identity({k:section[k] for k in ('mode','tenant_id','client_id','principal_id')})
                text(section['account'])
            else:
                keys(section, ['account', 'profile'] + (['server'] if name == 'sql_reader' else []))
                account_name(section['account']); profile_path(section['profile'])
            if name == 'sql_reader' and not re.fullmatch(r'[A-Za-z0-9.-]+', text(section['server'])):
                raise ValueError('SQL reader server must be a hostname')
    if 'sql_session' in fabric and 'sql_reader' in fabric and (
            fabric['sql_session']['profile'] == fabric['sql_reader'].get('profile')):
        raise ValueError('SQL reader and SQL session must use separate profiles')
    keys(config['storage'], ['database'])
    for section, key in ([(sql['auth'], 'credential_file')] if sql is not None else []) + [(fabric['auth'], 'python'), (config['storage'], 'database')]:
        if key not in section:continue
        if key == 'python' and fabric['auth']['mode'] in ('managed_identity', USER_CACHE, FEDERATED):
            text(section[key]);continue
        section[key] = str((ROOT / text(section[key])).resolve())
    return config
