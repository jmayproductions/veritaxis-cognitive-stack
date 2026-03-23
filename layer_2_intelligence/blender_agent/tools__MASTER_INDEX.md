# 🎬 SPRITE CAMERA CALIBRATION - MASTER INDEX

**Complete reference for the sprite camera calibration system integration with Blender.**

---

## 📍 YOU ARE HERE

Welcome! This is your starting point for camera calibration documentation.

**What do you want to do?**

### 🏃 **I want to START NOW** (5 minutes)
**→ [QUICK_START_POSTER.md](./QUICK_START_POSTER.md)** 
- 30-second quick start guide
- Visual workflow diagrams
- Keyboard shortcuts
- Success criteria
- Pin this to your desk!

### 🎮 **I want to USE IT** (15 minutes)
**→ [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md)**
- One-page reference
- All parameters explained
- Fix guide for common issues
- Keyboard shortcuts
- Quick lookup during work

### 🔧 **I need to INSTALL IT** (20 minutes)
**→ [COMPLETE_SETUP.md](./COMPLETE_SETUP.md)**
- Step-by-step installation
- Add-on verification
- First-time configuration
- Troubleshooting checklist
- Success verification

### 📚 **I want to UNDERSTAND IT** (60 minutes)
**→ [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md)** (then others)
- Complete architecture
- All components explained
- How they work together
- Integration points
- Production pipeline

### 🎓 **I'm LEARNING THIS** (90-180 minutes)
**→ [CALIBRATION_INDEX.md](./CALIBRATION_INDEX.md)**
- Learning path selection
- Beginner/Intermediate/Advanced
- Reading recommendations
- Time estimates
- Learning resources

---

## 📋 COMPLETE FILE LIST

### 🎯 START HERE (Choose One)

| File | Purpose | Time | Best For |
|------|---------|------|----------|
| **[QUICK_START_POSTER.md](./QUICK_START_POSTER.md)** | One-page visual reference | 2 min | Quick lookup |
| **[CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md)** | 30-second reference card | 3 min | During work |
| **[COMPLETE_SETUP.md](./COMPLETE_SETUP.md)** | Installation guide | 15 min | First-time setup |
| **[SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md)** | Architecture overview | 20 min | Understanding |
| **[CALIBRATION_INDEX.md](./CALIBRATION_INDEX.md)** | Learning path selector | 5 min | Choosing path |

### 📖 DETAILED GUIDES

| File | Purpose | Time | Read After |
|------|---------|------|------------|
| **[README.md](./README.md)** | Directory overview | 10 min | QUICK_START |
| **[SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md)** | Camera theory & math | 25 min | SYSTEM_OVERVIEW |
| **[BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md)** | Add-on tutorial | 20 min | COMPLETE_SETUP |
| **[COMPLETE_INTEGRATION_SUMMARY.md](./COMPLETE_INTEGRATION_SUMMARY.md)** | Everything summary | 15 min | Final review |

### 💻 SOURCE CODE

| File | Type | Purpose | Status |
|------|------|---------|--------|
| **[sprite_calibrator.py](./sprite_calibrator.py)** | FastAPI | Web UI | ✅ Running |
| **[blender_camera_sync.py](./blender_camera_sync.py)** | Add-on | Blender sync | ✅ Ready |
| **[sprite_camera_visualizer.py](./sprite_camera_visualizer.py)** | CLI | Validation | ✅ Tested |

---

## 🚀 QUICK DECISION TREE

```
                    START HERE
                        │
                        ↓
              What's your goal?
                        │
        ┌───────────────┼───────────────┐
        │               │               │
    Get it      Just want        Understand
    working     quick help       everything
    NOW         for later          
        │               │               │
        ↓               ↓               ↓
    QUICK_         CALIBRATION_       SYSTEM_
    START_         QUICK_REF.md       OVERVIEW
    POSTER.md                         + others
        │               │               │
        ↓               ↓               ↓
    Web UI          Keep              Full
    preset          handy             study
    export                            
    Blender                           
    load & done                       
```

---

## 📚 BY TOPIC

