"""Assess retained native facts, without requesting elevated metadata access."""
from .adapters.dax_transport import select


def assess(assets, configuration):
    fabric = configuration['fabric']
    service = fabric.get('auth', {}).get('mode') in ('federated_reader', 'managed_identity')
    reports = []
    for asset in assets:
        if asset.get('kind') != 'SemanticModel':
            continue
        workspace, model = asset['id'].removeprefix('fabric://').split('/')
        metadata = asset.get('metadata', {})
        observation = metadata.get('native_connections')
        # Only an explicitly retained native observation is authoritative.
        connections = observation.get('value') if isinstance(observation, dict) else None
        automatic = isinstance(connections, list) and any(
            row.get('connectivityType') == 'Automatic' for row in connections)
        rls = metadata.get('isEffectiveIdentityRolesRequired') is True
        binding = select(fabric, workspace, model).get('dax_transport', {})
        incompatible = service and (automatic or rls)
        report = dict(model=asset['id'], transport=binding.get('mode', 'execute_queries'),
                      status='UNVERIFIED' if connections is None and not rls else 'NO_KNOWN_INCOMPATIBILITY')
        if incompatible:
            report.update(status='CONFIGURED_XMLA' if binding.get('mode') == 'xmla' else 'XMLA_APPROVAL_REQUIRED',
                          reason='SERVICE_PRINCIPAL_SSO_OR_RLS_UNSUPPORTED_BY_EXECUTE_QUERIES')
            if binding.get('mode') != 'xmla':
                report['proposal'] = dict(operation='XMLA_EVALUATE', target=dict(workspace=workspace, model=model),
                    binding=dict(mode='xmla', workspace_id=workspace, models={model:asset['name']}),
                    required_setup=['verified workspace name', 'configured XMLA client library', 'owner approval'],
                    identity='existing configured reader', applied=False)
        reports.append(report)
    return reports
