@echo off
title AI Quiz Assistant - Launcher
echo Starting backend and frontend...
echo.

set WBTEMP=C:\Users\48742\.workbuddy\binaries
set PYEXE=%WBTEMP%\python\envs\default\Scripts\python.exe

rem Read the currently installed Node version from WorkBuddy's pointer file
set /p NODEVER=<"%WBTEMP%\node\versions\current"
set NPMCMD=%WBTEMP%\node\versions\%NODEVER%\npm.cmd

if not exist "%NPMCMD%" (
  echo ERROR: npm not found at %NPMCMD%
  pause
  exit /b 1
)

cd /d "%~dp0backend"
start "Quiz Backend" "%PYEXE%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000

cd /d "%~dp0frontend"
start "Quiz Frontend" "%NPMCMD%" run dev -- --host 127.0.0.1

echo.
echo Waiting for frontend to be ready...
timeout /t 6 /nobreak >nul
echo Opening http://localhost:5173 in your browser.
start "" http://localhost:5173
echo.
echo Close the two "Quiz" console windows to stop the servers.
echo.
pause
