# Sprite Camera Calibration - Documentation Index

**Complete documentation for the sprite camera calibration system.**

---

## 🚀 Getting Started (Pick Your Path)

### 🏃 I want to start NOW (5 minutes)
→ Read: [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md)
- 30-second quick start
- Workflow loop visualization
- Troubleshooting cheat sheet
- All presets at a glance

### 🔧 I need to install this (15 minutes)
→ Read: [COMPLETE_SETUP.md](./COMPLETE_SETUP.md)
- Step-by-step installation
- Add-on verification
- Config file location
- First-time configuration test

### 📚 I want to understand everything
→ Read: [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md)
- Architecture diagram
- All components explained
- Workflow examples
- Integration points

---

## 📖 Comprehensive Guides

### 🎮 Interactive Web UI
**File:** [sprite_calibrator.py](./sprite_calibrator.py)

Features:
- Real-time parameter adjustment with 8 sliders
- 4 preset camera configurations
- Live 2D character preview
- Fill ratio calculation and display
- Direction vector visualization
- JSON export for Blender
- Responsive HTML5 interface

**Start:** `python -m uvicorn tools.sprite_calibrator:app --reload --port 8001`
**Access:** http://localhost:8001

---

### 🔌 Blender Add-on Integration
**File:** [blender_camera_sync.py](./blender_camera_sync.py)

Features:
- Camera properties panel in Blender
- Load calibration from JSON
- Save current camera config
- Real-time sync mode (500ms polling)
- File-based communication with web UI
- No external dependencies

**Install:** Copy to Blender addons folder (see [COMPLETE_SETUP.md](./COMPLETE_SETUP.md))
**Usage:** Properties panel → Camera → Camera Calibration section

**Related Guide:** [BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md)
- Installation walkthrough
- Workflow scenarios
- Sync mode explanation
- Troubleshooting

---

### ✅ CLI Validator & Visualizer
**File:** [sprite_camera_visualizer.py](./sprite_camera_visualizer.py)

Features:
- Mathematical camera validation (no Blender required)
- Direction vector orthogonality check
- Frame coverage calculation
- ASCII diagram visualization
- JSON report generation
- Calibration checklist

**Run:** `python tools/sprite_camera_visualizer.py`
**Output:** ASCII diagram + JSON report + checklist

**Related Guide:** [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md)
- Camera math explained
- Validation criteria
- Common issues and fixes
- Recommended configurations

---

## 🎯 By Task

### I need to...

**📋 Calibrate a new camera setup**
1. Read: [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md) (2 min)
2. Start web UI (1 min)
3. Load preset, export config (2 min)
4. Load in Blender, render test (2 min)
5. Iterate if needed (5-10 min)
✓ **Total:** ~15 minutes

**🔧 Set up the system for the first time**
1. Read: [COMPLETE_SETUP.md](./COMPLETE_SETUP.md) (10 min)
2. Copy Blender add-on (2 min)
3. Restart Blender (1 min)
4. Enable add-on in preferences (1 min)
5. Test with preset (5 min)
✓ **Total:** ~20 minutes

**🎮 Use real-time sync mode**
1. Read: [BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md) → Sync Mode section (5 min)
2. Export initial config from web UI (1 min)
3. Blender: Click "▶ Start Sync" (1 min)
4. Adjust in web UI, watch Blender update (10-15 min)
5. Click "⏸ Stop Sync" when done (1 min)
✓ **Total:** ~20 minutes

**📊 Understand the camera math**
1. Read: [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) → Key Parameters section (10 min)
2. Check: [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md) → Camera Math section (5 min)
3. Run: `python tools/sprite_camera_visualizer.py` to see it in action (5 min)
✓ **Total:** ~20 minutes

**🚀 Integrate with production pipeline**
1. Read: [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md) → Integration Points section (5 min)
2. Check: [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) → DAG Integration section (5 min)
3. Implement in your DAG (20-60 min depending on pipeline)
✓ **Total:** ~30-70 minutes

---

## 📚 Documentation Files

| File | Purpose | Read Time | Best For |
|------|---------|-----------|----------|
| [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md) | One-page reference | 3 min | Quick lookup |
| [COMPLETE_SETUP.md](./COMPLETE_SETUP.md) | Installation guide | 15 min | First-time setup |
| [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md) | Complete architecture | 20 min | Understanding system |
| [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) | Camera theory & validation | 25 min | Learning camera math |
| [BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md) | Blender add-on workflow | 20 min | Using the add-on |
| [CALIBRATION_INDEX.md](./CALIBRATION_INDEX.md) | This file | 5 min | Navigation |

---

## 🔗 Source Files

| File | Type | Lines | Purpose |
|------|------|-------|---------|
| [sprite_calibrator.py](./sprite_calibrator.py) | FastAPI App | ~700 | Web UI server + HTML frontend |
| [blender_camera_sync.py](./blender_camera_sync.py) | Blender Add-on | ~450 | Blender integration |
| [sprite_camera_visualizer.py](./sprite_camera_visualizer.py) | CLI Tool | ~450 | Validation & visualization |

---

## 🎓 Learning Path

### Beginner
**Goal:** Get it working ASAP
```
1. CALIBRATION_QUICK_REF.md (3 min)
2. Web UI: Load "Side Scroller" preset
3. Blender: Load config
4. Render test (F12)
5. Done!
```

### Intermediate
**Goal:** Understand how it works
```
1. COMPLETE_SETUP.md (15 min) - installation
2. CALIBRATION_QUICK_REF.md (3 min) - workflows
3. SPRITE_CAMERA_GUIDE.md (25 min) - camera theory
4. Practice with 3 presets + custom
5. Try real-time sync mode
```

