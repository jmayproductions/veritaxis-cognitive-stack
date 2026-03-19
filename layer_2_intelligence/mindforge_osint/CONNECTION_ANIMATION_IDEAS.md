# 🎨 Connection Animation System

## Overview
MindForge has a toggle in the **top-right corner** that cycles through different connection animation styles. This is your testing ground for creating fancy edge animations!

## Current Toggle States
- **⚡ Default** - Clean professional lines
- **✨ Animated** - Ready for flowing particles
- **💫 Pulse** - Ready for pulsing glow effects
- **🌟 Glow** - Ready for neon-style glowing edges

## How to Add New Animation Styles

### 1. Create New Edge Component
Create a new file in `frontend/src/components/`:

```tsx
// Example: PulseEdge.tsx
import React from 'react';
import { EdgeProps, getBezierPath } from 'reactflow';

const PulseEdge: React.FC<EdgeProps> = ({
  id,
  sourceX,
  sourceY,
  targetX,
  targetY,
  sourcePosition,
  targetPosition,
  style = {},
  markerEnd,
}) => {
  const [edgePath] = getBezierPath({
    sourceX,
    sourceY,
    sourcePosition,
    targetX,
    targetY,
    targetPosition,
  });

  return (
    <>
      {/* Glowing background pulse */}
      <path
        id={id}
        style={{
          ...style,
          strokeWidth: 8,
          stroke: '#00ffc6',
          opacity: 0.3,
          filter: 'blur(4px)',
        }}
        className="react-flow__edge-path pulse-animation"
        d={edgePath}
      />
      
      {/* Main edge line */}
      <path
        style={{
          ...style,
          strokeWidth: 2,
          stroke: '#00ffc6',
        }}
        className="react-flow__edge-path"
        d={edgePath}
        markerEnd={markerEnd}
      />
    </>
  );
};

export default PulseEdge;
```

### 2. Add CSS Animation
In `frontend/src/index.css`:

```css
/* Pulse animation for edges */
@keyframes pulse-glow {
  0%, 100% {
    opacity: 0.3;
    stroke-width: 8px;
  }
  50% {
    opacity: 0.6;
    stroke-width: 12px;
  }
}

.pulse-animation {
  animation: pulse-glow 2s ease-in-out infinite;
}
```

### 3. Register in GraphCanvas.tsx
Find the `edgeTypes` definition (around line 280):

```tsx
const edgeTypes = React.useMemo(() => ({
  string: StringEdge,
  animatedString: AnimatedStringEdge,
  crtString: CRTStringEdge,
  forensic: ForensicEdge,
  pulse: PulseEdge,  // ← Add your new edge type
}), []);
```

### 4. Connect to Toggle State
In the edge creation logic, use `connectionAnimationStyle`:

```tsx
// When creating edges, set the type based on the toggle
const newEdge = {
  id: `edge-${source}-${target}`,
  source,
  target,
  type: connectionAnimationStyle === 'pulse' ? 'pulse' : 'string',
  // ... other edge properties
};
```

## Animation Ideas to Implement

### ✨ Animated (Flowing Particles)
- Particles flowing along the edge path
- Use SVG `<circle>` elements animated along the path
- Speed based on edge importance or data flow
- Reference: `AnimatedStringEdge.tsx` for inspiration

### 💫 Pulse
- Pulsing glow effect radiating from center
- Multiple layers with different opacities
- Sync pulse with data updates or events
- Add color variations based on edge type

### 🌟 Glow
- Neon-style glowing edges with bloom effect
- SVG filters for gaussian blur and brightness
- Color cycling for "hot" connections
- Intensity based on edge weight

### 🔍 Forensic (Evidence Chain)
- Numbered markers along the edge
- Timeline indicators showing sequence
- Evidence tags at connection points
- Different styles for verified vs unverified links

### 🕵️ Intel (Classified Style)
- Dashed lines for covert connections
- Encryption symbols along the path
- Redacted sections (gaps in line)
- Security clearance color coding

### ⏱️ Timeline
- Temporal flow indicators with arrows
- Date/time stamps at intervals
- Historical vs current connections
- Animated timeline scrubbing

### 🌐 Network Flow
- Data packet visualization
- Bandwidth indicators (line thickness)
- Latency ripples
- Bi-directional flow arrows

## Testing Your Animations

1. **Click the toggle** in the top-right corner to cycle through styles
2. **Create connections** between nodes to see the effect
3. **Console logs** show the current style: `🎨 Connection animation style: pulse`
4. **Test with different themes** (dark, light, neon-noir)

## Current Implementation Status

| Style | Status | Component | Notes |
|-------|--------|-----------|-------|
| Default | ✅ Ready | StringEdge | Clean professional look |
| Animated | 🚧 Placeholder | AnimatedStringEdge | Needs particle system |
| Pulse | 🚧 Placeholder | (Create PulseEdge) | Glowing pulse effect |
| Glow | 🚧 Placeholder | (Create GlowEdge) | Neon bloom effect |

## Location References

- **Toggle Button**: `GraphCanvas.tsx` line ~908
- **State Variable**: `GraphCanvas.tsx` line ~120
- **Edge Types**: `GraphCanvas.tsx` line ~280
- **Existing Edge Components**: `frontend/src/components/`
  - `StringEdge.tsx` - Basic edge
  - `AnimatedStringEdge.tsx` - Foundation for animations
  - `CRTStringEdge.tsx` - Retro CRT effect
  - `ForensicEdge.tsx` - Evidence visualization

## Performance Tips

1. **Use CSS animations** instead of JavaScript when possible
2. **Memoize edge components** to prevent unnecessary re-renders
3. **Limit particle count** for animated edges (max 20-30 particles)
4. **Use `requestAnimationFrame`** for smooth 60fps animations
5. **Consider edge count** - disable fancy effects if >100 edges

## Color Palette (for consistency)

```css
--neon-cyan: #00ffc6;      /* Primary glow */
--neon-pink: #ff0080;      /* Alert/Warning */
--neon-blue: #0080ff;      /* Info/Intel */
--neon-purple: #8000ff;    /* Forensic */
--neon-orange: #ff8000;    /* Timeline */
--neon-green: #00ff80;     /* Verified */
```

## Next Steps

1. Choose an animation style to implement (Pulse is easiest to start)
2. Create the component file
3. Add to edgeTypes
4. Test with the toggle
5. Iterate on design and performance
6. Share screenshots! 🎉

---

**Pro Tip**: Start simple! Even a basic color change or opacity animation can make a huge difference. You can always add complexity later.

**Remember**: The toggle is your sandbox - experiment freely without breaking the main app! 🚀
