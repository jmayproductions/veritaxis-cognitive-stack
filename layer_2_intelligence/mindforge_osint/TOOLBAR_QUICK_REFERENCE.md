# 🔧 Quick Reference: Professional Toolbar

## Keyboard Shortcuts

| Key | Tool/Action | Icon |
|-----|-------------|------|
| **V** | Select / Marquee | 🎯 |
| **H** | Move / Pan Canvas | 🖐️ |
| **C** | Connect / Link | 🔗 |
| **Delete** | Delete Selected | 🗑️ |
| **Ctrl+F** | Fit View | 🔍 |

## Tool Modes

### **🖐️ Move (H)**
- **Left-drag**: Pan canvas
- **Cursor**: Grab → Grabbing
- **Use for**: Navigation, exploration

### **🎯 Select (V)**  
- **Left-drag**: Box select (dashed box)
- **Cursor**: Crosshair
- **Use for**: Multi-select, bulk operations

### **🔗 Connect (C)**
- **Drag handle**: Create connections
- **Cursor**: Copy
- **Use for**: Relationship mapping

## Button Locations

```
┌─────────────────────────────────┐
│ 🖐️ 🎯 🔗 │ 🗑️ │ 🔍 ➕ ➖   │  ← Top-left toolbar
│    Tools   Action  View         │
└─────────────────────────────────┘
```

## Visual States

**Normal**: Gray (#94a3b8)  
**Hover**: White + subtle lift  
**Active**: Cyan glow (#00ffc6)  
**Delete Hover**: Red (#f87171)  
**View Hover**: Blue (#60a5fa)  

## Quick Actions

| Want to... | Do this... |
|------------|------------|
| Pan around | Press **H** → Drag |
| Select multiple | Press **V** → Drag box |
| Create link | Press **C** → Drag from handle |
| Delete items | Select → Press **Delete** |
| See everything | Press **Ctrl+F** |
| Zoom in/out | Click **+ / -** buttons |

## Pro Tips

- **Nodes always draggable** regardless of mode
- **Middle/right mouse** always pans (except Move mode)
- **Shift+Click** always multi-selects
- **Double-click** always opens dossier
- **Tool state persists** on page refresh

## Troubleshooting

**Toolbar not visible?**
→ Check top-left corner, z-index 2000

**Can't pan?**
→ Press H for Move mode

**Box select not working?**
→ Press V for Select mode

**Tool not switching?**
→ Check console for logs (F12)

---

**Test**: Press **H** → Should see Move tool glow cyan  
**Test**: Press **V** → Should see Select tool glow cyan  
**Test**: Press **C** → Should see Connect tool glow cyan  

✅ If all glow correctly = Toolbar working!
