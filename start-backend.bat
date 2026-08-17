@echo off
cd /d "%~dp0backend"

if not exist ".venv\Scripts\python.exe" (
    echo Creating virtual environment...
    python -m venv .venv
    call .venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call .venv\Scripts\activate.bat
)

if not exist "resolvex.db" (
    echo Seeding database...
    python seed.py
)

echo Starting ResolveX backend on http://localhost:8000
uvicorn app.main:app --reload --port 8000

pause
