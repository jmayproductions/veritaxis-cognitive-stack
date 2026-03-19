# 🧹 Clear localStorage - Stop "nana" / "charliek" Switching

**Problem**: MindForge keeps switching between old localStorage data ("nana", "charliek")  
**Solution**: Clear localStorage and use file-based storage instead

---

## 🎯 Quick Fix (Browser Console)

**Open browser console (F12) and paste this:**

```javascript
// 1. Show what's currently in localStorage
console.log('📊 Current localStorage keys:');
for(let i = 0; i < localStorage.length; i++){
  const key = localStorage.key(i);
  if(key.includes('mindforge') || key.includes('osint')){
    console.log(`  - ${key}: ${localStorage.getItem(key).length} chars`);
  }
}

// 2. Clear ALL MindForge localStorage
console.log('\n🧹 Clearing old localStorage...');
const keysToRemove = [];
for(let i = 0; i < localStorage.length; i++){
  const key = localStorage.key(i);
  if(key.includes('mindforge') || key.includes('osint')){
    keysToRemove.push(key);
  }
}
keysToRemove.forEach(key => {
  console.log(`  Removing: ${key}`);
  localStorage.removeItem(key);
});

console.log('\n✅ localStorage cleared!');
console.log('🔄 Refresh the page to start fresh.');
alert('✅ Old localStorage cleared!\n\nRefresh the page (F5) to start clean.\n\nUse file-based storage to save your work permanently.');
```

---

## 📋 Step-by-Step Instructions

### **Step 1: Clear Old Data**
1. Open MindForge: http://127.0.0.1:5174
2. Press **F12** to open Developer Console
3. Copy the script above and paste into console
4. Press Enter
5. Click OK on the alert
6. **Refresh the page (F5)**

### **Step 2: Load from File Storage**
After refresh, open console again (F12) and run:

```javascript
// List what's actually saved on disk
fetch('http://127.0.0.1:8000/projects/list')
  .then(r=>r.json())
  .then(projects=>{
    console.log('📁 Files saved on disk:');
    console.table(projects);
    alert(`Found ${projects.length} project(s) saved on disk`);
  });
```

### **Step 3: Load Your Real Data**
If you have your actual work saved (not the test files), load it:

```javascript
// Load a specific project by ID
const projectId = 'YOUR_PROJECT_ID_HERE'; // Get this from the list above
fetch(`http://127.0.0.1:8000/projects/load/${projectId}`)
  .then(r=>r.json())
  .then(p=>{
    window.useOSINTGraphStore.getState().updateGraph(p.data);
    alert(`✅ Loaded "${p.metadata.name}"\n${p.data.nodes.length} nodes restored!`);
  });
```

**OR load the latest file automatically:**

```javascript
// Load most recently modified project
fetch('http://127.0.0.1:8000/projects/list')
  .then(r=>r.json())
  .then(projects => {
    if(projects.length === 0){
      alert('No saved projects found. Start fresh!');
      return;
    }
    const latest = projects.sort((a,b)=>new Date(b.lastModified)-new Date(a.lastModified))[0];
    console.log('📂 Loading latest:', latest);
    return fetch(`http://127.0.0.1:8000/projects/load/${latest.id}`);
  })
  .then(r=>r?.json())
  .then(p=>{
    if(!p) return;
    window.useOSINTGraphStore.getState().updateGraph(p.data);
    alert(`✅ Loaded "${p.metadata.name}"\n${p.data.nodes.length} nodes, ${p.data.edges.length} edges restored!`);
  });
```

---

## 🛡️ Prevent This From Happening Again

### **ALWAYS Save to File Storage**

**Quick Save Bookmark** - Create a browser bookmark with this JavaScript:

```javascript
javascript:(function(){const{nodes,edges,fences}=window.useOSINTGraphStore.getState();const id=`project-${Date.now()}`;fetch('http://127.0.0.1:8000/projects/save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({metadata:{id,name:'Work Session',description:`Auto-save ${new Date().toLocaleString()}`,createdAt:new Date().toISOString(),lastModified:new Date().toISOString(),nodeCount:nodes.length,edgeCount:edges.length,fenceCount:fences?.length||0},data:{nodes,edges,fences}})}).then(r=>r.json()).then(r=>alert(`✅ Saved ${nodes.length} nodes!\nFile: ${r.filePath}`))})();
```

**Name the bookmark**: "💾 Save to Disk"

Click it anytime to save your current work to a real file!

---

## 🔍 Why This Happens

**localStorage Problems:**
- ❌ Browser-specific (Chrome vs Edge = different data)
- ❌ Context-specific (file:// vs http:// = different data)
- ❌ Volatile (can be cleared by browser)
- ❌ Multiple conflicting keys: `mindforge-unified.storage`, `mindforge-osint.projects`, etc.
- ❌ **Result**: "nana" ↔ "charliek" switching

**File-Based Storage Solutions:**
- ✅ Real .json files on disk
- ✅ Survives browser clears
- ✅ Works across all browsers
- ✅ Single source of truth
- ✅ Easy to backup
- ✅ **Result**: Never lose work again!

---

## 📂 Where Are My Files?

**Your saved projects are here:**
```
s:\dev\mind forge\mindforge-osint-v01.3\backend\saved_projects\
```

**View them:**
```powershell
# PowerShell
cd "s:\dev\mind forge\mindforge-osint-v01.3\backend"
dir saved_projects
Get-Content "saved_projects\project-XXXXX.json"
```

**Current saved files:**
- `project-1760510765370.json` (Test project 1)
- `project-1760510808348.json` (Test project 2)  
- `project-1760510814262.json` (Test project 3)

These are just test files from our API testing. Your real work should be saved with meaningful names!

---

## 🎯 Workflow for Beta Test Tomorrow

1. **Start fresh**: Clear localStorage (use script above)
2. **Work on investigation**: Add nodes, edges, fences
3. **Save frequently**: Use console command or bookmark
4. **Name your saves**: Use descriptive names like "Suspect-Network-Day1"
5. **Never worry**: Data is on disk, impossible to lose!

**Save Command Template:**
```javascript
const {nodes,edges,fences}=window.useOSINTGraphStore.getState();
fetch('http://127.0.0.1:8000/projects/save',{
  method:'POST',
  headers:{'Content-Type':'application/json'},
  body:JSON.stringify({
    metadata:{
      id:`investigation-${Date.now()}`,
      name:'Investigation Day 1',  // ← Change this!
      description:'Suspect network mapping',  // ← And this!
      createdAt:new Date().toISOString(),
      lastModified:new Date().toISOString(),
      nodeCount:nodes.length,
      edgeCount:edges.length,
      fenceCount:fences?.length||0
    },
    data:{nodes,edges,fences}
  })
}).then(r=>r.json()).then(r=>alert(`✅ Saved!\n${r.filePath}`));
```

---

## ✅ Success!

After clearing localStorage:
- No more "nana" or "charliek" appearing
- Fresh start every launch
- Load your real data from disk files
- Save new work to disk files
- **Never lose data again!** 🎉
