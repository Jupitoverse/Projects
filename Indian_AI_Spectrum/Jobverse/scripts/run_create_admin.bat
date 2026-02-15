@echo off
REM One-time script: Create or update super admin user (Abhishek Agrahari / abhi@indianaispectrum.com)
cd /d "%~dp0..\backend"
python data/seeds/create_admin.py
pause
