# MindForge OSINT - Changelog

## Version 1.5.0 - "Edge FX Revolution" (October 12, 2025) 🎨

### 🎨 Major Features

#### **20-Channel Forensic Edge FX System**
Complete professional visual effect system for intelligence connection visualization with unique signatures for each forensic connection type.

**Edge FX Types:**
- **Braided** - Counter-pulsing gold/magenta flows for money tracking 💸
- **Pulse** - Dashed radar-pulse scrolling for communications 📡
- **Drip** - Droplet particles falling for information leaks 💧
- **Glow** - Breathing neon aura for influence networks 🌟
- **Scales** - Balanced flares for legal relationships ⚖️
- **Static** - Flicker jitter for covert operations 👁️
- **Ripple** - Distorted echo waves for compromised systems 🌊
- **Hazard** - Zig-zag bursts for threat vectors ⚠️
- **Trace** - Dotted→solid verification for evidence chains 🔍
- **Ghost** - Faint opacity flicker for suspected links 👻
- **Grid** - Evenly spaced segments for data flows 📊
- **Bond** - Rope curve with heartbeat for familial ties ❤️
- **Wave** - Sine-wave oscillation for media flows 📺
- **Geo** - Arc with latitude ticks for geographic tracking 🌍
- **Beam** - Laser core + dash flow for social media 📱
- **Ledger** - Parallel lines for transaction records 📒
- **Broadcast** - Radiating pulses for propaganda 📻
- **Phantom** - Visible/invisible segments for unverified links 🕵️
- **Tension** - Snap oscillation for blackmail/coercion ⚡
- **Convoy** - Moving convoy dots for logistical support 🚚

**Theme Support:**
- **Intel Noir** - Bright glows, screen blend mode, vibrant colors
- **Dossier Grey** - Desaturated palette, multiply blend, professional aesthetic

#### **Named Project Management**
- Save projects with custom names
- Scrollable project browser with metadata
- Project statistics (node/edge/fence counts, timestamp)
- Delete projects with confirmation dialogs
- Current project tracking in UI
- User feedback alerts for all operations

#### **Edge FX Registry Architecture**
- Centralized configuration system (`EdgeFXRegistry.ts`)
- Theme-aware color switching (20 color pairs)
- Per-edge customization: stroke width, glow intensity, icons
- Modular CSS animation system (`ForensicEdgeFX.css`)
- Strength modifiers (weak/medium/strong)
- Hover effects with animation speedup
- Accessibility support (reduced motion, high contrast)

### 🐛 Bug Fixes
- ✅ Fixed save/load menu (corrupted emoji, low opacity, z-index issues)
- ✅ Fixed edge animations not rendering (type mismatch between old/new taxonomy)
- ✅ Fixed hardcoded icons in edge components
- ✅ Fixed blank screen caused by undefined variable references in ForensicEdge
- ✅ Removed legacy `FORENSIC_EDGE_TYPES` dependencies
- ✅ Fixed theme integration across all edge effects

### 🎨 UI/UX Improvements
- Enhanced save/load menu visibility (z-index: 9999, pointer-events)
- 💾 emoji for save operations
- Improved project browser with scrollable list and statistics
- Professional forensic intelligence taxonomy (20 connection types)
- Better visual feedback for user actions
- Cleaner theme switching

### 🔧 Technical Improvements
- Modular edge FX system architecture (registry pattern)
- Improved type safety in edge rendering
- Clean separation of concerns (config vs presentation)
- Performance optimization with CSS animations
- Theme provider integration for edge colors
- Helper function: `getEdgeFXConfig(edgeType, theme)`

### 📁 New Files
- `src/components/EdgeFXRegistry.ts` - Edge FX configuration system (263 lines)
- `src/components/ForensicEdgeFX.css` - Complete animation library (350+ lines)
- `EDGE_FX_GUIDE.md` - Complete edge effect documentation

### 🔄 Modified Files
- `App.tsx` - Named project system, improved save/load UI
- `ForensicEdge.tsx` - Complete refactor to use FX registry
- `utils/simpleSaveLoad.ts` - Added named project CRUD operations
- `index.html` - Updated title to "MindForge 1.5 by JMAYsoft"
- `package.json` - Version bump to 1.5.0

---

## Version 1.0 (October 2025) - Production Release 🎉

### 🎯 Major Features

#### Document Saving System
- **Project Manager**: Full-featured project management with metadata, autosave settings, and checkpoint history
- **File Manager Panel**: Quick save/load interface embedded in graph canvas
- **Emergency Backup**: Automatic backup on every graph change for disaster recovery
- **Import/Export**: `.mindforge` bundle format for sharing complete investigations
- **Legacy Migration**: Automatic normalization of older project formats
- **Unified Storage**: Single source of truth via `useProjectManager` Zustand store
- **Deep Cloning**: Graph snapshots prevent shared-reference bugs

#### Forensic Edge Analysis
- **12 Flow Types**: Money, defamation, harassment, info, legal, influence, communication, evidence, confirmed, speculation, threat, custom
- **Animated Edges**: Particle-based directional flow animations (SVG-based)
- **Relationship Strength**: Visual indicators (weak/medium/strong) via stroke width
- **Bidirectional Flows**: Two-way relationship visualization
- **Context Menu**: Right-click edges to modify type, strength, and direction
- **Auto-Detection**: Intelligent flow type inference based on node tags
- **Color-Coded**: Each flow type has distinct color (money: cyan, legal: purple, etc.)

### 🔧 Improvements

#### Performance
- Cloned graph data prevents mutation bugs
- Browser-safe persistence with proper guards
- Optimized autosave checkpoints (configurable retention)

#### UX
- Unsaved changes indicator (● in Projects button)
- Quick checkpoint creation independent of autosave
- Duplicate project functionality
- Enhanced export options (PNG, SVG, JSON, .mindforge)

#### Developer Experience
- TypeScript normalization helpers for legacy data
- Comprehensive error handling in storage layer
- Production build optimization (Vite)

### 📦 Storage Architecture

**Three localStorage Keys:**
- `mindforge-osint.projects` — Named projects with full metadata
- `mindforge-osint.autosaves` — Per-project checkpoint history (auto-pruned)
- `mindforge-osint.graph-backup` — Latest emergency backup

**Data Normalization:**
- Handles missing/malformed timestamps
- Migrates legacy project structures
- Validates graph data integrity
- Provides sensible defaults for all fields

### 🐛 Bug Fixes
- Fixed edge visual updates not re-rendering when data changes
- Corrected inline style overrides preventing CSS classes from applying
- Resolved duplicate localStorage access causing inconsistent state
- Fixed autosave settings persistence using stale data
- Corrected project duplication metadata issues

---

## Version 0.1.3 (Pre-release)
- Initial OSINT event node system
- Basic multimedia upload support
- Event Inspector panel
- Graph canvas with ReactFlow
- Export to PDF/Markdown

---

**Full Documentation**: See [README.md](./README.md)
