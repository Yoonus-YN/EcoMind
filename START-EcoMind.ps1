$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Write-Host "EcoMind AI project root: $Root" -ForegroundColor Green
Write-Host "Start the backend in Terminal 1:" -ForegroundColor Cyan
Write-Host "  cd `"$Root\backend`"; .\.venv\Scripts\Activate.ps1; uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
Write-Host "Start the frontend in Terminal 2:" -ForegroundColor Cyan
Write-Host "  cd `"$Root\frontend`"; npm run dev"
Write-Host "Backend docs: http://127.0.0.1:8000/docs"
Write-Host "Frontend:     http://localhost:3000"
