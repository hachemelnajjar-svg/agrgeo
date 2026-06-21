@echo off
REM ==============================================================
REM   Build AgroGeo Desktop Application
REM ==============================================================
title Building AgroGeo Desktop...

echo [1/3] Verifying frontend build...
if not exist "agrogeo-v2\frontend\dist\index.html" (
    echo [BUILD] Frontend dist not found. Building Vite project...
    pushd agrogeo-v2\frontend
    call npm.cmd run build
    popd
    echo [BUILD] Frontend build complete.
)

echo [2/3] Building executable with PyInstaller...
python -m PyInstaller --clean agrogeo_desktop.spec
if %errorlevel% neq 0 (
    echo [ERROR] PyInstaller build failed!
    pause
    exit /b 1
)

echo [3/3] Copying frontend dist next to executable...
if not exist "dist\dist" mkdir dist\dist
xcopy /E /I /Y "agrogeo-v2\frontend\dist" "dist\dist"

echo.
echo ========================================
echo   Build complete!
echo   Executable: dist\AgroGeo.exe
echo   Frontend:   dist\dist\
echo ========================================
echo   To run: double-click dist\AgroGeo.exe
echo   Frontend will be served from dist\dist\
echo ========================================
pause
