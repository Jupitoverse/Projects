@echo off
title Jobverse - Start
cd /d "%~dp0"

echo Starting Jobverse...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5500
echo.

start "Jobverse Backend" cmd /k "cd /d %~dp0backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
timeout /t 2 /nobreak >nul

start "Jobverse Frontend" cmd /k "cd /d %~dp0frontend && python -m http.server 5500"
echo.
echo Both servers started. Close the backend/frontend windows to stop.
pause
