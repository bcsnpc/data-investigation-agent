param([Parameter(Mandatory=$true)][string]$Receipt, [switch]$Execute)
$ErrorActionPreference = 'Stop'
$r = Get-Content -LiteralPath $Receipt -Raw | ConvertFrom-Json
$base = '/subscriptions/d5dd7d65-1b61-4025-b9f1-5f7b2f8d1ef9/resourceGroups/rg-dia-platform'
if ($r.resource_group -ne $base -or $r.rollback_revision -ne 'dia-demo-web--0000017') { throw 'Unexpected deployment receipt' }
$expected = @{
  container_app = "$base/providers/Microsoft.App/containerApps/dia-teams-bot"
  bot = "$base/providers/Microsoft.BotService/botServices/dia-teams-bot"
  identity = "$base/providers/Microsoft.ManagedIdentity/userAssignedIdentities/dia-teams-bot"
}
foreach ($key in $expected.Keys) {
  if ($r.$key -and $r.$key.id -ne $expected[$key]) { throw "Unexpected $key scope" }
}
Write-Output 'Plan: rollback portal; deactivate only recorded Teams web revision; remove exact staging callback; remove only recorded bot resources and Teams app. No worker or estate changes.'
if (-not $Execute) { Write-Output 'Dry run only. Supply -Execute after reviewing the receipt.'; return }
function Run-Az { param([string[]]$Arguments); & az @Arguments; if ($LASTEXITCODE -ne 0) { throw 'Azure operation failed; stopped' } }
Run-Az @('containerapp','ingress','traffic','set','-g','rg-dia-platform','-n','dia-demo-web','--revision-weight',"$($r.rollback_revision)=100",'--output','none')
foreach ($revision in @(@($r.previous_staged_revisions) + @($r.staged_revision) | Where-Object { $_ } | Select-Object -Unique)) {
  if ($revision -notmatch '^dia-demo-web--teams-[a-z0-9-]+$') { throw 'Unexpected Teams revision' }
  Run-Az @('containerapp','revision','deactivate','-g','rg-dia-platform','-n','dia-demo-web','--revision',$revision,'--output','none')
}
if ($r.staging_callback_added) {
  if ($r.staging_callback -ne 'https://dia-demo-web---staging.ashymoss-7544b38a.southcentralus.azurecontainerapps.io/.auth/login/aad/callback') { throw 'Unexpected callback' }
  $appId='03428b24-8839-4b26-b799-5684e694d874'
  $app = & az rest --method get --url "https://graph.microsoft.com/v1.0/applications/$appId" --output json | ConvertFrom-Json
  if ($LASTEXITCODE -ne 0) { throw 'Cannot read callback list' }
  $body = @{web=@{redirectUris=@($app.web.redirectUris | Where-Object { $_ -ne $r.staging_callback })}} | ConvertTo-Json -Depth 5
  $temp = Join-Path ([IO.Path]::GetTempPath()) ('dia-teams-callback-'+[guid]::NewGuid()+'.json')
  try { [IO.File]::WriteAllText($temp,$body); Run-Az @('rest','--method','patch','--url',"https://graph.microsoft.com/v1.0/applications/$appId",'--body',"@$temp",'--output','none') }
  finally { Remove-Item -LiteralPath $temp }
}
# Removing the dedicated bot app removes its federated credential and app-role
# assignments. No existing web/worker identity is modified.
foreach ($key in @('container_app','bot','identity')) {
  if ($r.$key) { Run-Az @('resource','delete','--ids',$expected[$key],'--output','none') }
}
if ($r.application.id) {
  if ($r.application.id -notmatch '^[a-f0-9-]{36}$' -or $r.application.displayName -ne 'dia-teams-bot') { throw 'Unexpected bot application' }
  Run-Az @('ad','app','delete','--id',$r.application.id)
}
if ($r.teams_catalog_id) {
  Write-Output "Remove only Teams app catalog ID $($r.teams_catalog_id) from the skynwhy tenant, using its owner session. Do not remove any other Teams app."
}
Write-Output 'Portal uses its original revision/config. Retain captures, history, and the receipt.'
Write-Output 'Owner Teams cleanup: uninstall the personal DIA app (manifest efe6078c-a4c0-4084-a937-6e558887cf8e) from admin@skynwhy.com. Remove only its Developer Portal draft 8320d9c5-0bd5-4729-8a45-81d8530325bb.'
Write-Output 'Restore admin@skynwhy.com to the prior Global setup policy, verify no other users have DIA owner evaluation, then remove that policy only. Do not change Global settings. These steps require the owner Teams session and are not silently treated as completed.'
