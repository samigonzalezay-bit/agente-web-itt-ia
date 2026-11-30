@echo off
chcp 65001 >nul
cd /d "%~dp0"
set ITT_OFFLINE=1
set ITT_EMBEDDINGS_BACKEND=lmstudio
set LM_STUDIO_MODEL=qwen2.5-1.5b-instruct
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1
set RUN_ID=%RANDOM%-%RANDOM%
".venv\Scripts\python.exe" -m unittest discover -s tests -p "test_*.py" -v
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" tests\evaluate_local.py funcional --output evidencia_funcional_revision-%RUN_ID%.json
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" tests\evaluate_local.py temperatura --output evidencia_temperatura_revision-%RUN_ID%.json
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" tests\evaluate_local.py estres --output evidencia_estres_revision-%RUN_ID%.json
echo Las pruebas nuevas se guardaron sin sobrescribir las evidencias finales.
echo Revisar respuestas antes de integrarlas al cierre y regenerar los documentos.
echo Ver README.md y scripts/resumir_cierre.py.
pause
