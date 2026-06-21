@echo off
REM AgroGeo v2 - Start script
echo ========================================
echo   AgroGeo v2 - Plateforme Geo-Agricole
echo ========================================
echo.

REM Check if frontend dist exists
if not exist "agrogeo-v2\frontend\dist" (
    echo [INFO] Frontend dist not found. Building Vite project...
    cd agrogeo-v2\frontend
    call npm.cmd run build
    cd ..\..
    echo [INFO] Frontend build complete.
)

echo [INFO] Starting AgroGeo desktop app...
echo [INFO] Backend API: http://127.0.0.1:8000
echo [INFO] Ctrl+C to stop
echo.

python agrogeo_backend.py
pause
