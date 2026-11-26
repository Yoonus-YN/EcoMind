$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location (Join-Path $Root "backend")
if (-not (Test-Path ".venv\Scripts\Activate.ps1")) { throw "Backend environment not found. Run .\INSTALL-WINDOWS.ps1 first." }
. .\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
