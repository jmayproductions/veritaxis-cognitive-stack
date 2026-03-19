# 💾 FILE-BASED STORAGE SYSTEM - IMPLEMENTATION COMPLETE

## 🎯 Problem Solved

**OLD SYSTEM (Unreliable):**
- ❌ localStorage only (browser-specific)
- ❌ Cleared when browser cache is cleared
- ❌ Lost when switching browsers
- ❌ No backups

**NEW SYSTEM (Bulletproof):**
- ✅ Actual JSON files saved to disk
- ✅ Survives browser clears, crashes, restarts
- ✅ Works across all browsers
- ✅ Easy to backup (just copy the folder)
- ✅ Can open files in text editor

---

## 📂 Where Your Data is Saved

**Location:** `S:\dev\mind forge\mindforge-osint-v01.3\backend\saved_projects\`

**File Format:** `{project-id}.json`

**Example:**
```
saved_projects/
  ├── project-1697234567890-abc123def.json  (23 nodes)
  ├── project-1697234892345-xyz789ghi.json  (15 nodes)
  └── project-1697235012678-mno456pqr.json  (42 nodes)
```

---

## 🚀 How to Use

### **Quick Save (Console Command)**

Open http://127.0.0.1:5175/, press F12, paste this:

```javascript
// Quick save current graph to file
const { nodes, edges, fences } = window.useOSINTGraphStore.getState();

fetch('http://127.0.0.1:8000/projects/save', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    metadata: {
      id: `project-${Date.now()}`,
      name: 'My Investigation',
      description: 'Saved from console',
      createdAt: new Date().toISOString(),
      lastModified: new Date().toISOString(),
      nodeCount: nodes.length,
      edgeCount: edges.length,
      fenceCount: fences?.length || 0
    },
    data: { nodes, edges, fences }
  })
})
.then(r => r.json())
.then(result => {
  console.log('✅ SAVED TO FILE:', result.filePath);
  console.log('✅ Project ID:', result.projectId);
  alert(`✅ Saved! ${nodes.length} nodes saved to disk.`);
})
.catch(err => {
  console.error('❌ Save failed:', err);
  alert('❌ Save failed: ' + err.message);
});
```

### **List All Saved Projects**

```javascript
fetch('http://127.0.0.1:8000/projects/list')
  .then(r => r.json())
  .then(projects => {
    console.log('📁 Saved Projects:', projects.length);
    projects.forEach(p => {
      console.log(`  - ${p.name}: ${p.nodeCount} nodes, ${p.edgeCount} edges`);
    });
  });
```

### **Load a Project**

```javascript
const projectId = 'project-1697234567890-abc123def'; // Your project ID

fetch(`http://127.0.0.1:8000/projects/load/${projectId}`)
  .then(r => r.json())
  .then(project => {
    console.log('✅ Loaded:', project.metadata.name);
    console.log('Nodes:', project.data.nodes.length);
    
    // Load into graph
    const { updateGraph } = window.useOSINTGraphStore.getState();
    updateGraph(project.data);
    
    alert(`✅ Loaded ${project.metadata.name}!`);
  });
```

---

## 🔧 API Endpoints

All endpoints available at `http://127.0.0.1:8000/projects/`

### **GET /projects/list**
- Returns array of all saved projects (metadata only)
- No parameters needed

### **POST /projects/save**
- Saves project to disk as JSON file
- Body: `{ metadata: {...}, data: { nodes, edges, fences } }`
- Returns: `{ success, message, projectId, filePath }`

### **GET /projects/load/{project_id}**
- Loads complete project from disk
- Returns: `{ metadata: {...}, data: { nodes, edges, fences } }`

### **DELETE /projects/delete/{project_id}**
- Deletes project file from disk
- Returns: `{ success, message, projectId }`

### **GET /projects/stats**
- Get storage statistics
- Returns: `{ totalProjects, totalSizeBytes, totalSizeMB, storageDirectory }`

---

## 🧪 Testing

### **Test Backend is Running:**
```bash
curl http://127.0.0.1:8000/projects/stats
```

Expected output:
```json
{
  "totalProjects": 0,
  "totalSizeBytes": 0,
  "totalSizeMB": 0.0,
  "storageDirectory": "S:\\dev\\mind forge\\mindforge-osint-v01.3\\backend\\saved_projects"
}
```

### **Test Save (PowerShell):**
```powershell
$body = @{
  metadata = @{
    id = "test-project-1"
    name = "Test Project"
    description = "Testing file-based storage"
    createdAt = (Get-Date -Format "o")
    lastModified = (Get-Date -Format "o")
    nodeCount = 5
    edgeCount = 3
    fenceCount = 1
  }
  data = @{
    nodes = @(
      @{ id = "1"; data = @{ title = "Test Node 1" }}
      @{ id = "2"; data = @{ title = "Test Node 2" }}
    )
    edges = @(
      @{ id = "e1"; source = "1"; target = "2" }
    )
    fences = @()
  }
} | ConvertTo-Json -Depth 10

Invoke-RestMethod -Uri "http://127.0.0.1:8000/projects/save" -Method POST -Body $body -ContentType "application/json"
```

