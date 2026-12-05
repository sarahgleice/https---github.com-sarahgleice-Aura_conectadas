$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location (Join-Path $Root "backend")

if (-not (Test-Path ".venv\Scripts\uvicorn.exe")) {
    Write-Error "Virtualenv não encontrado em backend\.venv. Execute a instalação descrita no README.md primeiro."
}

.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
