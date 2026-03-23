# Blender + Sprite Calibrator Integration Guide

**How to use the web calibrator alongside Blender for real-time camera setup.**

## Overview

The **Camera Calibration Sync** add-on creates a two-way workflow:

```
Web Calibrator UI (localhost:8001)
     ↓ (JSON config)
Blender Add-on
     ↓ (applies camera parameters)
Live Preview in Blender
     ↓ (test render)
Perfect Framing ✓
```

## Installation

### Step 1: Install Blender Add-on

1. Copy this file to your Blender add-ons directory:
   ```
   {Blender}/scripts/addons/camera_calibration_sync.py
   ```

   **Location by OS:**
   - **Windows**: `C:\Users\{Username}\AppData\Roaming\Blender Foundation\Blender\{Version}\scripts\addons\`
   - **macOS**: `/Users/{Username}/Library/Application Support/Blender/{Version}/scripts/addons/`
   - **Linux**: `~/.config/blender/{Version}/scripts/addons/`

2. Restart Blender

3. Enable the add-on:
   - Go to **Edit > Preferences > Add-ons**
   - Search for "Sprite Camera Calibration"
   - Check the box to enable

### Step 2: Start Web Calibrator

In your project terminal:
```bash
cd S:\Stack Template\Modules\blender_agent
python -m uvicorn tools.sprite_calibrator:app --reload --port 8001
```

Open browser to: **http://localhost:8001**

### Step 3: Open Blender Project

Open your sprite character Blender file.

## Workflow

### Quick Start (5 minutes)

**Step 1: Load Preset in Web UI**
```
Web UI → Click "Side Scroller" preset
→ See live 2D preview update
→ Check fill ratio (target: 50-80%)
```

**Step 2: Export Config**
```
Web UI → Click "📥 Export for Blender"
→ Saves camera_config.json to your Downloads
→ Move to your Blender project folder
```

**Step 3: Load in Blender**
```
Blender → Select Camera
→ Properties panel (right sidebar)
→ "Camera Calibration" section
→ Click "Load Calibration"
→ Camera updates instantly ✓
```

**Step 4: Test Render**
```
Blender → Camera view (Numpad 0)
→ Render image (F12)
→ Check character framing
→ If perfect → Done!
→ If needs adjustment → Go back to Step 1
```

## Detailed Workflow (Two Panels Side-by-Side)

### Setup
1. Open Blender on left monitor
2. Open Web Calibrator on right monitor (or browser window)
3. Position camera to see character in Blender viewport

### Interactive Adjustment Loop

**Phase 1: Find Rough Position**
```
Web UI:
  1. Adjust "Location X" slider
  2. Watch 2D preview - position character horizontally
  3. Adjust "Location Y" slider  
  4. Watch 2D preview - position character front/back
  5. Adjust "Location Z" slider
  6. Watch 2D preview - position character height
```

**Phase 2: Fine-tune Frame Coverage**
```
Web UI:
  7. Adjust "Orthoscale" slider
  8. Watch fill ratio update
  9. Target: 50-80% (good framing)
  10. If too small → decrease ortho_scale
  11. If too large → increase ortho_scale
```

**Phase 3: Adjust Rotation**
```
Web UI:
  12. Adjust "Rotation X/Y/Z" sliders
  13. Watch direction vectors update
  14. Ensure orthogonal (dot product ≈ 0)
  15. Point camera at character
```

**Phase 4: Test in Blender**
```
Web UI:
  16. Click "📥 Export for Blender"
  
Blender:
  17. Select Camera object
  18. Scroll down to "Camera Calibration" panel
  19. Click "Load Calibration"
  20. Blink viewport (press spacebar or rotate view)
  21. Enter Camera view (Numpad 0)
  22. Press F12 to test render
  23. Check character positioning
```

**Phase 5: Iterate**
```
If framing is wrong:
  → Go back to Web UI
  → Adjust parameters
  → Export and load again
  → Repeat until perfect

Once perfect:
  → Click "Save Calibration" in Blender panel
  → Config saved to your project
  → Ready for sprite capture
```

## Real-Time Sync Mode (Advanced)

For live updates as you adjust sliders:

1. **In Blender:**
   - Select Camera
   - Click "▶ Start Sync" in Camera Calibration panel
   - Panel shows "Status: SYNCING 🔄"

2. **In Web UI:**
   - Adjust any slider
   - Blender updates every 500ms
   - See changes live in viewport

3. **Stop Sync:**
   - Blender: Click "⏸ Stop Sync" button
   - Or close web UI tab

**Note:** Sync reads `camera_config.json` file. Web UI automatically saves to this file when you adjust sliders.

## Keyboard Shortcuts (Blender)

- **Numpad 0**: Enter camera view
- **Numpad Home**: Frame camera in viewport
- **Ctrl+Numpad 0**: Set active camera
- **F12**: Render image
- **Escape**: Cancel render/exit view

## Common Workflow Scenarios

### Scenario 1: Side-Scroller (Classic 2D)

```
Web UI:
  • Load "Side Scroller" preset
  • Adjust X slightly if character needs left/right positioning
  • Adjust ortho_scale if too large/small
  • Keep Y = -10 (camera looks at character from front)
  • Keep Z = 1.7 (camera height = eye level)

