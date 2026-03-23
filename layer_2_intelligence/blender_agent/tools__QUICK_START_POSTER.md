# 🎮 SPRITE CAMERA CALIBRATOR - QUICK START POSTER

Print this or pin in your workspace!

---

## ⚡ 30-SECOND START

```
1. Terminal: python -m uvicorn tools.sprite_calibrator:app --reload --port 8001
2. Browser: http://localhost:8001
3. Click:   "Side Scroller" preset
4. Click:   "📥 Export for Blender"
5. Blender: Select Camera → Properties → "Load Calibration"
6. Render:  Press F12
7. Check:   Character fills 50-80% of frame
8. Done:    ✓ Perfect framing!
```

---

## 🎯 THE GOAL

**Perfect sprite frame every time**

```
Too Small    │   Perfect   │   Too Large
(20% fill)   │ (50-80%)    │ (90%+ fill)
   ✗         │     ✓       │     ✗
   
Adjust:      │ Solution    │ Adjust:
Decrease     │ ────────►   │ Increase
Ortho Scale  │ You are     │ Ortho Scale
             │   here!     │
```

---

## 🎮 WEB UI CONTROLS

```
┌─ SLIDERS ─────────────────────────┐
│ Location X:    ←───●───→ Position │
│ Location Y:    ←───●───→ Distance │
│ Location Z:    ←───●───→ Height   │
│ Rotation X:    ←───●───→ Pitch    │
│ Rotation Y:    ←───●───→ Yaw      │
│ Rotation Z:    ←───●───→ Roll     │
│ Ortho Scale:   ←───●───→ Zoom     │
│ Pixels/Unit:   ←───●───→ Density  │
└────────────────────────────────────┘

📊 METRICS:
  • Fill Ratio: Shows % of frame
  • Direction Vectors: Orthogonal check
  • Visible Area: Size in Blender units

🎬 BUTTONS:
  • [Side Scroller] - Classic 2D
  • [Top Down] - Bird's eye
  • [Isometric] - 3/4 angle
  • [Custom] - Your setup
  • [📥 Export] - Save to Blender
  • [📋 Copy] - Copy JSON
```

---

## 🔌 BLENDER ADD-ON

```
Properties Panel:
┌─────────────────────────────────┐
│ Camera Calibration              │
├─────────────────────────────────┤
│ Status: Ready / SYNCING 🔄      │
├─────────────────────────────────┤
│ [Load Calibration] ← Import     │
│ [Save Calibration] ← Export     │
├─────────────────────────────────┤
│ [▶ Start Sync] or [⏸ Stop Sync]│
├─────────────────────────────────┤
│ Web UI: localhost:8001          │
└─────────────────────────────────┘
```

---

## ✅ VALIDATION CHECKLIST

```
Before you're done:
  ✓ Fill ratio 50-80%
  ✓ Character centered
  ✓ Head has space above
  ✓ Feet have space below
  ✓ No clipping in corners
  ✓ Direction vectors orthogonal
  ✓ Consistent framing
  ✓ Looks good in render
  → READY FOR PRODUCTION
```

---

## 🚨 QUICK FIX GUIDE

| Problem | Fix |
|---------|-----|
| **Too small (20%)** | Move Ortho Scale ← |
| **Too large (90%)** | Move Ortho Scale → |
| **Off left/right** | Adjust Location X |
| **Off front/back** | Adjust Location Y |
| **Off up/down** | Adjust Location Z |
| **Wrong angle** | Click a preset |
| **Won't load** | Export config first |
| **Add-on missing** | Copy to Blender addons |

---

## 🎬 PRESETS AT A GLANCE

```
Side Scroller       │ Top Down         │ Isometric
─────────────────┼──────────────────┼─────────────
Pos: 0,-10, 1.7 │ Pos: 0, 0, 12   │ Pos: 8,8,8
Rot: 0, 90, 0   │ Rot: 90, 0, 0   │ Rot: 54.74, 45, 0
Scale: 3.5      │ Scale: 8.0       │ Scale: 5.0
Fill: ~57%      │ Fill: ~25%       │ Fill: ~40%
Use for:        │ Use for:         │ Use for:
Classic 2D      │ Zelda-style      │ Diablo-style
```

---

## 🔄 ITERATION LOOP

```
          ┌─────────────────┐
          │   Web UI        │
          │ Adjust Sliders  │
          └────────┬────────┘
                   │
                   ↓ Export
          ┌─────────────────┐
          │   Blender       │
          │ Load Config     │
          └────────┬────────┘
                   │
                   ↓ F12 Render
          ┌─────────────────┐
          │   Test Render   │
          │  Check Framing  │
          └────────┬────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
       Looks Good?        No - Go Back
        │                     │
        ↓                     ↓
    DONE ✓            (Adjust Web UI)
```

---

## 📞 KEYBOARD SHORTCUTS (Blender)

| Key | Action |
|-----|--------|
| **Numpad 0** | Enter camera view |
| **F12** | Render image |
| **Escape** | Cancel render |
| **Ctrl+Z** | Undo |
| **Spacebar** | Play/Pause |

