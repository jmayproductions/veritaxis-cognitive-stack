# Complete Blender + Web Calibrator Setup

**End-to-end instructions for integrating sprite camera calibration with Blender.**

## What You're Setting Up

A complete workflow where:
1. **Web UI** (browser) lets you visualize and adjust camera parameters
2. **Blender** loads those configs and applies them to your camera
3. **Real-time sync** watches for changes and updates live
4. **Test renders** verify the framing is perfect

```
  Web Calibrator ←→ Camera Config ←→ Blender Camera
    (browser)         (JSON file)      (add-on)
```

---

## Installation Checklist

### ✅ Pre-requisites
- [ ] Blender 3.4+ installed
- [ ] Your character Blender file open
- [ ] Python venv activated (in terminal)
- [ ] Web calibrator running (`python -m uvicorn tools.sprite_calibrator:app ...`)

### ✅ Step 1: Copy Blender Add-on

**Find your Blender scripts folder:**

Windows:
```
C:\Users\{YourUsername}\AppData\Roaming\Blender Foundation\Blender\{Version}\scripts\addons\
```

macOS:
```
/Users/{YourUsername}/Library/Application Support/Blender/{Version}/scripts/addons/
```

Linux:
```
~/.config/blender/{Version}/scripts/addons/
```

**Copy file:**
```
From: S:\Stack Template\Modules\blender_agent\tools\blender_camera_sync.py
To:   {Blender scripts}/addons/camera_calibration_sync.py
```

### ✅ Step 2: Restart Blender

Close and reopen Blender completely.

### ✅ Step 3: Enable Add-on

In Blender:
1. Go to **Edit → Preferences**
2. Click **Add-ons** tab
3. Search for **"Sprite Camera"** or **"Calibration"**
4. Find **"Sprite Camera Calibration Sync"**
5. Check the ☑️ checkbox

You should see:
```
✓ Sprite Camera Calibration Sync
  by Pixel Synth (1.0.0)
```

### ✅ Step 4: Test Add-on

In your Blender scene:
1. Select your **Camera** object (click in outliner or viewport)
2. Go to **Properties** panel (right sidebar)
3. Scroll down to find **"Camera Calibration"** section
4. You should see:
   ```
   Camera Calibration
   Status: Ready 🟢
   [Load Calibration]
   [Save Calibration]
   [▶ Start Sync]
   Web UI: http://localhost:8001
   ```

✅ **If you see this, the add-on is installed correctly!**

---

## Quick Configuration Test

### 1. Generate Config in Web UI

Browser:
```
1. Go to http://localhost:8001
2. Click "Side Scroller" preset
3. See preview update
4. Click "📥 Export for Blender"
5. File downloads to ~/Downloads/camera_config.json
```

### 2. Move Config to Project

File manager:
```
1. Open Downloads folder
2. Find camera_config.json
3. Copy it
4. Paste into your Blender project root folder
```

For example if your .blend file is at:
```
C:\Projects\MyGame\my_character.blend
```

Then camera_config.json should be at:
```
C:\Projects\MyGame\camera_config.json
```

### 3. Load in Blender

Blender:
```
1. Blender scene is open with character
2. Select Camera object
3. Properties panel → Camera Calibration section
4. Click "Load Calibration"
5. Watch the camera move in viewport! ✓
6. Camera properties update
```

### 4. Test Render

Blender:
```
1. Press Numpad 0 to enter camera view
2. Press F12 to render
3. Character should fill 50-70% of frame
4. Head has space above, feet below
5. Perfect framing! ✓
```

---

## Using Real-Time Sync

### Enable Sync

Blender:
```
1. Select Camera
2. Properties → Camera Calibration
3. Click "▶ Start Sync"
4. Status changes to "SYNCING 🔄"
```

### Adjust Parameters Live

Browser (Web UI):
```
1. Move any slider
2. Watch the adjustment reflect in Blender viewport
3. Changes apply every ~500ms
4. Test different ortho scales, positions, rotations
```

Blender:
```
- Keep camera view open (Numpad 0)
- Watch live preview as you adjust
- See framing change in real-time
```

### Stop Sync

Blender:
```
1. Click "⏸ Stop Sync"
2. Status returns to "Ready"
```

---

## Typical Adjustment Workflow

### Scenario: Character is too small in frame

**Problem:** Fill ratio only 20%

**Solution:**

Web UI:
```
1. Find "Orthoscale" slider
2. Current value: 3.5
3. Decrease to 2.5
4. Watch preview: character gets bigger
5. Target fill ratio: 50-70%
6. Once happy: "📥 Export for Blender"
```

Blender:
```
1. "Load Calibration" button
2. Character fills more of frame
3. Render test (F12)
4. Looks good? → "Save Calibration"
```

### Scenario: Character positioned wrong (off-center)

**Problem:** Character is too far left/right or too high/low

**Solution:**

Web UI:
```
1. Find "Location X" slider (left/right)
2. Move slider to center character horizontally
3. Find "Location Y" slider (front/back distance)
4. Adjust if character looks too far/close
5. Find "Location Z" slider (height)
6. Move if character should be higher/lower
7. Watch 2D preview in real-time
```

Blender:
```
1. "Load Calibration"
2. Check positioning in viewport
3. If still wrong: go back to Web UI, adjust more
4. Repeat until perfect
```

### Scenario: Need different camera angle (3/4 view)

**Problem:** Side-scroller framing doesn't match art style

**Solution:**

Web UI:
```
1. Click "Isometric" preset
2. See preview update to 3/4 angle
3. Adjust ortho_scale for your fill ratio
4. Adjust X, Y, Z position if needed
5. Check direction vectors are orthogonal
```

