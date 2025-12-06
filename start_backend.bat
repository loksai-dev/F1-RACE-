@echo off
echo ========================================
echo Starting F1 Backend API Server
echo ========================================
cd /d "%~dp0"
python api/app.py
pause


