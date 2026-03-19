/**
 * 🧠 FORENSIC MINDMAP LAYOUT SCHEMA
 * Comprehensive layout system for OSINT investigations
 */

export type LayoutType = "spatial" | "hierarchical" | "temporal" | "network" | "radial";

export type LayoutDirection = "horizontal" | "vertical" | "radial" | "free";

export type LayoutOrigin = "center" | "top" | "left" | "custom";

export interface LayoutGeometry {
  origin: LayoutOrigin;
  gravity: number;      // pull to center (0-1)
  repulsion: number;    // node spacing (0-1)
  link_strength: number; // edge pull (0-1)
  direction: LayoutDirection;
  levels: "auto" | number; // number of tree layers
  angle_spread: number;    // for radial/umbrella style (degrees)
  layer_spacing: number;   // spacing between levels (px)
}

export interface LayoutInteraction {
  draggable: boolean;
  auto_cluster: boolean;
  timeline_sync: boolean;
}

export interface ForensicLayoutSchema {
  id: string;            // unique layout id
  name: string;          // human-readable name
  type: LayoutType;      // structural category
  description: string;   // purpose / forensic context
  geometry: LayoutGeometry;
  interaction: LayoutInteraction;
  use_cases: string[];   // scenarios where it's best
}

/**
 * Complete Forensic Layout Schema Definitions
 */
