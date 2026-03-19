# 🚨 EMERGENCY BACKUP SCRIPT - Save Your 23 Nodes!
# Run this immediately to backup your data

Write-Host "🚨 MindForge OSINT - Emergency Data Backup" -ForegroundColor Red
Write-Host "==========================================" -ForegroundColor Red
Write-Host ""

# Create backup directory
$backupDir = "S:\dev\mind forge\mindforge-osint-v01.3\EMERGENCY_BACKUPS"
if (-not (Test-Path $backupDir)) {
    New-Item -ItemType Directory -Path $backupDir | Out-Null
}

$timestamp = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
$backupFile = Join-Path $backupDir "backup_$timestamp.json"

Write-Host "📁 Creating backup at: $backupFile" -ForegroundColor Yellow
Write-Host ""

# Create JavaScript to extract localStorage
$jsScript = @'
// Extract all MindForge localStorage data
const data = {};

// Get all relevant keys
const keys = [
    'mindforge-unified.storage',
    'mindforge-unified.backups',
    'mindforge-osint.projects',
    'mindforge-osint.autosaves',
    'mindforge-osint.graph',
    'osint-graph-data'
];

keys.forEach(key => {
    const value = localStorage.getItem(key);
    if (value) {
        try {
            data[key] = JSON.parse(value);
        } catch (e) {
            data[key] = value;
        }
    }
});

// Also scan for any keys containing 'mindforge' or 'osint'
for (let i = 0; i < localStorage.length; i++) {
    const key = localStorage.key(i);
    if ((key.includes('mindforge') || key.includes('osint')) && !keys.includes(key)) {
        try {
            data[key] = JSON.parse(localStorage.getItem(key));
        } catch (e) {
            data[key] = localStorage.getItem(key);
        }
    }
}

// Create summary
data._BACKUP_METADATA = {
    timestamp: new Date().toISOString(),
    totalKeys: Object.keys(data).length - 1,
    url: window.location.href
};

// Count nodes
if (data['mindforge-unified.storage']?.currentProject?.data?.nodes) {
    data._BACKUP_METADATA.nodeCount = data['mindforge-unified.storage'].currentProject.data.nodes.length;
}
if (data['mindforge-osint.projects']?.[0]?.data?.nodes) {
    data._BACKUP_METADATA.projectsNodeCount = data['mindforge-osint.projects'][0].data.nodes.length;
}

// Output as formatted JSON
JSON.stringify(data, null, 2);
'@

# Save JS script
$jsFile = Join-Path $backupDir "extract-script.js"
$jsScript | Out-File -Encoding utf8 $jsFile

Write-Host "✅ Extraction script created" -ForegroundColor Green
Write-Host ""
Write-Host "🔧 NEXT STEPS:" -ForegroundColor Cyan
Write-Host "1. Open MindForge in browser: http://127.0.0.1:5175/" -ForegroundColor Yellow
Write-Host "2. Press F12 to open Developer Tools" -ForegroundColor Yellow
Write-Host "3. Go to the 'Console' tab" -ForegroundColor Yellow
Write-Host "4. Copy and paste this entire command:" -ForegroundColor Yellow
Write-Host ""
Write-Host $jsScript -ForegroundColor White
Write-Host ""
Write-Host "5. Press Enter - you'll see the JSON output" -ForegroundColor Yellow
Write-Host "6. Right-click the output > Copy object" -ForegroundColor Yellow
Write-Host "7. Paste into a text file and save as: $backupFile" -ForegroundColor Yellow
Write-Host ""
Write-Host "OR - Easier method:" -ForegroundColor Cyan
Write-Host "1. Open browser to: http://127.0.0.1:5175/" -ForegroundColor Yellow
Write-Host "2. F12 > Application tab > Local Storage > http://127.0.0.1:5175" -ForegroundColor Yellow
Write-Host "3. Right-click on entries > Export" -ForegroundColor Yellow
Write-Host ""

