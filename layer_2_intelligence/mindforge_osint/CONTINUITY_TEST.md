# 🔄 Continuity Test - File-Based Storage

**Date**: Testing data persistence across full stack restarts  
**Problem Solved**: No more "nana" reversions or lost nodes!

---

## 🎯 Test Objective

Verify that data saved to disk persists across:
- ✅ Browser refreshes
- ✅ Browser complete closure
- ✅ Backend server restarts
- ✅ Frontend server restarts
- ✅ **Full system restarts**

---

## 📋 Testing Procedure

### **Phase 1: Save Initial Data** ⬇️

1. **Open MindForge**: http://127.0.0.1:5174
2. **Create test nodes** (5-10 nodes minimum)
   - Different categories
   - Add some edges
   - Add some fences (optional)
3. **Open Browser Console** (F12)
4. **Run Save Command**:

```javascript
// Copy this entire block and paste into console
const {nodes, edges, fences} = window.useOSINTGraphStore.getState();
const projectId = `continuity-test-${Date.now()}`;
fetch('http://127.0.0.1:8000/projects/save', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    metadata: {
      id: projectId,
      name: 'Continuity Test',
      description: `Testing persistence - ${nodes.length} nodes`,
      createdAt: new Date().toISOString(),
      lastModified: new Date().toISOString(),
      nodeCount: nodes.length,
      edgeCount: edges.length,
      fenceCount: fences?.length || 0
    },
    data: {nodes, edges, fences}
  })
}).then(r=>r.json()).then(r=>{
  console.log('✅ SAVED:', r);
  console.log(`📁 File: ${r.filePath}`);
  console.log(`🆔 Project ID: ${projectId}`);
  alert(`✅ Saved ${nodes.length} nodes to disk!\nProject ID: ${projectId}`);
  // Store ID for later
  window.CONTINUITY_TEST_ID = projectId;
});
```

5. **Note the Project ID** - You'll need it for Phase 2

---

### **Phase 2: Full System Restart** 🔄

6. **Close browser completely** (all windows)
7. **Stop backend and frontend servers** (close terminal windows or Ctrl+C)
8. **Verify servers stopped**
9. **Relaunch everything**: Run `LAUNCH-SIMPLE.bat`
10. **Wait for servers to start**
11. **Open fresh browser**: http://127.0.0.1:5174

---

### **Phase 3: Load Saved Data** ⬆️

12. **Open Browser Console** (F12)
13. **Verify project still exists on disk**:

```javascript
// List all saved projects
fetch('http://127.0.0.1:8000/projects/list')
  .then(r=>r.json())
  .then(projects=>{
    console.table(projects);
    console.log(`✅ Found ${projects.length} project(s) on disk`);
    alert(`Found ${projects.length} saved project(s)`);
  });
```

14. **Load the continuity test project**:

```javascript
// Option A: Load latest project automatically
fetch('http://127.0.0.1:8000/projects/list')
  .then(r=>r.json())
  .then(projects => {
    const latest = projects.sort((a,b)=>new Date(b.lastModified)-new Date(a.lastModified))[0];
    console.log('📂 Loading:', latest);
    return fetch(`http://127.0.0.1:8000/projects/load/${latest.id}`);
  })
  .then(r=>r.json())
  .then(p=>{
    console.log('✅ LOADED:', p.metadata);
    window.useOSINTGraphStore.getState().updateGraph(p.data);
    alert(`✅ Loaded "${p.metadata.name}"\n${p.data.nodes.length} nodes restored!`);
  });
```

```javascript
// Option B: Load specific project by ID
const projectId = 'YOUR_PROJECT_ID_HERE'; // Replace with your ID
fetch(`http://127.0.0.1:8000/projects/load/${projectId}`)
  .then(r=>r.json())
  .then(p=>{
    console.log('✅ LOADED:', p.metadata);
    window.useOSINTGraphStore.getState().updateGraph(p.data);
    alert(`✅ Loaded "${p.metadata.name}"\n${p.data.nodes.length} nodes, ${p.data.edges.length} edges restored!`);
  });
```

---

### **Phase 4: Verification** ✅

15. **Check the graph**:
    - All nodes present?
    - All edges present?
    - All fences present?
    - Node properties intact (colors, names, etc.)?
    
16. **Verify file on disk**:
    - Navigate to: `backend/saved_projects/`
    - Find your project file: `continuity-test-[timestamp].json`
    - Open it to see your data

17. **Test multiple saves**:
    - Modify the graph (add/remove nodes)
    - Save again with same project ID (updates file)
    - Reload to verify changes persisted

---

## 🎉 Success Criteria

**TEST PASSES IF:**
- ✅ Data survives browser closure
- ✅ Data survives server restarts
- ✅ Data survives full system restart
- ✅ Project file exists in `backend/saved_projects/`
- ✅ All nodes, edges, and fences restored correctly
- ✅ Node properties (colors, names, etc.) preserved

**This proves file-based storage is 100% reliable!**

---

## 🔧 Troubleshooting

### "Cannot find project"
- Check `backend/saved_projects/` folder exists
- Verify .json files are present
- Make sure backend server is running (port 8000)

### "Failed to load"
- Check browser console for errors
- Verify backend server logs
- Try listing projects first to confirm file exists

### "Graph not updating"
- Check if `updateGraph` function exists:
  ```javascript
  console.log(window.useOSINTGraphStore.getState().updateGraph);
  ```
- Try manual update:
  ```javascript
  fetch('http://127.0.0.1:8000/projects/load/PROJECT_ID')
    .then(r=>r.json())
    .then(p=>{
      const store = window.useOSINTGraphStore.getState();
      store.setNodes(p.data.nodes);
      store.setEdges(p.data.edges);
      if(p.data.fences) store.updateFences(p.data.fences);
    });
  ```

---

## 📊 Check Saved Files

**Windows File Explorer:**
```
s:\dev\mind forge\mindforge-osint-v01.3\backend\saved_projects\
```

**PowerShell:**
```powershell
cd "s:\dev\mind forge\mindforge-osint-v01.3\backend"
dir saved_projects
```

**View file contents:**
```powershell
Get-Content "saved_projects\continuity-test-[timestamp].json" | ConvertFrom-Json | Format-List
```

---

## 🎯 Next Steps

Once continuity is confirmed:
1. **Beta test with confidence** - Your work won't disappear!
2. **Save frequently** - One console command preserves everything
3. **Backup projects** - Copy .json files for external backup
4. **Share projects** - Send .json files to collaborators

**No more localStorage volatility. No more "nana" reversions. No more lost nodes!** 🚀
