# 🧠 Intel HoverCards - Quick Reference Card

## Instant Test
```javascript
// Open console (F12) and run:
createSampleFenceWithCoalition();
// Then hover over the "Silicon Valley Policy Alliance" fence!
```

## Interaction Cheat Sheet

| Action | Result |
|--------|--------|
| **Hover over fence** | Card appears after 200ms |
| **Move mouse away** | Card fades after 300ms |
| **Click fence** | 📌 Pins card to top-right |
| **Press `Escape`** | Unpins card |
| **Click outside** | Unpins card |

## Coalition Types

```typescript
"political"   // 🔵 Blue  - Political parties, advocacy
"religious"   // 🟣 Purple - Religious organizations
"financial"   // 🟢 Green - Investment networks, banks
"media"       // 🟠 Orange - Media outlets
"military"    // 🔴 Red - Military, security firms
"hybrid"      // 🔷 Cyan - Cross-sector coalitions
```

## Add Coalition Data (Browser Console)

```javascript
const store = window.__MINDFORGE_STORE__;

store.updateFence("your_fence_id", {
  coalition: {
    id: "coalition_123",
    name: "My Coalition",
    type: "hybrid",
    summary: "A brief description of this coalition.",
    goals: [
      "Primary objective",
      "Secondary objective",
      "Tertiary objective"
    ],
    confidence: 0.75,
    operationalScope: "United States",
    lastVerified: "2025-10-12",
    sources: [
      { title: "Source 1", url: "https://..." },
      { title: "Source 2", url: "https://..." }
    ]
  }
});
```

## Confidence Levels

| Score | Meaning | Color |
|-------|---------|-------|
| 0.9-1.0 | **Verified** - Multiple primary sources | 🟢 Green |
| 0.7-0.9 | **Strong** - Good evidence | 🟢 Green |
| 0.5-0.7 | **Moderate** - Some evidence | 🟡 Yellow |
| 0.3-0.5 | **Limited** - Needs verification | 🟡 Yellow |
| 0.0-0.3 | **Speculative** - Unverified | 🔴 Red |

## Quick Templates

### Political
```javascript
{
  type: "political",
  name: "Progressive Alliance",
  summary: "Coalition of progressive advocacy groups.",
  goals: ["Policy reform", "Electoral support"],
  confidence: 0.8,
  operationalScope: "National"
}
```

### Financial
```javascript
{
  type: "financial",
  name: "Investment Network",
  summary: "Coordinated investment fund network.",
  goals: ["Market influence", "Risk sharing"],
  confidence: 0.7,
  operationalScope: "Global"
}
```

### Hybrid
```javascript
{
  type: "hybrid",
  name: "Tech-Policy Alliance",
  summary: "Cross-sector tech and policy coordination.",
  goals: ["Regulation influence", "Standards setting"],
  confidence: 0.75,
  operationalScope: "US & EU"
}
```

## Theme Colors

### Dark Theme (Intel Noir)
- Background: `slate-900/95`
- Border: `cyan-500/30`
- Text: `slate-100`
- Accent: `cyan-400`

### Light Theme (Dossier Grey)
- Background: `stone-50/95`
- Border: `stone-400/50`
- Text: `stone-800`
- Accent: `cyan-600`

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Escape` | Unpin coalition card |
| `Delete` | Delete selected fence |

## Card Sections

1. **Header** - Name + Type + Confidence %
2. **Confidence Bar** - Visual progress bar
3. **Summary** - 1-2 sentence description
4. **Operational Details** - Scope, region, ideology
5. **Goals** - Primary objectives (max 3 shown)
6. **Members** - Entity count
7. **Verification** - Last verified date
8. **Sources** - Citation links (max 2 shown)
9. **Footer** - Context hint

## Files Created

- `types/coalition.ts` - Data schema
- `components/CoalitionHoverCard.tsx` - Display component
- `INTEL_HOVERCARDS_GUIDE.md` - Full docs (2000+ words)
- `INTEL_HOVERCARDS_QUICKSTART.md` - Usage examples
- `INTEL_HOVERCARDS_SUMMARY.md` - Implementation summary

## Version

**MindForge 1.5** by JMAYsoft
Intel HoverCards - **Ready for Use** ✅

---

**Need Help?** See `INTEL_HOVERCARDS_GUIDE.md`
