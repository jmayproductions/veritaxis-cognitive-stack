# 🖱️ Create Desktop Shortcut for MindForge OSINT
# Run this script ONCE to create a desktop shortcut

Write-Host "🖱️ Creating Desktop Shortcut..." -ForegroundColor Cyan
Write-Host ""

# Get current script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$launchBat = Join-Path $scriptDir "LAUNCH.bat"

# Get desktop path
$desktop = [Environment]::GetFolderPath("Desktop")
$shortcutPath = Join-Path $desktop "🧠 MindForge OSINT.lnk"

# Create shortcut
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $launchBat
$shortcut.WorkingDirectory = $scriptDir
$shortcut.Description = "Launch MindForge OSINT (Frontend + Backend)"
$shortcut.IconLocation = "powershell.exe,0"
$shortcut.Save()

Write-Host "✅ Shortcut created on Desktop!" -ForegroundColor Green
Write-Host ""
Write-Host "📍 Location: $shortcutPath" -ForegroundColor Yellow
Write-Host ""
Write-Host "🎯 Double-click the shortcut to launch MindForge!" -ForegroundColor Cyan
Write-Host ""

# Release COM object
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($shell) | Out-Null

pause
