@echo off
echo =========================================
echo   Sistema de Registro de Pacientes
echo   Clinica de Acupuntura Puebla
echo =========================================
echo.

cd /d "%~dp0"

if not exist "venv" (
    echo Creando entorno virtual...
    python -m venv venv
    echo.
)

echo Activando entorno virtual...
call venv\Scripts\activate.bat

echo Verificando dependencias...
pip install -r requirements.txt -q

echo.
echo Iniciando aplicacion...
echo.
python main.py

pause
