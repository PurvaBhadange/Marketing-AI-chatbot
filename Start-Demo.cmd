@echo off
setlocal
cd /d "%~dp0frontend" || exit /b 1
where npm.cmd >nul 2>&1
if errorlevel 1 (
  echo Please install Node.js 22 LTS or newer from https://nodejs.org/ and reopen this file.
  pause
  exit /b 1
)
if not exist node_modules\.bin\vite.cmd (
  call npm.cmd ci
  if errorlevel 1 (
    pause
    exit /b 1
  )
)
call npm.cmd run demo
if errorlevel 1 pause
