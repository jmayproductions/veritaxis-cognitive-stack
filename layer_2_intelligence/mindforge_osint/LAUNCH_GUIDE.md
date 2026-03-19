# 🚀 MindForge OSINT - Launch Scripts

## Quick Start

### **Option 1: Double-Click Launch (Easiest)**
Simply double-click `LAUNCH.bat` in Windows Explorer.

This will:
1. ✅ Launch backend server in a new PowerShell window (port 8000)
2. ✅ Launch frontend dev server in a new PowerShell window (port 5173+)
3. ✅ Open your default browser to the frontend
4. ✅ Keep both servers running in separate windows

### **Option 2: PowerShell Direct**
Right-click `launch-mindforge.ps1` → Run with PowerShell

### **Option 3: Manual Launch**
If you prefer manual control:

**Terminal 1 - Backend:**
```powershell
cd "S:\dev\mind forge\.venv"
.\Scripts\Activate.ps1
cd "S:\dev\mind forge\mindforge-osint-v01.3\backend"
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 - Frontend:**
```powershell
cd "S:\dev\mind forge\mindforge-osint-v01.3\frontend"
npm run dev
```

---

## 🎯 What Gets Launched

### Backend Server
- **Port**: 8000
- **URL**: http://127.0.0.1:8000
- **API Docs**: http://127.0.0.1:8000/docs
- **Tech**: FastAPI + Uvicorn
- **Window**: Purple/Magenta terminal
- **Auto-reload**: Enabled (watches for file changes)

### Frontend Server
- **Port**: 5173 (or next available: 5174, 5175, etc.)
- **URL**: http://127.0.0.1:5173
- **Tech**: Vite + React + TypeScript
- **Window**: Cyan terminal
- **Hot reload**: Enabled (instant updates)

---

## 🛑 Stopping Servers

### To Stop:
1. Click on each PowerShell window
2. Press `Ctrl+C`
3. Confirm with `Y` if prompted
4. Close the windows

### Emergency Stop:
If servers won't stop normally:
```powershell
# Kill all Python processes (backend)
taskkill /F /IM python.exe

# Kill all Node processes (frontend)
taskkill /F /IM node.exe
```

**⚠️ Warning**: This will kill ALL Python/Node processes, not just MindForge!

---

## 📋 Requirements

### Before First Launch:

1. **Python Virtual Environment**
   - Located at: `S:\dev\mind forge\.venv`
   - Should have FastAPI, Uvicorn, and dependencies installed

2. **Node.js & NPM**
   - Node.js 18+ installed globally
   - Frontend dependencies installed (`npm install` already run)

3. **PowerShell Execution Policy**
   - May need to allow script execution:
   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

---

## 🔧 Troubleshooting

### **Backend Won't Start**
**Problem**: Virtual environment not found
**Solution**:
```powershell
cd "S:\dev\mind forge"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
cd mindforge-osint-v01.3\backend
pip install -r requirements.txt
```

**Problem**: Port 8000 already in use
**Solution**:
```powershell
# Find what's using port 8000
netstat -ano | findstr :8000

# Kill that process (replace <PID> with actual process ID)
taskkill /F /PID <PID>
```

### **Frontend Won't Start**
**Problem**: Node modules missing
**Solution**:
```powershell
cd "S:\dev\mind forge\mindforge-osint-v01.3\frontend"
npm install
```

**Problem**: Ports 5173-5175 all in use
**Solution**: Vite will auto-increment to next available port (5176, 5177, etc.)
- Check terminal output for actual port
- Update your browser URL accordingly

### **Execution Policy Error**
**Problem**: "...cannot be loaded because running scripts is disabled..."
**Solution**:
```powershell
# Run as Administrator, then:
Set-ExecutionPolicy RemoteSigned -Scope CurrentUser

