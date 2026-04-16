@echo off
echo Configurando tarea programada para actualización de loterías...
echo.

REM Obtener la ruta actual del script
set "SCRIPT_DIR=%~dp0"
set "PYTHON_PATH=%SCRIPT_DIR%venv\Scripts\python.exe"
set "SCRIPT_PATH=%SCRIPT_DIR%app\scripts\scheduler.py"

REM Verificar si Python existe
if not exist "%PYTHON_PATH%" (
    echo Python no encontrado en: %PYTHON_PATH%
    echo Por favor, asegúrate de tener un entorno virtual en venv/
    pause
    exit /b 1
)

REM Crear la tarea programada
schtasks /create /tn "Actualización Loterías" /tr "\"%PYTHON_PATH%\" -m app.scripts.scheduler --run" /sc daily /st 02:00 /ru SYSTEM /rl HIGHEST

if %errorlevel% equ 0 (
    echo.
    echo ✅ Tarea programada creada exitosamente!
    echo    Nombre: Actualización Loterías
    echo    Hora: 02:00 AM diariamente
    echo    Programa: %PYTHON_PATH%
    echo    Argumentos: -m app.scripts.scheduler --run
) else (
    echo.
    echo ❌ Error creando tarea programada.
    echo    Asegúrate de ejecutar este script como Administrador.
)

echo.
echo Para verificar la tarea:
echo   schtasks /query /tn "Actualización Loterías"
echo.
pause