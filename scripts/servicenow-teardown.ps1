param([switch]$RemoveStagingCallback, [switch]$RemoveConnectorState, [switch]$RemoveConnectorCloud, [switch]$PrepareNativeTeardown, [switch]$RestorePortal, [switch]$ProcessingDisabled)
$ErrorActionPreference = 'Stop'
$python = Join-Path $PSScriptRoot '..\.local\llm-env\Scripts\python.exe'
if ($RestorePortal) {
    if (-not $ProcessingDisabled) { throw 'Disable native processing and reconcile incidents first.' }
    & $python (Join-Path $PSScriptRoot '..\infra\servicenow\teardown_web.py') --processing-disabled
    if ($LASTEXITCODE -ne 0) { throw 'Portal rollback readback failed; inspect before continuing.' }
    if (-not ($RemoveConnectorCloud -or $RemoveConnectorState -or $RemoveStagingCallback -or $PrepareNativeTeardown)) { return }
}
if ($PrepareNativeTeardown) {
    & $python (Join-Path $PSScriptRoot '..\infra\servicenow\generate_teardown.py')
    if ($LASTEXITCODE -ne 0) { throw 'Native teardown preparation failed.' }
    if (-not ($RemoveConnectorCloud -or $RemoveConnectorState -or $RemoveStagingCallback)) { return }
}
if ($RemoveConnectorCloud) {
    if (-not $ProcessingDisabled) { throw 'Disable native outbound processing and reconcile active investigations before cloud removal.' }
    & $python (Join-Path $PSScriptRoot '..\infra\servicenow\teardown_cloud.py') --processing-disabled
    if ($LASTEXITCODE -ne 0) { throw 'Cloud removal failed; inspect the recorded resources before proceeding.' }
    if (-not $RemoveStagingCallback) { return }
}
if ($RemoveConnectorState) {
    if (-not $ProcessingDisabled) { throw 'Disable the ServiceNow property and connector processing first, then pass -ProcessingDisabled.' }
    $python = Join-Path $PSScriptRoot '..\.local\llm-env\Scripts\python.exe'
    & $python (Join-Path $PSScriptRoot '..\infra\servicenow\provision_state.py') --remove
    if ($LASTEXITCODE -ne 0) { throw 'Connector schema removal failed; no broad fallback is permitted.' }
    if (-not $RemoveStagingCallback) { return }
}
if (-not $RemoveStagingCallback) {
    throw 'Full teardown is not yet qualified. Keep processing disabled. Use -RemoveStagingCallback only to remove the exact approved staging redirect.'
}
$appObjectId = '03428b24-8839-4b26-b799-5684e694d874'
$callback = 'https://dia-demo-web---servicenow-staging.ashymoss-7544b38a.southcentralus.azurecontainerapps.io/.auth/login/aad/callback'
$cliPython = Join-Path $PSScriptRoot '..\.local\azure-cli-env\Scripts\python.exe'
$app = & $cliPython -m azure.cli ad app show --id $appObjectId --query web -o json | ConvertFrom-Json
if ($LASTEXITCODE -ne 0) { throw 'Cannot read the app registration.' }
$before = @($app.redirectUris)
if ($before -contains $callback) {
    $remaining = @($before | Where-Object { $_ -cne $callback })
    & $cliPython -m azure.cli ad app update --id $appObjectId --web-redirect-uris @remaining --only-show-errors
    if ($LASTEXITCODE -ne 0) { throw 'Callback removal failed.' }
}
$after = @((& $cliPython -m azure.cli ad app show --id $appObjectId --query web.redirectUris -o json | ConvertFrom-Json))
if ($LASTEXITCODE -ne 0 -or $after -contains $callback) { throw 'Callback removal readback failed.' }
if (@(Compare-Object @($before | Where-Object { $_ -cne $callback }) $after).Count -gt 0) {
    throw 'An unrelated redirect URI changed; inspect the app registration.'
}
Write-Output 'Removed only the ServiceNow staging callback; other redirects retained.'
