import React, { useCallback, useMemo } from "react";
import ReactFlow, {
  Controls,
  Background,
  BackgroundVariant,
  Node,
  Edge,
  useNodesState,
  useEdgesState,
  Connection,
  ConnectionMode,
  ConnectionLineType,
  useViewport,
  useReactFlow,
  SelectionMode,
} from "reactflow";
import "reactflow/dist/style.css";
import { AnimatePresence } from "framer-motion";
import { useOSINTGraphStore } from "../hooks/useGraphStore";
import { useTheme } from "../hooks/useTheme";
import NodeCard from "./NodeCard";
// import ExportToolbar from "./ExportToolbar"; // Removed - keeping UI simple
// import SaveToolbar from "./SaveToolbar"; // Removed - functionality moved to GraphToolbar
import SearchBar from "./SearchBar";
import ThemeToggle from "./ThemeToggle";
import TimelineButton from "./TimelineButton";
import TimelinePanel from "./TimelinePanel";
import MotionCanvasButton from "./MotionCanvasButton";
import MotionCanvasPanel from "./MotionCanvasPanel";
import StringEdge from "./StringEdge";
import AnimatedStringEdge from "./AnimatedStringEdge";
import CRTStringEdge from "./CRTStringEdge";
import ForensicEdge from "./ForensicEdge";
import EdgeContextMenu from "./EdgeContextMenu";
// import ProjectFileManager from "./ProjectFileManager"; // Temporarily disabled - using console commands
// import QuickSaveLoadButtons from "./QuickSaveLoadButtons"; // Moved to GraphToolbar
import FenceComponent from "./FenceComponent";
import FenceNode from "./FenceNode";
import FenceInspector from './FenceInspector';
import FenceCreationPanel from './FenceCreationPanel';
import EditFenceModal, { FenceData } from './EditFenceModal';
import { CoalitionHoverCard } from './CoalitionHoverCard';
import GraphToolbar from './GraphToolbar';
import { FenceCreationParams, Fence } from "../types/fences";
import { Coalition } from "../types/coalition";
import { LayoutMode } from "../utils/layoutAlgorithms";
import { applyAutoLayout, applyOSINTLayout } from "../utils/graphLayout";
import { snapPosition } from "../utils/snapToGrid";
import { ENABLE_NODE_SNAP, ENABLE_FENCE_SNAP } from "../config/editorSettings";
import "../utils/forensicTestScenario"; // Load test utilities
import { NodeCategory } from "../types/nodes";

// Node type configuration for context menu
const NODE_TYPES_MENU = [
  { category: "person" as NodeCategory, label: "🧑 Person", group: "Core Entities" },
  { category: "organization" as NodeCategory, label: "🏢 Organization", group: "Core Entities" },
  { category: "event" as NodeCategory, label: "📅 Event", group: "Core Entities" },
  { category: "location" as NodeCategory, label: "📍 Location", group: "Core Entities" },
  { category: "financial_account" as NodeCategory, label: "💰 Financial Account", group: "Assets & Infrastructure" },
  { category: "digital_infrastructure" as NodeCategory, label: "🖥️ Digital Infrastructure", group: "Assets & Infrastructure" },
  { category: "property" as NodeCategory, label: "🏠 Property", group: "Assets & Infrastructure" },
  { category: "document" as NodeCategory, label: "📄 Document", group: "Assets & Infrastructure" },
  { category: "evidence_item" as NodeCategory, label: "🔍 Evidence Item", group: "Evidence & Legal" },
  { category: "case_docket" as NodeCategory, label: "⚖️ Case/Docket", group: "Evidence & Legal" },
  { category: "narrative_claim" as NodeCategory, label: "💬 Narrative/Claim", group: "Information & Narrative" },
  { category: "media_outlet" as NodeCategory, label: "📺 Media Outlet", group: "Information & Narrative" },
  { category: "campaign_operation" as NodeCategory, label: "🎯 Campaign/Operation", group: "Information & Narrative" },
  { category: "alias_identity" as NodeCategory, label: "🎭 Alias/Identity", group: "Identity & Patterns" },
  { category: "pattern_signature" as NodeCategory, label: "🔄 Pattern/MO", group: "Identity & Patterns" },
  { category: "relationship_cluster" as NodeCategory, label: "🕸️ Relationship Cluster", group: "Identity & Patterns" },
];

// Top Navigation Bar
const TopNavigation = ({ 
  onTimelineOpen, 
  onMotionCanvasOpen, 
  onFileManagerOpen,
  onFenceCreate
}: { 
  onTimelineOpen: () => void; 
  onMotionCanvasOpen: () => void; 
  onFileManagerOpen: () => void;
  onFenceCreate: () => void;
}) => {
  const { nodes, edges, setNodes } = useOSINTGraphStore();
  const { theme } = useTheme();

  const handleAutoLayout = () => {
    const layouted = applyAutoLayout({ nodes, edges });
    setNodes(layouted.nodes);
  };

  const handleOSINTLayout = () => {
    const layouted = applyOSINTLayout({ nodes, edges });
    setNodes(layouted.nodes);
  };

  const panelClasses = useMemo(
    () =>
      theme === "dark"
        ? "backdrop-blur-sm rounded-lg p-2 border bg-slate-800/80 border-slate-600/60"
        : "backdrop-blur-sm rounded-lg p-2 border bg-white/80 border-slate-300/60",
    [theme]
  );

  return null;
};

interface GraphCanvasProps {
  onNodeDoubleClick?: (nodeId: string) => void;
  onEditNode?: (nodeId: string) => void;
  onOpenDossier?: (nodeId: string) => void;
}

