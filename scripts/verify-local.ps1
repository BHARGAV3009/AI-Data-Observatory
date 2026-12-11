param(
    [string]$MlPython = "AIDO-ML\.venv\Scripts\python.exe"
)

$ErrorActionPreference = "Stop"
$repoRoot = Split-Path -Parent $PSScriptRoot
$mlRoot = Join-Path $repoRoot "AIDO-ML"
$mlPythonPath = [System.IO.Path]::GetFullPath((Join-Path $repoRoot $MlPython))

if (-not (Test-Path $mlPythonPath)) {
    throw "AIDO-ML Python not found at $mlPythonPath. Pass -MlPython with the venv interpreter path."
}

Push-Location (Join-Path $repoRoot "server")
try {
    $previousMlPython = $env:ML_PYTHON
    $env:ML_PYTHON = $mlPythonPath
    npm test
    if ($LASTEXITCODE -ne 0) { throw "AIDO API tests failed." }
}
finally { $env:ML_PYTHON = $previousMlPython; Pop-Location }

Push-Location (Join-Path $repoRoot "client")
try {
    npm run lint; if ($LASTEXITCODE -ne 0) { throw "AIDO client lint failed." }
    npm run build; if ($LASTEXITCODE -ne 0) { throw "AIDO client build failed." }
}
finally { Pop-Location }

Push-Location $mlRoot
try {
    foreach ($testModule in @("test_stage1", "test_stage2", "test_summarize", "test_preprocess_data", "test_evaluation")) {
        & $mlPythonPath -m tests.$testModule
        if ($LASTEXITCODE -ne 0) { throw "AIDO-ML test module $testModule failed." }
    }
    & $mlPythonPath -m unittest tests.test_inference
    if ($LASTEXITCODE -ne 0) { throw "AIDO-ML inference tests failed." }
    & $mlPythonPath -m compileall -q src service tests train_model.py evaluate_temporal.py
    if ($LASTEXITCODE -ne 0) { throw "AIDO-ML compile check failed." }
}
finally { Pop-Location }

Push-Location $repoRoot
try {
    docker compose config --quiet
    if ($LASTEXITCODE -ne 0) { throw "Docker Compose configuration is invalid." }
}
finally { Pop-Location }

Write-Host "All local verification checks passed."
