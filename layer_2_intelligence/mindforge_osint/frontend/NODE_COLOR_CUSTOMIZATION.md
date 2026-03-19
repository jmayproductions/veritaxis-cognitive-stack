# 🎨 Node Color Customization - Implementation Guide

## Overview
Allows users to override category-based colors with custom background and glow colors for individual nodes, providing complete visual control for emphasis and organization.

---

## 🎯 Features

### 1. **Node Background Color**
- Custom background color for the entire node card
- Overrides the default category-based background
- Full color picker + hex code display
- Clear button to revert to default

### 2. **Node Border/Glow Color**
- Custom border color with glow effect
- Overrides default category border
- 3px border width for emphasis
- Glowing shadow effect (20px radius with 25% opacity)
- Clear button to revert to default

---

## 🔧 Technical Implementation

### Files Modified:

#### 1. **`types/nodes.ts`**
Added two new optional fields:
```typescript
nodeBackgroundColor?: string; // Hex color for custom node background
nodeGlowColor?: string; // Hex color for custom node border/glow effect
```

#### 2. **`components/EventInspector.tsx`**
Added color picker UI section (after faction colors, before event thumbnail):
- Background color picker with live preview
- Glow/border color picker with live preview
- Each shows current hex value in uppercase
- Clear buttons to reset to defaults
- Auto-save on change (200ms debounce)
- Form state includes both color fields

**Lines Added**: ~95 lines
- Background color section
- Glow color section
- Container with descriptive labels
- Auto-save integration

#### 3. **`components/NodeCard.tsx`**
Updated card styling logic:
- Conditionally applies category classes only if no custom colors set
- Custom background color overrides `categoryStyle.bgColor`
- Custom glow color creates border + shadow effect
- Maintains faction color support (fallback to faction if no glow color)
- Priority: Custom Glow > Faction Color > Category Default

**Styling Logic**:
```tsx
className={clsx(
  "base classes...",
  !nodeData.nodeBackgroundColor && categoryStyle.bgColor,
  !nodeData.nodeGlowColor && categoryStyle.borderColor,
  isSelected && "ring styles"
)}
style={{
  // Custom background
  ...(nodeData.nodeBackgroundColor ? { 
    backgroundColor: nodeData.nodeBackgroundColor 
  } : {}),
  
  // Custom glow OR faction color
  ...(nodeData.nodeGlowColor ? {
    borderColor: nodeData.nodeGlowColor,
    borderWidth: '3px',
    boxShadow: `0 0 20px ${nodeData.nodeGlowColor}40`
  } : nodeData.category === 'person' && nodeData.factionColor ? {
    borderColor: nodeData.factionColor,
    borderWidth: '3px',
    boxShadow: `0 0 20px ${nodeData.factionColor}40`
  } : {})
}}
```

---

## 🎨 Use Cases

### 1. **High-Priority Nodes**
- Background: Dark red (`#7f1d1d`)
- Glow: Bright red (`#ef4444`)
- **Use for**: Critical suspects, key evidence, urgent events

### 2. **Verified Information**
- Background: Dark green (`#14532d`)
- Glow: Bright green (`#22c55e`)
- **Use for**: Confirmed facts, verified sources, validated data

### 3. **Questionable/Unverified**
- Background: Dark yellow (`#713f12`)
- Glow: Bright yellow (`#eab308`)
- **Use for**: Rumors, unverified claims, pending verification

### 4. **Grouped Operations**
- Background: Dark purple (`#581c87`)
- Glow: Bright purple (`#a855f7`)
- **Use for**: Related operations, coordinated activities

### 5. **Foreign Actors**
- Background: Dark orange (`#7c2d12`)
- Glow: Bright orange (`#f97316`)
- **Use for**: International entities, foreign influence

### 6. **Legal/Official**
- Background: Dark blue (`#1e3a8a`)
- Glow: Bright cyan (`#06b6d4`)
- **Use for**: Court documents, official records, legal entities

---

## 🔄 Color Priority System

When rendering a node, colors are applied in this priority order:

### Background Color:
1. **Custom Background** (`nodeBackgroundColor`) ← Highest priority
2. **Category Default** (from `CATEGORY_STYLES`) ← Fallback

### Border/Glow Color:
1. **Custom Glow** (`nodeGlowColor`) ← Highest priority
2. **Faction Color** (`factionColor`, person nodes only) ← Medium priority
3. **Category Default** (from `CATEGORY_STYLES`) ← Fallback

This means:
- Custom colors **always** override category defaults
- Faction colors work independently but are overridden by glow colors
- You can mix: custom background + faction border, or any combination

---

