param([Parameter(Mandatory=$true)][string]$Ticket, [switch]$Replay, [string]$BaseUrl='http://127.0.0.1:8787')
$ErrorActionPreference='Stop'
$demoUri=[Uri]$BaseUrl
if ($demoUri.Scheme -ne 'http' -or $demoUri.Host -notin @('127.0.0.1','localhost')) { throw 'Loopback URL required' }
$demoTickets=Invoke-RestMethod "$BaseUrl/tickets.json"
$demoSelected=$demoTickets | Where-Object id -eq $Ticket
if (-not $demoSelected) { throw 'Unknown demo ticket' }
$demoBody=$demoSelected.request
$demoBody | Add-Member requester 'demo-presenter' -Force
$demoBody | Add-Member mode $(if($Replay){'replay'}else{'live'}) -Force
$demoRun=Invoke-RestMethod "$BaseUrl/v1/investigations" -Method Post -ContentType application/json -Headers @{'X-DIA-Demo'='1'} -Body ($demoBody | ConvertTo-Json -Depth 20)
$demoSeen=0
do {
    $demoStatus=Invoke-RestMethod "$BaseUrl$($demoRun.status_url)"
    while ($demoSeen -lt $demoStatus.progress.Count) {
        $demoEvent=$demoStatus.progress[$demoSeen]; Write-Host "$($demoEvent.phase): $($demoEvent.label) $($demoEvent.layer) $($demoEvent.value | ConvertTo-Json -Compress -Depth 8)"; $demoSeen++
    }
    if ($demoStatus.status -eq 'RUNNING') { Start-Sleep -Seconds 2 }
} while ($demoStatus.status -eq 'RUNNING')
$demoResult=Invoke-RestMethod "$BaseUrl$($demoStatus.result_url)"
Write-Host ($demoResult | ConvertTo-Json -Depth 20)
Start-Process "$BaseUrl/#$($demoRun.case_id)"
if ($demoStatus.status -ne 'COMPLETED') { throw 'Run did not complete; private capture retained' }
