<#
  local_start.ps1 — локальный запуск бэкенда (SQLite по умолчанию)
#>

Param()

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $scriptDir

$venvPython = Join-Path $scriptDir ".venv\Scripts\python.exe"
$venvPip = Join-Path $scriptDir ".venv\Scripts\pip.exe"

if (-Not (Test-Path $venvPython)) {
    Write-Host "Creating virtual environment..."
    python -m venv .venv
}

if (-Not (Test-Path $venvPython)) {
    Write-Error "Python virtual environment was not created. Install Python 3.12+ and retry."
    exit 1
}

Write-Host "Installing dependencies..."
& $venvPip install -r requirements.txt -q

Write-Host "Using Python: $venvPython"
Write-Host "Database: SQLite (default for local dev)"

& $venvPython manage.py migrate --noinput
& $venvPython manage.py ensure_admin
& $venvPython manage.py load_sample_library
if ($LASTEXITCODE -ne 0) {
    Write-Host "load_sample_library failed, trying load_demo_audio..."
    & $venvPython manage.py load_demo_audio
}

Write-Host "Starting server at http://localhost:8000"
& $venvPython manage.py runserver 0.0.0.0:8000
