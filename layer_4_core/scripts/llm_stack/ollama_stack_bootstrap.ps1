# ═══════════════════════════════════════════════════════════════════════════════
# MaySkull Ollama Stack Bootstrap Script
# ═══════════════════════════════════════════════════════════════════════════════
# Sets up Ollama, pulls models, configures firewall, and verifies connectivity
# ═══════════════════════════════════════════════════════════════════════════════

Write-Host ""
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  🔧 MAYSKULL OLLAMA STACK BOOTSTRAP" -ForegroundColor Cyan
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Require admin
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole] "Administrator")
if (-not $isAdmin) {
    Write-Host "❌ This script requires Administrator privileges" -ForegroundColor Red
    Write-Host "   Right-click and select 'Run as Administrator'" -ForegroundColor Yellow
    pause
    exit 1
}

# 1. Check and install Ollama
Write-Host "[1/5] 🚀 Checking Ollama installation..." -ForegroundColor Green

$ollamaInstalled = Get-Command "ollama" -ErrorAction SilentlyContinue
if (-not $ollamaInstalled) {
    Write-Host "  📦 Ollama not found - installing..." -ForegroundColor Yellow
    
    $installerPath = "$env:TEMP\OllamaSetup.exe"
    
    try {
        Write-Host "  ⬇️  Downloading installer..."
        Invoke-WebRequest -Uri "https://ollama.com/download/OllamaSetup.exe" -OutFile $installerPath -UseBasicParsing
        
        Write-Host "  🔧 Running installer..."
        Start-Process -FilePath $installerPath -Wait -NoNewWindow
        
        Write-Host "  ✅ Ollama installed successfully" -ForegroundColor Green
    } catch {
        Write-Host "  ❌ Failed to install Ollama: $_" -ForegroundColor Red
        Write-Host "  Please download manually from: https://ollama.com" -ForegroundColor Yellow
        pause
        exit 1
    }
} else {
    Write-Host "  ✅ Ollama already installed" -ForegroundColor Green
}

# 2. Pull LLaMA2 model
Write-Host ""
Write-Host "[2/5] 📦 Pulling LLaMA2 model..." -ForegroundColor Green

try {
    ollama pull llama2
    Write-Host "  ✅ LLaMA2 model ready" -ForegroundColor Green
} catch {
    Write-Host "  ⚠️  Failed to pull model: $_" -ForegroundColor Yellow
    Write-Host "  You can pull it later with: ollama pull llama2" -ForegroundColor Yellow
}

# 3. Start Ollama service
Write-Host ""
Write-Host "[3/5] 🧠 Starting Ollama server..." -ForegroundColor Green

$ollamaProcess = Get-Process -Name "ollama" -ErrorAction SilentlyContinue
if (-not $ollamaProcess) {
    Start-Process -FilePath "ollama" -ArgumentList "serve" -WindowStyle Hidden
    Start-Sleep -Seconds 3
    Write-Host "  ✅ Ollama server started" -ForegroundColor Green
} else {
    Write-Host "  ✅ Ollama already running" -ForegroundColor Green
}

# 4. Configure Windows Firewall
Write-Host ""
Write-Host "[4/5] 🔥 Configuring Windows Firewall..." -ForegroundColor Green

$ruleName = "Ollama LLM API (MaySkull)"
$existingRule = Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue

if ($existingRule) {
    Write-Host "  ℹ️  Firewall rule already exists" -ForegroundColor Cyan
} else {
    try {
        New-NetFirewallRule `
            -DisplayName $ruleName `
            -Direction Inbound `
            -LocalPort 11434 `
            -Protocol TCP `
            -Action Allow `
            -Profile Private,Domain `
            | Out-Null
        
        Write-Host "  ✅ Firewall rule created (port 11434)" -ForegroundColor Green
    } catch {
        Write-Host "  ⚠️  Failed to create firewall rule: $_" -ForegroundColor Yellow
    }
}

# 5. Verify connectivity
Write-Host ""
Write-Host "[5/5] 🔍 Verifying Ollama API..." -ForegroundColor Green

Start-Sleep -Seconds 2

try {
    $response = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -Method GET -TimeoutSec 10
    
    if ($response.models) {
        Write-Host "  ✅ Ollama API responding!" -ForegroundColor Green
        Write-Host ""
        Write-Host "  Available models:" -ForegroundColor Cyan
        foreach ($model in $response.models) {
            Write-Host "    • $($model.name)" -ForegroundColor White
        }
    } else {
        Write-Host "  ⚠️  API responding but no models found" -ForegroundColor Yellow
    }
} catch {
    Write-Host "  ❌ Failed to connect to Ollama on port 11434" -ForegroundColor Red
    Write-Host "  Error: $_" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "  Troubleshooting:" -ForegroundColor Cyan
    Write-Host "    1. Check if Ollama is running: Get-Process ollama" -ForegroundColor White
    Write-Host "    2. Check firewall settings" -ForegroundColor White
    Write-Host "    3. Restart Ollama: ollama serve" -ForegroundColor White
}

# Final notes
Write-Host ""
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "  ✅ OLLAMA STACK READY" -ForegroundColor Green
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Ollama API:     http://localhost:11434" -ForegroundColor White
Write-Host "  Test command:   ollama run llama2" -ForegroundColor White
Write-Host "  List models:    ollama list" -ForegroundColor White
Write-Host ""
Write-Host "  ⚠️  Antivirus Note:" -ForegroundColor Yellow
Write-Host "     If using Avast/other AV, add exception for:" -ForegroundColor White
Write-Host "     C:\Users\$env:USERNAME\AppData\Local\Programs\Ollama" -ForegroundColor White
Write-Host ""
Write-Host "════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

pause
