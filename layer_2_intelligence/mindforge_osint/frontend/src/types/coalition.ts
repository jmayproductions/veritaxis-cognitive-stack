/**
 * COALITION DATA SCHEMA
 * 
 * Defines the structure for coalition/cluster intelligence metadata
 * attached to fence boundaries in the graph.
 */

export interface Coalition {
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

export interface CoalitionSource {
  title: string;
  url: string;
}

/**
 * Default coalition template for new fences
 */
export const createDefaultCoalition = (fenceId: string, fenceName: string): Coalition => ({
  id: fenceId,
  name: fenceName || "Unnamed Coalition",
  type: "hybrid",
  goals: ["Intelligence gathering", "Network analysis"],
  summary: "A coalition cluster requiring analysis and verification.",
  members: [],
  confidence: 0.5,
  lastVerified: new Date().toISOString().split('T')[0],
  operationalScope: "Unknown",
  sources: []
});
