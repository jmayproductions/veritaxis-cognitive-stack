# Quick Reference: Edge Selection & Pan Controls 🎯

## 🖱️ Edge Selection (NEW!)

### How to Select Edges
```
Click Edge → Select (cyan glow)
Shift + Click → Multi-select
Ctrl + A → Select all
Delete → Delete selected
```

### Interaction Width
- **Visual Width:** 2-3px (thin aesthetic string)
- **Click Target:** 20px wide (easy to click)
- **Cursor:** Changes to pointer when hovering

---

## 🎮 Pan & Zoom Controls (UPDATED!)

### Panning
```
MOVE MODE (H):
├─ Left-Click Drag → Pan
├─ Space + Drag → Pan
└─ Middle/Right Drag → Pan

SELECT MODE (V):
├─ Space + Drag → Pan ⭐ (NEW)
└─ Middle/Right Drag → Pan

CONNECT MODE (C):
├─ Space + Drag → Pan ⭐ (NEW)
└─ Middle/Right Drag → Pan
```

### Zooming
```
Mouse Scroll → Zoom In/Out ⭐ (CHANGED)
Ctrl + 0 → Fit View
Toolbar Buttons → +/- Zoom
```

### What Changed?
| Old | New |
|-----|-----|
| Scroll = Pan | Scroll = Zoom |
| Space = ❌ | Space + Drag = Pan |
| Double-Click = Zoom | Double-Click = Open Node |

---

## 🎯 Tool Mode Summary

### Move Mode (H)
- **Purpose:** Navigate canvas
- **Left-Click:** Pan canvas
- **Cursor:** Grab hand
- **Use Case:** Exploring large graphs

### Select Mode (V)
- **Purpose:** Select elements
- **Left-Click Drag:** Box select
- **Cursor:** Crosshair
- **Use Case:** Multi-selecting nodes/edges

### Connect Mode (C)
- **Purpose:** Create connections
- **Left-Click Node:** Start edge
- **Cursor:** Copy/Link icon
- **Use Case:** Building relationships

---

## 💡 Pro Tips

### Edge Selection
- Click anywhere along the edge (not just center)
- Edges glow cyan when selected
- Right-click for context menu
- Works with all edge types (String, Animated, CRT, Forensic)

### Pan Without Switching Modes
- Hold **Space** in any mode to temporarily enable pan
- Release **Space** to return to normal mode
- Perfect for quick navigation while in Select/Connect mode

### Zoom Best Practices
- Use scroll wheel for quick zoom
- Use toolbar buttons for precise zoom levels
- Ctrl + 0 to fit entire graph in view

---

## ⚠️ Common Mistakes

❌ **DON'T:** Scroll to pan (it now zooms)  
✅ **DO:** Use Space + Drag to pan

❌ **DON'T:** Try to click edges with pixel precision  
✅ **DO:** Click anywhere near the edge (20px area)

❌ **DON'T:** Switch to Move mode just to pan once  
✅ **DO:** Hold Space while in Select/Connect mode

---

## 🧪 Quick Test

1. **Edge Selection Test:**
   - Create two nodes
   - Connect them with an edge
   - Click the edge → Should select (cyan glow)

2. **Space-Pan Test:**
   - Press V (Select mode)
   - Hold Space + Drag → Canvas pans
   - Release Space → Back to crosshair cursor

3. **Scroll-Zoom Test:**
   - Scroll mouse wheel → Canvas zooms
   - Verify NO panning occurs

---

**All features working?** ✅ You're ready to go!  
**Issues?** See `EDGE_SELECTION_AND_PAN_SENSITIVITY_FIX.md` for troubleshooting
