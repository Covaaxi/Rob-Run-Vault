@echo off
REM Builds a single standalone RobRunDashboard.exe (no Python needed to run it).
REM Requires Python + internet for the one-time PyInstaller install.
title Build Rob Run Dashboard EXE
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 ( echo Python is required. Install from https://www.python.org/downloads/ & pause & exit /b 1 )
echo Installing PyInstaller (one time)...
python -m pip install --user --upgrade pyinstaller || ( echo pip install failed & pause & exit /b 1 )
echo Building...
python -m PyInstaller --onefile --name "RobRunDashboard" --add-data "index.html;." robrun_app.py
echo.
echo Done. Your executable is in:  "%~dp0dist\RobRunDashboard.exe"
echo Keep it next to nothing else - index.html is bundled inside it.
pause
