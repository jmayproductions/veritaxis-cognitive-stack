# 🎨 Event Thumbnails & Faction Colors - Implementation Guide

## Overview
Added two new visual features to enhance node customization and storytelling:
1. **Event Thumbnails** - Hero images for event nodes (like portraits for people)
2. **Faction/Group Colors** - Color-coded borders for person nodes to show allegiances

---

## ✨ Features Added

### 1. Event Thumbnail System
- **Node Type**: Event nodes only
- **Format**: Base64 encoded images (any format)
- **Aspect Ratio**: 16:9 recommended (auto-scales)
- **Use Case**: Add a key image that represents the event (e.g., protest photo, meeting screenshot, location image)

### 2. Faction Color System  
- **Node Type**: Person nodes only
- **Format**: Hex color codes (#rrggbb)
- **Visual Effect**: 
  - 3px colored border
  - Subtle glow effect matching faction color
  - Color bar at bottom of portrait
- **Use Cases**:
  - Show organizational membership (e.g., all CIA members = blue)
  - Track faction drift over time (person changes from red to blue)
  - Visualize team/coalition structures
  - Identify infiltrators or double agents

---

## 🎯 How to Use

### Adding Event Thumbnails:
1. Create or open an **Event** node
2. In the Node Inspector panel, scroll to **"🖼️ Event Thumbnail"** section
3. Click the upload area or drag & drop an image
4. Image appears immediately on the node card
5. To remove: Click the **✕** button on the thumbnail

### Setting Faction Colors:
1. Create or open a **Person** node  
2. In the Node Inspector panel, scroll to **"🎨 Faction/Group Color"** section
3. Choose a color:
   - Use the color picker for custom colors
   - Click any of the 16 preset faction colors
4. The node border and glow update immediately
5. To remove: Click the **"Clear"** button

---

## 📊 Data Structure

### Type Definitions (nodes.ts)
```typescript
export interface GraphNodeData {
  // ... existing fields ...
  
  // Event node thumbnail
  eventThumbnail?: string; // Base64 encoded thumbnail image for event nodes (16:9 aspect ratio)
  
  // Person node faction color
  factionColor?: string; // Hex color for person nodes to show faction/group membership (e.g., #ff0000)
}
```

### Storage
- Both fields are stored in localStorage
- Auto-saved on change (200ms debounce)
- Persisted with graph save/load operations

---

## 🎨 Preset Faction Colors

The system includes 16 preset colors optimized for visibility:

| Color | Hex | Use Case |
|-------|-----|----------|
| **Red** | #ef4444 | Enemy faction, opposition |
| **Orange** | #f97316 | Allied but cautious |
| **Amber** | #f59e0b | Warning, uncertain |
| **Yellow** | #eab308 | Informants, cooperating |
| **Green** | #22c55e | Friendly, trusted |
| **Cyan** | #06b6d4 | Tech/digital groups |
| **Blue** | #3b82f6 | Law enforcement, official |
| **Purple** | #8b5cf6 | Intelligence agencies |
| **Pink** | #ec4899 | Political groups |
| **Rose** | #f43f5e | Activists, movements |
| **Teal** | #14b8a6 | NGO/humanitarian |
| **Lime** | #84cc16 | Environmental groups |
| **Indigo** | #6366f1 | Corporate interests |
| **Violet** | #a855f7 | Religious groups |
| **Fuchsia** | #d946ef | Underground networks |
| **Slate** | #64748b | Neutral/unknown |

---

## 💡 Use Cases & Examples

### Faction Color Examples:

**Intelligence Investigation:**
- Blue = FBI agents
- Purple = CIA operatives  
- Red = Foreign intelligence
- Slate = Unknown affiliation

**Criminal Network Mapping:**
- Red = Main cartel
- Orange = Rival gang
- Yellow = Informants
- Green = Cooperating witnesses
- Blue = Law enforcement

**Corporate Espionage:**
- Indigo = Company A employees
- Violet = Company B employees
- Cyan = Tech consultants
- Slate = Freelancers

**Political Analysis:**
- Red = Party A
- Blue = Party B
- Purple = Independents
- Pink = Activists
- Green = Environmental lobby

### Event Thumbnail Examples:

- **Protest Event**: Photo of the demonstration
- **Meeting Event**: Screenshot of video call or photo of venue
- **Incident Event**: Crime scene photo or location image
- **Conference Event**: Banner/promotional image
- **Transaction Event**: Receipt, document scan

---

## 🔧 Technical Implementation

### Files Modified:

1. **`types/nodes.ts`**
   - Added `eventThumbnail?: string`
   - Added `factionColor?: string`

2. **`components/EventInspector.tsx`**
   - Added event thumbnail upload UI (event nodes only)
   - Added faction color picker UI (person nodes only)
   - Color picker with 16 presets
   - Auto-save on change
   - Form state management

3. **`components/NodeCard.tsx`**
   - Display event thumbnail in 16:9 aspect ratio
   - Apply faction color to border + glow effect
   - Color bar at bottom of portraits

### Visual Effects:

**Person Node with Faction Color:**
```css
{
  borderColor: factionColor,
  borderWidth: '3px',
  boxShadow: `0 0 20px ${factionColor}40` /* 40 = 25% opacity */
}
```

**Portrait Color Bar:**
- 1px height bar at bottom of portrait
- Full width
- Uses faction color as background

---

## 🧪 Testing Checklist

### Event Thumbnails:
- [ ] Create event node
- [ ] Upload image via click
- [ ] Upload image via drag & drop
- [ ] Verify 16:9 display
- [ ] Remove thumbnail
- [ ] Test with large images (auto-resize)
- [ ] Test with small images (no stretching)
- [ ] Verify persistence after refresh

### Faction Colors:
- [ ] Create person node
- [ ] Select color from picker
- [ ] Click preset colors
- [ ] Verify border updates
- [ ] Verify glow effect
- [ ] Clear color
- [ ] Test multiple nodes with different colors
- [ ] Verify persistence after refresh
- [ ] Check portrait + faction color together

### Compatibility:
- [ ] Works with existing person portraits
- [ ] Works with event media attachments
- [ ] Compatible with zoom in/out
- [ ] No conflicts with node selection
- [ ] Auto-save functions correctly

---

## 🎭 Beta Test Scenarios

### Scenario 1: Criminal Network
1. Create 10 person nodes (gang members)
2. Color-code by:
   - Red = Gang leadership
   - Orange = Enforcers
   - Yellow = Informants
   - Slate = Unknown role
3. Create events for key incidents
4. Add thumbnails (crime scene photos)
5. Zoom out to see faction distribution

### Scenario 2: Corporate Investigation
1. Create companies (organization nodes)
2. Create employees (person nodes)
3. Color-code by:
   - Blue = Company A
   - Purple = Company B
   - Cyan = Consultants
4. Create meeting events with thumbnails
5. Track employee movement between companies (color changes)

### Scenario 3: Intelligence Operation
1. Create operatives (person nodes)
2. Color-code by:
   - Blue = Friendly intel
   - Red = Hostile intel
   - Green = Assets/informants
3. Create briefing events with thumbnails (documents)
4. Use larger portraits for handlers (portrait slider)
5. Map communication network

---

## 🚀 Future Enhancements

### Potential Additions:
- **Faction legends**: Auto-generate color key
- **Color groups**: Bulk apply colors to selected nodes
- **Color timeline**: Track color changes over time
- **Event gallery**: Multiple thumbnails for events
- **Thumbnail captions**: Add text overlay
- **Color animations**: Pulse effect for recent changes
- **Export legend**: Include color key in reports

---

## 📝 Notes

- Event thumbnails use Base64 encoding (no server needed)
- Faction colors are optional (default to category border)
- Both features have auto-save (200ms debounce)
- Compatible with all existing features (fences, zoom, etc.)
- No breaking changes to existing data structures

---

## ✅ Status

**Implementation Complete!**
- ✅ Type definitions added
- ✅ Form UI implemented
- ✅ Visual rendering complete
- ✅ Auto-save working
- ✅ No TypeScript errors
- ✅ Ready for beta testing

**Next Steps:**
1. Relaunch frontend to see changes
2. Test event thumbnail upload
3. Test faction color picker
4. Create sample scenario with both features
5. Note any bugs for tomorrow's beta test