Blender:
  • Load config
  • Render test
  • Character should fill 50-70% of frame
  • Head has clearance above, feet below
```

### Scenario 2: Top-Down (Zelda-style)

```
Web UI:
  • Load "Top Down" preset
  • Adjust X, Y for centering
  • Increase ortho_scale to 10-12 for overhead view
  • Character should fill 20-30% (bird's eye)

Blender:
  • Load config
  • Render test
  • Character should be fully visible from top
  • Consider increasing canvas size (60x60 px instead of 64x64)
```

### Scenario 3: Isometric (3/4 View)

```
Web UI:
  • Load "Isometric" preset
  • Adjust X, Y, Z together to reposition
  • Character should be at center-bottom of frame
  • fill ratio ~40%

Blender:
  • Load config
  • Render test
  • All sides of character visible
  • Matches reference isometric angle
```

## Troubleshooting

### "Add-on not showing up"

**Problem:** Camera Calibration panel doesn't appear

**Solution:**
1. Did you select a CAMERA object? (Not an armature)
   - Click camera in outliner → Try again
2. Is add-on enabled?
   - Edit > Preferences > Add-ons > Search "Sprite"
   - Check box should be ✓
3. Restart Blender after enabling

### "Load Calibration does nothing"

**Problem:** Button clicked but camera doesn't update

**Solution:**
1. Is the file `camera_config.json` in your project folder?
   - Download from web UI first: "📥 Export for Blender"
   - Place in root of your Blender project
2. Did you select the camera object?
   - It must be selected (orange outline in outliner)
3. Check Blender console for errors
   - Window > Toggle System Console

### "Sync keeps saying file not found"

**Problem:** Start Sync button works but nothing updates

**Solution:**
1. Export config from web UI at least once
2. Make sure `camera_config.json` is in project folder
3. File path in add-on: `{blender_file_directory}/camera_config.json`

### "Camera loads but looks wrong"

**Problem:** Config loads but rotation is incorrect

**Solution:**
1. In web UI, check "Direction Vectors" section
2. Make sure Forward/Up/Right are orthogonal (dot ≈ 0.0)
3. Use a preset instead of custom rotation angles
4. Export and reload

### "My character clips in corners"

**Problem:** Character fits in center but rotates outside frame

**Solution:**
1. Increase ortho_scale by 10-20%
   - Web UI: Move "Orthoscale" slider right
2. Or reduce character's bone rotation limits in pose library
3. Re-export and test render

## Advanced: Manual File Sync

If you prefer not to use the add-on:

1. **Generate config in web UI:**
   - Adjust parameters
   - Click "📥 Export for Blender"
   - Get `camera_config.json`

2. **Load in Blender manually:**
   ```python
   # Paste in Blender Python Console (Shift+F4):
   import json
   with open("/path/to/camera_config.json") as f:
       config = json.load(f)
   
   cam = bpy.context.scene.camera
   cam.location = config["location"]
   cam.rotation_euler = [
       config["rotation"][0] * 3.14159 / 180,  # Convert degrees → radians
       config["rotation"][1] * 3.14159 / 180,
       config["rotation"][2] * 3.14159 / 180
   ]
   cam.data.ortho_scale = config["ortho_scale"]
   cam.data.type = 'ORTHO'
   ```

3. **Camera updates immediately**

## File Locations

| Item | Location |
|------|----------|
| Add-on | `blender_agent/tools/blender_camera_sync.py` |
| Web calibrator | `blender_agent/tools/sprite_calibrator.py` |
| Config export | `Downloads/camera_config.json` (then move to project) |
| Web UI | `http://localhost:8001` |

## Integration with Production Pipeline

Once calibration is complete:

1. **Save camera config** in Blender
   - Properties → Camera Calibration → "Save Calibration"
   - Stores in `camera_config.json`

2. **Use in sprite capture DAG:**
   ```yaml
   nodes:
     - node_id: camera_setup
       module_name: camera_array
       command: create_camera
       inputs:
         config_file: "camera_config.json"
       outputs:
         - camera_obj
   ```

3. **Automate multi-angle captures:**
   - Create multiple configs (front, left, right views)
   - DAG loads each config
   - Captures all angles

## Next Steps

1. ✅ Start web calibrator (`python -m uvicorn ...`)
2. ✅ Install Blender add-on (copy file + enable)
3. ✅ Open Blender project with character
4. ✅ Load a preset in web UI
5. ✅ Click "Load Calibration" in Blender
6. ✅ Render test (F12)
7. ✅ Fine-tune if needed
8. ✅ Save config when satisfied

## Reference

- [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) - Camera math & validation
- [blender_camera_sync.py](./blender_camera_sync.py) - Full add-on source code
- [sprite_calibrator.py](./sprite_calibrator.py) - Web UI source code
