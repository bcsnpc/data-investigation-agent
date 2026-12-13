"""Operator-only temporary role lease; never used by the quantity reader."""
from contextlib import contextmanager


@contextmanager
def contributor(*,workspace,principal,approved_workspaces,list_roles,create,update,delete,record):
    """Callbacks use the operator's existing authority; no credentials are added.

    A shared binding or standing write role must be audited separately. Restore
    only this principal's direct assignment, including after a failed grant or
    scan. A cleanup failure is a failure, never a successful scan receipt.
    """
    if workspace not in approved_workspaces:raise ValueError('SCANNER_TEMPORARY_SCOPE_NOT_APPROVED')
    def own():return [a for a in list_roles() if a['principal']['id']==principal]
    before=own()
    if len(before)>1 or any(a['principal']['type']!='ServicePrincipal' or a['role']!='Viewer' for a in before):
        raise ValueError('SCANNER_STANDING_OR_SHARED_ROLE_REQUIRES_AUDIT')
    original=before[0] if before else None
    record({'status':'TEMPORARY_ROLE_STARTED','workspace':workspace,'principal':principal,
            'source':'direct ServicePrincipal workspace assignment','before':original['role'] if original else 'ABSENT'})
    try:
        if original:update(original['id'],'Contributor')
        else:create(principal,'Contributor')
        current=own()
        if len(current)!=1 or current[0]['role']!='Contributor':raise ValueError('SCANNER_TEMPORARY_ROLE_NOT_VERIFIED')
        yield
    finally:
        try:
            current=own()
            if len(current)>1:raise ValueError('SCANNER_DIRECT_ASSIGNMENT_AMBIGUOUS')
            if current:
                if current[0]['principal']['type']!='ServicePrincipal':raise ValueError('SCANNER_DIRECT_ASSIGNMENT_CHANGED')
                if original:update(current[0]['id'],'Viewer')
                else:delete(current[0]['id'])
            after=own()
            if (original and (len(after)!=1 or after[0]['role']!='Viewer')) or (not original and after):
                raise ValueError('SCANNER_REMOVAL_NOT_VERIFIED')
            if original and not after:raise ValueError('SCANNER_READ_ACCESS_NOT_RESTORED')
            record({'status':'TEMPORARY_WRITE_REMOVED_AND_VERIFIED','workspace':workspace,'principal':principal,
                    'after':'Viewer' if original else 'ABSENT','source':'direct ServicePrincipal workspace assignment'})
        except Exception:
            record({'status':'TEMPORARY_ROLE_CLEANUP_UNVERIFIED','workspace':workspace,'principal':principal})
            raise
