@echo off
title Push AI Quiz Assistant to Remote
cd /d "%~dp0"

set GITEXE=C:\Users\48742\.workbuddy\binaries\PortableGit\versions\1.3.0\cmd\git.exe

echo ============================================
echo   Push AI Quiz Assistant to Gitee / GitHub
echo ============================================
echo.
echo BEFORE YOU START (do this in your browser first):
echo   1. Log in to Gitee (gitee.com) or GitHub (github.com)
echo   2. Create a NEW EMPTY repository
echo      - Do NOT check "Initialize with README"
echo      - Make it PRIVATE if you want
echo   3. Copy the repository HTTPS URL
echo.
echo Example: https://gitee.com/yourname/ai-quiz-assistant.git
echo.
set /p URL=Paste your repository URL and press Enter: 

if "%URL%"=="" (
  echo ERROR: No URL entered.
  pause
  exit /b 1
)

"%GITEXE%" remote remove origin >nul 2>&1
"%GITEXE%" remote add origin %URL%
echo.
echo Remote set to: %URL%
echo Pushing main branch...
echo.
echo When prompted, enter your credentials:
echo   Gitee  - use your account + password
echo   GitHub - use your account + Personal Access Token as password
echo.

"%GITEXE%" push -u origin main

if errorlevel 1 (
  echo.
  echo [FAILED] Common fixes:
  echo   1. Wrong URL - run this script again with the correct URL
  echo   2. Login failed - Gitee uses password, GitHub needs a Personal
  echo      Access Token (Settings - Developer settings - Tokens)
  echo   3. Repo has a README - delete it on the website, then retry
  echo   4. Network blocked - check your internet connection
) else (
  echo.
  echo [SUCCESS] Pushed! Send this repository URL to your leader:
  echo   %URL%
  echo   (Send the homepage URL without the trailing .git)
)
echo.
pause
