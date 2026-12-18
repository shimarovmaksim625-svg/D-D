@echo off
chcp 65001 >nul
cd /d "%~dp0"

powershell -NoProfile -Command "$p=Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -UseBasicParsing -TimeoutSec 2 -ErrorAction SilentlyContinue; if ($p.StatusCode -eq 200) { exit 0 } else { exit 1 }" >nul 2>nul
if errorlevel 1 (
    if exist "%LOCALAPPDATA%\Programs\Ollama\ollama app.exe" (
        start "" "%LOCALAPPDATA%\Programs\Ollama\ollama app.exe"
    )

    powershell -NoProfile -Command "$ok=$false; for ($i=0; $i -lt 30; $i++) { try { $p=Invoke-WebRequest -Uri 'http://127.0.0.1:11434/api/tags' -UseBasicParsing -TimeoutSec 2 -ErrorAction Stop; if ($p.StatusCode -eq 200) { $ok=$true; break } } catch {}; Start-Sleep -Seconds 1 }; if (-not $ok) { exit 1 }" >nul 2>nul
    if errorlevel 1 (
        echo Ollama не отвечает на http://127.0.0.1:11434.
        echo Запустите Ollama вручную и проверьте порт командой:
        echo   ollama list
        pause
        exit /b 1
    )
)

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
