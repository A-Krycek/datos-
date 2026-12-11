param(
    [string]$BaseUrl = "http://localhost:8080",
    [string]$Username = "admin_sys",
    [Parameter(Mandatory = $true)][string]$Password
)

$ErrorActionPreference = "Stop"

Write-Host "Validando endpoints de microservicios en $BaseUrl ..." -ForegroundColor Cyan

$HealthPaths = @("/health", "/api/v1/auth/health", "/api/v1/devices/health", "/api/v1/evidences/health", "/api/v1/network/health")
foreach ($p in $HealthPaths) {
    $resp = Invoke-RestMethod -Uri "$BaseUrl$p" -Method Get
    Write-Host "[OK] $p -> $($resp.service) ($($resp.status))" -ForegroundColor Green
}

$LoginResp = Invoke-RestMethod -Uri "$BaseUrl/api/v1/auth/login" -Method Post -ContentType "application/x-www-form-urlencoded" -Body "username=$Username&password=$Password"
$Headers = @{ Authorization = "Bearer $($LoginResp.access_token)" }
Write-Host "[OK] Login JWT emitido para $($LoginResp.username) ($($LoginResp.role))" -ForegroundColor Green

$Devices = Invoke-RestMethod -Uri "$BaseUrl/api/v1/devices" -Method Get -Headers $Headers
Write-Host "[OK] Dispositivos listados: $($Devices.Count)" -ForegroundColor Green

$Net = Invoke-RestMethod -Uri "$BaseUrl/api/v1/network/optimize-flow?escenario=BASE" -Method Get -Headers $Headers
Write-Host "[OK] Edmonds-Karp BASE flujo maximo: $($Net.flujo_maximo_total_kg) kg/sem" -ForegroundColor Green

$Dossier = Invoke-RestMethod -Uri "$BaseUrl/api/v1/devices/QR-UIDA-PC-001/full-dossier" -Method Get -Headers $Headers
Write-Host "[OK] Full Dossier inter-servicios status: $($Dossier.service_status | ConvertTo-Json -Compress)" -ForegroundColor Green