const GraphCanvas: React.FC<GraphCanvasProps> = ({ onNodeDoubleClick, onEditNode, onOpenDossier }) => {
  const reactFlowWrapperRef = React.useRef<HTMLDivElement>(null);
  const [isTimelineOpen, setIsTimelineOpen] = React.useState(false);
  const [isMotionCanvasOpen, setIsMotionCanvasOpen] = React.useState(false);
  const [isFileManagerOpen, setIsFileManagerOpen] = React.useState(false);
  
  // 🎨 CONNECTION ANIMATION STYLES - Toggle for testing fancy edge animations
  // Future animation ideas:
  // - 'default': Clean, professional lines
  // - 'animated': Flowing data particles along edges
  // - 'pulse': Pulsing glow effect for active connections
  // - 'glow': Neon-style glowing edges with bloom effect
  // - 'forensic': Evidence chain visualization with markers
  // - 'intel': Classified intel style with dashed lines
  // - 'timeline': Temporal flow indicators with arrows
  const [connectionAnimationStyle, setConnectionAnimationStyle] = React.useState<'default' | 'animated' | 'pulse' | 'glow'>('default');
  
  const [contextMenu, setContextMenu] = React.useState<{
    show: boolean;
    x: number;
    y: number;
    nodeId: string | null;
  }>({ show: false, x: 0, y: 0, nodeId: null });
  const [edgeContextMenu, setEdgeContextMenu] = React.useState<{
    show: boolean;
    x: number;
    y: number;
    edgeId: string | null;
  }>({ show: false, x: 0, y: 0, edgeId: null });
  const [paneContextMenu, setPaneContextMenu] = React.useState<{
    show: boolean;
    x: number;
    y: number;
    graphPosition: { x: number; y: number } | null;
  }>({ show: false, x: 0, y: 0, graphPosition: null });
  const [showNodeTypeSubmenu, setShowNodeTypeSubmenu] = React.useState(false);
  const [isFencePanelOpen, setIsFencePanelOpen] = React.useState(false);
  const [fenceCreationPosition, setFenceCreationPosition] = React.useState<{ x: number; y: number } | null>(null);
  const [editingFenceId, setEditingFenceId] = React.useState<string | null>(null);
  const [inspectedFence, setInspectedFence] = React.useState<string | null>(null);
  const [editFenceModalOpen, setEditFenceModalOpen] = React.useState(false);
  const [editingFenceData, setEditingFenceData] = React.useState<{ id: string; data: FenceData } | null>(null);
  
  // 🔥 PERSISTENT SELECTION STATE - Professional multi-select system
  const [selectedElements, setSelectedElements] = React.useState<{
    nodes: string[];
    edges: string[];
  }>({ nodes: [], edges: [] });
  
  // 🔧 TOOLBAR STATE - Professional navigation modes
  const [activeTool, setActiveTool] = React.useState<'move' | 'select' | 'connect'>(() => {
    // Load from localStorage for persistence
    const saved = localStorage.getItem('mf_tool');
    return (saved as 'move' | 'select' | 'connect') || 'select';
  });
  
  // Intel HoverCard state
  const [hoveredCoalition, setHoveredCoalition] = React.useState<Coalition | null>(null);
  const [pinnedCoalition, setPinnedCoalition] = React.useState<Coalition | null>(null);
  const [hoverPosition, setHoverPosition] = React.useState<{ x: number; y: number } | null>(null);
  const hoverTimeoutRef = React.useRef<number | null>(null);
  
  // Debug: Log coalition state changes
  React.useEffect(() => {
    if (hoveredCoalition) {
      console.log("🎯 Hovered Coalition State:", hoveredCoalition.name);
    }
    if (pinnedCoalition) {
      console.log("📌 Pinned Coalition State:", pinnedCoalition.name);
    }
  }, [hoveredCoalition, pinnedCoalition]);
  
  // 🔧 TOOLBAR - Save tool state to localStorage
  React.useEffect(() => {
    localStorage.setItem('mf_tool', activeTool);
    console.log(`🔧 Tool switched to: ${activeTool}`);
  }, [activeTool]);
  
  // 🎹 KEYBOARD SHORTCUTS - Professional toolbar hotkeys
  React.useEffect(() => {
    const handleToolbarShortcuts = (event: KeyboardEvent) => {
      // Ignore if typing in input fields
      if (event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement) {
        return;
      }

      switch(event.key.toLowerCase()) {
        case 'v':
          // V = Select/Marquee tool
          event.preventDefault();
          setActiveTool('select');
          console.log('🎯 Switched to SELECT mode');
          break;
          
        case 'h':
          // H = Hand/Move tool
          event.preventDefault();
          setActiveTool('move');
          console.log('✋ Switched to MOVE mode');
          break;
          
        case 'c':
          // C = Connect/Link tool (only if not Ctrl+C)
          if (!event.ctrlKey && !event.metaKey) {
            event.preventDefault();
            setActiveTool('connect');
            console.log('🔗 Switched to CONNECT mode');
          }
          break;
      }
    };

    window.addEventListener('keydown', handleToolbarShortcuts);
    return () => window.removeEventListener('keydown', handleToolbarShortcuts);
  }, []);
  
  // Enhanced OSINT Event Node Component with access to callbacks
  const OSINTEventNode = React.useCallback(({ data, selected, id }: any) => {
    const { selectEvent, updateEventNode } = useOSINTGraphStore();

    console.log("OSINTEventNode props:", { data, selected, id });

    return (
      <NodeCard
        data={data}
        isSelected={selected}
        id={id}
        onInspect={(nodeId: string) => {
          console.log("Inspecting node:", nodeId);
          try {
            selectEvent(nodeId);
          } catch (error) {
            console.error("Error selecting event:", error);
          }
        }}
        onDossier={(nodeId: string) => {
          console.log("Opening dossier for node:", nodeId);
          try {
            if (onOpenDossier) {
              onOpenDossier(nodeId);
            }
          } catch (error) {
            console.error("Error opening dossier:", error);
          }
        }}
        onUpdate={(nodeId: string, updates: any) => {
          console.log("Updating node:", nodeId, updates);
          try {
            updateEventNode(nodeId, updates);
          } catch (error) {
            console.error("Error updating node:", error);
          }
        }}
      />
    );
  }, [onOpenDossier]);

  // Node type definitions
  const nodeTypes = React.useMemo(() => ({
    osintEvent: OSINTEventNode,
    eventNode: OSINTEventNode,
    fence: FenceNode, // ✅ Fence node type
  }), [OSINTEventNode]);

  // Edge type definitions for string physics
  // 🎨 TO IMPLEMENT ANIMATION STYLES:
  // 1. Create new edge component files (e.g., PulseEdge.tsx, GlowEdge.tsx)
  // 2. Add them to edgeTypes below
  // 3. In handleConnect or edge creation, set edge.type based on connectionAnimationStyle state
  // 4. Example: edge.type = connectionAnimationStyle === 'pulse' ? 'pulse' : 'string'
  const edgeTypes = React.useMemo(() => ({
    string: StringEdge,
    animatedString: AnimatedStringEdge,
    crtString: CRTStringEdge,
    forensic: ForensicEdge,
    // Future: Add more edge types here based on connectionAnimationStyle
    // pulse: PulseEdge,
    // glow: GlowEdge,
    // intel: IntelEdge,
  }), []);
  
  const { theme } = useTheme();
  const reactFlowInstance = useReactFlow();
  const { x: viewportX, y: viewportY, zoom } = useViewport();
  
  const {
    nodes: storeNodes,
    edges: storeEdges,
    selectedEventId,
    fences,
    selectedFenceId,
    addEdgeFromConnection,
    selectEvent,
    setNodes: updateStoreNodes,
    setEdges: updateStoreEdges,
    addNode,
    addEventNode,
    addSampleEventNode,
    applyLayoutMode,
    currentLayout,
    deleteNode: deleteNodeFromStore,
    deleteEdge: deleteEdgeFromStore,
    addFence,
    updateFence,
    deleteFence,
    selectFence,
  } = useOSINTGraphStore();

  const toGraphCoordinates = React.useCallback(
    (clientPosition: { x: number; y: number }) => {
      const bounds = reactFlowWrapperRef.current?.getBoundingClientRect();
      const relative = bounds
        ? { x: clientPosition.x - bounds.left, y: clientPosition.y - bounds.top }
        : clientPosition;
      return reactFlowInstance.project(relative);
    },
    [reactFlowInstance]
  );

  const closePaneContextMenu = React.useCallback(() => {
    setPaneContextMenu({ show: false, x: 0, y: 0, graphPosition: null });
    setShowNodeTypeSubmenu(false);
  }, []);

  const handleCreateNodeAt = React.useCallback((category: NodeCategory) => {
    if (paneContextMenu.graphPosition) {
      addNode(category, undefined, paneContextMenu.graphPosition);
    }
    closePaneContextMenu();
  }, [addNode, closePaneContextMenu, paneContextMenu.graphPosition]);

  const openFencePanelAt = React.useCallback((position: { x: number; y: number }) => {
    setFenceCreationPosition(position);
    setIsFencePanelOpen(true);
  }, []);

  const handleFenceCreationSubmit = React.useCallback(
    (params: FenceCreationParams) => {
      console.log('🎨 GraphCanvas handleFenceCreationSubmit params:', {
        fontSize: params.fontSize,
        fontWeight: params.fontWeight,
        fontFamily: params.fontFamily,
        fullParams: params
      });
      addFence(params);
      setIsFencePanelOpen(false);
    },
    [addFence]
  );

  const handleFencePanelClose = React.useCallback(() => {
    setIsFencePanelOpen(false);
  }, []);

  const handleFenceCreateButton = React.useCallback(() => {
    const bounds = reactFlowWrapperRef.current?.getBoundingClientRect();
    const centerClient = bounds
      ? { x: bounds.left + bounds.width / 2, y: bounds.top + bounds.height / 2 }
      : { x: window.innerWidth / 2, y: window.innerHeight / 2 };
    const graphPosition = toGraphCoordinates(centerClient);
    closePaneContextMenu();
    openFencePanelAt(graphPosition);
  }, [closePaneContextMenu, openFencePanelAt, toGraphCoordinates]);

  const handlePaneContextMenu = React.useCallback(
    (event: React.MouseEvent) => {
      event.preventDefault();
      const graphPosition = toGraphCoordinates({ x: event.clientX, y: event.clientY });
      setContextMenu({ show: false, x: 0, y: 0, nodeId: null });
      setEdgeContextMenu({ show: false, x: 0, y: 0, edgeId: null });
      setPaneContextMenu({
        show: true,
        x: event.clientX,
        y: event.clientY,
        graphPosition
      });
      setFenceCreationPosition(graphPosition);
      selectFence(null);
    },
    [selectFence, toGraphCoordinates]
  );

  const handlePaneCreateFenceOption = React.useCallback(() => {
    if (paneContextMenu.graphPosition) {
      openFencePanelAt(paneContextMenu.graphPosition);
    }
    closePaneContextMenu();
  }, [closePaneContextMenu, openFencePanelAt, paneContextMenu.graphPosition]);

  // Convert store nodes to React Flow nodes with persistent selection
  const nodes: Node[] = useMemo(() => {
    return storeNodes.map((node: any) => ({
      id: node.id,
      type: node.type || "osintEvent", // ✅ Support fence type
      position: node.position || { x: Math.random() * 500, y: Math.random() * 500 },
      data: {
        ...node.data,
        label: node.data?.title || node.data?.description || "Untitled Event",
      },
      // Mark as selected if in selectedElements OR legacy selectedEventId
      selected: selectedElements.nodes.includes(node.id) || node.id === selectedEventId,
    }));
  }, [storeNodes, selectedEventId, selectedElements.nodes]);

  // ✅ FENCE SYSTEM: Sort nodes so fences render FIRST (behind other nodes)
  const sortedNodes = useMemo(() => {
    const fenceNodes = nodes.filter((n) => n.type === 'fence');
    const regularNodes = nodes.filter((n) => n.type !== 'fence');
    return [...fenceNodes, ...regularNodes]; // Fences first, then regular nodes
  }, [nodes]);

  // Convert store edges to React Flow edges with string physics + persistent selection
  const edges: Edge[] = useMemo(() => {
    return storeEdges.map((edge: any) => {
      const sanitizedStyle = edge.style ? { ...edge.style } : undefined;
      if (sanitizedStyle) {
        delete sanitizedStyle.stroke;
        delete sanitizedStyle.strokeWidth;
      }

      return {
        id: edge.id,
        source: edge.source,
        target: edge.target,
        sourceHandle: edge.sourceHandle,
        targetHandle: edge.targetHandle,
        type: "forensic",
        data: edge.data ?? {},
        animated: edge.animated ?? false,
        style: sanitizedStyle,
        label: edge.label || "",
        labelStyle: edge.labelStyle || {
          fill: '#94a3b8',
          fontSize: 12,
          fontWeight: 600
        },
        labelBgStyle: edge.labelBgStyle || {
          fill: 'rgba(15, 23, 42, 0.9)',
          fillOpacity: 0.9
        },
        // Mark as selected if in selectedElements
        selected: selectedElements.edges.includes(edge.id),
      };
    });
  }, [storeEdges, selectedElements.edges]);

  // React Flow state management with auto-selection sync
  // ✅ Use sortedNodes instead of nodes to ensure fences render first
  const [reactFlowNodes, setReactFlowNodes, onNodesChange] = useNodesState(sortedNodes);
  const [reactFlowEdges, setReactFlowEdges, onEdgesChange] = useEdgesState(edges);

  // Sync store changes to React Flow
  React.useEffect(() => {
    setReactFlowNodes(sortedNodes); // ✅ Use sortedNodes
  }, [sortedNodes, setReactFlowNodes]);

  React.useEffect(() => {
    setReactFlowEdges(edges);
  }, [edges, setReactFlowEdges]);

  // Edit Fence Modal handlers (must be after reactFlowNodes is defined)
  const handleOpenEditFenceModal = React.useCallback((fenceId: string) => {
    const fenceNode = reactFlowNodes.find((n: Node) => n.id === fenceId && n.type === 'fence');
    
    if (fenceNode) {
      setEditingFenceData({
        id: fenceId,
        data: {
          title: fenceNode.data.title || 'Fence',
          color: fenceNode.data.color || '#3b82f6',
          fontSize: fenceNode.data.fontSize || 14,
          fontWeight: fenceNode.data.fontWeight || '600',
          fontFamily: fenceNode.data.fontFamily || 'Inter, system-ui, sans-serif',
          fontColor: fenceNode.data.fontColor || '#ffffff',
        },
      });
      setEditFenceModalOpen(true);
    }
  }, [reactFlowNodes]);

  const handleSaveFenceEdit = React.useCallback((fenceData: FenceData) => {
    if (editingFenceData) {
      // Update the fence node in React Flow
      setReactFlowNodes((nds) =>
        nds.map((n) =>
          n.id === editingFenceData.id
            ? {
                ...n,
                data: {
                  ...n.data,
                  ...fenceData,
                },
              }
            : n
        )
      );

      // Update the fence node in the store
      updateStoreNodes((storeNodes) =>
        storeNodes.map((n) =>
          n.id === editingFenceData.id
            ? {
                ...n,
                data: {
                  ...n.data,
                  ...fenceData,
                },
              }
            : n
        )
      );
    }
  }, [editingFenceData, setReactFlowNodes, updateStoreNodes]);

  const handleCloseEditFenceModal = React.useCallback(() => {
    setEditFenceModalOpen(false);
    setEditingFenceData(null);
  }, []);

  // Handle Delete key to delete selected nodes and fences - UPGRADED with bulk operations
  React.useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      // Ignore if typing in an input field
      if (event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement) {
        return;
      }

      if (event.key === 'Delete' || event.key === 'Backspace') {
        event.preventDefault();

        // Priority 1: Check if a fence is selected
        if (selectedFenceId) {
          console.log('🗑️ Attempting to delete fence:', selectedFenceId);
          if (confirm('Are you sure you want to delete this fence/diagram? This action cannot be undone.')) {
            deleteFence(selectedFenceId);
            selectFence(null);
          }
          return;
        }
        
        // Priority 2: Bulk delete edges from persistent selection
        if (selectedElements.edges.length > 0) {
          console.log(`🗑️ Deleting ${selectedElements.edges.length} edge(s)`);
          setReactFlowEdges(edges => edges.filter(edge => !selectedElements.edges.includes(edge.id)));
          updateStoreEdges(reactFlowEdges.filter(edge => !selectedElements.edges.includes(edge.id)));
          // Clear edge selection
          setSelectedElements(prev => ({ ...prev, edges: [] }));
          return;
        }

        // Priority 3: Bulk delete nodes from persistent selection
        if (selectedElements.nodes.length > 0) {
          const count = selectedElements.nodes.length;
          const confirmMsg = count === 1 
            ? 'Are you sure you want to delete this node? This action cannot be undone.' 
            : `Are you sure you want to delete ${count} nodes? This action cannot be undone.`;
          
          if (confirm(confirmMsg)) {
            console.log(`🗑️ Deleting ${count} node(s)`);
            selectedElements.nodes.forEach(nodeId => {
              deleteNodeFromStore(nodeId);
            });
            // Clear node selection
            setSelectedElements(prev => ({ ...prev, nodes: [] }));
          }
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [reactFlowNodes, reactFlowEdges, setReactFlowEdges, updateStoreEdges, deleteNodeFromStore, selectedFenceId, deleteFence, selectFence, selectedElements]);

  // 🔥 PERSISTENT SELECTION HANDLERS - Click to select/deselect with Shift multi-select
  const handleNodeClick = useCallback((event: React.MouseEvent, node: Node) => {
    event.stopPropagation();
    
    // Shift+Click for multi-select
    if (event.shiftKey) {
      setSelectedElements(prev => {
        const isSelected = prev.nodes.includes(node.id);
        return {
          ...prev,
          nodes: isSelected
            ? prev.nodes.filter(id => id !== node.id)
            : [...prev.nodes, node.id]
        };
      });
    } else {
      // Single click - toggle this node, clear edges
      setSelectedElements(prev => {
        const isSelected = prev.nodes.includes(node.id);
        return {
          nodes: isSelected ? [] : [node.id],
          edges: []
        };
      });
    }
  }, []);

  const handleEdgeClick = useCallback((event: React.MouseEvent, edge: Edge) => {
    event.stopPropagation();
    
    // Shift+Click for multi-select
    if (event.shiftKey) {
      setSelectedElements(prev => {
        const isSelected = prev.edges.includes(edge.id);
        return {
          ...prev,
          edges: isSelected
            ? prev.edges.filter(id => id !== edge.id)
            : [...prev.edges, edge.id]
        };
      });
    } else {
      // Single click - toggle this edge, clear nodes
      setSelectedElements(prev => {
        const isSelected = prev.edges.includes(edge.id);
        return {
          nodes: [],
          edges: isSelected ? [] : [edge.id]
        };
      });
    }
  }, []);

  // 🔥 CTRL+A SELECT ALL - Professional keyboard shortcut
  React.useEffect(() => {
    const handleSelectAll = (event: KeyboardEvent) => {
      // Ignore if typing in input fields
      if (event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement) {
        return;
      }

      // Ctrl+A (Windows/Linux) or Cmd+A (Mac)
      if ((event.ctrlKey || event.metaKey) && event.key === 'a') {
        event.preventDefault();
        
        // Select ALL nodes and edges
        const allNodeIds = reactFlowNodes.map(n => n.id);
        const allEdgeIds = reactFlowEdges.map(e => e.id);
        
        setSelectedElements({
          nodes: allNodeIds,
          edges: allEdgeIds
        });
        
        console.log(`🎯 Selected ALL: ${allNodeIds.length} nodes + ${allEdgeIds.length} edges`);
      }

      // Escape to deselect all
      if (event.key === 'Escape') {
        setSelectedElements({ nodes: [], edges: [] });
        console.log('🔓 Deselected all elements');
      }
    };

    window.addEventListener('keydown', handleSelectAll);
    return () => window.removeEventListener('keydown', handleSelectAll);
  }, [reactFlowNodes, reactFlowEdges]);

  // 🔥 SYNC REACT FLOW DRAG-BOX SELECTION - Sync native multi-select with our persistent state
  React.useEffect(() => {
    const syncSelection = () => {
      const selectedNodeIds = reactFlowNodes.filter(n => n.selected).map(n => n.id);
      const selectedEdgeIds = reactFlowEdges.filter(e => e.selected).map(e => e.id);
      
      // Only update if selection changed (avoid infinite loops)
      if (
        JSON.stringify(selectedNodeIds.sort()) !== JSON.stringify(selectedElements.nodes.sort()) ||
        JSON.stringify(selectedEdgeIds.sort()) !== JSON.stringify(selectedElements.edges.sort())
      ) {
        setSelectedElements({
          nodes: selectedNodeIds,
          edges: selectedEdgeIds
        });
      }
    };

    // Debounce to avoid excessive updates
    const timeoutId = setTimeout(syncSelection, 100);
    return () => clearTimeout(timeoutId);
  }, [reactFlowNodes, reactFlowEdges]);

  // Handle node dragging with real-time snapping
  const handleNodeDrag = useCallback((event: any, node: Node, nodes: Node[]) => {
    // Apply snapping based on node type
    const shouldSnapNode = node.type === 'fence' ? ENABLE_FENCE_SNAP : ENABLE_NODE_SNAP;
    
    if (shouldSnapNode) {
      const snappedPosition = snapPosition(node.position);
      
      // Calculate the delta between original and snapped position
      const deltaX = snappedPosition.x - node.position.x;
      const deltaY = snappedPosition.y - node.position.y;
      
      // Apply the same delta to all selected nodes
      setReactFlowNodes((nds) =>
        nds.map((n) => {
          if (n.selected || n.id === node.id) {
            return {
              ...n,
              position: {
                x: n.position.x + deltaX,
                y: n.position.y + deltaY,
              },
            };
          }
          return n;
        })
      );
    }
  }, [setReactFlowNodes]);

  // Handle node position changes with snapping
  const handleNodeDragStop = useCallback((event: any, node: Node, nodes: Node[]) => {
    // Use the nodes parameter from React Flow which has the current positions
    // Filter for selected nodes (including the one being dragged)
    const selectedNodes = nodes.filter(n => n.selected || n.id === node.id);
    
    // Apply snapping based on node type
    const shouldSnapNode = node.type === 'fence' ? ENABLE_FENCE_SNAP : ENABLE_NODE_SNAP;
    
    // Update all selected nodes in the store with their current positions
    updateStoreNodes((storeNodes) => {
      const updated = storeNodes.map((storeNode) => {
        const movedNode = selectedNodes.find(n => n.id === storeNode.id);
        if (movedNode) {
          const finalPosition = shouldSnapNode ? snapPosition(movedNode.position) : movedNode.position;
          return { ...storeNode, position: finalPosition };
        }
        return storeNode;
      });
      return updated;
    });
  }, [updateStoreNodes]);

  // Custom nodes change handler to detect deletions
  const handleNodesChange = useCallback((changes: any[]) => {
    // Apply the changes to React Flow first
    onNodesChange(changes);
    
    // Check for node removals and sync to store
    const removals = changes.filter(change => change.type === 'remove');
    if (removals.length > 0) {
      removals.forEach(removal => {
        console.log('Deleting node from store:', removal.id);
        deleteNodeFromStore(removal.id);
      });
    }
  }, [onNodesChange, deleteNodeFromStore]);

  // Handle new connections
  const onConnect = useCallback(
    (connection: Connection) => {
      console.log("New connection:", connection);
      addEdgeFromConnection(connection);
    },
    [addEdgeFromConnection]
  );

  // Handle edge updates (rewiring connections)
  const onEdgeUpdate = useCallback(
    (oldEdge: Edge, newConnection: Connection) => {
      console.log("Edge update:", { oldEdge, newConnection });
      setReactFlowEdges((els) => {
        const filtered = els.filter((e) => e.id !== oldEdge.id);
        const newEdge = {
          ...oldEdge,
          source: newConnection.source!,
          target: newConnection.target!,
          sourceHandle: newConnection.sourceHandle,
          targetHandle: newConnection.targetHandle,
        };
        const updatedEdges = [...filtered, newEdge];
        updateStoreEdges(updatedEdges);
        return updatedEdges;
      });
    },
    [setReactFlowEdges, updateStoreEdges]
  );

  // Handle right-click context menu
  const onNodeContextMenu = useCallback((event: React.MouseEvent, node: Node) => {
    event.preventDefault();
    closePaneContextMenu();
    selectFence(null);
    setContextMenu({
      show: true,
      x: event.clientX,
      y: event.clientY,
      nodeId: node.id,
    });
  }, [closePaneContextMenu, selectFence]);

  const onEdgeContextMenu = useCallback((event: React.MouseEvent, edge: Edge) => {
    event.preventDefault();
    closePaneContextMenu();
    setEdgeContextMenu({
      show: true,
      x: event.clientX,
      y: event.clientY,
      edgeId: edge.id,
    });
  }, [closePaneContextMenu]);

  const onPaneClick = useCallback(() => {
    setContextMenu({ show: false, x: 0, y: 0, nodeId: null });
    setEdgeContextMenu({ show: false, x: 0, y: 0, edgeId: null });
    closePaneContextMenu();
    selectFence(null);
    // Unpin coalition on pane click
    setPinnedCoalition(null);
    // 🔥 Clear persistent selection when clicking empty canvas
    setSelectedElements({ nodes: [], edges: [] });
  }, [closePaneContextMenu, selectFence]);

  // Intel HoverCard handlers
  const handleFenceHover = useCallback((fence: Fence, event: React.MouseEvent) => {
    console.log("🧠 Fence hover detected:", fence.title, "Has coalition:", !!fence.coalition);
    if (pinnedCoalition) return; // Don't show hover if there's a pinned card
    
    if (fence.coalition) {
      console.log("✅ Coalition data found, setting up hover card");
      // Clear any existing timeout
      if (hoverTimeoutRef.current) {
        clearTimeout(hoverTimeoutRef.current);
      }
      
      // Set position and delay hover card appearance
      setHoverPosition({ x: event.clientX, y: event.clientY });
      hoverTimeoutRef.current = window.setTimeout(() => {
        console.log("📊 Showing coalition card for:", fence.coalition?.name);
        setHoveredCoalition(fence.coalition || null);
      }, 200); // 200ms delay
    } else {
      console.log("⚠️ No coalition data on fence:", fence.title);
    }
  }, [pinnedCoalition]);

  const handleFenceLeave = useCallback(() => {
    if (pinnedCoalition) return; // Don't hide if pinned
    
    // Clear timeout if we leave before delay completes
    if (hoverTimeoutRef.current) {
      clearTimeout(hoverTimeoutRef.current);
      hoverTimeoutRef.current = null;
    }
    
    // Delayed fade-out
    setTimeout(() => {
      if (!pinnedCoalition) {
        setHoveredCoalition(null);
      }
    }, 300); // 300ms fade-out delay
  }, [pinnedCoalition]);

  const handleFenceClick = useCallback((fence: Fence) => {
    if (fence.coalition) {
      // Toggle pin state
      if (pinnedCoalition?.id === fence.coalition.id) {
        setPinnedCoalition(null);
        setHoveredCoalition(null);
      } else {
        setPinnedCoalition(fence.coalition);
        setHoveredCoalition(null); // Hide hover when pinning
      }
    }
    selectFence(fence.id);
  }, [pinnedCoalition, selectFence]);

  // Handle Escape key to unpin
  React.useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && pinnedCoalition) {
        setPinnedCoalition(null);
      }
    };
    window.addEventListener('keydown', handleEscape);
    return () => window.removeEventListener('keydown', handleEscape);
  }, [pinnedCoalition]);

  const backgroundClasses = useMemo(
    () => (theme === "dark" ? "bg-slate-900/80" : "bg-slate-100/80"),
    [theme]
  );

  return (
    <div id="react-flow-container" ref={reactFlowWrapperRef} className={`w-full h-full relative ${backgroundClasses}`}>
      {/* 🔧 PROFESSIONAL TOOLBAR - Navigation & Editing Modes */}
      <GraphToolbar
        activeTool={activeTool}
        onToolChange={setActiveTool}
        onDelete={() => {
          // Trigger same delete logic as Delete key
          if (selectedElements.edges.length > 0) {
            setReactFlowEdges(edges => edges.filter(edge => !selectedElements.edges.includes(edge.id)));
            updateStoreEdges(reactFlowEdges.filter(edge => !selectedElements.edges.includes(edge.id)));
            setSelectedElements(prev => ({ ...prev, edges: [] }));
          } else if (selectedElements.nodes.length > 0) {
            const count = selectedElements.nodes.length;
            if (confirm(`Delete ${count} node(s)?`)) {
              selectedElements.nodes.forEach(nodeId => deleteNodeFromStore(nodeId));
              setSelectedElements(prev => ({ ...prev, nodes: [] }));
            }
          }
        }}
        onFitView={() => {
          reactFlowInstance.fitView({ padding: 0.2, duration: 400 });
        }}
      />
      
      {/* 🎨 CONNECTION ANIMATION TOGGLE - For testing fancy edge animations */}
      <div className="absolute top-4 right-4 z-50 bg-slate-800/90 border border-slate-600 rounded px-3 py-2">
        <button
          onClick={() => {
            const styles: Array<'default' | 'animated' | 'pulse' | 'glow'> = ['default', 'animated', 'pulse', 'glow'];
            const currentIndex = styles.indexOf(connectionAnimationStyle);
            const nextStyle = styles[(currentIndex + 1) % styles.length];
            setConnectionAnimationStyle(nextStyle);
            console.log(`🎨 Connection animation style: ${nextStyle}`);
          }}
          className="text-xs text-white hover:text-cyan-400 transition-colors"
        >
          {connectionAnimationStyle === 'default' && '⚡ Default'}
          {connectionAnimationStyle === 'animated' && '✨ Animated'}
          {connectionAnimationStyle === 'pulse' && '💫 Pulse'}
          {connectionAnimationStyle === 'glow' && '🌟 Glow'}
        </button>
      </div>

      {/* 
        LAYERING SYSTEM:
        - Fences at z-index 2 (DOM above ReactFlow for click interaction)
        - ReactFlow at z-index 1 (nodes and edges)
        - CSS mix-blend-mode in FenceComponent makes fills appear visually behind
        - Fence borders/handles remain clickable and visible
      */}
      
      {/* Fence overlay - DOM layer above for interaction, visually behind via CSS */}
      <div className="absolute inset-0 pointer-events-none" style={{ zIndex: 10 }}>
        <svg className="w-full h-full">
          <g transform={`translate(${viewportX}, ${viewportY}) scale(${zoom})`}>
            {fences.map((fence) => (
              <g key={fence.id} className="pointer-events-auto">
                <FenceComponent
                  fence={fence}
                  isSelected={selectedFenceId === fence.id}
                  onSelect={(id) => selectFence(id)}
                  onUpdate={(id, updates) => updateFence(id, updates)}
                  onDelete={(id) => deleteFence(id)}
                  onInspect={(id) => {
                    setEditingFenceId(id);
                    setIsFencePanelOpen(true);
                  }}
                  scale={zoom || 1}
                  onHover={handleFenceHover}
                  onLeave={handleFenceLeave}
                  onClick={handleFenceClick}
                />
              </g>
            ))}
          </g>
        </svg>
        
        {/* Fence Selection Indicator */}
        {selectedFenceId && (
          <div className="absolute top-4 left-1/2 transform -translate-x-1/2 bg-blue-600 text-white px-4 py-2 rounded-lg shadow-lg z-50 pointer-events-none flex items-center gap-2">
            <span>📐 Fence Selected</span>
            <span className="text-xs opacity-75">Press DELETE to remove</span>
          </div>
        )}
      </div>
      
      {/* ReactFlow - STRIPPED TO BASICS + Selection Features */}
      <ReactFlow
        nodes={reactFlowNodes}
        edges={reactFlowEdges}
        onNodesChange={handleNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        onNodeDrag={handleNodeDrag}
        onNodeDragStop={handleNodeDragStop}
        onNodeContextMenu={onNodeContextMenu}
        onEdgeContextMenu={onEdgeContextMenu}
        onNodeDoubleClick={(event, node) => {
          onNodeDoubleClick?.(node.id);
        }}
        onPaneClick={onPaneClick}
        onPaneContextMenu={handlePaneContextMenu}
        nodeTypes={nodeTypes}
        edgeTypes={edgeTypes}
        
        // 🔥 PERSISTENT SELECTION - Click handlers
        onNodeClick={handleNodeClick}
        onEdgeClick={handleEdgeClick}
        
        // � TOOLBAR MODE - Dynamic behavior based on active tool
        panOnDrag={activeTool === 'move' ? true : [1, 2]} // Move mode: left-drag pans, otherwise middle/right
        selectionOnDrag={activeTool === 'select'} // Select mode: enable drag-box
        selectionMode={SelectionMode.Partial}
        multiSelectionKeyCode="Shift"
        deleteKeyCode={null} // Disable default (we handle Delete in our hook)
        connectionMode={activeTool === 'connect' ? ConnectionMode.Loose : ConnectionMode.Strict}
        
        // 🎯 PAN SENSITIVITY - Reduce accidental panning
        panOnScroll={false} // Disable scroll-to-pan (use scroll to zoom instead)
        zoomOnScroll={true} // Enable zoom on scroll
        zoomOnDoubleClick={false} // Disable double-click zoom (conflicts with node double-click)
        panActivationKeyCode="Space" // Hold Space to enable pan mode temporarily
        selectNodesOnDrag={false} // Prevent accidental selection while dragging
        
        // 🔍 ZOOM RANGE - Extended for large graph overview
        minZoom={0.1} // Allow zooming out 10x more than default (0.5)
        maxZoom={4} // Allow zooming in 4x closer than default (2)
        
        // Basic selection features (always enabled)
        elementsSelectable={true}
        nodesConnectable={true}
        nodesDraggable={true} // Nodes always draggable regardless of tool
        
        fitView
        attributionPosition="bottom-left"
        className={`react-flow-dark-mode mode-${activeTool}`}
      >
        <Background
          variant={BackgroundVariant.Dots}
          gap={20}
          size={1}
          color={theme === "dark" ? "#374151" : "#d1d5db"}
        />
        <Controls className="react-flow-controls" />
      </ReactFlow>

      {/* Intel HoverCard - Coalition Intelligence Overlay */}
      <AnimatePresence>
        {hoveredCoalition && !pinnedCoalition && (
          <CoalitionHoverCard 
            coalition={hoveredCoalition}
            position={hoverPosition || undefined}
            isPinned={false}
          />
        )}
        {pinnedCoalition && (
          <CoalitionHoverCard 
            coalition={pinnedCoalition}
            isPinned={true}
          />
        )}
      </AnimatePresence>

      {/* Top Navigation */}
      <TopNavigation
        onTimelineOpen={() => setIsTimelineOpen(true)}
        onMotionCanvasOpen={() => setIsMotionCanvasOpen(true)}
        onFileManagerOpen={() => setIsFileManagerOpen(true)}
        onFenceCreate={handleFenceCreateButton}
      />

      {/* Context Menus */}
      {contextMenu.show && (() => {
        const node = reactFlowNodes.find((n: Node) => n.id === contextMenu.nodeId);
        const isFence = node?.type === 'fence';
        
        console.log('Context menu for node:', node?.id, 'type:', node?.type, 'isFence:', isFence);
        
        return (
          <div
            className="fixed bg-slate-800 border border-slate-600 rounded-lg shadow-xl z-50 py-2"
            style={{ left: contextMenu.x, top: contextMenu.y }}
          >
            {isFence ? (
              // Fence context menu
              <>
                <button
                  onClick={() => {
                    if (contextMenu.nodeId) {
                      handleOpenEditFenceModal(contextMenu.nodeId);
                    }
                    setContextMenu({ show: false, x: 0, y: 0, nodeId: null });
                  }}
                  className="block w-full px-4 py-2 text-left text-slate-200 hover:bg-slate-700"
                >
                  ✏️ Edit Fence
                </button>
                <hr className="my-1 border-slate-600" />
                <button
                  onClick={() => {
                    if (contextMenu.nodeId && confirm("Are you sure you want to delete this fence? This action cannot be undone.")) {
                      deleteNodeFromStore(contextMenu.nodeId);
                    }
                    setContextMenu({ show: false, x: 0, y: 0, nodeId: null });
                  }}
                  className="block w-full px-4 py-2 text-left text-red-400 hover:bg-red-900/30"
                >
                  🗑️ Delete Fence
                </button>
              </>
            ) : (
              // Regular node context menu
              <>
                <button
                  onClick={() => {
                    if (contextMenu.nodeId && onEditNode) {
                      onEditNode(contextMenu.nodeId);
                    }
                    setContextMenu({ show: false, x: 0, y: 0, nodeId: null });
                  }}
                  className="block w-full px-4 py-2 text-left text-slate-200 hover:bg-slate-700"
                >
                  ✏️ Edit Node
                </button>
                <button
                  onClick={() => {
                    if (contextMenu.nodeId && onOpenDossier) {
                      onOpenDossier(contextMenu.nodeId);
                    }
                    setContextMenu({ show: false, x: 0, y: 0, nodeId: null });
                  }}
                  className="block w-full px-4 py-2 text-left text-slate-200 hover:bg-slate-700"
                >
                  📋 Open Dossier
                </button>
                <hr className="my-1 border-slate-600" />
                <button
                  onClick={() => {
                    if (contextMenu.nodeId && confirm("Are you sure you want to delete this node? This action cannot be undone.")) {
                      deleteNodeFromStore(contextMenu.nodeId);
                    }
                    setContextMenu({ show: false, x: 0, y: 0, nodeId: null });
                  }}
                  className="block w-full px-4 py-2 text-left text-red-400 hover:bg-red-900/30"
                >
                  🗑️ Delete Node
                </button>
              </>
            )}
          </div>
        );
      })()}

      <EdgeContextMenu
        show={edgeContextMenu.show}
        x={edgeContextMenu.x}
        y={edgeContextMenu.y}
        edgeId={edgeContextMenu.edgeId}
        onClose={() => setEdgeContextMenu({ show: false, x: 0, y: 0, edgeId: null })}
      />

      {paneContextMenu.show && (
        <div 
          className="fixed z-50" 
          style={{ left: paneContextMenu.x, top: paneContextMenu.y }}
          onClick={(e) => e.stopPropagation()}
        >
          <div className="bg-slate-800 border border-slate-600 rounded-lg shadow-xl py-2 min-w-[200px]">
            {/* Create Node Here with submenu */}
            <div className="relative">
              <button
                onClick={() => setShowNodeTypeSubmenu(!showNodeTypeSubmenu)}
                className="block w-full px-4 py-2 text-left text-slate-200 hover:bg-slate-700 flex items-center justify-between"
              >
                <span>🎯 Create Node Here</span>
                <span className="text-xs">{showNodeTypeSubmenu ? '▼' : '▶'}</span>
              </button>
              
              {/* Node Type Submenu - Scrollable List */}
              {showNodeTypeSubmenu && (
                <div 
                  className="mt-1 ml-4 bg-slate-900/50 border-l-2 border-slate-600 rounded max-h-[400px] overflow-y-auto scrollbar-thin scrollbar-thumb-slate-600 scrollbar-track-slate-800"
                  style={{ 
                    maxHeight: 'min(400px, calc(100vh - 150px))',
                    scrollbarWidth: 'thin',
                    scrollbarColor: '#475569 #1e293b'
                  }}
                >
                  {/* Group nodes by category */}
                  {['Core Entities', 'Assets & Infrastructure', 'Evidence & Legal', 'Information & Narrative', 'Identity & Patterns'].map((group) => (
                    <div key={group}>
                      <div className="px-3 py-1.5 text-xs font-bold text-slate-300 bg-slate-800/80 sticky top-0 z-10 backdrop-blur-sm">
                        {group}
                      </div>
                      {NODE_TYPES_MENU.filter(nt => nt.group === group).map((nodeType) => (
                        <button
                          key={nodeType.category}
                          onClick={() => handleCreateNodeAt(nodeType.category)}
                          className="block w-full px-4 py-2 text-left text-sm text-slate-200 hover:bg-slate-700/50 transition-colors border-b border-slate-700/30"
                        >
                          {nodeType.label}
                        </button>
                      ))}
                    </div>
                  ))}
                </div>
              )}
            </div>
            
            <hr className="my-1 border-slate-600" />
            
            <button
              onClick={handlePaneCreateFenceOption}
              className="block w-full px-4 py-2 text-left text-slate-200 hover:bg-slate-700"
            >
              🪢 Create Fence Here
            </button>
          </div>
        </div>
      )}

      {/* Panels */}
      <TimelinePanel isOpen={isTimelineOpen} onClose={() => setIsTimelineOpen(false)} />
      <MotionCanvasPanel isOpen={isMotionCanvasOpen} onClose={() => setIsMotionCanvasOpen(false)} />

      {/* Edit Fence Modal */}
      {editingFenceData && (
        <EditFenceModal
          isOpen={editFenceModalOpen}
          onClose={handleCloseEditFenceModal}
          onSave={handleSaveFenceEdit}
          initialData={editingFenceData.data}
        />
      )}
      {/* {isFileManagerOpen && <ProjectFileManager onClose={() => setIsFileManagerOpen(false)} />} */}

      {/* Fence Inspector */}
      {inspectedFence && (
        <FenceInspector
          fence={fences.find(f => f.id === inspectedFence)!}
          onClose={() => setInspectedFence(null)}
        />
      )}

          <FenceCreationPanel
            isOpen={isFencePanelOpen}
            onClose={() => {
              handleFencePanelClose();
              setFenceCreationPosition(null);
              setEditingFenceId(null);
            }}
            onCreateFence={(params) => {
              handleFenceCreationSubmit(params);
              setFenceCreationPosition(null);
              setEditingFenceId(null);
            }}
            onUpdateFence={(fenceId, updates) => {
              updateFence(fenceId, updates);
              // Don't close panel - allow live editing
              // setIsFencePanelOpen(false);
              // setEditingFenceId(null);
            }}
            mousePosition={fenceCreationPosition}
            editingFence={editingFenceId ? fences.find(f => f.id === editingFenceId) : null}
          />
    </div>
  );
};

export default GraphCanvas;

