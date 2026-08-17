@echo off
cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo Installing frontend dependencies...
    call npm install
)

echo Starting ResolveX frontend on http://localhost:3000
call npm run dev

pause
