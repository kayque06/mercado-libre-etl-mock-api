$ErrorActionPreference = "Stop"

$ProjectRoot = $PSScriptRoot
$Python = Join-Path `
    $ProjectRoot `
    ".venv\Scripts\python.exe"

if (-not (Test-Path $Python)) {
    throw (
        "Ambiente virtual não encontrado. " +
        "Execute: python -m venv .venv"
    )
}

Set-Location $ProjectRoot

& $Python `
    -m uvicorn `
    app:app `
    --host 127.0.0.1 `
    --port 8000
