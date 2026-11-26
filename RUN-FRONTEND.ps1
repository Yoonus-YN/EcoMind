$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location (Join-Path $Root "frontend")
if (-not (Test-Path "node_modules")) { throw "Frontend dependencies not found. Run .\INSTALL-WINDOWS.ps1 first." }
if (-not (Test-Path ".env.local")) { Copy-Item ".env.example" ".env.local" }
npm run dev
