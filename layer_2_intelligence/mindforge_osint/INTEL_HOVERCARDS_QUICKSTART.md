# Quick Start: Intel HoverCards

## 🚀 Immediate Usage

Intel HoverCards are now **LIVE** in MindForge 1.5! Here's how to use them:

## ✅ What's Working Right Now

1. **Hover Detection**: Hover over any fence boundary
2. **Pin Functionality**: Click a fence to pin the intelligence card
3. **Unpin**: Press `Escape` or click outside to unpin
4. **Theme Support**: Cards automatically match your theme (Intel Noir / Dossier Grey)

## 📝 Adding Coalition Data to Fences

Coalition data must currently be added programmatically. Here's how:

### Method 1: Browser Console (Quick Test)

```javascript
// Open browser console (F12)
// Get the fence store
const store = window.__MINDFORGE_STORE__;

// Find your fence ID (check in the fence inspector or console)
const fenceId = "fence_xyz123";

// Create coalition data
const coalitionData = {
  id: fenceId,
  name: "Silicon Valley Tech Coalition",
  type: "financial",
  summary: "A network of tech companies coordinating on policy and market strategy.",
  goals: [
    "Influence technology regulation",
    "Market consolidation",
    "Talent acquisition coordination"
  ],
  confidence: 0.78,
  operationalScope: "United States - Silicon Valley",
  members: [], // Will auto-populate from fence
  lastVerified: "2025-10-12",
  sources: [
    { 
      title: "Tech Coalition Analysis Report", 
      url: "https://example.com/report1" 
    },
    { 
      title: "Market Intelligence Brief", 
      url: "https://example.com/report2" 
    }
  ]
};

// Update the fence with coalition data
store.updateFence(fenceId, { coalition: coalitionData });
```

### Method 2: Code Integration

Add this utility function to your project:

```typescript
// utils/coalitionHelper.ts
import { Coalition } from '../types/coalition';
import { useOSINTGraphStore } from '../hooks/useGraphStore';

export function addCoalitionToFence(
  fenceId: string,
  coalitionData: Partial<Coalition>
) {
  const store = useOSINTGraphStore.getState();
  
  const coalition: Coalition = {
    id: coalitionData.id || fenceId,
    name: coalitionData.name || "Unnamed Coalition",
    type: coalitionData.type || "hybrid",
    summary: coalitionData.summary || "Coalition under investigation",
    goals: coalitionData.goals || [],
    members: coalitionData.members || [],
    confidence: coalitionData.confidence || 0.5,
    lastVerified: coalitionData.lastVerified || new Date().toISOString().split('T')[0],
    ...coalitionData
  };
  
  store.updateFence(fenceId, { coalition });
}
```

## 🎯 Example Coalitions

### Political Coalition
```javascript
{
  name: "Progressive Policy Alliance",
  type: "political",
  summary: "Coalition of advocacy groups pushing for progressive policy reforms.",
  goals: [
    "Climate legislation passage",
    "Healthcare reform advocacy",
    "Campaign finance limits"
  ],
  ideology: "Progressive",
  operationalScope: "United States",
  region: "National",
  confidence: 0.85,
  lastVerified: "2025-10-12"
}
```

### Financial Network
```javascript
{
  name: "Offshore Investment Network",
  type: "financial",
  summary: "Network of investment firms utilizing offshore tax structures.",
  goals: [
    "Tax optimization",
    "Asset protection",
    "Regulatory arbitrage"
  ],
  operationalScope: "Global",
  region: "Cayman Islands, Switzerland, Singapore",
  confidence: 0.72,
  sources: [
    { title: "Panama Papers Analysis", url: "https://..." },
    { title: "ICIJ Investigation", url: "https://..." }
  ]
}
```

### Media Coalition
```javascript
{
  name: "Alternative Media Network",
  type: "media",
  summary: "Coordinated network of media outlets sharing content and narratives.",
  goals: [
    "Narrative amplification",
    "Audience cross-pollination",
    "Advertiser network sharing"
  ],
  operationalScope: "North America",
  confidence: 0.68,
  lastVerified: "2025-10-10"
}
```

### Military/Security Coalition
```javascript
{
  name: "Private Security Alliance",
  type: "military",
  summary: "Network of private military contractors operating in conflict zones.",
  goals: [
    "Contract coordination",
    "Resource sharing",
    "Market division"
  ],
  operationalScope: "Middle East & Africa",
  region: "Iraq, Syria, Libya",
  confidence: 0.61,
  sources: [
    { title: "PMC Coordination Report", url: "https://..." }
  ]
}
```

### Hybrid Coalition
```javascript
{
  name: "Tech-Policy Influence Network",
  type: "hybrid",
  summary: "Cross-sector alliance between tech firms, think tanks, and policy groups.",
  goals: [
    "Technology policy influence",
    "Research funding coordination",
    "Regulatory capture",
    "Public opinion shaping"
  ],
  ideology: "Techno-progressive",
  operationalScope: "United States & European Union",
  confidence: 0.79,
  sources: [
    { title: "Think Tank Funding Analysis", url: "https://..." },
    { title: "Policy Network Mapping", url: "https://..." }
  ]
}
```

## 🎨 Coalition Type Reference

| Type | Use Case | Color |
|------|----------|-------|
| `political` | Political parties, advocacy groups | Blue |
| `religious` | Religious organizations, faith-based networks | Purple |
| `financial` | Investment networks, banking consortiums | Green |
| `media` | Media outlets, content networks | Orange |
| `military` | Military alliances, security firms | Red |
| `hybrid` | Cross-sector coalitions | Cyan |

## 📊 Confidence Score Guidelines

- **0.9-1.0**: Multiple verified primary sources, high confidence
- **0.7-0.9**: Strong evidence, some direct sources
- **0.5-0.7**: Moderate evidence, mostly secondary sources
- **0.3-0.5**: Limited evidence, needs verification
- **0.0-0.3**: Speculative, requires significant research

## 🔧 Testing Your HoverCards

1. **Create a fence** in MindForge
2. **Add coalition data** using Method 1 or 2 above
3. **Hover over the fence** - card should appear after 200ms
4. **Click the fence** - card should pin with 📌 badge
5. **Press Escape** - card should unpin

## 💡 Tips & Tricks

- **Start Simple**: Begin with just name, type, summary, and confidence
- **Add Details Later**: Sources and goals can be added as you investigate
- **Update Confidence**: As evidence accumulates, update the confidence score
- **Document Sources**: Always include at least 2-3 sources for credibility
- **Use Descriptive Names**: Make coalition names intelligence-style and specific

## 🚧 Future Enhancements

Coming soon to FenceCreationPanel:
- ✅ Coalition data input fields (UI integration)
- ✅ Visual coalition type selector
- ✅ Goal list builder
- ✅ Source citation manager
- ✅ Confidence slider with guidelines
- ✅ Quick templates for common coalition types

## 📚 Full Documentation

See `INTEL_HOVERCARDS_GUIDE.md` for complete documentation including:
- Advanced features
- Security considerations
- Best practices
- Analyst workflows
- Testing scenarios

---

**MindForge 1.5 by JMAYsoft**
