@echo off
REM Build a standalone desktop application for AgroGeo.
python -m pip install --upgrade pyinstaller
python -m PyInstaller --onefile --add-data "agrogeo_full_platform.html;." --add-data "agrogeo_platform_mockup.html;." agrogeo_backend.py
echo Build complete. The executable can be found in the dist folder.
pause
