@echo off
title Rob Run Command Center
cd /d "%~dp0"
where python >nul 2>nul
if errorlevel 1 (
  echo.
  echo   Python is required to run the live launcher.
  echo   Install it from https://www.python.org/downloads/  ^(tick "Add to PATH"^)
  echo   -- or just open index.html directly for the offline app.
  echo.
  pause
  exit /b 1
)
python "%~dp0robrun_app.py" %*
pause
