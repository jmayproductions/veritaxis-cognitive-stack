@echo off
REM MindForge OSINT - One-Click Launch (Batch Version)
REM Double-click this file to start both servers

echo.
echo ========================================
echo  MindForge OSINT - Starting...
echo ========================================
echo.

REM Launch PowerShell script
powershell.exe -ExecutionPolicy Bypass -File "%~dp0launch-mindforge.ps1"

pause
