"""Assess retained native facts, without requesting elevated metadata access."""
from .dax_transport import select
import json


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
        defined_security = False
        for part in assets:
            if part.get('kind')=='DefinitionPart' and part.get('parent_id')==asset['id'] and part.get('name')=='model.bim':
                try:
                    roles=json.loads(part['metadata']['content']).get('model',{}).get('roles',[])
                    defined_security = defined_security or any(t.get('filterExpression') or t.get('metadataPermission')=='none' or
                        any(c.get('metadataPermission')=='none' for c in t.get('columnPermissions',[]))
                        for role in roles for t in role.get('tablePermissions',[]))
                except (KeyError,ValueError,TypeError):pass
        binding = select(fabric, workspace, model).get('dax_transport', {})
        report = dict(model=asset['id'], transport=binding.get('mode', 'execute_queries'),
                      status='UNVERIFIED' if connections is None and not rls else 'NO_KNOWN_INCOMPATIBILITY')
        if defined_security:
            report['security_roles_defined'] = True
            report['security_note'] = 'Role definitions alone do not establish the configured reader membership; access is verified by the native model probe.'
        if service and rls:
            report.update(status='READER_SECURITY_REVIEW_REQUIRED',reason='SERVICE_PRINCIPAL_RLS_OLS_UNSUPPORTED',
                required_setup=['owner review of the reader/security design; XMLA is not a bypass'],applied=False)
        elif service and automatic:
            report.update(status='CONFIGURED_XMLA' if binding.get('mode') == 'xmla' else 'XMLA_APPROVAL_REQUIRED',
                          reason='SERVICE_PRINCIPAL_SSO_UNSUPPORTED_BY_EXECUTE_QUERIES')
            if binding.get('mode') != 'xmla':
                report['proposal'] = dict(operation='XMLA_EVALUATE', target=dict(workspace=workspace, model=model),
                    binding=dict(mode='xmla', workspace_id=workspace, models={model:asset['name']}),
                    required_setup=['verified workspace name', 'configured XMLA client library', 'owner approval'],
                    identity='existing configured reader', applied=False)
        reports.append(report)
    return reports