# Or bypass for single script:
powershell -ExecutionPolicy Bypass -File launch-mindforge.ps1
```

### **Browser Doesn't Open**
- Launch script will attempt to open http://127.0.0.1:5173
- If frontend started on different port, manually navigate to it
- Check frontend terminal window for actual URL

---

## 🎨 Script Features

### ✅ Automatic Checks
- Validates directories exist before launch
- Activates Python virtual environment
- Changes to correct working directories
- Shows colorized status messages

### ✅ Separate Windows
- Backend and Frontend run in isolated PowerShell windows
- Each window stays open for debugging
- Can stop/restart individually

### ✅ Smart Delays
- 3-second wait between backend and frontend launch
- 5-second initialization period
- 3-second delay before opening browser

### ✅ Informative Output
- Color-coded messages (Green=success, Red=error, Yellow=info)
- Shows URLs for both servers
- Instructions for stopping servers

---

## 📝 Customization

### Change Backend Port
Edit `launch-mindforge.ps1` line:
```powershell
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
# Change 8000 to your desired port
```

### Change Virtual Environment Location
Edit `launch-mindforge.ps1` line:
```powershell
$venvPath = "S:\dev\mind forge\.venv"
# Change to your venv location
```

### Disable Auto Browser Opening
Comment out in `launch-mindforge.ps1`:
```powershell
# Start-Process "http://127.0.0.1:5173"
```

### Add Additional Services
Add more `Start-Process powershell` blocks in `launch-mindforge.ps1`:
```powershell
$myServiceScript = @"
cd 'C:\path\to\service'
npm start
"@
Start-Process powershell -ArgumentList "-NoExit", "-Command", $myServiceScript
```

---

## 🐳 Docker Comparison

### Your LLM Docker Setup (Nice!)
```bash
docker-compose up
# OR
docker run ...
```
**Benefits**: Single command, isolated, reproducible

### MindForge Launch Script (Similar!)
```batch
LAUNCH.bat
# OR
launch-mindforge.ps1
```
**Benefits**: Single command, multiple terminals, easy debugging

**Future**: Could Dockerize MindForge too!
```yaml
# docker-compose.yml (future)
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
  frontend:
    build: ./frontend
    ports:
      - "5173:5173"
```

---

## 📊 Process Management

### View Running Servers
```powershell
# Backend (Python)
Get-Process python | Select-Object Id, ProcessName, CPU

# Frontend (Node)
Get-Process node | Select-Object Id, ProcessName, CPU
```

### Check Ports
```powershell
# See what's listening on ports
netstat -ano | findstr "8000 5173 5174 5175"
```

### Memory Usage
```powershell
# Backend memory
(Get-Process python).WorkingSet64 / 1MB

# Frontend memory
(Get-Process node).WorkingSet64 / 1MB
```

---

## ✅ Beta Test Checklist

Before tomorrow's beta test:

- [ ] Run `LAUNCH.bat` to test both servers start
- [ ] Verify backend accessible at http://127.0.0.1:8000/docs
- [ ] Verify frontend loads at http://127.0.0.1:5173
- [ ] Test node color customization feature
- [ ] Create test graph with mixed colors
- [ ] Verify colors persist after reload
- [ ] Test all 16 node categories
- [ ] Test fence creation/editing
- [ ] Test edge effects (all 20+ types)
- [ ] Test media uploads (portraits, thumbnails, etc.)
- [ ] Test graph save/load
- [ ] Test export to Markdown/JSON

---

## 🎉 Success Indicators

### Backend Running ✅
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [xxxxx] using WatchFiles
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Frontend Running ✅
```
VITE v5.4.20  ready in 201 ms

➜  Local:   http://127.0.0.1:5173/
➜  press h + enter to show help
```

### Browser Opens ✅
- MindForge OSINT interface loads
- Dark cyberpunk theme visible
- Canvas ready for nodes
- Toolbar with all tools
- No console errors (F12)

---

## 📞 Support

If launch scripts fail:
1. Check terminal output for specific errors
2. Verify requirements (Python venv, Node.js, npm packages)
3. Try manual launch to isolate issue
4. Check firewall/antivirus isn't blocking ports
5. Ensure no other services using ports 8000, 5173

---

**Created**: 2025-10-13
**Version**: 1.0
**Tested**: Windows 11, PowerShell 5.1+, Python 3.11+, Node.js 18+