# Also create a simple HTML backup tool
$htmlBackup = @"
<!DOCTYPE html>
<html>
<head>
    <title>MindForge Data Backup Tool</title>
    <style>
        body { font-family: monospace; padding: 20px; background: #1e293b; color: #e2e8f0; }
        button { padding: 10px 20px; margin: 10px; font-size: 16px; cursor: pointer; background: #3b82f6; color: white; border: none; border-radius: 5px; }
        button:hover { background: #2563eb; }
        pre { background: #0f172a; padding: 20px; border-radius: 5px; overflow-x: auto; }
        .success { color: #22c55e; }
        .warning { color: #eab308; }
        .error { color: #ef4444; }
    </style>
</head>
<body>
    <h1>🚨 MindForge OSINT - Data Backup Tool</h1>
    <p class="warning">⚠️ Use this to extract and save your localStorage data</p>
    
    <button onclick="extractData()">📦 Extract Data</button>
    <button onclick="downloadBackup()">💾 Download Backup</button>
    <button onclick="showSummary()">📊 Show Summary</button>
    
    <h2>Status:</h2>
    <pre id="output">Click "Extract Data" to begin...</pre>
    
    <script>
        let backupData = null;
        
        function extractData() {
            const output = document.getElementById('output');
            output.textContent = 'Extracting data from localStorage...\n\n';
            
            const data = {};
            const keys = [
                'mindforge-unified.storage',
                'mindforge-unified.backups',
                'mindforge-osint.projects',
                'mindforge-osint.autosaves'
            ];
            
            // Extract known keys
            keys.forEach(key => {
                const value = localStorage.getItem(key);
                if (value) {
                    try {
                        data[key] = JSON.parse(value);
                        output.textContent += '✅ Found: ' + key + '\n';
                    } catch (e) {
                        data[key] = value;
                        output.textContent += '⚠️ Found (raw): ' + key + '\n';
                    }
                }
            });
            
            // Scan all keys
            for (let i = 0; i < localStorage.length; i++) {
                const key = localStorage.key(i);
                if ((key.includes('mindforge') || key.includes('osint')) && !keys.includes(key)) {
                    try {
                        data[key] = JSON.parse(localStorage.getItem(key));
                        output.textContent += '✅ Found: ' + key + '\n';
                    } catch (e) {
                        data[key] = localStorage.getItem(key);
                        output.textContent += '⚠️ Found (raw): ' + key + '\n';
                    }
                }
            }
            
            // Add metadata
            data._BACKUP_METADATA = {
                timestamp: new Date().toISOString(),
                totalKeys: Object.keys(data).length - 1,
                url: window.location.href
            };
            
            // Count nodes
            if (data['mindforge-unified.storage']?.currentProject?.data?.nodes) {
                const nodeCount = data['mindforge-unified.storage'].currentProject.data.nodes.length;
                data._BACKUP_METADATA.nodeCount = nodeCount;
                output.textContent += '\n✅ Found ' + nodeCount + ' nodes in current project!\n';
            }
            
            backupData = data;
            output.textContent += '\n✅ Extraction complete! Click "Download Backup" to save.\n';
        }
        
        function downloadBackup() {
            if (!backupData) {
                alert('Please extract data first!');
                return;
            }
            
            const json = JSON.stringify(backupData, null, 2);
            const blob = new Blob([json], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'mindforge-backup-' + new Date().toISOString().replace(/:/g, '-') + '.json';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            
            document.getElementById('output').textContent = '✅ Backup downloaded successfully!';
        }
        
        function showSummary() {
            if (!backupData) {
                alert('Please extract data first!');
                return;
            }
            
            const output = document.getElementById('output');
            let summary = '📊 BACKUP SUMMARY\n';
            summary += '==================\n\n';
            summary += 'Timestamp: ' + backupData._BACKUP_METADATA.timestamp + '\n';
            summary += 'Total Keys: ' + backupData._BACKUP_METADATA.totalKeys + '\n';
            
            if (backupData._BACKUP_METADATA.nodeCount) {
                summary += 'Node Count: ' + backupData._BACKUP_METADATA.nodeCount + '\n';
            }
            
            summary += '\nKeys Found:\n';
            Object.keys(backupData).forEach(key => {
                if (key !== '_BACKUP_METADATA') {
                    summary += '  - ' + key + '\n';
                    
                    // Show node count for this key if available
                    if (backupData[key]?.currentProject?.data?.nodes) {
                        summary += '    Nodes: ' + backupData[key].currentProject.data.nodes.length + '\n';
                    }
                    if (Array.isArray(backupData[key]) && backupData[key][0]?.data?.nodes) {
                        summary += '    Nodes: ' + backupData[key][0].data.nodes.length + '\n';
                    }
                }
            });
            
            output.textContent = summary;
        }
    </script>
</body>
</html>
"@

$htmlFile = Join-Path $backupDir "backup-tool.html"
$htmlBackup | Out-File -Encoding utf8 $htmlFile

Write-Host "✅ HTML backup tool created at: $htmlFile" -ForegroundColor Green
Write-Host ""
Write-Host "🚀 Opening backup tool in browser..." -ForegroundColor Cyan
Start-Process $htmlFile

Write-Host ""
Write-Host "✅ BACKUP PROCESS STARTED" -ForegroundColor Green
Write-Host "Follow the instructions in the browser window!" -ForegroundColor Yellow
Write-Host ""

pause

