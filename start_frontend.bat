@echo off
echo ========================================
echo Starting F1 React Frontend
echo ========================================
echo.
echo NOTE: This requires Node.js to be installed
echo Download from: https://nodejs.org/
echo.
cd /d "%~dp0\frontend"
if exist "node_modules" (
    echo Dependencies already installed
) else (
    echo Installing dependencies...
    call npm install
)
echo.
echo Starting development server...
call npm run dev
pause


