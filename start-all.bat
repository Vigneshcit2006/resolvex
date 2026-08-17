@echo off
echo Launching ResolveX backend and frontend in separate windows...
start "ResolveX Backend"  cmd /k "%~dp0start-backend.bat"
timeout /t 3 /nobreak >nul
start "ResolveX Frontend" cmd /k "%~dp0start-frontend.bat"
echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:3000
