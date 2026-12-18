@echo off
setlocal
cd /d "%~dp0" || exit /b 1
docker info >nul 2>&1
if errorlevel 1 (
  echo Install and start Docker Desktop with Linux containers, then reopen this file.
  pause
  exit /b 1
)
echo First startup downloads dependencies and models. This may take several minutes.
docker compose up --build -d
if errorlevel 1 (
  docker compose logs --tail 25
  pause
  exit /b 1
)
echo Visit http://127.0.0.1:5173 and http://127.0.0.1:8000/docs
echo To stop, open a terminal in this folder and run docker compose down
start "" http://127.0.0.1:5173
pause
