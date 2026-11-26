$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "=== EcoMind AI setup ===" -ForegroundColor Green

$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) { throw "Python was not found. Install Python 3.11+ and reopen PowerShell." }
$node = Get-Command node -ErrorAction SilentlyContinue
$npm = Get-Command npm -ErrorAction SilentlyContinue
if (-not $node -or -not $npm) { throw "Node.js and npm were not found. Install Node.js 20.9+ and reopen PowerShell." }

Write-Host "[1/3] Preparing Python backend..." -ForegroundColor Cyan
Set-Location (Join-Path $Root "backend")
if (-not (Test-Path ".venv")) { python -m venv .venv }
$pythonExe = Join-Path (Get-Location) ".venv\Scripts\python.exe"
& $pythonExe -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "Could not upgrade pip." }
& $pythonExe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Backend dependency installation failed. See the README troubleshooting notes." }

Write-Host "[2/3] Preparing frontend..." -ForegroundColor Cyan
Set-Location (Join-Path $Root "frontend")
if (-not (Test-Path ".env.local")) { Copy-Item ".env.example" ".env.local" }
npm install
if ($LASTEXITCODE -ne 0) { throw "Frontend dependency installation failed." }

Write-Host "[3/3] Setup complete." -ForegroundColor Green
Write-Host "Open two VS Code terminals and run:" -ForegroundColor Yellow
Write-Host "  .\RUN-BACKEND.ps1" -ForegroundColor White
Write-Host "  .\RUN-FRONTEND.ps1" -ForegroundColor White
Write-Host "Then open http://localhost:3000" -ForegroundColor Green
