param([switch]$DropHistory)
$ErrorActionPreference = 'Stop'
# Owner-run rollback only. This script has not been executed.
$receiptPath = Join-Path $PSScriptRoot '..\docs\demo-cloud-resources.json'
$receipt = Get-Content -LiteralPath $receiptPath -Raw | ConvertFrom-Json
$group = 'rg-dia-platform'
$subscription = 'd5dd7d65-1b61-4025-b9f1-5f7b2f8d1ef9'
function Invoke-AzChecked([string[]]$Arguments) {
    & az @Arguments
    if ($LASTEXITCODE -ne 0) { throw 'Azure teardown operation failed; stop and inspect the remaining receipt.' }
}
# Remove the database grant before deleting the identity; retain history by default.
if (-not $env:PGSERVICE) { throw 'Set PGSERVICE to the existing platform owner connection before teardown.' }
& psql -v ON_ERROR_STOP=1 -c 'REVOKE EXECUTE ON FUNCTION dia_web.send_worker_reply(text,text) FROM "id-dia-demo-web"; REVOKE ALL ON dia_web.investigations,dia_web.run_control FROM "id-dia-demo-web"; REVOKE USAGE ON SCHEMA dia_web FROM "id-dia-demo-web"; REVOKE SELECT ON dia_state.state_schema_versions,dia_state.state_accounts,dia_state.state_reservations,dia_state.state_documents,dia_state.state_usage,dia_state.state_read_allocations FROM "id-dia-demo-web"; REVOKE USAGE ON SCHEMA dia_state FROM "id-dia-demo-web"; DROP ROLE "id-dia-demo-web";'
if ($LASTEXITCODE -ne 0) { throw 'Database grant removal failed; cloud resources left unchanged.' }
if ($receipt.container_app) {
    if ($receipt.container_app.name -ne 'dia-demo-web') { throw 'Unexpected application in receipt' }
    Invoke-AzChecked @('containerapp','delete','--name','dia-demo-web','--resource-group',$group,'--subscription',$subscription,'--yes')
}
# Includes the owner-approved graph-scan execution-read assignment; never deletes the job.
foreach ($assignment in $receipt.assignments) {
    if ($assignment.principalId -ne $receipt.identity.principalId -or
        -not $assignment.id.StartsWith("/subscriptions/$subscription/", [StringComparison]::OrdinalIgnoreCase)) {
        throw 'Unexpected role assignment in receipt'
    }
    Invoke-AzChecked @('role','assignment','delete','--ids',$assignment.id)
}
foreach ($role in $receipt.custom_roles) {
    if (-not $role.name.StartsWith('DIA Demo ')) { throw 'Unexpected custom role in receipt' }
    Invoke-AzChecked @('role','definition','delete','--name',($role.id.Split('/')[-1]))
}
if ($receipt.budget) {
    if ($receipt.budget.name -ne 'dia-demo-web-10') { throw 'Unexpected budget in receipt' }
    Invoke-AzChecked @('rest','--method','delete','--url',($receipt.budget.id+'?api-version=2023-11-01'))
}
if ($receipt.application) {
    if ($receipt.application.displayName -ne 'dia-demo-web') { throw 'Unexpected Entra application in receipt' }
    Invoke-AzChecked @('ad','app','delete','--id',$receipt.application.id)
}
if ($receipt.auth_secret) {
    if ($receipt.auth_secret.name -ne 'demo-web-entra-client-secret') { throw 'Unexpected secret in receipt' }
    # Soft delete only; never purge the existing vault or unrelated credentials.
    Invoke-AzChecked @('keyvault','secret','delete','--vault-name','kv-dia-d5dd7d65','--name',$receipt.auth_secret.name,'--output','none')
}
if ($receipt.identity) {
    if (-not $receipt.identity.id.EndsWith('/userAssignedIdentities/id-dia-demo-web',[StringComparison]::OrdinalIgnoreCase)) {
        throw 'Unexpected managed identity in receipt'
    }
    Invoke-AzChecked @('identity','delete','--ids',$receipt.identity.id)
}
if ($DropHistory) {
    # Use the owner's already-configured PostgreSQL service, never worker authority.
    if (-not $env:PGSERVICE) { throw 'Set PGSERVICE to the existing owner connection before using -DropHistory.' }
    & psql -v ON_ERROR_STOP=1 -c 'DROP SCHEMA IF EXISTS dia_web CASCADE;'
    if ($LASTEXITCODE -ne 0) { throw 'History removal failed' }
} else {
    Write-Output 'dia_web history retained.'
}
Write-Output 'Only receipt-listed demo web resources were removed. Existing worker and estate resources were not changed.'
