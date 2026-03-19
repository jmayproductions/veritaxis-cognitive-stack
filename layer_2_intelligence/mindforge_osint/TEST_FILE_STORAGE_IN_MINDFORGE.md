# 🎯 TESTING FILE-BASED STORAGE IN MINDFORGE

## ✅ Servers Running

- **Backend:** http://127.0.0.1:8000 ✅
- **Frontend:** http://127.0.0.1:5174 ✅

## 🧪 How to Test File Storage in MindForge

### Step 1: Open MindForge
Navigate to: **http://127.0.0.1:5174**

### Step 2: Create Some Nodes
Add a few nodes to your graph (5-10 nodes for testing)

### Step 3: Save to File (Browser Console)

1. Press **F12** to open Developer Tools
2. Go to **Console** tab
3. Paste this code:

```javascript
// Get current graph data
const { nodes, edges, fences } = window.useOSINTGraphStore.getState();

// Save to file
fetch('http://127.0.0.1:8000/projects/save', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    metadata: {
      id: `project-${Date.now()}`,
      name: 'Beta Test Project',
      description: 'Testing file-based storage',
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
  console.log('✅ SAVED TO FILE!', result);
  console.log('File path:', result.filePath);
  console.log('Project ID:', result.projectId);
  alert(`✅ Saved ${nodes.length} nodes to disk!`);
})
.catch(err => {
  console.error('❌ Save failed:', err);
  alert('❌ Save failed: ' + err.message);
});
```

4. Press **Enter**

You should see:
- ✅ Success message in console
- Alert showing how many nodes were saved
- File path where it was saved

### Step 4: Verify File Exists

Navigate to folder:
```
S:\dev\mind forge\mindforge-osint-v01.3\backend\saved_projects\
```

You should see a new `.json` file with your project data!

### Step 5: Test Reload

1. **Refresh the browser** (F5)
2. Graph will be empty
3. **Open console** (F12)
4. **List saved projects:**

```javascript
fetch('http://127.0.0.1:8000/projects/list')
  .then(r => r.json())
  .then(projects => {
    console.log('📁 Saved Projects:', projects);
    projects.forEach(p => {
      console.log(`  - ${p.name}: ${p.nodeCount} nodes, ${p.edgeCount} edges`);
      console.log(`    ID: ${p.id}`);
    });
  });
```

5. **Load a project** (copy project ID from above, then paste it in the code below):

```javascript
const projectId = 'PROJECT_ID_HERE'; // Replace with actual ID

fetch(`http://127.0.0.1:8000/projects/load/${projectId}`)
  .then(r => r.json())
  .then(project => {
    console.log('✅ Loaded:', project.metadata.name);
    console.log('Data:', project.data);
    
    // Load into graph
    const { updateGraph } = window.useOSINTGraphStore.getState();
    updateGraph(project.data);
    
    alert(`✅ Loaded ${project.metadata.name}!\n${project.data.nodes.length} nodes restored!`);
  });
```

### Step 6: Verify Data Persists

1. Save a project (Step 3)
2. **Close browser completely**
3. Reopen: http://127.0.0.1:5174
4. List projects (Step 5)
5. **Your project should still be there!** ✅

This proves files survive browser restart!

---

## 🎯 What to Test

### Basic Functionality:
- ✅ Create nodes → Save → File appears in folder
- ✅ Refresh browser → Load → Nodes reappear
- ✅ Close browser → Reopen → List shows projects
- ✅ Multiple saves → Multiple files created
- ✅ Load different projects → Correct data loads

### Edge Cases:
- ✅ Save with 0 nodes (should work)
- ✅ Save with many nodes (50+)
- ✅ Save with edges and fences
- ✅ Save → Edit → Save again (should update file)

---

## 🚀 Quick Test Commands

### Save Current Graph:
```javascript
const {nodes, edges, fences} = window.useOSINTGraphStore.getState();
fetch('http://127.0.0.1:8000/projects/save', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    metadata: {
      id: `project-${Date.now()}`,
      name: prompt('Project name:', 'Test'),
      description: 'Quick save',
      createdAt: new Date().toISOString(),
      lastModified: new Date().toISOString(),
      nodeCount: nodes.length,
      edgeCount: edges.length,
      fenceCount: fences?.length || 0
    },
    data: {nodes, edges, fences}
  })
}).then(r=>r.json()).then(r=>alert(`Saved! ${r.filePath}`));
```

### List All Projects:
```javascript
fetch('http://127.0.0.1:8000/projects/list')
  .then(r=>r.json())
  .then(p=>{console.table(p);alert(`${p.length} projects on disk`)});
```

### Load Latest Project:
```javascript
fetch('http://127.0.0.1:8000/projects/list')
  .then(r=>r.json())
  .then(projects => {
    const latest = projects.sort((a,b)=>new Date(b.lastModified)-new Date(a.lastModified))[0];
    return fetch(`http://127.0.0.1:8000/projects/load/${latest.id}`);
  })
  .then(r=>r.json())
  .then(p=>{
    window.useOSINTGraphStore.getState().updateGraph(p.data);
    alert(`Loaded ${p.metadata.name}!`);
  });
```

---

## 📊 Expected Results

**After Testing, You Should Have:**
1. ✅ Multiple `.json` files in `backend/saved_projects/`
2. ✅ Ability to save any graph state
3. ✅ Ability to load any saved project
4. ✅ Data that persists after browser restart
5. ✅ **NO MORE DATA LOSS!** 🎉

---

## 🎯 For Beta Test Tomorrow

**You can:**
- Create nodes during investigation
- Save periodically using console command
- Close browser anytime - data is safe
- Reload previous investigations
- Export specific saved projects

**Your data is:**
- ✅ On disk (not in volatile localStorage)
- ✅ Portable (copy files anywhere)
- ✅ Backup-friendly (just copy folder)
- ✅ Permanent (survives cache clears)

---

## 🔥 Ready to Test!

Open: **http://127.0.0.1:5174**

And start testing! 🚀
