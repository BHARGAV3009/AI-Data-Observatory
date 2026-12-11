param(
    [string]$BaseUrl = "http://localhost:8080",
    [string]$Fixture = "examples\fraud_detection_dummy.csv"
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$fixturePath = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $Fixture))
if (-not (Test-Path $fixturePath)) { throw "Fraud fixture not found: $fixturePath" }
$fixtureCsv = Get-Content -LiteralPath $fixturePath -Raw

function New-SmokeAccount {
    param([string]$Name)
    $session = New-Object Microsoft.PowerShell.Commands.WebRequestSession
    $tag = [guid]::NewGuid().ToString("N")
    $body = @{
        name = $Name
        email = "aido-smoke-$tag@example.test"
        password = "AidoSmoke-$tag-StrongPass9!"
    } | ConvertTo-Json
    Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/auth/register" `
        -WebSession $session -ContentType "application/json" -Body $body | Out-Null
    return $session
}

$ownerSession = New-SmokeAccount -Name "AIDO Fraud Smoke Owner"
$status = Invoke-RestMethod -Method Get -Uri "$BaseUrl/api/ml/fraud/status" -WebSession $ownerSession
if (-not $status.available) { throw "AIDO-ML service is unavailable: $($status.message)" }

$upload = Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/datasets" `
    -WebSession $ownerSession -ContentType "text/csv" `
    -Headers @{ "X-File-Name" = "fraud_detection_dummy.csv" } -Body $fixtureCsv
$datasetId = $upload.dataset.id
if (-not $datasetId) { throw "Dataset upload did not return an id." }

$scan = Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/datasets/$datasetId/fraud-scans" `
    -WebSession $ownerSession -ContentType "application/json" -Body "{}"
if ($scan.run.rowsScored -ne $upload.dataset.rowCount) { throw "Fraud scan row count did not match the uploaded dataset." }

$history = Invoke-RestMethod -Method Get -Uri "$BaseUrl/api/datasets/$datasetId/fraud-scans" -WebSession $ownerSession
if (-not ($history.runs | Where-Object { $_.id -eq $scan.run.id })) { throw "Fraud scan was not persisted in history." }

$otherSession = New-SmokeAccount -Name "AIDO Fraud Smoke Other"
$otherAccountReceived404 = $false
try {
    Invoke-RestMethod -Method Get -Uri "$BaseUrl/api/datasets/$datasetId/fraud-scans" -WebSession $otherSession | Out-Null
} catch {
    $response = $_.Exception.Response
    if ($response -and [int]$response.StatusCode -eq 404) { $otherAccountReceived404 = $true }
    else { throw }
}
if (-not $otherAccountReceived404) { throw "Cross-account dataset access was not rejected with 404." }

Write-Host "Fraud workflow passed: service readiness, upload, scoring ($($scan.run.rowsScored) rows), persisted history, and cross-account 404."
Write-Host "This smoke test creates two local test accounts, one dataset, and one fraud-run record."
