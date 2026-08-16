@echo off
REM local_start.bat — локальный запуск бэкенда (SQLite по умолчанию)
cd /d "%~dp0"

if not exist .venv\Scripts\python.exe (
  echo Creating virtual environment...
  python -m venv .venv
)

if not exist .venv\Scripts\python.exe (
  echo Python virtual environment was not created. Install Python 3.12+ and retry.
  exit /b 1
)

echo Installing dependencies...
.venv\Scripts\pip.exe install -r requirements.txt -q

echo Database: SQLite (default for local dev)
.venv\Scripts\python.exe manage.py migrate --noinput
.venv\Scripts\python.exe manage.py ensure_admin
.venv\Scripts\python.exe manage.py load_sample_library
if errorlevel 1 (
  echo load_sample_library failed, trying load_demo_audio...
  .venv\Scripts\python.exe manage.py load_demo_audio
)

echo Starting server at http://localhost:8000
.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