---

## 💾 FILE LOCATIONS

```
Source Code:
  └─ tools/
      ├─ sprite_calibrator.py     ← Web UI
      ├─ blender_camera_sync.py   ← Add-on
      └─ sprite_camera_visualizer.py ← CLI

Installation:
  └─ Blender Addons Folder/
      └─ camera_calibration_sync.py ← Copy here

Config:
  └─ Your Project Folder/
      └─ camera_config.json ← Auto-created
```

---

## 🎯 FILL RATIO FORMULA

```
Fill Ratio = (Character Height px) / (Frame Height px) × 100%

Example:
  Character is 2.0 Blender units tall
  You want 60% fill
  
  Ortho Scale = 2.0 / 0.6 = 3.33

Target Fill Ratio: 50-80%
  50-60% = Safe (lots of headroom)
  60-80% = Good (balanced framing)
  80-90% = Tight (risky, may clip)
  > 90% = Danger (will clip)
```

---

## 🌐 WORKFLOW AT A GLANCE

```
┌─────────────────────────────────────────────┐
│       SPRITE CAMERA CALIBRATION WORKFLOW    │
├─────────────────────────────────────────────┤
│                                             │
│  Terminal      Browser     Blender   Render│
│     │             │           │         │  │
│     ↓             ↓           ↓         ↓  │
│  Start UI  →  Adjust    →  Load     →  F12 │
│             Parameters      Config         │
│             Select Preset   Apply       ✓  │
│             Preview Fill    Verify      OK │
│             Export JSON     Save         ✓ │
│                           Calibration Done │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🚀 FIRST-TIME INSTALLATION

```
1. Copy file:
   tools/blender_camera_sync.py
   ↓
2. Paste to Blender Addons:
   {Blender}/scripts/addons/camera_calibration_sync.py
   ↓
3. Restart Blender
   ↓
4. Enable Add-on:
   Edit → Preferences → Add-ons → Search "Sprite" → ✓
   ↓
5. Open your character blend file
   ↓
6. Select Camera object
   ↓
7. Properties → Camera Calibration
   ↓
8. See the panel appear!
   ↓
✓ You're ready to calibrate!
```

---

## 📊 STATS AT A GLANCE

```
Parameter       Min   Default   Max    Unit
────────────────────────────────────────────
Location X      -10      0      10    units
Location Y      -20     -10      5    units
Location Z       0      1.7     5     units
Rotation X       0      0      360    degrees
Rotation Y       0      90     360    degrees
Rotation Z       0      0      360    degrees
Ortho Scale      1      3.5     20    units
Pixels/Unit     32      64     256    px/unit

Key Metric: Fill Ratio
  Minimum:  30%  (too small)
  Target:   50-80%
  Maximum:  90%  (too large)
```

---

## 💡 PRO TIPS

```
✓ Always start with a preset (don't guess angles)
✓ Adjust ONE slider at a time
✓ Watch the 2D preview update in real-time
✓ Use sync mode for fine-tuning (live Blender view)
✓ Test with actual animation (not just T-pose)
✓ Save your final config
✓ Document custom presets for your art style
✓ If unsure, export and test in Blender first
```

---

## ⚠️ COMMON MISTAKES

```
❌ Using custom rotation angles (use presets!)
❌ Forgetting to export before loading
❌ Not checking fill ratio (target: 50-80%)
❌ Adjusting multiple sliders at once
❌ Not using sync mode for verification
❌ Not saving final config
❌ Using perspective camera (use orthographic!)
❌ Not testing with real animation
```

---

## 🎉 SUCCESS LOOKS LIKE

```
Character render shows:
  ✓ Character fills 50-80% of frame
  ✓ Entire character visible
  ✓ Head has space above
  ✓ Feet have space below
  ✓ No perspective distortion
  ✓ Centered in frame
  ✓ Consistent framing in all poses
  ✓ Ready for sprite sheet generation!
```

---

## 📚 DOCS QUICK LINKS

```
30-second start?
  → CALIBRATION_QUICK_REF.md

Need full setup?
  → COMPLETE_SETUP.md

Want to understand?
  → SYSTEM_OVERVIEW.md

Camera math?
  → SPRITE_CAMERA_GUIDE.md

Blender integration?
  → BLENDER_INTEGRATION_GUIDE.md

Navigation?
  → CALIBRATION_INDEX.md
```

---

## 🎯 YOU ARE HERE

```
START
  ↓
30-Second Quick Start (this page)
  ↓
Web UI: Load Preset
  ↓
Export Config
  ↓
Blender: Load Calibration
  ↓
Render Test (F12)
  ↓
Perfect? ──NO→ Fine-tune & iterate
  │           ↓
  │        (back to Web UI)
  │
 YES
  ↓
Save Config
  ↓
✓ DONE - Ready for sprite capture!
```

---

**Pin this where you can see it! 📌**

*Last updated: January 5, 2026*
*Sprite Camera Calibration v1.0*