export const FORENSIC_LAYOUTS: Record<string, ForensicLayoutSchema> = {
  
  // ⚙️ 1. Freestyle Layout (Manual Control)
  freestyle: {
    id: "freestyle",
    name: "Freestyle",
    type: "network",
    description: "Manual freeform placement — best for intuitive clustering, brainstorming, or raw OSINT boards.",
    geometry: {
      origin: "center",
      gravity: 0.2,
      repulsion: 0.5,
      link_strength: 0.3,
      direction: "free",
      levels: "auto",
      angle_spread: 360,
      layer_spacing: 0
    },
    interaction: {
      draggable: true,
      auto_cluster: false,
      timeline_sync: false
    },
    use_cases: ["brainstorming", "multi-cluster investigations", "manual tagging", "interviews", "OSINT triage"]
  },

  // 🌐 2. Web Layout (Radial Network)
  web: {
    id: "web",
    name: "Web Network",
    type: "radial",
    description: "Radial graph from a central node. Great for influence webs, money trails, or hub-centric analysis.",
    geometry: {
      origin: "center",
      gravity: 0.6,
      repulsion: 0.3,
      link_strength: 0.5,
      direction: "radial",
      levels: "auto",
      angle_spread: 360,
      layer_spacing: 180
    },
    interaction: {
      draggable: true,
      auto_cluster: true,
      timeline_sync: false
    },
    use_cases: ["influence mapping", "funding networks", "propaganda flow", "shell organizations"]
  },

  // 🌲 3. Tree Layout (Hierarchical)
  tree: {
    id: "tree",
    name: "Hierarchical Tree",
    type: "hierarchical",
    description: "Top-down or left-right branching tree — ideal for corporate hierarchies, legal structures, or family trees.",
    geometry: {
      origin: "top",
      gravity: 0.7,
      repulsion: 0.3,
      link_strength: 0.9,
      direction: "vertical",
      levels: "auto",
      angle_spread: 90,
      layer_spacing: 160
    },
    interaction: {
      draggable: true,
      auto_cluster: false,
      timeline_sync: false
    },
    use_cases: ["org charts", "case breakdowns", "command structures", "chain-of-command"]
  },

  // 👪 4. Family Layout (Kinship / Relational)
  family: {
    id: "family",
    name: "Family Network",
    type: "network",
    description: "Symmetrical kinship mapping with marriage and sibling linking; avoids vertical bias and maintains generational symmetry.",
    geometry: {
      origin: "center",
      gravity: 0.5,
      repulsion: 0.4,
      link_strength: 0.6,
      direction: "horizontal",
      levels: "auto",
      angle_spread: 180,
      layer_spacing: 120
    },
    interaction: {
      draggable: true,
      auto_cluster: true,
      timeline_sync: false
    },
    use_cases: ["familial ties", "nepotism webs", "dynasties", "bloodline mapping"]
  },

  // ⏳ 5. Timeline Layout (Temporal Progression)
  timeline: {
    id: "timeline",
    name: "Chronological Timeline",
    type: "temporal",
    description: "Linear or curved timeline with events distributed by timestamp; best for legal cases, attacks, or media waves.",
    geometry: {
      origin: "left",
      gravity: 0.3,
      repulsion: 0.6,
      link_strength: 0.4,
      direction: "horizontal",
      levels: "auto",
      angle_spread: 0,
      layer_spacing: 200
    },
    interaction: {
      draggable: true,
      auto_cluster: false,
      timeline_sync: true
    },
    use_cases: ["case evolution", "media event chronology", "incident reporting", "pattern tracking"]
  },

  // ☂️ 6. Umbrella Layout (Category Parent Mapping)
  umbrella: {
    id: "umbrella",
    name: "Umbrella Cluster",
    type: "radial",
    description: "One parent node with multiple categorized children arranged in arcs or half-circles — great for topic clustering or umbrella organizations.",
    geometry: {
      origin: "top",
      gravity: 0.7,
      repulsion: 0.4,
      link_strength: 0.8,
      direction: "radial",
      levels: 2,
      angle_spread: 180,
      layer_spacing: 150
    },
    interaction: {
      draggable: true,
      auto_cluster: true,
      timeline_sync: false
    },
    use_cases: ["umbrella orgs", "political influence", "media ecosystems", "hierarchical propaganda structures"]
  },

  // 🧩 7. Grid Layout (Spatial Comparison / Multi-Cluster Overview)
  grid: {
    id: "grid",
    name: "Grid Matrix",
    type: "spatial",
    description: "Organized by category or type into grid zones — useful for comparing actors or grouping by confidence/region.",
    geometry: {
      origin: "top",
      gravity: 0.5,
      repulsion: 0.5,
      link_strength: 0.1,
      direction: "horizontal",
      levels: "auto",
      angle_spread: 0,
      layer_spacing: 100
    },
    interaction: {
      draggable: true,
      auto_cluster: true,
      timeline_sync: false
    },
    use_cases: ["matrix analysis", "category comparison", "multi-case visualization"]
  },

  // 🔁 8. Circular Chain Layout (Operational Flow / Conspiracy Loop)
  circle: {
    id: "circle",
    name: "Circular Chain",
    type: "radial",
    description: "Nodes placed around a ring, emphasizing cyclical influence, feedback loops, or closed networks.",
    geometry: {
      origin: "center",
      gravity: 0.8,
      repulsion: 0.2,
      link_strength: 0.7,
      direction: "radial",
      levels: 1,
      angle_spread: 360,
      layer_spacing: 200
    },
    interaction: {
      draggable: true,
      auto_cluster: true,
      timeline_sync: false
    },
    use_cases: ["money laundering loops", "echo chambers", "mutual influence", "cyclical operations"]
  },

  // 🕳️ 9. Converge Layout (Source Attribution / Funnel Flow)
  converge: {
    id: "converge",
    name: "Converge Funnel",
    type: "hierarchical",
    description: "Multiple origin nodes funnel into one endpoint — ideal for tracing disinformation campaigns or coordinated influence.",
    geometry: {
      origin: "top",
      gravity: 0.9,
      repulsion: 0.3,
      link_strength: 0.9,
      direction: "vertical",
      levels: "auto",
      angle_spread: 60,
      layer_spacing: 180
    },
    interaction: {
      draggable: true,
      auto_cluster: true,
      timeline_sync: false
    },
    use_cases: ["disinformation source tracing", "money funneling", "coordinated influence"]
  }
};

/**
 * Helper function to get layout by ID
 */
export function getLayoutSchema(id: string): ForensicLayoutSchema | undefined {
  return FORENSIC_LAYOUTS[id];
}

/**
 * Helper function to get layouts by type
 */
export function getLayoutsByType(type: LayoutType): ForensicLayoutSchema[] {
  return Object.values(FORENSIC_LAYOUTS).filter(layout => layout.type === type);
}

/**
 * Helper function to get layouts by use case
 */
export function getLayoutsByUseCase(useCase: string): ForensicLayoutSchema[] {
  return Object.values(FORENSIC_LAYOUTS).filter(layout => 
    layout.use_cases.some(uc => uc.toLowerCase().includes(useCase.toLowerCase()))
  );
}

/**
 * Layout Summary for Quick Reference
 */
export const LAYOUT_SUMMARY = {
  "Freestyle": "manual exploration",
  "Web": "radial network influence", 
  "Tree": "hierarchies, chains of command",
  "Family": "kinship & social webs",
  "Timeline": "chronological sequence",
  "Umbrella": "parent-category clustering",
  "Grid": "comparative / categorical",
  "Circular Chain": "feedback & closed loops",
  "Converge": "source attribution & funnels"
} as const;