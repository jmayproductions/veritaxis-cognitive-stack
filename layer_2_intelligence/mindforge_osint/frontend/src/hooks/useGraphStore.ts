import { create } from "zustand";
import { Connection, Edge, Node } from "reactflow";
import { GraphNodeData, NodeCategory } from "../types/nodes";
import { applyLayout, LayoutMode, LayoutConfig } from "../utils/layoutAlgorithms";
import { useUnifiedFileManager } from "./useUnifiedFileManager";
import {
  Fence,
  FenceCreationParams,
  FENCE_CATEGORY_STYLES,
  DEFAULT_FENCE_DIMENSIONS
} from "../types/fences";

export interface OSINTGraphData {
  nodes: Node[];
  edges: Edge[];
  fences: Fence[];
}

interface OSINTGraphStore extends OSINTGraphData {
  collapsedNodeIds: string[];
  selectedEventId: string | null;
  selectedFenceId: string | null;
  currentLayout: LayoutMode;
  setNodes: (updater: Node[] | ((nodes: Node[]) => Node[])) => void;
  setEdges: (updater: Edge[] | ((edges: Edge[]) => Edge[])) => void;
  updateGraph: (graph: OSINTGraphData) => void;
  addNode: (category: NodeCategory, parentId?: string, position?: { x: number; y: number }) => void;
  deleteNode: (nodeId: string) => void;
  deleteEdge: (edgeId: string) => void;
  addEventNode: (parentId?: string) => void;
  addSampleEventNode: (parentId?: string) => void;
  addEdgeFromConnection: (connection: Connection) => void;
  updateEdge: (edgeId: string, updates: Partial<Edge>) => void;
  resetGraph: () => void;
  toggleCollapse: (nodeId: string) => void;
  selectEvent: (eventId: string | null) => void;
  updateEventNode: (nodeId: string, data: Partial<GraphNodeData>) => void;
  updateNode: (nodeId: string, data: Partial<GraphNodeData>) => void;
  applyLayoutMode: (mode: LayoutMode, centerNode?: string) => void;
  setFences: (updater: Fence[] | ((fences: Fence[]) => Fence[])) => void;
  addFence: (params: FenceCreationParams) => void;
  updateFence: (fenceId: string, updates: Partial<Fence>) => void;
  deleteFence: (fenceId: string) => void;
  selectFence: (fenceId: string | null) => void;
  addNodesToFence: (fenceId: string, nodeIds: string[]) => void;
  removeNodeFromFence: (fenceId: string, nodeId: string) => void;
}

const STORAGE_KEY = "mindforge-osint.graph";

const DEFAULT_GRAPH: OSINTGraphData = {
  nodes: [
    {
      id: "sample-event-1",
      type: "eventNode",
      position: { x: 0, y: 0 },
      data: {
        category: "event",
        title: "Sample OSINT Event",
        summary: "This is a sample event node for OSINT analysis",
        timestamp: new Date().toISOString(),
        location: null,
        links: ["https://example.com/source1"],
        images: [],
        videos: [],
        audio: [],
        files: [],
        attributes: [],
        tags: ["sample", "demo"],
        confidence: 0.75,
        nodeId: "sample-event-1"
      }
    }
  ],
  edges: [],
  fences: []
};

const cloneFence = (fence: Fence): Fence => {
  const category = fence.category ?? "custom";
  const baseStyle = FENCE_CATEGORY_STYLES[category] ?? FENCE_CATEGORY_STYLES.custom;
  const defaultDimensions = DEFAULT_FENCE_DIMENSIONS[fence.shape ?? "rectangle"];
  const metadata = fence.metadata ?? {
    createdAt: new Date().toISOString(),
    lastModified: new Date().toISOString(),
    tags: []
  };

  return {
    ...fence,
    category,
    shape: fence.shape ?? "rectangle",
    id: fence.id ?? `fence-${Date.now()}`,
    position: fence.position ? { ...fence.position } : { x: 0, y: 0 },
    dimensions: fence.dimensions
      ? { ...defaultDimensions, ...fence.dimensions }
      : { ...defaultDimensions },
    style: { ...baseStyle, ...(fence.style ?? {}) },
    // ✅ Preserve font properties
    fontSize: fence.fontSize,
    fontWeight: fence.fontWeight,
    fontFamily: fence.fontFamily,
    fontColor: fence.fontColor,
    metadata: {
      ...metadata,
      tags: Array.isArray(metadata.tags) ? [...metadata.tags] : []
    },
    containedNodeIds: Array.isArray(fence.containedNodeIds)
      ? [...fence.containedNodeIds]
      : [],
    titleEntity: fence.titleEntity
      ? {
          ...fence.titleEntity,
          position: { ...fence.titleEntity.position },
          style: fence.titleEntity.style ? { ...fence.titleEntity.style } : undefined
        }
      : undefined
  };
};

const sanitizeFences = (fences: Fence[], validNodeIds: Set<string>): Fence[] =>
  fences.map((fence) => {
    const cloned = cloneFence(fence);
    cloned.containedNodeIds = cloned.containedNodeIds.filter((id) => validNodeIds.has(id));
    return cloned;
  });

const uniqueStrings = (values: string[]): string[] =>
  Array.from(new Set(values.filter((value): value is string => typeof value === "string" && value.trim().length > 0)));

const DEFAULT_NODE_WIDTH = 280;
const DEFAULT_NODE_HEIGHT = 180;

const getNodeDimensions = (node: Node) => {
  const width = typeof node.width === "number" && node.width > 0 ? node.width : DEFAULT_NODE_WIDTH;
  const height = typeof node.height === "number" && node.height > 0 ? node.height : DEFAULT_NODE_HEIGHT;
  return { width, height };
};

const getNodeCenter = (node: Node) => {
  const { width, height } = getNodeDimensions(node);
  return {
    x: node.position.x + width / 2,
    y: node.position.y + height / 2
  };
};

