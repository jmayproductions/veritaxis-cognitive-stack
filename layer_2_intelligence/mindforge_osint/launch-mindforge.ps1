# 🚀 MindForge OSINT - One-Click Launch Script
# Launches Frontend and Backend in separate PowerShell windows

Write-Host "🧠 MindForge OSINT - Starting..." -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Get script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$frontendDir = Join-Path $scriptDir "frontend"
$backendDir = Join-Path $scriptDir "backend"
$venvPath = "S:\dev\mind forge\.venv"

# Check if directories exist
if (-not (Test-Path $frontendDir)) {
    Write-Host "❌ ERROR: Frontend directory not found at: $frontendDir" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $backendDir)) {
    Write-Host "❌ ERROR: Backend directory not found at: $backendDir" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Directories validated" -ForegroundColor Green
Write-Host ""

# Launch Backend in new PowerShell window
Write-Host "🔧 Launching Backend Server..." -ForegroundColor Yellow
$backendScript = @"
Write-Host '🐍 MindForge Backend - Starting...' -ForegroundColor Magenta
Write-Host '======================================' -ForegroundColor Magenta
Write-Host ''
cd '$backendDir'
& '$venvPath\Scripts\Activate.ps1'
Write-Host '✅ Virtual environment activated' -ForegroundColor Green
Write-Host '🚀 Starting Uvicorn server on http://127.0.0.1:8000' -ForegroundColor Green
Write-Host ''
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript

Write-Host "✅ Backend launched in new window" -ForegroundColor Green
Write-Host ""

# Wait a moment for backend to start
Start-Sleep -Seconds 3

# Launch Frontend in new PowerShell window
Write-Host "⚛️ Launching Frontend Server..." -ForegroundColor Yellow
$frontendScript = @"
Write-Host '⚛️ MindForge Frontend - Starting...' -ForegroundColor Cyan
Write-Host '======================================' -ForegroundColor Cyan
Write-Host ''
cd '$frontendDir'
Write-Host '✅ Changed to frontend directory' -ForegroundColor Green
Write-Host '🚀 Starting Vite dev server...' -ForegroundColor Green
Write-Host ''
npm run dev
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript

Write-Host "✅ Frontend launched in new window" -ForegroundColor Green
Write-Host ""

# Wait for servers to initialize
Write-Host "⏳ Waiting for servers to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Display summary
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "✨ MindForge OSINT - Servers Running!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "🔧 Backend:  http://127.0.0.1:8000" -ForegroundColor Magenta
Write-Host "⚛️ Frontend: http://127.0.0.1:5173 (or next available port)" -ForegroundColor Cyan
Write-Host ""
Write-Host "📝 Check the new PowerShell windows for server logs" -ForegroundColor Yellow
Write-Host "🛑 Press Ctrl+C in each window to stop servers" -ForegroundColor Yellow
Write-Host ""
Write-Host "🎉 Ready for beta testing!" -ForegroundColor Green
Write-Host ""

# Open browser after delay
Write-Host "🌐 Opening browser in 3 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 3
Start-Process "http://127.0.0.1:5173"

Write-Host "✅ Launch complete! You can close this window." -ForegroundColor Green
