$ErrorActionPreference = 'Stop'

$projectRoot = $PSScriptRoot
$python = Join-Path $projectRoot '.venv\Scripts\python.exe'
$backendRoot = Join-Path $projectRoot 'versiones_academicas\parte_ii'
$requirements = Join-Path $backendRoot 'backend\requirements.txt'
$environmentFile = Join-Path $backendRoot '.env'

if (-not (Test-Path $python)) {
    python -m venv (Join-Path $projectRoot '.venv')
}

& $python -m pip install -r $requirements
if ($LASTEXITCODE -ne 0) { throw 'No se pudieron instalar las dependencias.' }

if (-not (Test-Path $environmentFile)) {
    $secretKey = & $python -c 'import secrets; print(secrets.token_hex(32))'
    (Get-Content (Join-Path $backendRoot 'backend\.env.example')) -replace '^SECRET_KEY=.*$', "SECRET_KEY=$secretKey" |
        Set-Content -Encoding ascii $environmentFile
}

Push-Location $backendRoot
try {
    & $python -m fastapi dev backend/app/main.py --host 127.0.0.1 --port 8000
} finally {
    Pop-Location
}