const isNodeInsideFence = (node: Node, fence: Fence): boolean => {
  const center = getNodeCenter(node);

  if (fence.shape === "rectangle") {
    const withinX = center.x >= fence.position.x && center.x <= fence.position.x + fence.dimensions.width;
    const withinY = center.y >= fence.position.y && center.y <= fence.position.y + fence.dimensions.height;
    return withinX && withinY;
  }

  const radius = fence.dimensions.radius ?? Math.max(fence.dimensions.width, fence.dimensions.height) / 2;
  const fenceCenterX = fence.position.x + radius;
  const fenceCenterY = fence.position.y + radius;
  const deltaX = center.x - fenceCenterX;
  const deltaY = center.y - fenceCenterY;
  return deltaX * deltaX + deltaY * deltaY <= radius * radius;
};

const haveSameMembers = (a: string[], b: string[]): boolean => {
  if (a.length !== b.length) return false;
  const setA = new Set(a);
  for (const id of b) {
    if (!setA.has(id)) {
      return false;
    }
  }
  return true;
};

const syncFenceMembership = (nodes: Node[], fences: Fence[]): { fences: Fence[]; changed: boolean } => {
  if (fences.length === 0) return { fences, changed: false };

  let changed = false;
  const nextFences = fences.map((fence) => {
    const contained = nodes
      .filter((node) => isNodeInsideFence(node, fence))
      .map((node) => node.id);
    const uniqueContained = Array.from(new Set(contained));

    if (!haveSameMembers(uniqueContained, fence.containedNodeIds)) {
      changed = true;
      return mergeFence(fence, { containedNodeIds: uniqueContained });
    }

    return fence;
  });

  return { fences: nextFences, changed };
};

const finalizeGraphState = (
  nodes: Node[],
  edges: Edge[],
  collapsedIds: string[],
  fences: Fence[],
  previousSelectedFenceId: string | null
) => {
  const validNodeIds = new Set<string>(nodes.map((node) => node.id));
  const sanitized = sanitizeFences(fences, validNodeIds);
  const membership = syncFenceMembership(nodes, sanitized);
  const recalculated = recalcVisibility(nodes, edges, collapsedIds, membership.fences);
  const selectedFenceId =
    previousSelectedFenceId && membership.fences.some((fence) => fence.id === previousSelectedFenceId)
      ? previousSelectedFenceId
      : null;

  return {
    graph: recalculated,
    fences: membership.fences,
    selectedFenceId
  };
};

const mergeFence = (fence: Fence, updates: Partial<Fence>): Fence => {
  const metadataUpdates = (updates.metadata ?? {}) as Partial<Fence["metadata"]>;
  const updatedFence: Fence = {
    ...fence,
    ...updates,
    position: updates.position ? { ...fence.position, ...updates.position } : fence.position,
    dimensions: updates.dimensions ? { ...fence.dimensions, ...updates.dimensions } : fence.dimensions,
    style: updates.style ? { ...fence.style, ...updates.style } : fence.style,
    // ✅ Preserve font properties - use updates if provided, otherwise keep existing
    fontSize: updates.fontSize !== undefined ? updates.fontSize : fence.fontSize,
    fontWeight: updates.fontWeight !== undefined ? updates.fontWeight : fence.fontWeight,
    fontFamily: updates.fontFamily !== undefined ? updates.fontFamily : fence.fontFamily,
    fontColor: updates.fontColor !== undefined ? updates.fontColor : fence.fontColor,
    metadata: {
      ...fence.metadata,
      ...metadataUpdates,
      lastModified: new Date().toISOString(),
      tags: metadataUpdates.tags
        ? uniqueStrings(metadataUpdates.tags)
        : [...fence.metadata.tags]
    },
    containedNodeIds: updates.containedNodeIds
      ? Array.from(new Set(updates.containedNodeIds))
      : [...fence.containedNodeIds]
  };

  if (Object.prototype.hasOwnProperty.call(updates, "titleEntity")) {
    const nextTitle = updates.titleEntity;
    if (nextTitle) {
      updatedFence.titleEntity = {
        ...fence.titleEntity,
        ...nextTitle,
        position: nextTitle.position
          ? { ...(fence.titleEntity?.position ?? { x: 0, y: 0 }), ...nextTitle.position }
          : fence.titleEntity?.position ?? { x: 0, y: 0 },
        style: nextTitle.style
          ? { ...(fence.titleEntity?.style ?? {}), ...nextTitle.style }
          : fence.titleEntity?.style
      };
    } else {
      updatedFence.titleEntity = undefined;
    }
  }

  return updatedFence;
};

