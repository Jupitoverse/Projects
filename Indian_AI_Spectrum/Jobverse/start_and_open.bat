@echo off
title Jobverse Launcher
cd /d "%~dp0"
set "ROOT=%~dp0"

echo Jobverse: Starting BOTH backend and frontend...
echo.

REM 0) Fix super admin so login works (run check_login.py in backend folder)
if exist "%ROOT%backend\check_login.py" (
  cd /d "%ROOT%backend"
  python check_login.py 2>nul
  cd /d "%ROOT%"
)
echo.

REM 1) Start backend from its own folder (so "app" module is found)
start "Jobverse Backend" /min cmd /k call "%ROOT%backend\run_server.bat"
timeout /t 3 /nobreak >nul

REM 2) Start frontend from its own folder
start "Jobverse Frontend" /min cmd /k call "%ROOT%frontend\run_server.bat"

REM 3) Wait for servers to be ready then open browser
echo Waiting for servers to start...
timeout /t 6 /nobreak >nul

REM 4) Open login page (Chrome preferred, else default browser)
set "URL=http://localhost:5500/login.html"
if exist "C:\Program Files\Google\Chrome\Application\chrome.exe" (
    start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" "%URL%"
) else if exist "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" (
    start "" "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe" "%URL%"
) else (
    start "" "%URL%"
)

echo.
echo Done. Login page should open in browser.
echo To stop: close "Jobverse Backend" and "Jobverse Frontend" from Taskbar.
timeout /t 2 /nobreak >nul
exit
 