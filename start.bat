@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
set "PY=.venv\Scripts\python.exe"
"%PY%" -c "import django, psycopg" 2>nul || "%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto end
"%PY%" launch.py
:end
pause
