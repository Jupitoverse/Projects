@echo off
REM Run periodically (e.g. every 10 hours via Task Scheduler) to push changes to GitHub
cd /d "%~dp0.."
git add -A
git status
git commit -m "Jobverse: periodic sync %date% %time%" 2>nul
if errorlevel 1 (
    echo Nothing to commit or not a git repo.
) else (
    git push
)
REM Remove 'pause' when running from Task Scheduler (every 10 hours)
if "%1" neq "auto" pause