## 💾 Data Persistence

Both color fields are:
- ✅ Stored in node data object
- ✅ Auto-saved to graph state (200ms debounce)
- ✅ Persisted in localStorage
- ✅ Included in graph save/load
- ✅ Exported in JSON/Markdown reports

---

## 🎯 UI/UX Details

### Color Picker Section
- **Location**: EventInspector, after faction color, before event thumbnail
- **Container**: Dark slate background with border, visually separated
- **Layout**: Two subsections (background + glow)
- **Each Subsection**:
  - Label with icon
  - Color input (12x12px square)
  - Current hex value display (uppercase)
  - Clear button (appears only when color is set)
  - Helper text

### Color Input
- Type: HTML5 color picker
- Size: 48x48px (3rem x 3rem)
- Border: 2px slate-600
- Rounded corners
- Cursor: pointer

### Current Value Display
- Font: Medium weight, slate-300
- Shows hex code in uppercase
- Falls back to "Default" when cleared

### Clear Button
- Text: "Clear" in red-400
- Hover: red-300 with red-500/10 background
- Only visible when color is set
- Resets to `null` on click

---

## 🧪 Testing Checklist

- [x] Color pickers appear in inspector for all node types
- [x] Background color overrides category default
- [x] Glow color overrides category border
- [x] Clear buttons reset colors correctly
- [x] Hex values display correctly
- [x] Auto-save triggers on color change
- [x] Colors persist after reload
- [x] Faction colors still work (when no glow color set)
- [x] Selected state (ring) still visible
- [x] Works with all 16 node categories
- [x] No TypeScript errors
- [x] No visual artifacts or CSS conflicts

---

## 📝 Example Color Combinations

### Subtle Emphasis
```
Background: #1e293b (slate-800)
Glow: #60a5fa (blue-400)
Effect: Professional blue highlight
```

### High Alert
```
Background: #450a0a (red-950)
Glow: #dc2626 (red-600)
Effect: Urgent red warning
```

### Success/Verified
```
Background: #052e16 (green-950)
Glow: #16a34a (green-600)
Effect: Confirmed green check
```

### Investigation Focus
```
Background: #422006 (amber-950)
Glow: #f59e0b (amber-500)
Effect: Attention-grabbing amber
```

### Neutral Emphasis
```
Background: #18181b (zinc-900)
Glow: #a1a1aa (zinc-400)
Effect: Subtle gray focus
```

---

## 🚀 Future Enhancements

Potential additions (not implemented):
- [ ] Color presets (like faction colors)
- [ ] Color themes for entire graphs
- [ ] Color-based search/filter
- [ ] Gradient backgrounds
- [ ] Animated glow effects
- [ ] Text color customization
- [ ] Badge/icon color coordination

---

## 📊 Beta Test Scenarios

### Scenario 1: Criminal Network
- **High-priority suspects**: Red background + red glow
- **Verified members**: Green background + green glow
- **Under investigation**: Yellow background + yellow glow
- **Result**: Instant visual status indicators

### Scenario 2: Multi-Faction Operation
- **Faction A**: Blue glow (faction color)
- **Faction B**: Red glow (faction color)
- **Key players**: Dark backgrounds to stand out
- **Result**: Clear faction identification with emphasis

### Scenario 3: Timeline Investigation
- **Past events**: Gray tones
- **Current events**: Bright colors
- **Future events**: Pastel colors
- **Result**: Temporal progression visualization

---

## 🎓 User Guide Summary

**To customize node colors:**

1. **Select any node** on the graph
2. **Inspector opens** on the right side
3. **Scroll down** to "🎨 Custom Node Colors" section
4. **Background Color**:
   - Click color square to open picker
   - Choose color or enter hex code
   - Auto-saves in 200ms
5. **Border/Glow Color**:
   - Click color square to open picker
   - Choose color or enter hex code
   - Auto-saves in 200ms
6. **Clear Colors**:
   - Click "Clear" button next to each color
   - Reverts to category default

**Tips:**
- Custom colors override category defaults
- Faction colors (person nodes) work alongside these
- Use high contrast for important nodes
- Dark backgrounds + bright glows = best visibility
- Save your graph to persist colors

---

## ✅ Implementation Status

**Completed:**
- ✅ Type definitions (`nodeBackgroundColor`, `nodeGlowColor`)
- ✅ EventInspector UI (color pickers with live preview)
- ✅ NodeCard rendering logic (priority system)
- ✅ Auto-save integration
- ✅ Form state management
- ✅ Clear button functionality
- ✅ Hex value display
- ✅ Documentation

**Ready for Beta Test** ✨
