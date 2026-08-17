@echo off
cd /d "%~dp0backend"

if not exist ".venv\Scripts\python.exe" (
    echo Backend virtual environment not found. Run start-backend.bat first to set it up.
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat
echo Starting ResolveX standalone MCP server (stdio)...
python -m mcp_server.server

pause