### Advanced
**Goal:** Customize and integrate
```
1. SYSTEM_OVERVIEW.md (20 min) - architecture
2. BLENDER_INTEGRATION_GUIDE.md (20 min) - add-on details
3. Source code review (30 min) - understand implementation
4. Integrate with your DAG (60+ min)
5. Create custom presets for your art style
6. Optimize for your pipeline
```

---

## ⚡ Quick Commands

**Start web UI:**
```bash
cd S:\Stack Template\Modules\blender_agent
python -m uvicorn tools.sprite_calibrator:app --reload --port 8001
```

**Test CLI validator:**
```bash
python tools/sprite_camera_visualizer.py
```

**Install Blender add-on:**
```bash
# Copy this file:
#   tools/blender_camera_sync.py
# To Blender addons folder (see COMPLETE_SETUP.md)
# Then restart Blender
```

---

## 🎯 Common Workflows

### Workflow A: Solo Developer
1. Web UI: Tweak parameters
2. Export config
3. Blender: Load config
4. Render test
5. Repeat until perfect
6. Save config

### Workflow B: With Real-Time Sync
1. Export initial config
2. Blender: Start Sync
3. Web UI: Adjust sliders
4. Blender: Watch live updates
5. Perfect it
6. Blender: Stop Sync
7. Save config

### Workflow C: Batch Processing
1. Create multiple configs (3 angles)
2. Save each as JSON
3. DAG loads each config
4. Batch renders all versions
5. Select best result
6. Deploy to production

---

## ✅ Validation Checklist

Before using in production:

- [ ] Read quick reference (3 min)
- [ ] Start web UI successfully
- [ ] Load "Side Scroller" preset
- [ ] See fill ratio 50-80%
- [ ] Export config
- [ ] Blender add-on installed
- [ ] Load calibration in Blender
- [ ] Render test shows good framing
- [ ] Direction vectors orthogonal
- [ ] Save config
- [ ] Document your custom config
- [ ] Test with real animation
- [ ] All team members trained

---

## 🔍 Find What You Need

**I want to know...**

| Question | Answer |
|----------|--------|
| What is fill ratio? | [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md#key-parameters) |
| How do I install the add-on? | [COMPLETE_SETUP.md](./COMPLETE_SETUP.md#installation-checklist) |
| What's a preset? | [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md#-presets) |
| How does sync work? | [BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md#real-time-sync-mode-advanced) |
| What's the camera math? | [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md#camera-math) |
| How do I troubleshoot? | [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md#common-issues--fixes) |
| What files do I need? | [COMPLETE_SETUP.md](./COMPLETE_SETUP.md#file-locations) |
| How do I integrate with DAG? | [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md#with-dag-pipeline) |

---

## 📞 Support

**Problem:** Something doesn't work

**Solution:**
1. Check [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md) → Troubleshooting
2. Check [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) → Common Issues
3. Check [COMPLETE_SETUP.md](./COMPLETE_SETUP.md) → Troubleshooting
4. Review source code comments
5. Check Blender console (Window → System Console)
6. Try with a preset first (don't use custom values)

---

## 🎯 Key Concepts

### Fill Ratio
The percentage of frame the character occupies.
- **Target:** 50-80%
- **Too small:** Decrease ortho_scale
- **Too large:** Increase ortho_scale
→ [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md#orthographic-scale)

### Orthoscale
The visible height in Blender units.
- **Default:** 3.5
- **Formula:** `ortho_scale = character_height / fill_ratio`
- **Example:** 2.0 units tall character, 60% fill = ortho_scale 3.33
→ [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md#orthographic-scale)

### Direction Vectors
Forward, Up, Right axes from camera perspective.
- **Must be:** Orthogonal (perpendicular)
- **Check:** Dot product ≈ 0.0
- **Use presets:** They have correct vectors
→ [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md#direction-vectors)

### Presets
Pre-configured camera setups.
- **Side Scroller:** (0, -10, 1.7) rotation (0, 90, 0)
- **Top Down:** (0, 0, 12) rotation (90, 0, 0)
- **Isometric:** (8, 8, 8) rotation (54.74, 45, 0)
→ [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md#-presets)

---

## 📈 System Status

| Component | Status |
|-----------|--------|
| Web UI | ✅ Running on port 8001 |
| Blender Add-on | ✅ Ready to install |
| CLI Validator | ✅ Tested and working |
| Documentation | ✅ Complete |
| Integration | ✅ Ready for DAG |

---

## 🎉 Next Steps

1. **Pick your learning path** (Beginner/Intermediate/Advanced)
2. **Read appropriate docs** (3-25 min)
3. **Install the system** (15-20 min)
4. **Do your first calibration** (10-15 min)
5. **Master real-time sync** (10-15 min)
6. **Integrate with pipeline** (30-60 min)
7. **Deploy to production** (Ready!)

---

## 📚 Full Documentation List

1. **[CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md)** - 1-page reference
2. **[COMPLETE_SETUP.md](./COMPLETE_SETUP.md)** - Installation guide
3. **[SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md)** - Architecture overview
4. **[SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md)** - Camera theory
5. **[BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md)** - Add-on guide
6. **[CALIBRATION_INDEX.md](./CALIBRATION_INDEX.md)** - This file

---

**Sprite Camera Calibration v1.0 | 2026**

*Choose your documentation path above and start calibrating! 🚀*
