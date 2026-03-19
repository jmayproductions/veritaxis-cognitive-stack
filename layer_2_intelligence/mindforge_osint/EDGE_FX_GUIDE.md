# Edge FX System Guide - MindForge 1.5

## Overview

MindForge 1.5 introduces a revolutionary **20-Channel Forensic Edge FX System** for professional intelligence visualization. Each connection type has a unique visual signature optimized for forensic analysis.

---

## 🎨 Visual Effect Types

### Primary Connection Types (10)

#### 1. 💸 Money Flow - `money_flow`
**FX Type:** `braided`
**Visual:** Gold (#FFD600) and magenta counter-pulsing flows
**Use Case:** Financial transactions, money laundering networks, cryptocurrency flows
**Animation:** Two independent flow streams moving in opposite directions with pulsing glow

#### 2. 📡 Communication - `communication`
**FX Type:** `pulse`
**Visual:** Dashed cyan (#64D2FF) radar-pulse scrolling
**Use Case:** Phone calls, emails, encrypted messages, signal intelligence
**Animation:** Pulsing segments that scroll along the path like radar sweeps

#### 3. 💧 Information Leak - `information_leak`
**FX Type:** `drip`
**Visual:** Blue-white (#E4E8EE) droplet particles falling
**Use Case:** Data exfiltration, document leaks, whistleblowing
**Animation:** Individual droplets that fall along the edge path with gravity effect

#### 4. 🌟 Influence - `influence`
**FX Type:** `glow`
**Visual:** Pink (#FF87B0) breathing neon aura
**Use Case:** Political influence, social manipulation, power dynamics
**Animation:** Gentle breathing glow that pulses in and out

#### 5. ⚖️ Legal Relationship - `legal_relationship`
**FX Type:** `scales`
**Visual:** Purple (#B896FF) balanced flares
**Use Case:** Lawsuits, contracts, legal representation, court cases
**Animation:** Symmetrical flares that pulse from center, representing balanced justice

#### 6. 👁️ Covert Operation - `covert_operation`
**FX Type:** `static`
**Visual:** Dark red (#FF2C55) flicker jitter
**Use Case:** Clandestine activities, espionage, black ops
**Animation:** Erratic flickering with random intensity changes

#### 7. 🌊 Compromised System - `compromised_system`
**FX Type:** `ripple`
**Visual:** Orange (#FF9900) distorted echo waves
**Use Case:** Hacked systems, backdoors, malware infections
**Animation:** Rippling waves that propagate outward like spreading corruption

#### 8. ⚠️ Threat Vector - `threat_vector`
**FX Type:** `hazard`
**Visual:** Hazard red (#FF0022) zig-zag with burst particles
**Use Case:** Attack vectors, vulnerabilities, security threats
**Animation:** Jagged path with particle bursts at vertices

#### 9. 🔍 Evidence Chain - `evidence_chain`
**FX Type:** `trace`
**Visual:** Grey (#AAAAAA) dotted → solid on verify
**Use Case:** Chain of custody, forensic evidence, verification paths
**Animation:** Starts dotted, solidifies on hover/verification

#### 10. 👻 Suspected Link - `suspected_link`
**FX Type:** `ghost`
**Visual:** Teal (#00A6A6) faint opacity flicker
**Use Case:** Unconfirmed connections, intelligence leads, hypothesis testing
**Animation:** Fades in and out with low opacity flicker

---

### Secondary Connection Types (10)

#### 11. 📊 Data Flow - `data_flow`
**FX Type:** `grid`
**Visual:** Orange (#FF7B00) evenly spaced segments
**Use Case:** Database connections, API calls, data pipelines
**Animation:** Segmented line with even spacing, representing discrete data packets

#### 12. ❤️ Familial Tie - `familial_tie`
**FX Type:** `bond`
**Visual:** Mint green (#00C48C) rope curve with heartbeat
**Use Case:** Family relationships, kinship networks, genealogy
**Animation:** Thick rope-like curve with pulsing heartbeat rhythm

#### 13. 📺 Media Flow - `media_flow`
**FX Type:** `wave`
**Visual:** Lime (#7CFC00) sine-wave oscillation
**Use Case:** News propagation, viral content, information cascades
**Animation:** Smooth sine wave oscillation along the path

#### 14. 🌍 Geographic Tracking - `geographic_tracking`
**FX Type:** `geo`
**Visual:** Sky blue (#0099FF) arc with latitude ticks
**Use Case:** Location tracking, travel routes, geospatial analysis
**Animation:** Arc with tick marks like latitude/longitude lines

#### 15. 📱 Social Media Link - `social_media_link`
**FX Type:** `beam`
**Visual:** Gold (#FFD480) laser core + dash flow
**Use Case:** Social network connections, follower graphs, online relationships
**Animation:** Bright laser beam core with dashed outer flow

#### 16. 📒 Transaction Record - `transaction_record`
**FX Type:** `ledger`
**Visual:** Amber (#FFB700) parallel lines
**Use Case:** Financial records, blockchain transactions, audit trails
**Animation:** Multiple parallel lines representing ledger entries

#### 17. 📻 Propaganda - `propaganda`
**FX Type:** `broadcast`
**Visual:** Lavender (#8888FF) radiating pulses
**Use Case:** Disinformation campaigns, state propaganda, influence operations
**Animation:** Pulses radiate outward from source like radio waves

#### 18. 🕵️ Unverified - `unverified`
**FX Type:** `phantom`
**Visual:** Grey visible/invisible segments
**Use Case:** Unconfirmed intelligence, rumor analysis, pending verification
**Animation:** Alternating visible/invisible segments create "dotted" effect

#### 19. ⚡ Blackmail/Coercion - `blackmail_coercion`
**FX Type:** `tension`
**Visual:** Hot pink (#FF004C) snap oscillation
**Use Case:** Extortion, coercion, pressure tactics
**Animation:** Rapid snapping oscillation showing stress/tension

#### 20. 🚚 Logistical Support - `logistical_support`
**FX Type:** `convoy`
**Visual:** Aqua green (#00FF9D) moving convoy dots
**Use Case:** Supply chains, equipment transport, resource allocation
**Animation:** Dots moving in formation like a convoy

---

## 🎭 Theme System

### Intel Noir (Dark Theme)
- **Palette:** Bright, vibrant colors (#FFD600, #64D2FF, #FF87B0, etc.)
- **Blend Mode:** `screen` for luminous glow effects
- **Aesthetic:** High-tech, cyberpunk, intelligence agency
- **Best For:** Night work, tactical operations, covert analysis

### Dossier Grey (Light Theme)
- **Palette:** Desaturated professional colors (#B59A00, #005A7A, etc.)
- **Blend Mode:** `multiply` for subtle integration
- **Aesthetic:** Professional reports, printed documents, courtroom presentations
- **Best For:** Reports, presentations, evidence documentation

---

## 🔧 Technical Architecture

### EdgeFXRegistry.ts
Centralized configuration mapping connection types to visual effects:

```typescript
export const edgeFXRegistry: Record<string, EdgeFXConfig> = {
  money_flow: {
    fx: 'braided',
    colorDark: '#FFD600',
    colorLight: '#B59A00',
    icon: '💸',
    strokeWidth: 2.5,
    glowIntensity: 0.8
  },
  // ... 19 more configurations
};

// Get themed config
const config = getEdgeFXConfig('money_flow', 'dark');
// Returns: { fx: 'braided', color: '#FFD600', icon: '💸', ... }
```

### ForensicEdgeFX.css
Complete CSS animation library with keyframes for all 20 FX types:

```css
.fx-braided {
  stroke-dasharray: 8 4;
  animation: braided-flow 3s linear infinite,
             braided-pulse 2s ease-in-out infinite;
}

@keyframes braided-flow {
  to { stroke-dashoffset: -12; }
}

@keyframes braided-pulse {
  0%, 100% { opacity: 0.8; }
  50% { opacity: 1; }
}
```

### ForensicEdge.tsx
Component integration:

```typescript
const { theme } = useTheme();
const fxConfig = getEdgeFXConfig(type, theme);
const fxClass = `fx-${fxConfig.fx}`; // e.g., 'fx-braided'

<path
  className={`forensic-edge strength-${strength} ${fxClass}`}
  style={{
    stroke: fxConfig.color,
    strokeWidth: fxConfig.strokeWidth
  }}
/>
```

---

## 💡 Usage Guide

### Creating Connections
1. Drag from a node's handle to another node
2. Right-click the edge to open context menu
3. Select connection type from Primary or Secondary tabs
4. Adjust strength (weak/medium/strong)
5. Toggle bidirectional flow if needed

### Customizing Appearance
- **Strength:** Affects stroke width and glow intensity
  - Weak: Thin line, subtle glow
  - Medium: Standard appearance
  - Strong: Thick line, bright glow
- **Theme:** Automatically adapts colors when switching Intel Noir ↔ Dossier Grey
- **Hover:** All animations speed up on hover for emphasis

### Best Practices
- **Money Flow:** Use for financial networks, crypto transactions
- **Communication:** Phone/email networks, encrypted channels
- **Information Leak:** Whistleblowers, data breaches, exposed documents
- **Influence:** Political power, social manipulation, lobbying
- **Legal Relationship:** Lawsuits, contracts, legal representation
- **Threat Vector:** Cyberattacks, vulnerabilities, security risks
- **Evidence Chain:** Forensic analysis, chain of custody
- **Suspected Link:** Unconfirmed intelligence, working hypotheses

---

## 🎯 Performance

### Optimization Features
- CSS-based animations (GPU accelerated)
- Reduced motion support for accessibility
- High contrast mode compatible
- Efficient keyframe animations
- Theme-aware color switching (no runtime recalculation)

### Accessibility
```css
@media (prefers-reduced-motion: reduce) {
  .forensic-edge { animation: none !important; }
}

@media (prefers-contrast: high) {
  .forensic-edge { stroke-width: 3px !important; }
}
```

---

## 📊 Registry Structure

Each edge FX config contains:
- `fx`: Animation type (20 options)
- `colorDark`: Intel Noir color (bright)
- `colorLight`: Dossier Grey color (desaturated)
- `icon`: Unicode emoji for flow symbol
- `strokeWidth`: Default line thickness (1-3px)
- `glowIntensity`: Glow strength multiplier (0-1)

---

## 🚀 Future Enhancements

Potential additions for MindForge 1.6+:
- Custom FX builder for user-defined animations
- FX intensity slider (subtle → extreme)
- Per-edge color override
- Animation speed control
- Export FX configurations
- FX presets (subtle, standard, dramatic)

---

**MindForge 1.5 by JMAYsoft**
Professional OSINT Intelligence Graph Platform