### 🎮 Web Calibrator
- [QUICK_START_POSTER.md](./QUICK_START_POSTER.md) - How to use
- [README.md](./README.md#web-ui-features) - Features
- [sprite_calibrator.py](./sprite_calibrator.py) - Source code
- Access at: **http://localhost:8001**

### 🔌 Blender Add-on
- [COMPLETE_SETUP.md](./COMPLETE_SETUP.md) - Installation
- [BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md) - Workflow
- [blender_camera_sync.py](./blender_camera_sync.py) - Source code
- Location: Camera properties panel

### ✅ Validation & Testing
- [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) - Validation criteria
- [sprite_camera_visualizer.py](./sprite_camera_visualizer.py) - CLI tool
- Run with: `python sprite_camera_visualizer.py`

### 📊 Parameters & Math
- [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md#key-parameters) - Parameter guide
- [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md#camera-math) - Math details
- [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md#-metrics) - Quick reference

### 🎯 Presets
- [QUICK_START_POSTER.md](./QUICK_START_POSTER.md#-presets-at-a-glance) - All presets
- [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md#-presets) - Preset details
- [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md#-presets) - Quick lookup

### 🔧 Installation
- [COMPLETE_SETUP.md](./COMPLETE_SETUP.md) - Step-by-step
- [README.md](./README.md#installation) - Quick install
- [BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md) - Add-on details

### 🐛 Troubleshooting
- [QUICK_START_POSTER.md](./QUICK_START_POSTER.md#-quick-fix-guide) - Quick fixes
- [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md#-troubleshooting) - Common issues
- [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md#common-issues--fixes) - Detailed fixes
- [COMPLETE_SETUP.md](./COMPLETE_SETUP.md#troubleshooting) - Setup issues

### 🔗 Integration
- [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md#-integration-points) - Integration points
- [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md#integration-with-dag-pipeline) - DAG integration
- [README.md](./README.md#integration-with-pipeline) - Pipeline setup

### 📈 Workflows
- [QUICK_START_POSTER.md](./QUICK_START_POSTER.md#-workflow-at-a-glance) - Visual workflow
- [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md#-iteration-loop) - Iteration loop
- [BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md#workflow) - Detailed workflows
- [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md#-workflow-examples) - Example scenarios

---

## ⏱️ TIME ESTIMATES

### Quick Path (30 minutes)
1. QUICK_START_POSTER.md (2 min)
2. Start web UI (1 min)
3. Load preset (1 min)
4. Export config (1 min)
5. Blender load (2 min)
6. Render test (2 min)
7. Practice with presets (10 min)
8. CALIBRATION_QUICK_REF.md (3 min)
9. Read README.md (5 min)

### Complete Path (180+ minutes)
1. QUICK_START_POSTER.md (2 min)
2. COMPLETE_SETUP.md (15 min)
3. Install & test (20 min)
4. SYSTEM_OVERVIEW.md (20 min)
5. SPRITE_CAMERA_GUIDE.md (25 min)
6. BLENDER_INTEGRATION_GUIDE.md (20 min)
7. Practice workflows (30 min)
8. Integration testing (20 min)
9. Create custom presets (10 min)

---

## 🎓 LEARNING PATHS

### 👨‍💻 For Beginners
**Goal:** Get it working ASAP

Path:
```
1. QUICK_START_POSTER.md (2 min)
2. Start web server (1 min)
3. Load "Side Scroller" preset (1 min)
4. Export config (1 min)
5. Blender load (2 min)
6. Render test (2 min)
7. Success! ✓ (9 min total)
```

Then read:
- CALIBRATION_QUICK_REF.md (for quick lookup)
- README.md (for overview)

### 👨‍🔬 For Intermediate
**Goal:** Understand how it works

Path:
```
1. COMPLETE_SETUP.md (15 min)
2. Install Blender add-on (10 min)
3. SYSTEM_OVERVIEW.md (20 min)
4. Try real-time sync (15 min)
5. SPRITE_CAMERA_GUIDE.md (25 min)
6. Experiment with custom preset (15 min)
7. Success! ✓ (100 min total)
```

Then read:
- BLENDER_INTEGRATION_GUIDE.md (for workflows)
- Source code comments (for implementation)

### 👨‍🏫 For Advanced
**Goal:** Master and customize

Path:
```
1. All documentation (150 min)
2. Source code review (30 min)
3. Create batch pipeline (40 min)
4. Production integration (60+ min)
5. Team training (30 min)
6. Success! ✓ (310+ min total)
```

Then consider:
- Creating custom presets for your art style
- Optimizing for your specific pipeline
- Automating calibration process
- Building team workflows

---

## 📞 FIND WHAT YOU NEED

### Problem: I need help with...

| Topic | Read This |
|-------|-----------|
| Adding a new parameter | [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) |
| API endpoints | [README.md](./README.md) |
| Batch processing | [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md) |
| Blender setup | [COMPLETE_SETUP.md](./COMPLETE_SETUP.md) |
| Camera math | [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) |
| Clipping issues | [QUICK_START_POSTER.md](./QUICK_START_POSTER.md) |
| Code architecture | [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md) |
| DAG integration | [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) |
| Direction vectors | [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) |
| Export/Import | [README.md](./README.md) |
| File locations | [COMPLETE_SETUP.md](./COMPLETE_SETUP.md) |
| Fill ratio | [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md) |
| First-time setup | [COMPLETE_SETUP.md](./COMPLETE_SETUP.md) |
| Keyboard shortcuts | [QUICK_START_POSTER.md](./QUICK_START_POSTER.md) |
| Off-center character | [QUICK_START_POSTER.md](./QUICK_START_POSTER.md) |
| Orthogonality | [SYSTEM_OVERVIEW.md](./SYSTEM_OVERVIEW.md) |
| Parameter ranges | [CALIBRATION_QUICK_REF.md](./CALIBRATION_QUICK_REF.md) |
| Presets | [QUICK_START_POSTER.md](./QUICK_START_POSTER.md) |
| Real-time sync | [BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md) |
| Rotation issues | [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) |
| Starting the server | [README.md](./README.md) |
| Sync not working | [COMPLETE_SETUP.md](./COMPLETE_SETUP.md) |
| Too large/small | [QUICK_START_POSTER.md](./QUICK_START_POSTER.md) |
| Troubleshooting | [SPRITE_CAMERA_GUIDE.md](./SPRITE_CAMERA_GUIDE.md) |
| Web UI features | [README.md](./README.md) |
| Workflows | [BLENDER_INTEGRATION_GUIDE.md](./BLENDER_INTEGRATION_GUIDE.md) |

---

## ✅ QUICK CHECKLIST

Before you start:
- [ ] Python installed
- [ ] Blender installed (3.4+)
- [ ] Web UI running on port 8001
- [ ] Character .blend file ready
- [ ] Read QUICK_START_POSTER.md (2 min)

During setup:
- [ ] Blender add-on copied to addons folder
- [ ] Blender restarted
- [ ] Add-on enabled in preferences
- [ ] Camera object selected
- [ ] Camera Calibration panel visible

First calibration:
- [ ] Load "Side Scroller" preset
- [ ] Watch 2D preview
- [ ] Export config
- [ ] Blender: Load calibration
- [ ] Blender: Render test (F12)
- [ ] Character fills 50-80%?
- [ ] Save config

Success criteria:
- [ ] Fill ratio 50-80%
- [ ] Character centered
- [ ] Direction vectors orthogonal
- [ ] Consistent framing
- [ ] Config saved
- [ ] Ready for production

---

## 🎉 SUCCESS PATH

```
START
  │
  ├─→ Read QUICK_START_POSTER.md (2 min)
  │
  ├─→ Start web server (1 min)
  │   python -m uvicorn tools.sprite_calibrator:app ...
  │
  ├─→ Open http://localhost:8001 (1 min)
  │
  ├─→ Click "Side Scroller" preset (1 min)
  │
  ├─→ Click "📥 Export for Blender" (1 min)
  │
  ├─→ Blender: Select camera (1 min)
  │
  ├─→ Blender: Properties → "Load Calibration" (2 min)
  │
  ├─→ Blender: Press F12 to render (2 min)
  │
  ├─→ Verify character fills 50-80% (1 min)
  │
  ├─→ Success! ✓
  │
  └─→ Next: Install add-on for production use
      (See COMPLETE_SETUP.md)
```

**Total time to first working calibration: ~15 minutes**

---

## 🔗 QUICK LINKS

**Web UI:** http://localhost:8001
**Start Server:** `python -m uvicorn tools.sprite_calibrator:app --reload --port 8001`
**Test CLI:** `python sprite_camera_visualizer.py`

**Navigation:** [CALIBRATION_INDEX.md](./CALIBRATION_INDEX.md)
**Quick Reference:** [QUICK_START_POSTER.md](./QUICK_START_POSTER.md)
**Setup:** [COMPLETE_SETUP.md](./COMPLETE_SETUP.md)

---

## 📊 SYSTEM STATUS

| Component | Status | Notes |
|-----------|--------|-------|
| Web Calibrator | ✅ Running | http://localhost:8001 |
| Blender Add-on | ✅ Ready | Code complete, ready to install |
| CLI Validator | ✅ Tested | Verified with examples |
| Documentation | ✅ Complete | 9 comprehensive guides |
| Integration | ✅ Ready | File-based sync working |

---

## 🎯 NEXT STEP

**Choose your starting point above and begin!**

Unsure where to start? → **[QUICK_START_POSTER.md](./QUICK_START_POSTER.md)** (2 minutes)

---

**Sprite Camera Calibration System v1.0**

*Professional sprite camera setup. Perfect framing every time.*

Last updated: January 5, 2026

---

## 📖 ALL FILES AT A GLANCE

```
tools/
├─ MASTER_INDEX.md ........................ You are here
├─
├─ QUICK_START_POSTER.md ................. Start → 2 min reference
├─ CALIBRATION_QUICK_REF.md .............. Start → 3 min lookup  
├─ QUICK_START_POSTER.md ................. Start → 30 sec visuals
├─
├─ README.md ............................. Directory overview (10 min)
├─ CALIBRATION_INDEX.md .................. Navigation hub (5 min)
├─ COMPLETE_SETUP.md ..................... Installation (15 min)
├─
├─ SYSTEM_OVERVIEW.md .................... Architecture (20 min)
├─ SPRITE_CAMERA_GUIDE.md ................ Camera theory (25 min)
├─ BLENDER_INTEGRATION_GUIDE.md .......... Add-on guide (20 min)
├─
├─ COMPLETE_INTEGRATION_SUMMARY.md ....... Everything summary (15 min)
├─
├─ sprite_calibrator.py .................. Web UI (~700 lines)
├─ blender_camera_sync.py ................ Blender add-on (~450 lines)
└─ sprite_camera_visualizer.py ........... CLI validator (~450 lines)
```
