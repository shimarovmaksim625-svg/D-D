@echo off
chcp 65001 >nul
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" main.py
    goto result
)

where python >nul 2>nul
if not errorlevel 1 (
    python main.py
    goto result
)

where py >nul 2>nul
if not errorlevel 1 (
    py main.py
    goto result
)

echo Python не найден. Установите Python или создайте виртуальное окружение.
pause
exit /b 1

:result
if errorlevel 1 (
    echo.
    echo Игра завершилась с ошибкой.
    pause
)
