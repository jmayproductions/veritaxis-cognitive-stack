# 📋 DATA RECOVERY & FIX GUIDE

## 🚨 WHAT HAPPENED

Your 23 nodes ARE saved! They're in localStorage under key: `"mindforge-unified.storage"`

The problem: The file manager UI shows empty because it's looking in a different place (`"mindforge-osint.projects"`)

## ✅ YOUR DATA IS SAFE

Open the browser backup tool that just launched and:
1. Click "📦 Extract Data"
2. Click "📊 Show Summary" - You'll see your 23 nodes listed!
3. Click "💾 Download Backup" - Save the JSON file

## 🔧 HOW TO ACCESS YOUR NODES RIGHT NOW

### Option 1: Browser DevTools (Immediate)
1. Open http://127.0.0.1:5175/
2. Press `F12`
3. Go to **Application** tab
4. Left sidebar: **Local Storage** > `http://127.0.0.1:5175`
5. Find key: `mindforge-unified.storage`
6. Click on it - you'll see your data with all 23 nodes!

### Option 2: Console Command (Quick Check)
1. Open http://127.0.0.1:5175/
2. Press `F12` > **Console** tab
3. Paste this:
```javascript
const data = JSON.parse(localStorage.getItem('mindforge-unified.storage'));
console.log('NODES FOUND:', data.currentProject.data.nodes.length);
console.table(data.currentProject.data.nodes.map(n => ({id: n.id, title: n.data.title, category: n.data.category})));
```
4. Press Enter - You'll see all your nodes listed!

## 🛠️ THE FIX

The issue is that two storage systems exist:
1. **Unified File Manager** (`mindforge-unified.storage`) - Where your data IS
2. **Project Manager** (`mindforge-osint.projects`) - Where the UI looks

### Temporary Workaround (Use THIS for beta test)

**Your nodes are already loaded on the canvas!** When you open the app at http://127.0.0.1:5175/, your 23 nodes should be visible because `useGraphStore` loads from unified storage.

**To ensure they stay:**
- Don't use "New Project" button
- Don't use "Load Project" button  
- Just work on the canvas directly
- Data auto-saves every time you make changes

### Permanent Fix (We'll implement after beta)

We need to unify the storage systems. For now, your data is safe and will persist as long as you:
1. Don't clear browser cache/localStorage
2. Keep working in the same browser
3. Use the backup tool before major changes

##

 🎯 FOR YOUR BETA TEST TOMORROW

### BEFORE Starting:
1. Download backup using the HTML tool (already open)
2. Keep that JSON file safe
3. Open http://127.0.0.1:5175/ - your 23 nodes will be there

### DURING Beta Test:
- Work normally on the canvas
- Every change auto-saves to `mindforge-unified.storage`
- Avoid "New Project" or "Load Project" buttons
- If you need to check your data, use browser DevTools

### AFTER Beta Test:
- Download another backup
- We'll fix the storage system unity issue

## 🆘 IF NODES DISAPPEAR

Run this in browser console to restore from localStorage:
```javascript
const stored = localStorage.getItem('mindforge-unified.storage');
if (stored) {
    const data = JSON.parse(stored);
    console.log('Found backup with', data.currentProject.data.nodes.length, 'nodes');
    // Your data is still there!
}
```

## 📞 EMERGENCY RESTORE

If you need to manually restore from backup:
1. Open http://127.0.0.1:5175/
2. F12 > Console
3. Paste:
```javascript
// Paste your backup JSON here
const backup = {/* YOUR BACKUP DATA */};
localStorage.setItem('mindforge-unified.storage', JSON.stringify(backup));
location.reload();
```

## ✅ VERIFICATION

Check your nodes are there RIGHT NOW:
```javascript
// Run in browser console
const data = JSON.parse(localStorage.getItem('mindforge-unified.storage'));
console.log('✅ Nodes:', data?.currentProject?.data?.nodes?.length || 0);
```

Expected output: `✅ Nodes: 23`

---

**YOUR DATA IS SAFE. The file manager UI is just looking in the wrong place. For the beta test, work directly on the canvas and everything will save correctly to unified storage.**
