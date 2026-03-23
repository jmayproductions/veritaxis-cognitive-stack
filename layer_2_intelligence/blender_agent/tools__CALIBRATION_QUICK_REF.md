# Camera Calibration Workflow Reference

## 🚀 30-Second Quick Start

1. **Terminal:** `python -m uvicorn tools.sprite_calibrator:app --reload --port 8001`
2. **Browser:** Open http://localhost:8001
3. **Web UI:** Click "Side Scroller" preset
4. **Web UI:** Click "📥 Export for Blender"
5. **Blender:** Select camera → Properties → "Load Calibration"
6. **Blender:** Press F12 to render
7. **Done:** Character should fill 50-80% of frame

---

## 🎮 Two Tools Working Together

### Web Calibrator (Visualization)
- **URL:** http://localhost:8001
- **Purpose:** Visualize camera setup, adjust parameters
- **Output:** camera_config.json
- **Presets:** Side-scroller, top-down, isometric, custom

### Blender Add-on (Implementation)
- **Location:** Properties → Camera → Calibration Sync
- **Purpose:** Load config, apply to camera, test render
- **Actions:** Load, Save, Start/Stop Sync
- **Input:** camera_config.json

---

## 🎯 Adjustment Checklist

| Parameter | Purpose | Adjust When |
|-----------|---------|-------------|
| **Location X** | Left/Right positioning | Character off-center horizontally |
| **Location Y** | Front/Back distance | Character too far/close |
| **Location Z** | Height positioning | Character too high/low in frame |
| **Orthoscale** | Frame size/zoom | Character fill % wrong (target 50-80%) |
| **Rotation X/Y/Z** | Camera angle | Perspective wrong (prefer presets) |
| **Pixels per Unit** | Pixel density | Detail level (64 = default) |

---

## ✅ Validation

**Good Setup:**
- ✓ Fill ratio 50-80%
- ✓ Character centered
- ✓ Head clearance above
- ✓ Feet clearance below
- ✓ Direction vectors orthogonal
- ✓ No clipping in corners

**Bad Setup:**
- ✗ Fill < 30% (too small)
- ✗ Fill > 90% (will clip)
- ✗ Non-orthogonal vectors
- ✗ Character off-center
- ✗ Perspective (should be orthographic)

---

## 🔄 Iteration Loop

```
Web UI:
  Adjust slider
  ↓
  Watch fill % update
  ↓
  If happy: Export
    ↓
Blender:
  Load config
  ↓
  Render (F12)
  ↓
  Check result
  ↓
  If bad: Go back to Web UI
  If good: Save config & done
```

---

## 📋 Sync Mode

**Enable (Blender):**
- Select camera → Camera properties
- Click "▶ Start Sync"
- Watch status: "Status: SYNCING 🔄"

**Adjust (Web UI):**
- Move any slider
- Blender updates every 500ms
- Live preview in viewport

**Disable (Blender):**
- Click "⏸ Stop Sync"

---

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| Add-on missing | Copy to Blender addons folder, restart Blender |
| Config not loading | Export from web UI first, place in project folder |
| Sync not working | Restart Blender, enable add-on, select camera |
| Wrong rotation | Use preset instead of manual rotation angles |
| Character clips | Increase ortho_scale by 10-20% |

---

## 💾 Files

| File | Purpose | Location |
|------|---------|----------|
| `sprite_calibrator.py` | Web UI server | `tools/` |
| `blender_camera_sync.py` | Blender add-on | `tools/` (copy to Blender addons) |
| `camera_config.json` | Camera config | Your project folder (auto-generated) |

---

## 🎮 Presets

```python
Side Scroller:   (0, -10, 1.7) rotation (0, 90, 0)   ortho 3.5
Top Down:        (0,   0, 12) rotation (90, 0, 0)    ortho 8.0
Isometric:       (8,   8,  8) rotation (54.74, 45, 0) ortho 5.0
Custom:          Your values
```

---

## 📊 Metrics

- **Fill Ratio:** % of frame character occupies (target: 50-80%)
- **Visible Area:** How much space character fits (in Blender units)
- **Distance:** How far camera is from origin
- **Direction Vectors:** Forward/Up/Right axes (must be perpendicular)

---

## ⌨️ Blender Shortcuts

- **Numpad 0:** Camera view
- **F12:** Render
- **Spacebar:** Play (or toggle sidebar)
- **Escape:** Cancel

---

## 📚 Full Docs

- [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) - Detailed camera theory
- [BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md) - Full integration walkthrough
- [sprite_calibrator.py](./sprite_calibrator.py) - Web UI source (400+ lines)
- [blender_camera_sync.py](./blender_camera_sync.py) - Add-on source (450+ lines)

---

## 🎯 Next: Sprite Capture

Once camera is calibrated:

1. Set up character poses in Blender
2. Load pose library with animations
3. Use PixelSynth pipeline to capture sprites
4. Run DAG with camera config
5. Get sprite sheets automatically

📌 **Camera calibration = Perfect sprite foundations**