const createFenceFromParams = (params: FenceCreationParams): Fence => {
  const id = `fence-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
  const baseStyle = FENCE_CATEGORY_STYLES[params.category];
  const defaultDimensions = DEFAULT_FENCE_DIMENSIONS[params.shape];

  console.log('Creating fence with params:', params);
  console.log('Base style for category', params.category, ':', baseStyle);

  const newFence = {
    id,
    shape: params.shape,
    position: { ...params.position },
    dimensions: { ...defaultDimensions },
    title: params.title,
    description: params.description ?? "",
    category: params.category,
    fontSize: params.fontSize,
    fontWeight: params.fontWeight,
    fontFamily: params.fontFamily,
    fontColor: params.fontColor,
    style: {
      ...baseStyle,
      ...(params.customStyle ?? {})
    },
    metadata: {
      createdAt: new Date().toISOString(),
      lastModified: new Date().toISOString(),
      tags: []
    },
    containedNodeIds: [],
    titleEntity: undefined
  };

  console.log('Created fence:', newFence);
  return newFence;
};

const cloneGraph = (graph: OSINTGraphData): OSINTGraphData => ({
  nodes: graph.nodes.map((node) => ({
    ...node,
    data: { ...(node.data ?? {}) }
  })),
  edges: graph.edges.map((edge) => ({ ...edge })),
  fences: graph.fences.map((fence) => cloneFence(fence))
});

const normalizeGraphNode = (node: Node): Node => {
  const incoming = (node.data ?? {}) as Partial<GraphNodeData>;
  const hasTimestamp = Object.prototype.hasOwnProperty.call(incoming, "timestamp");

  const normalizedData: GraphNodeData = {
    nodeId: node.id,
    category: incoming.category ?? "event",
    title: incoming.title ?? "Untitled Node",
    summary: incoming.summary ?? "",
    timestamp: hasTimestamp ? incoming.timestamp : new Date().toISOString(),
    location: incoming.location ?? null,
    links: Array.isArray(incoming.links) ? incoming.links : [],
    images: Array.isArray(incoming.images) ? incoming.images : [],
    videos: Array.isArray(incoming.videos) ? incoming.videos : [],
    audio: Array.isArray(incoming.audio) ? incoming.audio : [],
    files: Array.isArray(incoming.files) ? incoming.files : [],
    attributes: Array.isArray(incoming.attributes) ? incoming.attributes : [],
    tags: Array.isArray(incoming.tags) ? incoming.tags : [],
    confidence: typeof incoming.confidence === "number" ? incoming.confidence : 0.5,
    portrait: incoming.portrait,
    portraitSize: incoming.portraitSize,
    organizationLogo: incoming.organizationLogo,
    panoramicPhoto: incoming.panoramicPhoto,
    forensicGallery: Array.isArray(incoming.forensicGallery)
      ? incoming.forensicGallery
      : [],
  };

  return {
    ...node,
    type: node.type ?? "eventNode",
    position: node.position ?? { x: 0, y: 0 },
    data: {
      ...incoming,
      ...normalizedData
    }
  };
};

const createNodeTemplate = (category: NodeCategory, nodeId: string): GraphNodeData => {
  const base: GraphNodeData = {
    nodeId,
    category,
    title: "Untitled Node",
    summary: "",
    timestamp: new Date().toISOString(),
    location: null,
    links: [],
    images: [],
    videos: [],
    audio: [],
    files: [],
    attributes: [],
    tags: ["new"],
    confidence: 0.5,
    portrait: undefined,
    organizationLogo: undefined,
    panoramicPhoto: undefined,
    forensicGallery: []
  };

  switch (category) {
    case "event":
      return {
        ...base,
        title: "New OSINT Event",
        summary: "Click to add event details and evidence",
        tags: ["event"],
      };
    case "person":
      return {
        ...base,
        title: "New Person of Interest",
        summary: "Track an individual involved in the investigation",
        attributes: [
          { label: "Role", value: "Unknown" },
          { label: "Affiliation", value: "Unconfirmed" }
        ],
        tags: ["person"],
        timestamp: undefined,
      };
    case "organization":
      return {
        ...base,
        title: "New Organization",
        summary: "Monitor the organization and its activities",
        attributes: [
          { label: "Type", value: "Unknown" },
          { label: "Location", value: "Unspecified" }
        ],
        tags: ["organization"],
        timestamp: undefined,
      };
    case "location":
      return {
        ...base,
        title: "New Location",
        summary: "Geographic point of interest",
        location: "Unspecified",
        tags: ["location"],
      };
    
    // Asset/Resource nodes
    case "financial_account":
      return {
        ...base,
        title: "Financial Account",
        summary: "Bank account, crypto wallet, or payment system",
        attributes: [
          { label: "Account Type", value: "Unknown" },
          { label: "Institution", value: "TBD" },
          { label: "Status", value: "Active" }
        ],
        tags: ["financial", "account"],
        timestamp: undefined,
      };
    case "digital_infrastructure":
      return {
        ...base,
        title: "Digital Infrastructure",
        summary: "Domain, IP, phone, email, or social media account",
        attributes: [
          { label: "Asset Type", value: "Unknown" },
          { label: "Platform", value: "TBD" },
          { label: "Status", value: "Active" }
        ],
        tags: ["digital", "infrastructure"],
        timestamp: undefined,
      };
    case "property":
      return {
        ...base,
        title: "Physical Property",
        summary: "Real estate, vehicle, or equipment",
        attributes: [
          { label: "Property Type", value: "Unknown" },
          { label: "Owner", value: "TBD" },
          { label: "Value", value: "Unknown" }
        ],
        tags: ["property", "asset"],
        timestamp: undefined,
      };
    case "document":
      return {
        ...base,
        title: "Document",
        summary: "File, record, contract, or evidence document",
        attributes: [
          { label: "Document Type", value: "Unknown" },
          { label: "Source", value: "TBD" },
          { label: "Classification", value: "Unclassified" }
        ],
        tags: ["document", "record"],
      };
    case "media_outlet":
      return {
        ...base,
        title: "Media Outlet", 
        summary: "Media organization, channel, or platform",
        attributes: [
          { label: "Media Type", value: "Unknown" },
          { label: "Platform", value: "TBD" },
          { label: "Authenticity", value: "Unverified" }
        ],
        tags: ["media", "artifact"],
      };
    
    // Legal/Administrative nodes
    case "case_docket":
      return {
        ...base,
        title: "Legal Case",
        summary: "Court case, investigation, or legal proceeding",
        attributes: [
          { label: "Case Type", value: "Unknown" },
          { label: "Court", value: "TBD" },
          { label: "Status", value: "Active" }
        ],
        tags: ["legal", "case"],
      };
    case "evidence_item":
      return {
        ...base,
        title: "Evidence Item",
        summary: "Forensic evidence or investigative material",
        attributes: [
          { label: "Evidence Type", value: "Unknown" },
          { label: "Chain of Custody", value: "TBD" },
          { label: "Status", value: "Active" }
        ],
        tags: ["evidence", "forensic"],
      };
    
    // Information/Narrative nodes
    case "narrative_claim":
      return {
        ...base,
        title: "Narrative/Claim",
        summary: "Talking point, meme, propaganda, or disinformation",
        attributes: [
          { label: "Claim Type", value: "Unknown" },
          { label: "Veracity", value: "Unverified" },
          { label: "Spread", value: "Limited" }
        ],
        tags: ["narrative", "claim"],
      };
    case "campaign_operation":
      return {
        ...base,
        title: "Campaign/Operation",
        summary: "Coordinated influence operation or PR campaign",
        attributes: [
          { label: "Operation Type", value: "Unknown" },
          { label: "Scope", value: "TBD" },
          { label: "Status", value: "Active" }
        ],
        tags: ["campaign", "operation"],
      };
    
    // Identity/Evidence nodes
    case "alias_identity":
      return {
        ...base,
        title: "Alias/Identity",
        summary: "Fake name, shell company, or sockpuppet account",
        attributes: [
          { label: "Identity Type", value: "Unknown" },
          { label: "Real Identity", value: "TBD" },
          { label: "Purpose", value: "Unknown" }
        ],
        tags: ["alias", "identity"],
        timestamp: undefined,
      };
    case "pattern_signature":
      return {
        ...base,
        title: "Pattern/Signature",
        summary: "Behavioral pattern or modus operandi",
        attributes: [
          { label: "Pattern Type", value: "Unknown" },
          { label: "Frequency", value: "TBD" },
          { label: "Confidence", value: "Low" }
        ],
        tags: ["pattern", "signature"],
        timestamp: undefined,
      };
    
    default:
      return base;
  }
};

const normalizeEdge = (edge: Edge): Edge => ({
  ...edge,
  id: edge.id ?? `e-${edge.source}-${edge.target}`
});

const persistGraph = (graph: OSINTGraphData, collapsed: string[]) => {
  if (typeof window === "undefined") return;
  
  try {
    // Use unified file manager instead of direct localStorage
    const unifiedStore = useUnifiedFileManager.getState();
    unifiedStore.updateGraphData(graph);
    
    console.log("📊 Graph persisted via unified file manager");
  } catch (error) {
    console.warn("Failed to persist OSINT graph", error);
  }
};

const loadPersistedGraph = (): OSINTGraphData & { collapsedNodeIds: string[] } => {
  if (typeof window === "undefined") {
    const baseGraph = cloneGraph(DEFAULT_GRAPH);
    return { ...baseGraph, collapsedNodeIds: [] };
  }
  
  try {
    // Try to load from unified file manager first
    const unifiedStore = useUnifiedFileManager.getState();
    const projectData = unifiedStore.currentProject?.data;
    if (projectData) {
      const nodes = Array.isArray(projectData.nodes)
        ? projectData.nodes.map(normalizeGraphNode)
        : cloneGraph(DEFAULT_GRAPH).nodes;
      const edges = Array.isArray(projectData.edges)
        ? projectData.edges.map(normalizeEdge)
        : cloneGraph(DEFAULT_GRAPH).edges;
  const nodeIds = new Set<string>(nodes.map((node) => node.id));
      const fences = Array.isArray(projectData.fences)
        ? sanitizeFences(projectData.fences.map((fence) => cloneFence(fence)), nodeIds)
        : [];
      
      return {
        nodes,
        edges,
        fences,
        collapsedNodeIds: []
      };
    }
    
    // Fallback to old storage for migration
    const stored = window.localStorage.getItem(STORAGE_KEY);
    if (stored) {
      const parsed = JSON.parse(stored);
      const nodes = Array.isArray(parsed.nodes)
        ? parsed.nodes.map(normalizeGraphNode)
        : cloneGraph(DEFAULT_GRAPH).nodes;
      const edges = Array.isArray(parsed.edges)
        ? parsed.edges.map(normalizeEdge)
        : cloneGraph(DEFAULT_GRAPH).edges;
  const nodeIds = new Set<string>(nodes.map((node: Node) => node.id));
      const migrated = {
        nodes,
        edges,
        fences: Array.isArray(parsed.fences)
          ? sanitizeFences(parsed.fences.map((fence: Fence) => cloneFence(fence)), nodeIds)
          : [],
        collapsedNodeIds: Array.isArray(parsed.collapsedNodeIds)
          ? parsed.collapsedNodeIds.filter((id: unknown): id is string => typeof id === "string")
          : []
      };
      
      // Migrate to unified system
      unifiedStore.updateGraphData({
        nodes: migrated.nodes,
        edges: migrated.edges,
        fences: migrated.fences
      });
      console.log("🔄 Migrated data to unified file manager");
      
      return migrated;
    }
  } catch (error) {
    console.warn("Failed to load persisted graph", error);
  }
  
  const fallbackGraph = cloneGraph(DEFAULT_GRAPH);
  return { ...fallbackGraph, collapsedNodeIds: [] };
};

const recalcVisibility = (
  nodes: Node[],
  edges: Edge[],
  collapsedIds: string[],
  fences: Fence[] = []
): OSINTGraphData => {
  const collapsed = new Set(collapsedIds);
  const adjacency = new Map<string, string[]>();
  
  edges.forEach((edge) => {
    if (!adjacency.has(edge.source)) {
      adjacency.set(edge.source, []);
    }
    adjacency.get(edge.source)!.push(edge.target);
  });

  const hidden = new Set<string>();
  const visit = (id: string) => {
    const children = adjacency.get(id) ?? [];
    children.forEach((child) => {
      if (!hidden.has(child)) {
        hidden.add(child);
        visit(child);
      }
    });
  };
  collapsed.forEach(visit);

  const nextNodes = nodes.map((node) => ({
    ...node,
    hidden: hidden.has(node.id),
    data: {
      ...(node.data ?? {}),
      collapsed: collapsed.has(node.id)
    }
  }));

  const nextEdges = edges.map((edge) => ({
    ...edge,
    hidden: hidden.has(edge.source) || hidden.has(edge.target)
  }));

  return { nodes: nextNodes, edges: nextEdges, fences };
};

// Helper functions for relationship detection and edge styling
const getRelationshipType = (sourceNode: any, targetNode: any): string => {
  if (!sourceNode || !targetNode) return 'related';
  
  const sourceData = sourceNode.data;
  const targetData = targetNode.data;
  
  // Check for shared tags
  const sharedTags = sourceData.tags?.filter((tag: string) => 
    targetData.tags?.includes(tag)
  );
  
  if (sharedTags?.length > 0) {
    return `shared: ${sharedTags[0]}`;
  }
  
  // Check for location proximity
  if (sourceData.location && targetData.location) {
    return 'co-located';
  }
  
  // Check for temporal proximity
  if (sourceData.timestamp && targetData.timestamp) {
    const timeDiff = Math.abs(
      new Date(sourceData.timestamp).getTime() - 
      new Date(targetData.timestamp).getTime()
    );
    if (timeDiff < 24 * 60 * 60 * 1000) { // 24 hours
      return 'concurrent';
    }
  }
  
  // Check for shared links/sources
  const sharedLinks = sourceData.links?.filter((link: string) => 
    targetData.links?.includes(link)
  );
  
  if (sharedLinks?.length > 0) {
    return 'same source';
  }
  
  return 'related';
};

const getEdgeColor = (relationshipType: string): string => {
  if (relationshipType.includes('shared:')) return '#60a5fa'; // blue for shared tags
  if (relationshipType === 'co-located') return '#34d399'; // green for location
  if (relationshipType === 'concurrent') return '#fbbf24'; // amber for time
  if (relationshipType === 'same source') return '#f87171'; // red for same source
  return '#94a3b8'; // default gray
};

// Map relationship types to forensic edge types
const mapRelationshipToForensicType = (relationshipType: string): string => {
  if (relationshipType.includes('shared:')) return 'info';
  if (relationshipType === 'co-located') return 'communication';
  if (relationshipType === 'concurrent') return 'info';
  if (relationshipType === 'same source') return 'influence';
  if (relationshipType.includes('financial') || relationshipType.includes('money')) return 'money';
  if (relationshipType.includes('legal') || relationshipType.includes('court')) return 'legal';
  if (relationshipType.includes('harassment') || relationshipType.includes('threat')) return 'harassment';
  if (relationshipType.includes('defamation') || relationshipType.includes('reputation')) return 'defamation';
  return 'info'; // default
};

// Determine relationship strength
const getRelationshipStrength = (sourceNode: any, targetNode: any): string => {
  if (!sourceNode?.data || !targetNode?.data) return 'weak';
  
  const sourceData = sourceNode.data;
  const targetData = targetNode.data;
  
  // Strong: Multiple connections, recent timestamps, specific locations
  let strongFactors = 0;
  
  if (sourceData.tags?.length > 0 && targetData.tags?.length > 0) {
    const sharedTags = sourceData.tags.filter((tag: string) => targetData.tags.includes(tag));
    if (sharedTags.length > 2) strongFactors++;
  }
  
  if (sourceData.location && targetData.location && sourceData.location === targetData.location) {
    strongFactors++;
  }
  
  if (sourceData.links?.length > 0 && targetData.links?.length > 0) {
    const sharedLinks = sourceData.links.filter((link: string) => targetData.links.includes(link));
    if (sharedLinks.length > 0) strongFactors++;
  }
  
  if (strongFactors >= 2) return 'strong';
  if (strongFactors === 1) return 'medium';
  return 'weak';
};

// Check if relationship is bidirectional
const isBidirectionalRelationship = (relationshipType: string): boolean => {
  return relationshipType === 'co-located' || 
         relationshipType.includes('shared:') || 
         relationshipType === 'concurrent';
};

// Get edge color from forensic type
const getEdgeColorFromType = (type: string): string => {
  switch (type) {
    case 'money': return '#00ffcc';
    case 'defamation': return '#ff0055';
    case 'harassment': return '#ffb700';
    case 'info': return '#00ccff';
    case 'legal': return '#a855f7';
    case 'influence': return '#ff6b35';
    case 'communication': return '#7dd3fc';
    case 'evidence': return '#fbbf24';
    case 'confirmed': return '#10b981';
    case 'speculation': return '#8b5cf6';
    case 'threat': return '#ef4444';
    default: return '#00ccff';
  }
};

// Get stroke width from strength
const getStrokeWidthFromStrength = (strength: string): number => {
  switch (strength) {
    case 'weak': return 1;
    case 'medium': return 2;
    case 'strong': return 3;
    default: return 2;
  }
};

const persistedGraph = loadPersistedGraph();
const initialGraph = recalcVisibility(
  persistedGraph.nodes,
  persistedGraph.edges,
  persistedGraph.collapsedNodeIds,
  persistedGraph.fences
);

const useOSINTGraphStore = create<OSINTGraphStore>((set, get) => ({
  ...initialGraph,
  collapsedNodeIds: persistedGraph.collapsedNodeIds,
  selectedEventId: null,
  selectedFenceId: null,
  currentLayout: "FREE" as LayoutMode,
  
  setNodes: (updater) => {
    set((state) => {
      const nextNodes = typeof updater === "function"
        ? (updater as (nodes: Node[]) => Node[])(state.nodes)
        : updater;
      const normalized = nextNodes.map(normalizeGraphNode);
      const filteredCollapsed = state.collapsedNodeIds.filter((id) =>
        normalized.some((node) => node.id === id)
      );
      const finalized = finalizeGraphState(
        normalized,
        state.edges,
        filteredCollapsed,
        state.fences,
        state.selectedFenceId
      );
      persistGraph(finalized.graph, filteredCollapsed);
      return {
        nodes: finalized.graph.nodes,
        edges: finalized.graph.edges,
        fences: finalized.fences,
        collapsedNodeIds: filteredCollapsed,
        selectedFenceId: finalized.selectedFenceId
      };
    });
  },
  
  setEdges: (updater) => {
    set((state) => {
      const nextEdges = typeof updater === "function"
        ? (updater as (edges: Edge[]) => Edge[])(state.edges)
        : updater;
      const normalized = nextEdges.map(normalizeEdge);
      const finalized = finalizeGraphState(
        state.nodes,
        normalized,
        state.collapsedNodeIds,
        state.fences,
        state.selectedFenceId
      );
      persistGraph(finalized.graph, state.collapsedNodeIds);
      return {
        nodes: finalized.graph.nodes,
        edges: finalized.graph.edges,
        fences: finalized.fences,
        collapsedNodeIds: state.collapsedNodeIds,
        selectedFenceId: finalized.selectedFenceId
      };
    });
  },
  
  updateGraph: (graph) => {
    const normalizedNodes = graph.nodes.map(normalizeGraphNode);
    const normalizedEdges = graph.edges.map(normalizeEdge);
    const activeCollapsed = get().collapsedNodeIds.filter((id) =>
      normalizedNodes.some((node) => node.id === id)
    );
    const incomingFences = Array.isArray(graph.fences) ? graph.fences : get().fences;
    const finalized = finalizeGraphState(
      normalizedNodes,
      normalizedEdges,
      activeCollapsed,
      incomingFences,
      get().selectedFenceId
    );
    persistGraph(finalized.graph, activeCollapsed);
    set({
      nodes: finalized.graph.nodes,
      edges: finalized.graph.edges,
      fences: finalized.fences,
      collapsedNodeIds: activeCollapsed,
      selectedFenceId: finalized.selectedFenceId
    });
  },
  
  addNode: (category, parentId, position) => {
    console.log("addNode called with category, parentId, and position:", category, parentId, position);
    const id = `${category}-${Math.random().toString(36).slice(2, 9)}`;
    console.log("Generated new node ID:", id);
    set((state) => {
      console.log("Current state nodes before adding:", state.nodes.length);
      const parent = parentId ? state.nodes.find((node) => node.id === parentId) : undefined;
      
      // Use provided position, or calculate based on parent, or use default
      const nodePosition = position 
        ? position
        : parent
          ? {
              x: parent.position.x + 200 * (Math.random() - 0.5),
              y: parent.position.y + 160 * (Math.random() - 0.5)
            }
          : { 
              x: 200 + (Math.random() - 0.5) * 400, 
              y: 100 + (Math.random() - 0.5) * 300 
            };
      
      const newNodeData = createNodeTemplate(category, id);
      const newNode = {
        id,
        type: "eventNode",
        position: nodePosition,
        data: newNodeData
      };
      
      const nextNodes = [...state.nodes, newNode];
      console.log("Adding new node:", newNode);
      console.log("Next nodes array:", nextNodes.length, nextNodes);
      
      const nextEdges = parent
        ? [
            ...state.edges,
            {
              id: `e-${parent.id}-${id}`,
              source: parent.id,
              target: id
            }
          ]
        : state.edges;
      const normalizedNodes = nextNodes.map(normalizeGraphNode);
      const normalizedEdges = nextEdges.map(normalizeEdge);
      const finalized = finalizeGraphState(
        normalizedNodes,
        normalizedEdges,
        state.collapsedNodeIds,
        state.fences,
        state.selectedFenceId
      );
      persistGraph(finalized.graph, state.collapsedNodeIds);
  console.log("Recalculated nodes:", finalized.graph.nodes.length);
  console.log("Final recalculated nodes:", finalized.graph.nodes);
      return {
        nodes: finalized.graph.nodes,
        edges: finalized.graph.edges,
        fences: finalized.fences,
        selectedFenceId: finalized.selectedFenceId
      };
    });
  },

  deleteNode: (nodeId) => {
    set((state) => {
      // Remove the node from nodes array
      const nextNodes = state.nodes.filter((node) => node.id !== nodeId);
      
      // Remove all edges connected to this node
      const nextEdges = state.edges.filter(
        (edge) => edge.source !== nodeId && edge.target !== nodeId
      );
      
      // Remove from collapsed nodes if present
      const nextCollapsedNodeIds = state.collapsedNodeIds.filter((id) => id !== nodeId);
      
      // Clear selection if the deleted node was selected
      const nextSelectedEventId = state.selectedEventId === nodeId ? null : state.selectedEventId;
      const normalizedNodes = nextNodes.map(normalizeGraphNode);
      const normalizedEdges = nextEdges.map(normalizeEdge);
      const finalized = finalizeGraphState(
        normalizedNodes,
        normalizedEdges,
        nextCollapsedNodeIds,
        state.fences,
        state.selectedFenceId
      );
      persistGraph(finalized.graph, nextCollapsedNodeIds);
      
      return {
        nodes: finalized.graph.nodes,
        edges: finalized.graph.edges,
        fences: finalized.fences,
        collapsedNodeIds: nextCollapsedNodeIds,
        selectedEventId: nextSelectedEventId,
        selectedFenceId: finalized.selectedFenceId
      };
    });
  },

  deleteEdge: (edgeId) => {
    set((state) => {
      // Remove the edge from edges array
      const nextEdges = state.edges.filter((edge) => edge.id !== edgeId);
      
      const normalizedNodes = state.nodes.map(normalizeGraphNode);
      const normalizedEdges = nextEdges.map(normalizeEdge);
      const finalized = finalizeGraphState(
        normalizedNodes,
        normalizedEdges,
        state.collapsedNodeIds,
        state.fences,
        state.selectedFenceId
      );
      persistGraph(finalized.graph, state.collapsedNodeIds);
      
      return {
        edges: finalized.graph.edges,
      };
    });
  },

  addEventNode: (parentId) => get().addNode("event", parentId),
  
  addSampleEventNode: (parentId) => {
    console.log("addSampleEventNode called with parentId:", parentId);
    const id = `event-${Math.random().toString(36).slice(2, 9)}`;
    console.log("Generated new sample event ID:", id);
    set((state) => {
      console.log("Current state nodes before adding sample:", state.nodes.length);
      const parent = parentId ? state.nodes.find((node) => node.id === parentId) : undefined;
      const position = parent
        ? {
            x: parent.position.x + 200 * (Math.random() - 0.5),
            y: parent.position.y + 160 * (Math.random() - 0.5)
          }
        : { 
            x: 200 + (Math.random() - 0.5) * 400, 
            y: 100 + (Math.random() - 0.5) * 300 
          };
      
      const newNode = {
        id,
        type: "eventNode",
        position,
        data: {
          category: "event",
          title: "Sample OSINT Investigation",
          summary: "This is a sample event showing how to structure OSINT investigations. Contains example data for demonstration purposes.",
          timestamp: new Date().toISOString(),
          location: "Example Location, City, Country",
          links: [
            "https://example.com/source1",
            "https://example.com/verification",
            "https://osintframework.com"
          ],
          images: [],
          videos: [],
          audio: [],
          files: [],
          attributes: [],
          tags: ["sample", "demo", "osint", "investigation"],
          confidence: 0.75,
          nodeId: id
        }
      };
      
      const nextNodes = [...state.nodes, newNode];
      console.log("Adding new sample node:", newNode);
      console.log("Next nodes array:", nextNodes.length, nextNodes);
      
      const nextEdges = parent
        ? [
            ...state.edges,
            {
              id: `e-${parent.id}-${id}`,
              source: parent.id,
              target: id
            }
          ]
        : state.edges;
      const normalizedNodes = nextNodes.map(normalizeGraphNode);
      const normalizedEdges = nextEdges.map(normalizeEdge);
      const finalized = finalizeGraphState(
        normalizedNodes,
        normalizedEdges,
        state.collapsedNodeIds,
        state.fences,
        state.selectedFenceId
      );
      persistGraph(finalized.graph, state.collapsedNodeIds);
      console.log("Recalculated sample nodes:", finalized.graph.nodes.length);
      console.log("Final recalculated sample nodes:", finalized.graph.nodes);
      return {
        nodes: finalized.graph.nodes,
        edges: finalized.graph.edges,
        fences: finalized.fences,
        collapsedNodeIds: state.collapsedNodeIds,
        selectedFenceId: finalized.selectedFenceId
      };
    });
  },
  
  addEdgeFromConnection: (connection) => {
    const { source, target, sourceHandle, targetHandle } = connection;
    if (!source || !target) return;
    
    set((state) => {
      const normalizedSourceHandle = sourceHandle ?? null;
      const normalizedTargetHandle = targetHandle ?? null;

      const exists = state.edges.some(
        (edge) =>
          edge.source === source &&
          edge.target === target &&
          (edge.sourceHandle ?? null) === normalizedSourceHandle &&
          (edge.targetHandle ?? null) === normalizedTargetHandle
      );
      if (exists) return state;
      
      // Determine relationship type based on node context
      const sourceNode = state.nodes.find(n => n.id === source);
      const targetNode = state.nodes.find(n => n.id === target);
      const relationshipType = getRelationshipType(sourceNode, targetNode);
      
      const nextEdges = [
        ...state.edges,
        {
          id: `e-${source}-${normalizedSourceHandle ?? 'default'}-${target}-${normalizedTargetHandle ?? 'default'}-${Date.now()}`,
          source,
          target,
          sourceHandle: normalizedSourceHandle ?? undefined,
          targetHandle: normalizedTargetHandle ?? undefined,
          type: 'forensic',
          animated: false, // Animation handled by custom component
          style: { 
            stroke: getEdgeColor(relationshipType),
            strokeWidth: 2
          },
          label: relationshipType,
          labelStyle: { 
            fill: '#94a3b8', 
            fontSize: 12,
            fontWeight: 600
          },
          labelBgStyle: { 
            fill: 'rgba(15, 23, 42, 0.9)', 
            fillOpacity: 0.9 
          },
          data: {
            relationshipType,
            type: mapRelationshipToForensicType(relationshipType),
            strength: getRelationshipStrength(sourceNode, targetNode),
            bidirectional: isBidirectionalRelationship(relationshipType),
            timestamp: new Date().toISOString()
          }
        }
      ];
      
  const recalculated = recalcVisibility(state.nodes, nextEdges, state.collapsedNodeIds, state.fences);
      persistGraph(recalculated, state.collapsedNodeIds);
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges
      };
    });
  },
  
  updateEdge: (edgeId, updates) => {
    set((state) => {
      const updatedEdges = state.edges.map(edge => {
        if (edge.id === edgeId) {
          // Force complete re-render by creating entirely new edge object
          const updatedEdge = {
            ...edge,
            ...updates,
            id: edge.id, // Keep same ID
            data: {
              ...edge.data,
              ...updates.data
            },
            // Force React Flow to treat this as a new edge
            key: `${edge.id}-${Date.now()}`,
            style: {
              ...edge.style,
              ...updates.style,
              // Add timestamp to force visual update
              stroke: getEdgeColorFromType(updates.data?.type || edge.data?.type || 'info'),
              strokeWidth: getStrokeWidthFromStrength(updates.data?.strength || edge.data?.strength || 'medium')
            }
          };
          return updatedEdge;
        }
        return edge;
      });
      
  const recalculated = recalcVisibility(state.nodes, updatedEdges, state.collapsedNodeIds, state.fences);
      persistGraph(recalculated, state.collapsedNodeIds);
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges
      };
    });
  },
  
  resetGraph: () => {
    const graph = cloneGraph(DEFAULT_GRAPH);
    const recalculated = recalcVisibility(graph.nodes, graph.edges, [], graph.fences);
    persistGraph(recalculated, []);
    set({
      nodes: recalculated.nodes,
      edges: recalculated.edges,
      fences: graph.fences,
      collapsedNodeIds: [],
      selectedEventId: null,
      selectedFenceId: null
    });
  },
  
  toggleCollapse: (nodeId) => {
    set((state) => {
      const nextCollapsed = state.collapsedNodeIds.includes(nodeId)
        ? state.collapsedNodeIds.filter((id) => id !== nodeId)
        : [...state.collapsedNodeIds, nodeId];
      
      const recalculated = recalcVisibility(state.nodes, state.edges, nextCollapsed, state.fences);
      persistGraph(recalculated, nextCollapsed);
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges,
        collapsedNodeIds: nextCollapsed
      };
    });
  },
  
  selectEvent: (eventId) => {
    set({ selectedEventId: eventId });
  },
  
  updateNode: (nodeId, data) => {
    set((state) => {
      const nextNodes = state.nodes.map((node) => {
        if (node.id === nodeId) {
          return {
            ...node,
            data: {
              ...node.data,
              ...data,
              nodeId
            }
          };
        }
        return node;
      });
      
      const recalculated = recalcVisibility(nextNodes, state.edges, state.collapsedNodeIds, state.fences);
      persistGraph(recalculated, state.collapsedNodeIds);
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges
      };
    });
  },

  updateEventNode: (nodeId, data) => get().updateNode(nodeId, data),

  applyLayoutMode: (mode: LayoutMode, centerNode?: string) => {
    set((state) => {
      const config: LayoutConfig = {
        mode,
        centerNode,
        spacing: 300,
        layers: 3
      };
      
      const layoutNodes = applyLayout(state.nodes, state.edges, config);
  const recalculated = recalcVisibility(layoutNodes, state.edges, state.collapsedNodeIds, state.fences);
      persistGraph(recalculated, state.collapsedNodeIds);
      
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges,
        currentLayout: mode
      };
    });
  },

  setFences: (updater) => {
    set((state) => {
      const nextFences = typeof updater === "function"
        ? (updater as (fences: Fence[]) => Fence[])(state.fences)
        : updater;
      const validNodeIds = new Set<string>(state.nodes.map((node) => node.id));
      const sanitized = sanitizeFences(nextFences, validNodeIds);
      const recalculated = recalcVisibility(state.nodes, state.edges, state.collapsedNodeIds, sanitized);
      persistGraph(recalculated, state.collapsedNodeIds);
      const selectedFenceId = state.selectedFenceId && sanitized.some((fence) => fence.id === state.selectedFenceId)
        ? state.selectedFenceId
        : null;
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges,
        fences: sanitized,
        selectedFenceId
      };
    });
  },

  addFence: (params) => {
    const newFence = createFenceFromParams(params);
    set((state) => {
      const nextFences = [...state.fences, newFence];
      const validNodeIds = new Set<string>(state.nodes.map((node) => node.id));
      const sanitized = sanitizeFences(nextFences, validNodeIds);
      const recalculated = recalcVisibility(state.nodes, state.edges, state.collapsedNodeIds, sanitized);
      persistGraph(recalculated, state.collapsedNodeIds);
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges,
        fences: sanitized,
        selectedFenceId: newFence.id
      };
    });
  },

  updateFence: (fenceId, updates) => {
    set((state) => {
      const nextFences = state.fences.map((fence) =>
        fence.id === fenceId ? mergeFence(fence, updates) : fence
      );
      const validNodeIds = new Set<string>(state.nodes.map((node) => node.id));
      const sanitized = sanitizeFences(nextFences, validNodeIds);
      const recalculated = recalcVisibility(state.nodes, state.edges, state.collapsedNodeIds, sanitized);
      persistGraph(recalculated, state.collapsedNodeIds);
      const selectedFenceId = state.selectedFenceId && sanitized.some((fence) => fence.id === state.selectedFenceId)
        ? state.selectedFenceId
        : null;
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges,
        fences: sanitized,
        selectedFenceId
      };
    });
  },

  deleteFence: (fenceId) => {
    set((state) => {
      const nextFences = state.fences.filter((fence) => fence.id !== fenceId);
      const recalculated = recalcVisibility(state.nodes, state.edges, state.collapsedNodeIds, nextFences);
      persistGraph(recalculated, state.collapsedNodeIds);
      const selectedFenceId = state.selectedFenceId === fenceId ? null : state.selectedFenceId;
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges,
        fences: nextFences,
        selectedFenceId
      };
    });
  },

  selectFence: (fenceId) => {
    set((state) => {
      if (fenceId && !state.fences.some((fence) => fence.id === fenceId)) {
        return { selectedFenceId: null };
      }
      return { selectedFenceId: fenceId };
    });
  },

  addNodesToFence: (fenceId, nodeIds) => {
    set((state) => {
      const validNodeIds = new Set<string>(state.nodes.map((node) => node.id));
      const filteredIds = nodeIds.filter((id) => validNodeIds.has(id));
      if (filteredIds.length === 0) {
        return state;
      }

      let changed = false;
      const nextFences = state.fences.map((fence) => {
        if (fence.id !== fenceId) return fence;
        const mergedIds = Array.from(new Set([...fence.containedNodeIds, ...filteredIds]));
        if (mergedIds.length === fence.containedNodeIds.length) {
          return fence;
        }
        changed = true;
        return mergeFence(fence, { containedNodeIds: mergedIds });
      });

      if (!changed) {
        return state;
      }

      const sanitized = sanitizeFences(nextFences, validNodeIds);
      const recalculated = recalcVisibility(state.nodes, state.edges, state.collapsedNodeIds, sanitized);
      persistGraph(recalculated, state.collapsedNodeIds);
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges,
        fences: sanitized
      };
    });
  },

  removeNodeFromFence: (fenceId, nodeId) => {
    set((state) => {
      let changed = false;
      const nextFences = state.fences.map((fence) => {
        if (fence.id !== fenceId) return fence;
        if (!fence.containedNodeIds.includes(nodeId)) return fence;
        changed = true;
        const remaining = fence.containedNodeIds.filter((id) => id !== nodeId);
        return mergeFence(fence, { containedNodeIds: remaining });
      });

      if (!changed) {
        return state;
      }

      const sanitized = sanitizeFences(nextFences, new Set<string>(state.nodes.map((node) => node.id)));
      const recalculated = recalcVisibility(state.nodes, state.edges, state.collapsedNodeIds, sanitized);
      persistGraph(recalculated, state.collapsedNodeIds);
      return {
        nodes: recalculated.nodes,
        edges: recalculated.edges,
        fences: sanitized
      };
    });
  }
}));

export { useOSINTGraphStore };