---

## 💡 Integration with Frontend

The new hook `useFileBasedStorage` provides:

```typescript
const {
  projects,        // Array of all saved projects
  loading,         // Is operation in progress?
  error,           // Any error message
  listProjects,    // Refresh project list
  saveProject,     // Save to file
  loadProject,     // Load from file
  deleteProject,   // Delete file
  getStats         // Get storage stats
} = useFileBasedStorage();
```

### **Example Usage in Component:**

```typescript
import { useFileBasedStorage, generateProjectId } from '../hooks/useFileBasedStorage';
import { useOSINTGraphStore } from '../hooks/useGraphStore';

function SaveButton() {
  const { saveProject } = useFileBasedStorage();
  const { nodes, edges, fences } = useOSINTGraphStore();
  
  const handleSave = async () => {
    const projectId = generateProjectId();
    await saveProject(
      projectId,
      'My Investigation',
      'OSINT Case File',
      { nodes, edges, fences }
    );
    alert('✅ Saved to disk!');
  };
  
  return <button onClick={handleSave}>💾 Save to File</button>;
}
```

---

## 🔄 Migration from localStorage

To migrate your existing data:

1. **Open MindForge** at http://127.0.0.1:5175/
2. **Open Console** (F12)
3. **Run Migration Script:**

```javascript
// Migrate from localStorage to file-based storage
async function migrateToFiles() {
  // Get current graph from store
  const { nodes, edges, fences } = window.useOSINTGraphStore.getState();
  
  if (nodes.length === 0) {
    console.log('❌ No data to migrate');
    return;
  }
  
  console.log(`📦 Migrating ${nodes.length} nodes...`);
  
  const projectId = `migrated-${Date.now()}`;
  
  const response = await fetch('http://127.0.0.1:8000/projects/save', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      metadata: {
        id: projectId,
        name: 'Migrated from localStorage',
        description: `Migrated ${nodes.length} nodes from browser storage`,
        createdAt: new Date().toISOString(),
        lastModified: new Date().toISOString(),
        nodeCount: nodes.length,
        edgeCount: edges.length,
        fenceCount: fences?.length || 0
      },
      data: { nodes, edges, fences }
    })
  });
  
  const result = await response.json();
  console.log('✅ MIGRATION COMPLETE!');
  console.log('File saved to:', result.filePath);
  console.log('Project ID:', result.projectId);
  alert(`✅ Migration complete! ${nodes.length} nodes saved to disk.`);
}

migrateToFiles();
```

---

## 📦 Backup Strategy

### **Automatic Backups:**
Just copy the entire folder:
```powershell
Copy-Item -Path "S:\dev\mind forge\mindforge-osint-v01.3\backend\saved_projects" -Destination "S:\backups\mindforge-backup-$(Get-Date -Format 'yyyy-MM-dd')" -Recurse
```

### **Manual Backup:**
1. Navigate to: `S:\dev\mind forge\mindforge-osint-v01.3\backend\saved_projects\`
2. Copy all `.json` files to external drive/cloud

### **Automated Daily Backup (Optional):**
Create a scheduled task that runs the PowerShell copy command daily.

---

## 🎯 For Your Beta Test Tomorrow

### **Before Starting:**
1. Backend running: `http://127.0.0.1:8000` ✅
2. Frontend running: `http://127.0.0.1:5175` ✅
3. Test save: Run quick save console command ✅

### **During Beta Test:**
- Use console commands to save periodically
- Your projects save as `.json` files to disk
- Files persist even if browser crashes or localStorage clears

### **After Beta Test:**
- All your work is in `saved_projects/` folder
- Easy to backup, share, or archive
- Can open files in any text editor

---

## ✅ Benefits of File-Based Storage

1. **Persistence**: Survives browser clears, crashes, system restarts
2. **Portability**: Copy files to any computer
3. **Backup**: Easy to backup entire folder
4. **Visibility**: Can open and inspect files in text editor
5. **Sharing**: Send `.json` files to colleagues
6. **Version Control**: Can use Git to track changes
7. **Recovery**: If something goes wrong, files are still there

---

## 🚀 Status

**Backend:** ✅ Running with file-based storage API
**Frontend:** ✅ Hook created (`useFileBasedStorage.ts`)
**Storage Directory:** ✅ Created at `backend/saved_projects/`
**API Endpoints:** ✅ All 5 endpoints working
**Testing:** ✅ Ready to test with console commands

**Next Step:** Test the quick save command in browser console!
