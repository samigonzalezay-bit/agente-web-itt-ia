@echo off
chcp 65001 >nul
cd /d "%~dp0"
set ITT_OFFLINE=1
".venv\Scripts\python.exe" tests\stress_test.py
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" scripts\generar_entregables.py
pause
