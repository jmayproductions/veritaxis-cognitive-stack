# Intel HoverCards - Coalition Intelligence Popups

## 🧠 Feature Overview

**Intel HoverCards** (Coalition Info Popups) provide contextual intelligence dossiers when hovering over fence boundaries (coalition clusters/groupings) in the MindForge OSINT graph. This feature surfaces detailed information about political, religious, financial, media, military, or hybrid coalitions represented by fences.

---

## 📊 Data Model

### Coalition Interface

```typescript
interface Coalition {
  id: string;
  name: string;
  type: "political" | "religious" | "financial" | "media" | "military" | "hybrid";
  goals: string[];
  ideology?: string;
  members: string[];        // node IDs
  region?: string;
  confidence: number;       // 0–1
  lastVerified?: string;
  summary: string;          // 1-2 sentence narrative
  sources?: CoalitionSource[];
  operationalScope?: string;
}

interface CoalitionSource {
  title: string;
  url: string;
}
```

### Integration with Fences

Coalitions are stored as optional metadata within fence objects:

```typescript
interface Fence {
  // ...existing fence properties
  coalition?: Coalition; // Intel HoverCard coalition data
}
```

---

## 🎨 User Experience

### Hover Behavior

| Action | Result |
|--------|--------|
| **Hover over fence** | Animated outline glow (theme accent color) |
| **Delay 200ms** | Fade-in HoverCard near cursor or pinned top-right |
| **Move away** | Fade-out after 300ms |
| **Click fence** | Locks the card ("pinned dossier") |
| **Esc / Click outside** | Unpins the card |

### Visual States

1. **Hover State**: Card appears near cursor with subtle animation
2. **Pinned State**: Card locks to top-right, shows 📌 PINNED badge
3. **Confidence Bar**: Animated color-coded progress bar
   - Green (≥80%): High confidence
   - Yellow (≥50%): Medium confidence
   - Red (<50%): Low confidence

---

## 💻 Implementation Details

### Components

#### 1. CoalitionHoverCard.tsx
Main display component for coalition intelligence.

**Features:**
- Type-specific color coding
- Animated confidence bar
- Collapsible goals list
- Source citations with links
- Theme-aware styling (Intel Noir / Dossier Grey)
- Motion animations with Framer Motion

#### 2. GraphCanvas.tsx Integration
Manages hover state and rendering logic.

**State Management:**
```typescript
const [hoveredCoalition, setHoveredCoalition] = React.useState<Coalition | null>(null);
const [pinnedCoalition, setPinnedCoalition] = React.useState<Coalition | null>(null);
const [hoverPosition, setHoverPosition] = React.useState<{ x: number; y: number } | null>(null);
```

**Event Handlers:**
- `handleFenceHover`: 200ms delayed hover activation
- `handleFenceLeave`: 300ms delayed fade-out
- `handleFenceClick`: Toggle pin state
- Escape key listener for unpinning

#### 3. FenceComponent.tsx Updates
Enhanced with hover event handlers.

**New Props:**
```typescript
onHover?: (fence: Fence, event: React.MouseEvent) => void;
onLeave?: () => void;
onClick?: (fence: Fence) => void;
```

---

## 🎯 Coalition Type Colors

| Type | Dark Theme | Light Theme |
|------|-----------|-------------|
| **Political** | Blue-400 | Blue-600 |
| **Religious** | Purple-400 | Purple-600 |
| **Financial** | Green-400 | Green-600 |
| **Media** | Orange-400 | Orange-600 |
| **Military** | Red-400 | Red-600 |
| **Hybrid** | Cyan-400 | Cyan-600 |

---

## 📋 HoverCard Information Display

### Primary Information
- **Coalition Name**: Large, type-colored heading
- **Type Badge**: Uppercase type label with confidence percentage
- **Confidence Bar**: Animated progress bar (0-100%)
- **Summary**: 1-2 sentence narrative description

### Operational Details
- **Operational Scope**: Geographic/functional scope
- **Region**: Specific region if applicable
- **Ideology**: Political/religious ideology if applicable

### Goals & Objectives
- Up to 3 primary goals displayed
- "+X more..." indicator for additional goals
- Type-colored bullet points

### Member Information
- **Known Members**: Count of entities in coalition
- Displayed in styled info box

### Verification Data
- **Last Verified**: Date stamp
- **Sources**: Clickable citation links (first 2 shown)
- "+X more sources" indicator

### Footer
- Context-sensitive hint text:
  - Unpinned: "Click fence to pin dossier"
  - Pinned: "Click outside to unpin"

---

## 🔧 Usage Guide

### Adding Coalition Data to a Fence

Coalition data can be added programmatically:

```typescript
import { createDefaultCoalition } from '../types/coalition';

// Create a default coalition template
const coalition = createDefaultCoalition(fenceId, fenceName);

// Customize coalition data
coalition.type = "political";
coalition.goals = ["Policy capture", "Media influence"];
coalition.summary = "A political influence network focused on policy and media.";
coalition.confidence = 0.85;
coalition.members = ["node1", "node2", "node3"];
coalition.operationalScope = "North America & EU";
coalition.sources = [
  { title: "Intelligence Report #123", url: "https://..." },
  { title: "OSINT Analysis", url: "https://..." }
];

// Attach to fence
updateFence(fenceId, { coalition });
```

### Default Coalition Template

The `createDefaultCoalition` helper generates a baseline coalition:

```typescript
{
  id: fenceId,
  name: fenceName || "Unnamed Coalition",
  type: "hybrid",
  goals: ["Intelligence gathering", "Network analysis"],
  summary: "A coalition cluster requiring analysis and verification.",
  members: [],
  confidence: 0.5,
  lastVerified: "2025-10-12",
  operationalScope: "Unknown",
  sources: []
}
```

