@echo off
REM ═══════════════════════════════════════════════════════════════════════════════
REM MaySkull JAM MODE - One-Click Local AI Stack Launcher
REM ═══════════════════════════════════════════════════════════════════════════════
REM Boots all MaySkull LLM stack services in parallel
REM ═══════════════════════════════════════════════════════════════════════════════

echo.
echo ════════════════════════════════════════════════════════════════
echo   🎛️  MAYSKULL JAM MODE - Local AI Stack Launcher
echo ════════════════════════════════════════════════════════════════
echo.

REM Set paths
set MAYSKULL_ROOT=%~dp0..\..\..
set SCRIPTS_DIR=%MAYSKULL_ROOT%\scripts\llm_stack
set VENV=%MAYSKULL_ROOT%\.venv\Scripts

REM Check virtual environment
if not exist "%VENV%\activate.bat" (
    echo ❌ Virtual environment not found at: %VENV%
    echo Please run: python -m venv .venv
    pause
    exit /b 1
)

REM Create logs directory
if not exist "%SCRIPTS_DIR%\logs" mkdir "%SCRIPTS_DIR%\logs"

echo 📋 Starting services...
echo.

REM 1. Check Ollama
echo [1/4] 🚀 Checking Ollama...
where ollama >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   ✅ Ollama found - starting server...
    start "Ollama Server" /MIN cmd /k "ollama serve > %SCRIPTS_DIR%\logs\ollama.log 2>&1"
    timeout /t 2 /nobreak >nul
) else (
    echo   ⚠️  Ollama not installed - skipping
    echo   Install from: https://ollama.com/download
)

REM 2. MixBot API
echo [2/4] 🎤 Starting MixBot API (port 8010)...
start "MaySkull MixBot API" cmd /k "cd /d %SCRIPTS_DIR% && %VENV%\activate && python multimodal_mixbot.py"
timeout /t 2 /nobreak >nul

REM 3. Monitor API
echo [3/4] 📈 Starting Monitor API (port 8020)...
start "MaySkull Monitor API" cmd /k "cd /d %SCRIPTS_DIR% && %VENV%\activate && python monitor_api.py"
timeout /t 2 /nobreak >nul

REM 4. Open UI
echo [4/4] 🖥️  Opening MixBot UI...
start "" "%SCRIPTS_DIR%\frontend\mixbot_ui.html"

echo.
echo ════════════════════════════════════════════════════════════════
echo   ✅ JAM MODE ONLINE
echo ════════════════════════════════════════════════════════════════
echo.
echo   Services running:
echo   • MixBot API:    http://localhost:8010
echo   • Monitor API:   http://localhost:8020
echo   • Ollama:        http://localhost:11434
echo.
echo   Web UI opened in browser
echo   API docs at:     http://localhost:8010/docs
echo.
echo   Press Ctrl+C in service windows to stop
echo ════════════════════════════════════════════════════════════════
echo.
pause
