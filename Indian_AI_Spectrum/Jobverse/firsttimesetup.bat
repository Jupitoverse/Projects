@echo off
title Jobverse - First Time Setup
cd /d "%~dp0"

echo ========================================
echo   Jobverse - First Time Setup
echo ========================================
echo.

echo [1/4] Installing backend dependencies...
cd backend
pip install -r requirements.txt
if errorlevel 1 (
    echo Failed to install dependencies. Check Python/pip.
    pause
    exit /b 1
)

echo.
echo [2/4] Initializing database...
python -c "from app.models.database import init_db; init_db()"
if errorlevel 1 (
    echo Database init failed.
    pause
    exit /b 1
)

echo.
echo [3/4] Creating super admin user...
python data/seeds/create_admin.py

echo.
echo [4/4] Optional: seed portfolio templates? (run manually if needed)
echo   cd backend ^&^& python data/seeds/seed_portfolio_templates.py
echo.

cd ..
echo ========================================
echo   Setup complete. Run start.bat to launch.
echo ========================================
pause