Blender:
```
1. "Load Calibration"
2. Render (F12)
3. Character shows from 3/4 angle
4. Check if matches your art direction
5. If good: save, else adjust Web UI again
```

---

## Saving Your Configuration

Once you're happy with the camera setup:

### In Blender
```
1. Select Camera
2. Properties → Camera Calibration
3. Click "Save Calibration"
4. File saved to: {project_folder}/camera_config.json
5. Message: "✓ Saved camera config"
```

### In Web UI (Optional - for sharing)
```
1. With your final settings in place
2. Click "📋 Copy JSON"
3. Paste into team chat/documentation
4. Others can load exact same setup
```

---

## Integration with Production

Once calibrated, use the config in your sprite pipeline:

### Manual Loading (One-time)
```python
# In Blender script:
import json
config = json.load(open("camera_config.json"))
camera = bpy.context.scene.camera
camera.location = config["location"]
camera.data.ortho_scale = config["ortho_scale"]
# etc...
```

### DAG Integration (Automated)
```yaml
nodes:
  - node_id: setup_camera
    module: camera_array
    inputs:
      config_file: "camera_config.json"
    outputs:
      - camera
```

### Production Sprite Capture
```bash
# Your sprite capture pipeline:
1. Load camera config
2. Set up character pose
3. Render sprite frames
4. Composite into sprite sheet
→ Perfect results with consistent framing!
```

---

## Troubleshooting

### "Camera Calibration panel doesn't appear"

**Checklist:**
- [ ] Did you select a CAMERA object? (not armature/mesh)
- [ ] Is add-on checked in Preferences?
- [ ] Restart Blender after enabling add-on?
- [ ] No errors in system console (Window → System Console)?

**Fix:**
```
1. Edit → Preferences → Add-ons
2. Search "Calibration"
3. Uncheck box
4. Check box
5. Restart Blender
```

### "Load Calibration does nothing"

**Checklist:**
- [ ] Is camera_config.json in your project folder?
- [ ] Export from Web UI first?
- [ ] File in correct location?

**Fix:**
```
1. Go to Web UI: http://localhost:8001
2. Click "📥 Export for Blender"
3. Save to: {your project folder}/camera_config.json
4. Go back to Blender
5. Try "Load Calibration" again
```

### "Sync button doesn't work"

**Checklist:**
- [ ] Web calibrator running?
- [ ] camera_config.json in project folder?
- [ ] Camera selected?

**Fix:**
```
Terminal:
  python -m uvicorn tools.sprite_calibrator:app --reload --port 8001

Blender:
  1. File → Project Settings → Project folder = where .blend is
  2. Select Camera
  3. Click "▶ Start Sync"
```

### "Camera loads but rotation is wrong"

**Problem:** Config loads but camera points wrong direction

**Solution:**
```
Web UI:
  1. DON'T use manual rotation values
  2. Use a PRESET instead (Side Scroller, Top Down, Isometric)
  3. Presets have correct rotation already
  4. Only adjust Location X/Y/Z and Orthoscale
```

### "Character clips in render corners"

**Problem:** Character fits center but rotates outside frame

**Solution:**
```
Web UI:
  1. Find "Orthoscale" slider
  2. INCREASE value (5.0 → 6.0)
  3. This makes visible area bigger
  4. Reload in Blender
  5. More safety margin now
```

---

## Performance Tips

### If sync is slow:
- Sync updates every 500ms (by design)
- Disable sync when not adjusting
- Close Web UI if not using

### If Blender freezes:
- Stop sync (click pause button)
- Check system console for errors
- Restart Blender if needed

### If render is slow:
- Lower resolution (32x32 instead of 64x64)
- Reduce scene complexity
- Use viewport render instead of final render

---

## Keyboard Shortcuts Reference

| Action | Shortcut |
|--------|----------|
| Camera view | Numpad 0 |
| Render | F12 |
| Frame camera in view | Numpad Home |
| Toggle fullscreen | Spacebar |
| Cancel render | Escape |
| Undo | Ctrl+Z |
| Redo | Ctrl+Shift+Z |

---

## Files Involved

```
Your Project:
  ├── my_character.blend
  └── camera_config.json          ← Auto-created, loaded by add-on

Web UI Server:
  └── tools/sprite_calibrator.py

Blender Add-on:
  {Blender scripts}/addons/camera_calibration_sync.py

Documentation:
  ├── CALIBRATION_QUICK_REF.md     ← Quick lookup
  ├── SPRITE_CAMERA_GUIDE.md       ← Camera math
  ├── BLENDER_INTEGRATION_GUIDE.md ← Full integration
  └── COMPLETE_SETUP.md            ← This file
```

---

## Next Steps

1. ✅ Copy add-on file to Blender
2. ✅ Restart Blender
3. ✅ Enable add-on in Preferences
4. ✅ Test: Select camera, see "Camera Calibration" panel
5. ✅ Export config from Web UI
6. ✅ Place camera_config.json in project folder
7. ✅ Load in Blender
8. ✅ Render test (F12)
9. ✅ Iterate until perfect
10. ✅ Save calibration
11. ✅ Use in production pipeline

**Congrats! You now have perfect sprite camera calibration! 🎉**

---

## Quick Links

- **Web UI:** http://localhost:8001
- [Quick Reference](./CALIBRATION_QUICK_REF.md)
- [Camera Math Guide](./SPRITE_CAMERA_GUIDE.md)
- [Integration Details](./BLENDER_INTEGRATION_GUIDE.md)
- Add-on Source: [blender_camera_sync.py](./blender_camera_sync.py)
- Web UI Source: [sprite_calibrator.py](./sprite_calibrator.py)
