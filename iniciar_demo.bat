@echo off
chcp 65001 >nul
cd /d "%~dp0"
set ITT_OFFLINE=1
set HF_HUB_OFFLINE=1
set TRANSFORMERS_OFFLINE=1
set OPENBLAS_NUM_THREADS=1
set OMP_NUM_THREADS=1
set MKL_NUM_THREADS=1
if not defined ITT_EMBEDDINGS_BACKEND set ITT_EMBEDDINGS_BACKEND=lmstudio
if not exist ".venv\Scripts\python.exe" (
    echo Primero instala el entorno indicado en README.md.
    pause
    exit /b 1
)
echo Abre http://127.0.0.1:7860. Para consultas, inicia LM Studio en puerto 1234.
".venv\Scripts\python.exe" app.py
pause
