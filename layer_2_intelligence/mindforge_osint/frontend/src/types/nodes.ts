import { ForensicPhoto, OrganizationLogo, PanoramicPhoto } from "./media";

// RECOMMENDED FORENSIC NODE SET (Industry Standard – 16 total)
export type NodeCategory =
  // Core Entities (1-4)
  | "person"
  | "organization"
  | "event"
  | "location"
  // Assets & Infrastructure (5-8)
  | "financial_account"      // Financial Account / Transaction
  | "digital_infrastructure"  // Digital Infrastructure (domains, IPs, servers)
  | "property"               // Property / Asset
  | "document"               // Document / Record
  // Evidence & Legal (9-10)
  | "evidence_item"          // Evidence Item
  | "case_docket"            // Case / Docket
  // Information & Narrative (11-13)
  | "narrative_claim"        // Narrative / Claim
  | "media_outlet"           // Media Outlet / Channel
  | "campaign_operation"     // Campaign / Operation
  // Identity & Patterns (14-16)
  | "alias_identity"         // Alias / Identity
  | "pattern_signature"      // Pattern / Modus Operandi
  | "relationship_cluster";  // Relationship Cluster

export interface NodeAttribute {
  label: string;
  value: string;
  icon?: string;
}

export interface GraphNodeData {
  nodeId: string;
  category: NodeCategory;
  title: string;
  summary?: string;
  timestamp?: string;
  location?: { lat: number; lon: number; name?: string } | string | null;
  attributes?: NodeAttribute[];
  tags: string[];
  links: string[];
  images: string[];
  videos: string[];
  audio: string[];
  files: string[];
  confidence: number;
  portrait?: string; // Base64 encoded portrait image for person nodes
  portraitSize?: number; // Height in pixels for portrait display (64-320px) - shows hierarchy
  factionColor?: string; // Hex color for person nodes to show faction/group membership (e.g., #ff0000)
  
  // Event node thumbnail
  eventThumbnail?: string; // Base64 encoded thumbnail image for event nodes (16:9 aspect ratio)
  
  // Node color customization (overrides category defaults)
  nodeBackgroundColor?: string; // Hex color for custom node background (e.g., #1e293b)
  nodeGlowColor?: string; // Hex color for custom node border/glow effect (e.g., #3b82f6)
  
  // New media fields
  organizationLogo?: OrganizationLogo; // For organization nodes - square or banner logos
  panoramicPhoto?: PanoramicPhoto; // For location nodes - 16:9 panoramic view
  forensicGallery?: ForensicPhoto[]; // For location nodes - complete photo gallery
}
