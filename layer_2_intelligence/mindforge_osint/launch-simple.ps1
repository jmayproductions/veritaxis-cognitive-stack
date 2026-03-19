# Simple Launch Script for MindForge
# No fancy emojis, just reliable launching

$ErrorActionPreference = "Stop"

# Get the root directory
$rootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $rootDir "backend"
$frontendDir = Join-Path $rootDir "frontend"

Write-Host "======================================" -ForegroundColor Cyan
Write-Host " MindForge OSINT Platform - Launcher" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Validate directories
if (-not (Test-Path $backendDir)) {
    Write-Host "ERROR: Backend directory not found at: $backendDir" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $frontendDir)) {
    Write-Host "ERROR: Frontend directory not found at: $frontendDir" -ForegroundColor Red
    exit 1
}

Write-Host "Root Directory: $rootDir" -ForegroundColor Gray
Write-Host "Backend Directory: $backendDir" -ForegroundColor Gray
Write-Host "Frontend Directory: $frontendDir" -ForegroundColor Gray
Write-Host ""

# Launch Backend
Write-Host "[1/2] Starting Backend Server..." -ForegroundColor Yellow
$backendScript = @"
Write-Host 'MindForge Backend - Starting...' -ForegroundColor Magenta
Write-Host '======================================' -ForegroundColor Magenta
Write-Host ''
cd '$backendDir'
Write-Host 'Activating Python environment...' -ForegroundColor Green
.\.venv\Scripts\Activate.ps1
Write-Host 'Starting Uvicorn server...' -ForegroundColor Green
Write-Host ''
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript
Write-Host "Backend launched in new window (port 8000)" -ForegroundColor Green
Write-Host ""

# Wait for backend to start
Start-Sleep -Seconds 3

# Launch Frontend
Write-Host "[2/2] Starting Frontend Server..." -ForegroundColor Yellow
$frontendScript = @"
Write-Host 'MindForge Frontend - Starting...' -ForegroundColor Cyan
Write-Host '======================================' -ForegroundColor Cyan
Write-Host ''
cd '$frontendDir'
Write-Host 'Changed to frontend directory' -ForegroundColor Green
Write-Host 'Starting Vite dev server...' -ForegroundColor Green
Write-Host ''
npm run dev
"@

Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript
Write-Host "Frontend launched in new window (port 5173/5174/5175)" -ForegroundColor Green
Write-Host ""

# Wait for servers to initialize
Write-Host "Waiting for servers to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Open browser with cleanup page
Write-Host "Opening browser..." -ForegroundColor Green
Start-Process "http://127.0.0.1:5173/clear-and-launch.html"

Write-Host ""
Write-Host "======================================" -ForegroundColor Green
Write-Host " MindForge is now running!" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green
Write-Host ""
Write-Host "Backend:  http://127.0.0.1:8000" -ForegroundColor Cyan
Write-Host "Frontend: http://127.0.0.1:5173 (check console for actual port)" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press any key to close this launcher window..." -ForegroundColor Gray
Write-Host "(Backend and Frontend will keep running in their own windows)" -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
