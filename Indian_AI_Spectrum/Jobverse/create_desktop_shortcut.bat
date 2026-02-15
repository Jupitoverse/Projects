@echo off
REM Creates desktop launcher for Jobverse (shortcut + backup .bat)
cd /d "%~dp0"
set "DESKTOP=%USERPROFILE%\Desktop"
set "ROOT=%~dp0"

REM 1) Create Jobverse.bat on Desktop (always works when double-clicked)
set "BATFILE=%DESKTOP%\Jobverse.bat"
echo @echo off > "%BATFILE%"
echo cd /d "%ROOT%" >> "%BATFILE%"
echo call start_and_open.bat >> "%BATFILE%"
echo pause >> "%BATFILE%"
echo Created: %BATFILE%

REM 2) Create .lnk shortcut (optional; needs PowerShell)
set "SHORTCUT=%DESKTOP%\Jobverse.lnk"
set "TARGET=%ROOT%start_and_open.bat"
set "WORKDIR=%ROOT%"
powershell -NoProfile -Command "$WshShell = New-Object -ComObject WScript.Shell; $s = $WshShell.CreateShortcut('%SHORTCUT%'); $s.TargetPath = '%TARGET%'; $s.WorkingDirectory = '%WORKDIR%'; $s.Description = 'Start Jobverse'; if (Test-Path 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe') { $s.IconLocation = 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe,0' }; $s.Save(); Write-Host 'Shortcut: %SHORTCUT%'" 2>nul
if exist "%SHORTCUT%" (echo Shortcut created: Jobverse.lnk) else (echo Shortcut skipped. Use Jobverse.bat on Desktop.)

echo.
echo On your Desktop you now have:
echo   - Jobverse.bat   (double-click to start backend, frontend, and browser)
echo   - Jobverse.lnk   (if created)
echo.
pause