---

## 🎨 Theme Integration

### Intel Noir (Dark Mode)
- **Background**: Slate-900/95 with backdrop blur
- **Border**: Cyan-500/30 with subtle glow
- **Text**: Slate-100 primary, Slate-300 secondary
- **Accent**: Cyan-400
- **Shadow**: Cyan-500/10

### Dossier Grey (Light Mode)
- **Background**: Stone-50/95 with backdrop blur
- **Border**: Stone-400/50
- **Text**: Stone-800 primary, Stone-700 secondary
- **Accent**: Cyan-600
- **Shadow**: Stone-900/20

---

## 🚀 Advanced Features

### Planned Enhancements

1. **Mini Graph Preview**
   - Small inset visualization of coalition's internal network
   - Clickable nodes to jump to entities

2. **Intel Score Bar**
   - Multi-dimensional confidence indicators
   - Separate scores for verification, completeness, currency

3. **Mode Toggle**
   - Summary view (default)
   - Details view (expanded information)
   - Evidence view (source documentation)

4. **Edge Highlight Sync**
   - Hovering card highlights related nodes & edges
   - Visual relationship mapping

5. **Export & Sharing**
   - Export coalition dossier as PDF
   - Share link to coalition intel card
   - Generate intelligence briefing

6. **Historical Timeline**
   - Coalition evolution over time
   - Member additions/removals
   - Confidence score changes

---

## 📝 Best Practices

### Coalition Naming
- Use descriptive, intelligence-style names
- Example: "Silicon Valley Tech Coalition"
- Example: "Eastern European Criminal Network"

### Goal Specification
- Keep goals concise (1-2 lines each)
- Use action-oriented language
- Prioritize most important goals first

### Confidence Scoring
- **0.9-1.0**: Verified with multiple primary sources
- **0.7-0.9**: Strong evidence, some primary sources
- **0.5-0.7**: Moderate evidence, mostly secondary sources
- **0.3-0.5**: Limited evidence, requires verification
- **0.0-0.3**: Speculative, requires significant verification

### Source Documentation
- Include at least 2-3 sources per coalition
- Prioritize primary sources (documents, leaks, official records)
- Include date and reliability assessment
- Link to archived versions when possible

---

## 🔐 Security Considerations

### Sensitive Information
- Coalition data is stored in browser localStorage
- No server-side persistence by default
- Consider encryption for sensitive OSINT work

### Source Protection
- Avoid including identifying information about sources
- Use archived/proxied URLs for sources
- Redact sensitive metadata before sharing

---

## 🧪 Testing

### Test Scenarios

1. **Hover Activation**
   - Verify 200ms delay before card appears
   - Confirm smooth fade-in animation

2. **Pin Functionality**
   - Click fence to pin card
   - Verify 📌 PINNED badge appears
   - Confirm Escape key unpins

3. **Multi-Coalition**
   - Create multiple fences with different coalitions
   - Verify correct coalition displays for each fence
   - Test switching between coalitions

4. **Theme Switching**
   - Toggle between Intel Noir and Dossier Grey
   - Verify colors update correctly
   - Check contrast and readability

5. **Edge Cases**
   - Fence without coalition data (no card should show)
   - Coalition with minimal data
   - Coalition with maximum data (many goals, sources)

---

## 📚 Example Coalition Configurations

### Political Coalition
```typescript
{
  type: "political",
  name: "Progressive Policy Network",
  summary: "Coalition of advocacy groups focused on environmental and social policy reform.",
  goals: [
    "Carbon neutrality legislation by 2030",
    "Universal healthcare advocacy",
    "Campaign finance reform"
  ],
  operationalScope: "United States",
  confidence: 0.82,
  members: ["node_org1", "node_org2", "node_person1"]
}
```

### Financial Coalition
```typescript
{
  type: "financial",
  name: "Offshore Banking Network",
  summary: "Complex web of shell companies and offshore accounts used for asset concealment.",
  goals: [
    "Tax avoidance through offshore structures",
    "Asset protection and privacy",
    "International fund transfers"
  ],
  operationalScope: "Global - Focus on tax havens",
  confidence: 0.67,
  region: "Caribbean, Switzerland, Singapore"
}
```

### Hybrid Coalition
```typescript
{
  type: "hybrid",
  name: "Tech-Media Influence Alliance",
  summary: "Cross-sector coalition leveraging technology platforms and media outlets for narrative shaping.",
  goals: [
    "Platform policy influence",
    "Content moderation standards",
    "Public opinion formation",
    "Regulatory capture"
  ],
  ideology: "Techno-progressive",
  operationalScope: "North America & EU",
  confidence: 0.75
}
```

---

## 🎓 Training & Documentation

### User Training
1. Enable fence creation
2. Add coalition metadata to fences
3. Practice hovering and pinning
4. Review confidence scoring methodology
5. Understand source citation practices

### Analyst Workflow
1. Identify coalition/cluster in investigation
2. Create fence boundary around member nodes
3. Populate coalition metadata
4. Assign confidence score based on evidence
5. Document sources and verification date
6. Review and update as new intelligence emerges

---

## Version History

- **v1.5** (October 2025): Initial Intel HoverCards implementation
  - Basic hover and pin functionality
  - Coalition data schema
  - Theme-aware styling
  - Confidence scoring visualization

---

## Support & Feedback

For issues, feature requests, or questions about Intel HoverCards:
- Create detailed issue reports with screenshots
- Include coalition data structure examples
- Describe expected vs actual behavior
- Note theme mode and browser version

---

**MindForge 1.5 by JMAYsoft**
*Intelligence Graph Platform*
