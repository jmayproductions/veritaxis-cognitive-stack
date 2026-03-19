# 🎯 Quick Reference: Selection System

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| **Ctrl+A** (Cmd+A) | Select all nodes + edges |
| **Escape** | Deselect all |
| **Delete** / **Backspace** | Delete selected (edges: instant, nodes: confirm) |
| **Shift+Click** | Add/remove from selection |

## Mouse Actions

| Action | Result |
|--------|--------|
| Click node | Select node (deselect others) |
| Click edge | Select edge (deselect others) |
| Click canvas | Deselect all |
| Shift+Click | Add to selection / Remove if already selected |
| Left-drag canvas | Draw selection box |

## Visual Feedback

- **Selected Node**: Pulsing emerald ring (2s cycle)
- **Selected Edge**: Pulsing emerald glow (2s cycle)
- **Hover Edge**: Lighter emerald preview
- **Selection Box**: Dashed emerald rectangle

## Multi-Select Methods

1. **Shift+Click**: Click multiple elements while holding Shift
2. **Drag-Box**: Left-click + drag on empty canvas
3. **Ctrl+A**: Select everything at once

## Delete Behavior

- **Edges**: Delete immediately (no confirmation)
- **Nodes**: Show confirmation dialog with count
- **Bulk**: Can delete multiple items at once

## Tips

- Escape clears all selections instantly
- Right-click works on selected elements
- Selection persists during drag/zoom/pan
- Ctrl+A in search bar types "a" (won't select graph)

---

**Quick Test**:
1. Ctrl+A → All selected
2. Shift+Click node → Deselects that node
3. Escape → All deselected
4. Drag selection box → Multi-select
5. Delete → Bulk delete

✅ If all work = System operational!
