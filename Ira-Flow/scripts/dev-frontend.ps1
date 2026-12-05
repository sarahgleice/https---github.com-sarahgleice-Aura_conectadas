$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $Root "frontend")

if (-not (Test-Path "node_modules")) {
    Write-Error "node_modules não encontrado. Execute 'npm install' em frontend/ primeiro."
}

npm run dev
