import { useMemo, useState, useEffect, useRef } from "react";
import { ReactFlowProvider } from "reactflow";
import clsx from "clsx";
import GraphCanvas from "./components/GraphCanvas";
import EventInspector from "./components/EventInspector";
import ProjectManager from "./components/ProjectManager";
import TimelinePanel from "./components/TimelinePanel";
import MotionCanvasPanel from "./components/MotionCanvasPanel";
import FenceCreationPanel from "./components/FenceCreationPanel";
import DraggablePod from "./components/DraggablePod";
import { StorageMigrationManager } from "./components/StorageMigrationManager";
import LocalStorageDebugger from "./components/LocalStorageDebugger";
import { FileManagementStatus } from "./components/FileManagementStatus";
import FileManagementSystem from "./components/FileManagementSystem";
import { NodeDossierPanel } from "./components/NodeDossierPanel";
import { DossierToggle } from "./components/DossierToggle";
import { ThemeSelector } from "./components/ThemeSelector";
import { PodOrganizer } from "./components/PodOrganizer";
import { ProjectPersistenceTest } from "./components/ProjectPersistenceTest";
import { createDefaultDossier } from "./types/dossier";
import { ThemeProvider, useTheme } from "./hooks/useTheme";
import { useOSINTGraphStore } from "./hooks/useGraphStore";
import { useSimpleSaveLoad } from "./hooks/useSimpleSaveLoad";
import { usePodManager } from "./hooks/usePodManager";
import { 
  exportSession, 
  importSession, 
  loadSession, 
  saveNamedProject, 
  loadNamedProject, 
  getAllProjects,
  deleteNamedProject 
} from "./utils/simpleSaveLoad";
import { GraphNodeData, NodeCategory } from "./types/nodes";
import { FORENSIC_LAYOUTS } from "./types/layoutSchema";
import { FenceCreationParams } from "./types/fences";

const AppContent = () => {
  const { theme } = useTheme();
  const [isProjectManagerOpen, setIsProjectManagerOpen] = useState(false);
  const [showMigrationManager, setShowMigrationManager] = useState(false);
  const [showAdvancedNodes, setShowAdvancedNodes] = useState(false);
  const [showDebugMode, setShowDebugMode] = useState(false);
  const [isTimelineOpen, setIsTimelineOpen] = useState(false);
  const [isMotionCanvasOpen, setIsMotionCanvasOpen] = useState(false);
  const [isFencePanelOpen, setIsFencePanelOpen] = useState(false);
  const [showSaveLoadMenu, setShowSaveLoadMenu] = useState(false);
  const [showSaveDialog, setShowSaveDialog] = useState(false);
  const [showLoadDialog, setShowLoadDialog] = useState(false);
  const [projectName, setProjectName] = useState('');
  const [currentProjectName, setCurrentProjectName] = useState<string | null>(null);
  const [showFileManager, setShowFileManager] = useState(false);
  const [selectedNodeForDossier, setSelectedNodeForDossier] = useState<string | null>(null);
  const [showDossierToggleDemo, setShowDossierToggleDemo] = useState(false);
  const [showPodOrganizer, setShowPodOrganizer] = useState(false);
  const [showPersistenceTest, setShowPersistenceTest] = useState(false);
  
  const saveLoadMenuRef = useRef<HTMLDivElement>(null);
  const saveDialogRef = useRef<HTMLDivElement>(null);
  const loadDialogRef = useRef<HTMLDivElement>(null);
  
  // Pod Manager
  const {
    pods,
    movePodUp,
    movePodDown,
    togglePodVisibility,
    resetPods,
    getPodPosition,
  } = usePodManager();
  
  const { 
    nodes, 
    edges,
    fences,
    selectedEventId,
    selectEvent,
    addNode,
    addSampleEventNode,
    applyLayoutMode,
    addFence,
    updateGraph,
  } = useOSINTGraphStore();

  // Initialize simple save/load system with auto-save
  const { save, load, hasUnsavedChanges } = useSimpleSaveLoad();

  // Apply forensic layout schema
  const applyLayout = (layoutId: string) => {
    const layout = FORENSIC_LAYOUTS[layoutId];
    if (!layout) {
      console.warn(`Unknown layout: ${layoutId}`);
      return;
    }

    // Map forensic schema IDs to available LayoutMode types
    const layoutModeMap: Record<string, 'FREE' | 'WEB' | 'TREE' | 'UMBRELLA' | 'TIMELINE' | 'FAMILY_TREE'> = {
      "freestyle": "FREE",
      "web": "WEB", 
      "tree": "TREE",
      "family": "FAMILY_TREE",
      "timeline": "TIMELINE",
      "umbrella": "UMBRELLA",
      "grid": "FREE", // Grid uses free positioning for now
      "circle": "WEB", // Circle uses web (radial) layout
      "converge": "WEB", // Converge uses web (central hub) layout
    };

    const mode = layoutModeMap[layoutId];
    if (mode) {
      console.log(`🧠 Applying ${layout.name} Layout (${mode}):`, layout);
      applyLayoutMode(mode);
    } else {
      console.warn(`No layout mode mapping for: ${layoutId}`);
    }
  };

  // Handle fence creation
  const handleFenceCreate = () => {
    console.log("Opening fence creation panel");
    setIsFencePanelOpen(true);
  };

  // Save/Load handlers
  const handleNewProject = () => {
    if (nodes.length > 0 || edges.length > 0) {
      if (!confirm('Start a new project? Unsaved changes will be lost unless you save first.')) {
        return;
      }
    }
    updateGraph({ nodes: [], edges: [], fences: [] });
    setCurrentProjectName(null);
    setShowSaveLoadMenu(false);
    alert('✅ New project started!');
  };

  const handleSaveNow = () => {
    setShowSaveLoadMenu(false);
    setShowSaveDialog(true);
  };

  const handleSaveProject = () => {
    if (!projectName.trim()) {
      alert('⚠️ Please enter a project name');
      return;
    }

    const result = saveNamedProject(projectName.trim(), nodes, edges, fences);
    if (result.success) {
      setCurrentProjectName(projectName.trim());
      alert(`✅ Project "${projectName}" saved successfully!`);
      setShowSaveDialog(false);
      setProjectName('');
    } else {
      alert(`❌ Failed to save: ${result.error || 'Unknown error'}`);
    }
  };

  const handleLoadSession = () => {
    setShowSaveLoadMenu(false);
    setShowLoadDialog(true);
  };

  const handleLoadProject = (name: string) => {
    const sessionData = loadNamedProject(name);
    if (sessionData) {
      updateGraph({
        nodes: sessionData.nodes,
        edges: sessionData.edges,
        fences: sessionData.fences || []
      });
      setCurrentProjectName(name);
      alert(`✅ Project "${name}" loaded successfully!`);
      setShowLoadDialog(false);
    } else {
      alert(`❌ Failed to load project "${name}"`);
    }
  };

  const handleDeleteProject = (name: string) => {
    if (confirm(`Delete project "${name}"? This cannot be undone!`)) {
      const success = deleteNamedProject(name);
      if (success) {
        alert(`✅ Project "${name}" deleted`);
        // Force re-render of project list
        setShowLoadDialog(false);
        setTimeout(() => setShowLoadDialog(true), 10);
      }
    }
  };

  const handleExportSession = () => {
    const sessionData = loadSession();
    if (sessionData) {
      exportSession(sessionData);
      console.log('📤 Session exported to file');
      alert('✅ Session exported to file!');
    } else {
      alert('⚠️ No session to export');
    }
    setShowSaveLoadMenu(false);
  };

  const handleImportSession = () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json';
    input.onchange = async (e) => {
      const file = (e.target as HTMLInputElement).files?.[0];
      if (file) {
        try {
          const sessionData = await importSession(file);
          updateGraph({
            nodes: sessionData.nodes,
            edges: sessionData.edges,
            fences: sessionData.fences || []
          });
          console.log('📥 Session imported successfully');
          alert(`✅ Imported ${sessionData.nodes.length} nodes, ${sessionData.edges.length} edges!`);
        } catch (error) {
          console.error('❌ Failed to import session:', error);
          alert(`❌ Failed to import: ${error}`);
        }
      }
    };
    input.click();
    setShowSaveLoadMenu(false);
  };

  // Close save/load menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (saveLoadMenuRef.current && !saveLoadMenuRef.current.contains(event.target as Node)) {
        setShowSaveLoadMenu(false);
      }
    };

    if (showSaveLoadMenu) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }
  }, [showSaveLoadMenu]);

  // Close save dialog when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (saveDialogRef.current && !saveDialogRef.current.contains(event.target as Node)) {
        setShowSaveDialog(false);
      }
    };

    if (showSaveDialog) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }
  }, [showSaveDialog]);

  // Close load dialog when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (loadDialogRef.current && !loadDialogRef.current.contains(event.target as Node)) {
        setShowLoadDialog(false);
      }
    };

    if (showLoadDialog) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }
  }, [showLoadDialog]);

  const selectedEvent = useMemo(() => {
    console.log("Looking for selectedEventId:", selectedEventId);
    console.log("Available nodes:", nodes.map(n => ({ id: n.id, type: n.type, data: n.data })));
    
    const foundNode = nodes.find(node => node.id === selectedEventId);
    console.log("foundNode:", foundNode);
    
    if (foundNode && foundNode.data) {
      console.log("foundNode.data:", foundNode.data);
      console.log("Returning foundNode.data");
      return foundNode.data;
    }
    
    console.log("No matching node found or no data, returning null");
    return null;
  }, [nodes, selectedEventId]);

  // Theme-aware styling
  const themeClasses = useMemo(() => {
    return theme === "dark" 
      ? "dark bg-slate-950 text-slate-100" 
      : "light bg-stone-100 text-stone-900";
  }, [theme]);

  const headerClasses = useMemo(() => {
    return theme === "dark"
      ? "bg-slate-900/80 backdrop-blur border-b border-slate-700/60"
      : "bg-stone-200/80 backdrop-blur border-b border-stone-300/60";
  }, [theme]);

  const categoryCounts = useMemo(() => {
    const counts: Record<NodeCategory, number> = {
      // Core Entities (1-4)
      person: 0,
      organization: 0,
      event: 0,
      location: 0,
      // Assets & Infrastructure (5-8)
      financial_account: 0,
      digital_infrastructure: 0,
      property: 0,
      document: 0,
      // Evidence & Legal (9-10)
      evidence_item: 0,
      case_docket: 0,
      // Information & Narrative (11-13)
      narrative_claim: 0,
      media_outlet: 0,
      campaign_operation: 0,
      // Identity & Patterns (14-16)
      alias_identity: 0,
      pattern_signature: 0,
      relationship_cluster: 0,
    };
    nodes.forEach((node) => {
      const category = (node.data as GraphNodeData | undefined)?.category ?? "event";
      if (counts[category] !== undefined) {
        counts[category] += 1;
      }
    });
    return counts;
  }, [nodes]);

  const nodeCount = nodes.length;
  const sourceCount = nodes.reduce((total, node) => {
    return total + (node.data?.links?.length || 0);
  }, 0);
  const mediaCount = nodes.reduce((total, node) => {
    const data = node.data;
    return total + (data?.images?.length || 0) + (data?.videos?.length || 0) + 
           (data?.audio?.length || 0) + (data?.files?.length || 0);
  }, 0);

  return (
    <ReactFlowProvider>
      <div className={clsx("h-screen w-full overflow-hidden crt-screen crt-flicker", themeClasses)}>
        {/* CRT Overlay for Neon Noir theme */}
        {theme === "neon-noir" && <div className="crt-overlay"></div>}
        
        {/* Clean Header - Logo + Search + Stats only */}
        <header className={clsx("flex items-center justify-between px-4 py-2 interactive-glow relative z-50", headerClasses)}>
          <div className="flex items-center gap-3">
            <div className={`text-lg font-bold ${
              theme === "dark" ? "text-slate-100" : "text-stone-900"
            }`}>
              [ MindForge 1.0 Beta ] :: Veritaxis AI // Mavera Systems
            </div>
            
            {/* Quick Stats */}
            <div className={`flex gap-4 text-xs px-3 py-1 rounded-lg ${
              theme === "dark" ? "bg-slate-800/30 text-slate-400" : "bg-stone-300/30 text-stone-600"
            }`}>
              <span>📊 {nodeCount} Nodes</span>
              <span>🔗 {sourceCount} Sources</span>
              <span>📎 {mediaCount} Media</span>
            </div>
          </div>

          <div className="flex items-center gap-3">
            {/* Load/Save Button - REMOVED: Now in GraphToolbar
            <div className="relative" ref={saveLoadMenuRef}>
              ... Projects dropdown menu removed ...
            </div>
            */}

            {/* Files Button - REMOVED: Redundant with toolbar
            <button
              onClick={() => setShowFileManager(true)}
              className={`px-3 py-2 rounded text-sm font-medium transition-all duration-200 ${
                theme === "dark" 
                  ? 'bg-purple-600/20 text-purple-200 hover:bg-purple-600/30' 
                  : 'bg-purple-700/80 text-white hover:bg-purple-800/80'
              }`}
              title="Media Library - Manage files, images, and videos"
            >
              📁 Files
            </button>
            */}

            {/* Pod Organizer Button - REMOVED: Redundant
            <button
              onClick={() => setShowPodOrganizer(!showPodOrganizer)}
              className={`px-3 py-2 rounded text-sm font-medium transition-all duration-200 ${
                showPodOrganizer
                  ? theme === "dark"
                    ? "bg-cyan-600/30 text-cyan-200"
                    : theme === "neon-noir"
                    ? "bg-transparent border-2 border-neon-cyan text-neon-cyan"
                    : "bg-cyan-700/80 text-white"
                  : theme === "dark" 
                    ? "bg-cyan-600/20 text-cyan-200 hover:bg-cyan-600/30" 
                    : theme === "neon-noir"
                    ? "bg-transparent border border-neon-cyan text-neon-cyan hover:bg-neon-cyan/10"
                    : "bg-cyan-700/80 text-white hover:bg-cyan-800/80"
              }`}
              title="Organize and reorder pods"
            >
              🎛️ Pods
            </button>
            */}

            {/* Theme Selector */}
            <ThemeSelector />
            
            {/* Debug Mode Button */}
            <div className="relative">
              <button
                onClick={() => setShowDebugMode(!showDebugMode)}
                className={`px-3 py-2 rounded text-sm font-medium transition-all duration-200 ${
                  theme === "dark" 
                    ? "bg-slate-700/50 text-slate-200 hover:bg-slate-600/50" 
                    : "bg-stone-300/50 text-stone-800 hover:bg-stone-400/50"
                }`}
                title="Toggle debug tools"
              >
                🛠️
              </button>
              
              {showDebugMode && (
                <div className={`absolute top-full right-0 mt-2 rounded-lg shadow-2xl backdrop-blur-sm border min-w-48 z-[100] ${
                  theme === "dark" 
                    ? "bg-slate-900/95 border-slate-700/60" 
                    : "bg-stone-100/95 border-stone-300/60"
                }`}>
                  <div className={`px-3 py-2 rounded-t-lg text-sm font-semibold border-b ${
                    theme === "dark" 
                      ? "bg-slate-800/50 text-slate-200 border-slate-700" 
                      : "bg-stone-200/50 text-stone-800 border-stone-300"
                  }`}>
                    🔧 Developer Tools
                  </div>
                  <div className="p-2 space-y-2">
                    <button
                      onClick={() => setShowMigrationManager(true)}
                      className={`w-full text-left px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                        theme === "dark" 
                          ? "bg-amber-600/20 text-amber-200 hover:bg-amber-600/30" 
                          : "bg-amber-700/80 text-white hover:bg-amber-800/80"
                      }`}
                      title="Recover lost files from previous sessions"
                    >
                      🔄 Recover Files
                    </button>
                    <button
                      onClick={() => {
                        setShowPersistenceTest(true);
                        setShowDebugMode(false);
                      }}
                      className={`w-full text-left px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                        theme === "dark" 
                          ? "bg-blue-600/20 text-blue-200 hover:bg-blue-600/30" 
                          : "bg-blue-700/80 text-white hover:bg-blue-800/80"
                      }`}
                      title="Test project save/load functionality"
                    >
                      🧪 Test Persistence
                    </button>
                    <button
                      onClick={() => {
                        setShowDossierToggleDemo(!showDossierToggleDemo);
                        setShowDebugMode(false);
                      }}
                      className={`w-full text-left px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                        showDossierToggleDemo
                          ? (theme === "dark" 
                              ? "bg-cyan-600/30 text-cyan-200 hover:bg-cyan-600/40" 
                              : "bg-cyan-700/90 text-white hover:bg-cyan-800/90")
                          : (theme === "dark" 
                              ? "bg-cyan-600/20 text-cyan-200 hover:bg-cyan-600/30" 
                              : "bg-cyan-700/80 text-white hover:bg-cyan-800/80")
                      }`}
                      title="Test compact dossier toggle component with sample data"
                    >
                      🎯 DossierToggle Demo
                    </button>
                    <div className={`text-xs px-2 py-1 rounded ${
                      theme === "dark" ? "bg-slate-700/50 text-slate-400" : "bg-stone-300/50 text-stone-600"
                    }`}>
                      💾 Storage Debug Active
                    </div>
                    <div className={`text-xs px-2 py-1 rounded ${
                      theme === "dark" ? "bg-slate-700/50 text-slate-400" : "bg-stone-300/50 text-stone-600"
                    }`}>
                      📁 File Management Active
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className="relative flex h-[calc(100%-4rem)] overflow-hidden">
          {/* MindForge Background Watermark */}
          <div className="absolute inset-0 flex items-center justify-center pointer-events-none z-0">
            <img 
              src="/mindforge-brand-logo.png"
              alt="MindForge" 
              className="w-[1200px] h-[1200px] object-contain opacity-[0.15]"
              style={{
                mixBlendMode: theme === 'dark' ? 'screen' : 'multiply'
              }}
            />
          </div>

          {/* Graph Canvas */}
          <div className="flex-1 relative z-10">
            <GraphCanvas 
              onNodeDoubleClick={(nodeId) => setSelectedNodeForDossier(nodeId)}
              onEditNode={(nodeId) => selectEvent(nodeId)}
              onOpenDossier={(nodeId) => setSelectedNodeForDossier(nodeId)}
            />
            
            {/* Pod Organizer Panel */}
            {showPodOrganizer && (
              <PodOrganizer
                pods={pods}
                onMoveUp={movePodUp}
                onMoveDown={movePodDown}
                onToggleVisibility={togglePodVisibility}
                onReset={resetPods}
              />
            )}
            
            {/* Node Creation Pod */}
            {getPodPosition('node-creation-pod') && (
              <DraggablePod
                id="node-creation-pod"
                title="Add Nodes"
                icon="🧩"
                initialX={getPodPosition('node-creation-pod')!.x}
                initialY={getPodPosition('node-creation-pod')!.y}
              >
                <div className="grid grid-cols-3 gap-2 max-w-sm">
                {/* Core Entity Types - Row 1 */}
                <button
                  onClick={() => addNode("event")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-sky-500/20 text-sky-200 hover:bg-sky-500/30" 
                      : "bg-sky-600/80 text-white hover:bg-sky-700/80"
                  }`}
                >
                  📅 Event
                </button>
                <button
                  onClick={() => addNode("person")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-amber-500/20 text-amber-200 hover:bg-amber-500/30" 
                      : "bg-amber-600/80 text-white hover:bg-amber-700/80"
                  }`}
                >
                  🧑 Person
                </button>
                <button
                  onClick={() => addNode("organization")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-violet-500/20 text-violet-200 hover:bg-violet-500/30" 
                      : "bg-violet-600/80 text-white hover:bg-violet-700/80"
                  }`}
                >
                  🏢 Org
                </button>
                
                {/* Core Entity Types - Row 2 */}
                <button
                  onClick={() => addNode("location")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-emerald-500/20 text-emerald-200 hover:bg-emerald-500/30" 
                      : "bg-emerald-600/80 text-white hover:bg-emerald-700/80"
                  }`}
                >
                  📍 Location
                </button>
                <button
                  onClick={() => addNode("financial_account")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-green-600/20 text-green-200 hover:bg-green-600/30" 
                      : "bg-green-700/80 text-white hover:bg-green-800/80"
                  }`}
                  title="Bank accounts, crypto wallets"
                >
                  💳 Money
                </button>
                <button
                  onClick={() => addNode("digital_infrastructure")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-cyan-600/20 text-cyan-200 hover:bg-cyan-600/30" 
                      : "bg-cyan-700/80 text-white hover:bg-cyan-800/80"
                  }`}
                  title="Domains, IPs, servers, infrastructure"
                >
                  🌐 Digital Infra
                </button>
                
                {/* Asset & Evidence Types - Row 3 */}
                <button
                  onClick={() => addNode("document")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-slate-600/20 text-slate-200 hover:bg-slate-600/30" 
                      : "bg-slate-700/80 text-white hover:bg-slate-800/80"
                  }`}
                  title="Files, contracts, evidence"
                >
                  📄 Docs
                </button>
                <button
                  onClick={() => addNode("evidence_item")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-teal-600/20 text-teal-200 hover:bg-teal-600/30" 
                      : "bg-teal-700/80 text-white hover:bg-teal-800/80"
                  }`}
                  title="Evidence items, proof"
                >
                  🔍 Evidence
                </button>
                <button
                  onClick={() => addNode("property")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-rose-600/20 text-rose-200 hover:bg-rose-600/30" 
                      : "bg-rose-700/80 text-white hover:bg-rose-800/80"
                  }`}
                >
                  🏠 Property
                </button>
                
                {/* Advanced Types - Row 4 */}
                <button
                  onClick={() => addNode("media_outlet")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-indigo-600/20 text-indigo-200 hover:bg-indigo-600/30" 
                      : "bg-indigo-700/80 text-white hover:bg-indigo-800/80"
                  }`}
                >
                  📺 Media
                </button>
                <button
                  onClick={() => addNode("case_docket")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-orange-600/20 text-orange-200 hover:bg-orange-600/30" 
                      : "bg-orange-700/80 text-white hover:bg-orange-800/80"
                  }`}
                >
                  ⚖️ Legal
                </button>
                <button
                  onClick={() => addNode("narrative_claim")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-purple-600/20 text-purple-200 hover:bg-purple-600/30" 
                      : "bg-purple-700/80 text-white hover:bg-purple-800/80"
                  }`}
                >
                  � Narrative
                </button>
                <button
                  onClick={() => addNode("pattern_signature")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-lime-600/20 text-lime-200 hover:bg-lime-600/30" 
                      : "bg-lime-700/80 text-white hover:bg-lime-800/80"
                  }`}
                >
                  🧬 Pattern
                </button>
                
                {/* Tools - Row 5 */}
                <button
                  onClick={() => addNode("campaign_operation")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-yellow-600/20 text-yellow-200 hover:bg-yellow-600/30" 
                      : "bg-yellow-700/80 text-white hover:bg-yellow-800/80"
                  }`}
                >
                  🎯 Campaign
                </button>
                <button
                  onClick={() => addNode("relationship_cluster")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-fuchsia-600/20 text-fuchsia-200 hover:bg-fuchsia-600/30" 
                      : "bg-fuchsia-700/80 text-white hover:bg-fuchsia-800/80"
                  }`}
                >
                  🔗 Cluster
                </button>
                <button
                  onClick={() => addNode("alias_identity")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-gray-600/20 text-gray-200 hover:bg-gray-600/30" 
                      : "bg-gray-700/80 text-white hover:bg-gray-800/80"
                  }`}
                >
                  🎭 Alias
                </button>
                <button
                  onClick={() => {
                    console.log("Add Sample button clicked!");
                    addSampleEventNode();
                  }}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-purple-600/20 text-purple-200 hover:bg-purple-600/30" 
                      : "bg-purple-700/80 text-white hover:bg-purple-800/80"
                  }`}
                >
                  📝 Sample Data
                </button>
              </div>
            </DraggablePod>
            )}

            {/* Layout Presets Pod - Forensic Mindmap Schema */}
            {getPodPosition('layout-schema-pod') && (
            <DraggablePod
              id="layout-schema-pod"
              title="Forensic Layout Schema"
              icon="🧠"
              initialX={getPodPosition('layout-schema-pod')!.x}
              initialY={getPodPosition('layout-schema-pod')!.y}
            >
              <div className="grid grid-cols-3 gap-2 max-w-sm">
                {/* Row 1: Core Investigation Layouts */}
                <button
                  onClick={() => applyLayout("freestyle")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-slate-600/20 text-slate-200 hover:bg-slate-600/30" 
                      : "bg-slate-700/80 text-white hover:bg-slate-800/80"
                  }`}
                  title="Manual freeform placement — brainstorming, OSINT triage"
                >
                  ⚙️ Freestyle
                </button>
                <button
                  onClick={() => applyLayout("web")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-green-600/20 text-green-200 hover:bg-green-600/30" 
                      : "bg-green-700/80 text-white hover:bg-green-800/80"
                  }`}
                  title="Radial network — influence mapping, funding networks"
                >
                  🌐 Web
                </button>
                <button
                  onClick={() => applyLayout("tree")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-purple-600/20 text-purple-200 hover:bg-purple-600/30" 
                      : "bg-purple-700/80 text-white hover:bg-purple-800/80"
                  }`}
                  title="Hierarchical tree — org charts, command structures"
                >
                  🌲 Tree
                </button>
                
                {/* Row 2: Specialized Analysis Layouts */}
                <button
                  onClick={() => applyLayout("family")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-pink-600/20 text-pink-200 hover:bg-pink-600/30" 
                      : "bg-pink-700/80 text-white hover:bg-pink-800/80"
                  }`}
                  title="Kinship mapping — familial ties, nepotism webs, dynasties"
                >
                  👪 Family
                </button>
                <button
                  onClick={() => applyLayout("timeline")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-blue-600/20 text-blue-200 hover:bg-blue-600/30" 
                      : "bg-blue-700/80 text-white hover:bg-blue-800/80"
                  }`}
                  title="Temporal progression — case evolution, incident reporting"
                >
                  ⏳ Timeline
                </button>
                <button
                  onClick={() => applyLayout("umbrella")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-indigo-600/20 text-indigo-200 hover:bg-indigo-600/30" 
                      : "bg-indigo-700/80 text-white hover:bg-indigo-800/80"
                  }`}
                  title="Category clustering — umbrella orgs, political influence"
                >
                  ☂️ Umbrella
                </button>
                
                {/* Row 3: Advanced Investigative Layouts */}
                <button
                  onClick={() => applyLayout("grid")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-cyan-600/20 text-cyan-200 hover:bg-cyan-600/30" 
                      : "bg-cyan-700/80 text-white hover:bg-cyan-800/80"
                  }`}
                  title="Spatial comparison — matrix analysis, category comparison"
                >
                  🧩 Grid
                </button>
                <button
                  onClick={() => applyLayout("circle")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-orange-600/20 text-orange-200 hover:bg-orange-600/30" 
                      : "bg-orange-700/80 text-white hover:bg-orange-800/80"
                  }`}
                  title="Cyclical operations — money laundering loops, echo chambers"
                >
                  🔁 Circle
                </button>
                <button
                  onClick={() => applyLayout("converge")}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-amber-600/20 text-amber-200 hover:bg-amber-600/30" 
                      : "bg-amber-700/80 text-white hover:bg-amber-800/80"
                  }`}
                  title="Source attribution — disinformation tracing, coordinated influence"
                >
                  �️ Converge
                </button>
              </div>
            </DraggablePod>
            )}

            {/* Advanced Tools Pod */}
            {getPodPosition('advanced-tools-pod') && (
            <DraggablePod
              id="advanced-tools-pod"
              title="Advanced Tools"
              icon="🔧"
              initialX={getPodPosition('advanced-tools-pod')!.x}
              initialY={getPodPosition('advanced-tools-pod')!.y}
            >
              <div className="grid grid-cols-2 gap-2 max-w-sm">
              <button
                  onClick={handleFenceCreate}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-blue-600/20 text-blue-200 hover:bg-blue-600/30" 
                      : "bg-blue-700/80 text-white hover:bg-blue-800/80"
                  }`}
                  title="Create fences and groupings for visual organization"
                >
                  🪢 Fence
                </button>
                <button
                  onClick={() => setIsTimelineOpen(true)}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-green-600/20 text-green-200 hover:bg-green-600/30" 
                      : "bg-green-700/80 text-white hover:bg-green-800/80"
                  }`}
                  title="Open timeline analysis and temporal sequencing"
                >
                  📅 Timeline
                </button>
                <button
                  onClick={() => setIsMotionCanvasOpen(true)}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-purple-600/20 text-purple-200 hover:bg-purple-600/30" 
                      : "bg-purple-700/80 text-white hover:bg-purple-800/80"
                  }`}
                  title="Interactive motion canvas for dynamic presentations"
                >
                  🎬 Motion
                </button>
                <button
                  onClick={() => {
                    try {
                      import('./utils/forensicTestScenario').then(module => {
                        module.createForensicTestScenario();
                        // Also create a sample fence with logo
                        setTimeout(() => {
                          module.createSampleFenceWithLogo();
                        }, 500);
                      });
                    } catch (error) {
                      console.error('Error loading test scenario:', error);
                    }
                  }}
                  className={`px-3 py-2 rounded text-xs font-medium transition-all duration-200 ${
                    theme === "dark" 
                      ? "bg-orange-600/20 text-orange-200 hover:bg-orange-600/30" 
                      : "bg-orange-700/80 text-white hover:bg-orange-800/80"
                  }`}
                  title="Load forensic test scenario with sample fence logo and info block"
                >
                  🔬 Test
                </button>
              </div>
            </DraggablePod>
            )}
            
            {/* Instructions overlay */}
            {nodeCount === 1 && (
              <div className={`absolute bottom-4 left-4 rounded-lg p-4 max-w-sm border z-50 ${
                theme === "dark" 
                  ? "bg-slate-900/90 border-slate-700" 
                  : "bg-stone-100/90 border-stone-300"
              }`}>
                <h4 className={`font-bold mb-2 ${theme === "dark" ? "text-sky-400" : "text-blue-600"}`}>
                  Welcome to MindForge OSINT!
                </h4>
                <ul className={`text-sm space-y-1 ${theme === "dark" ? "text-slate-300" : "text-stone-700"}`}>
                  <li>• Use the <strong>🎛️ Pods</strong> button to organize panels</li>
                  <li>• Use the <strong>right pod</strong> for layouts</li>
                  <li>• Click nodes to inspect details</li>
                  <li>• Right-click nodes to create branches</li>
                  <li>• Save projects with autosave 💾</li>
                </ul>
              </div>
            )}
            
            {/* DossierToggle Demo Pod */}
            {showDossierToggleDemo && (
              <DraggablePod
                id="dossier-toggle-demo"
                title="DossierToggle Demo"
                icon="🎯"
                initialX={20}
                initialY={120}
              >
                <div className="p-4 space-y-4">
                  <div className={`text-xs mb-3 ${
                    theme === "dark" ? "text-slate-400" : "text-stone-600"
                  }`}>
                    Compact toggle system for quick dossier access. Click module icons to preview data.
                  </div>
                  
                  {/* Close button */}
                  <button
                    onClick={() => setShowDossierToggleDemo(false)}
                    className={`absolute top-2 right-2 px-2 py-1 rounded text-xs ${
                      theme === "dark"
                        ? "bg-slate-700 hover:bg-slate-600 text-slate-300"
                        : "bg-stone-200 hover:bg-stone-300 text-stone-700"
                    }`}
                  >
                    ✕
                  </button>
                  
                  {/* Demo Dossier with Toggle */}
                  <div className={`rounded-lg border p-3 ${
                    theme === "dark" 
                      ? "bg-slate-800/50 border-slate-600" 
                      : "bg-white border-stone-200"
                  }`}>
                    <div className={`text-sm font-semibold mb-2 ${
                      theme === "dark" ? "text-slate-200" : "text-stone-800"
                    }`}>
                      John Doe - Person Entity
                    </div>
                    
                    <DossierToggle
                      dossier={(() => {
                        const demo = createDefaultDossier('demo-node', 'John Doe');
                        demo.notes = [
                          { id: '1', author: 'System', content: 'Software engineer at TechCorp', timestamp: new Date().toISOString(), isPinned: true },
                          { id: '2', author: 'System', content: 'Lives in San Francisco, CA', timestamp: new Date().toISOString(), isPinned: false },
                          { id: '3', author: 'System', content: 'Attended Stanford University 2015-2019', timestamp: new Date().toISOString(), isPinned: false }
                        ];
                        demo.media.images = [
                          'https://via.placeholder.com/150/0891b2/ffffff?text=Profile',
                          'https://via.placeholder.com/150/0891b2/ffffff?text=Office',
                          'https://via.placeholder.com/150/0891b2/ffffff?text=Event'
                        ];
                        demo.references = [
                          { id: '1', title: 'LinkedIn Profile', url: 'https://linkedin.com/in/johndoe', category: 'social', addedAt: new Date().toISOString() },
                          { id: '2', title: 'GitHub Account', url: 'https://github.com/johndoe', category: 'social', addedAt: new Date().toISOString() },
                          { id: '3', title: 'Company Bio', url: 'https://techcorp.com/team/johndoe', category: 'other', addedAt: new Date().toISOString() }
                        ];
                        demo.timeline = [
                          { id: '1', type: 'custom', description: 'Graduated from Stanford University', timestamp: '2019-06-15T00:00:00.000Z' },
                          { id: '2', type: 'custom', description: 'Started at TechCorp as Junior Developer', timestamp: '2019-07-01T00:00:00.000Z' },
                          { id: '3', type: 'custom', description: 'Promoted to Senior Engineer', timestamp: '2021-03-15T00:00:00.000Z' },
                          { id: '4', type: 'custom', description: 'Speaking at Tech Conference', timestamp: '2023-01-10T00:00:00.000Z' }
                        ];
                        return demo;
                      })()}
                      onUpdate={(updates) => {
                        console.log('Dossier updated:', updates);
                      }}
                    />
                  </div>
                  
                  <div className={`text-xs italic ${
                    theme === "dark" ? "text-slate-500" : "text-stone-500"
                  }`}>
                    💡 Tip: Toggle shows first 3 notes, 6 media items, 5 links, and 5 timeline events. Check console for updates.
                  </div>
                </div>
              </DraggablePod>
            )}
          </div>

          {/* Event Inspector Panel */}
          <EventInspector
            event={selectedEvent}
            onClose={() => selectEvent(null)}
          />
        </main>

        {/* Project Manager Modal */}
        <ProjectManager
          isOpen={isProjectManagerOpen}
          onClose={() => setIsProjectManagerOpen(false)}
        />

        {/* Storage Migration Manager */}
        {showMigrationManager && (
          <StorageMigrationManager onClose={() => setShowMigrationManager(false)} />
        )}

        {/* Project Persistence Test */}
        {showPersistenceTest && (
          <ProjectPersistenceTest onClose={() => setShowPersistenceTest(false)} />
        )}

        {/* Debug Components (Always Active in Background) */}
        {showDebugMode && (
          <>
            <LocalStorageDebugger />
            <FileManagementStatus />
          </>
        )}

        {/* File Management System */}
        <FileManagementSystem 
          isOpen={showFileManager}
          onClose={() => setShowFileManager(false)}
        />

        {/* Advanced Tool Panels */}
        <TimelinePanel isOpen={isTimelineOpen} onClose={() => setIsTimelineOpen(false)} />
        <MotionCanvasPanel isOpen={isMotionCanvasOpen} onClose={() => setIsMotionCanvasOpen(false)} />
        {isFencePanelOpen && (
          <FenceCreationPanel
            isOpen={isFencePanelOpen}
            onClose={() => setIsFencePanelOpen(false)}
            onCreateFence={(params: FenceCreationParams) => {
              addFence(params);
              setIsFencePanelOpen(false);
            }}
            mousePosition={{ x: 400, y: 300 }} // Default position
          />
        )}

        {/* Node Dossier Panel */}
        {selectedNodeForDossier && (
          <NodeDossierPanel
            nodeId={selectedNodeForDossier}
            nodeName={nodes.find(n => n.id === selectedNodeForDossier)?.data?.label || 'Unknown Node'}
            onClose={() => setSelectedNodeForDossier(null)}
          />
        )}

        {/* Save Project Dialog */}
        {showSaveDialog && (
          <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-[999]">
            <div 
              ref={saveDialogRef}
              className={`rounded-xl shadow-2xl border p-6 w-[500px] ${
                theme === "dark" 
                  ? "bg-slate-800/100 border-slate-600" 
                  : "bg-white/100 border-stone-300"
              }`}
            >
              <h2 className={`text-xl font-bold mb-4 ${
                theme === "dark" ? "text-slate-100" : "text-stone-900"
              }`}>
                💾 Save Project
              </h2>
              
              <div className="mb-6">
                <label className={`block text-sm font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-stone-700"
                }`}>
                  Project Name
                </label>
                <input
                  type="text"
                  value={projectName}
                  onChange={(e) => setProjectName(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      handleSaveProject();
                    } else if (e.key === 'Escape') {
                      setShowSaveDialog(false);
                    }
                  }}
                  placeholder={currentProjectName || "Enter project name..."}
                  autoFocus
                  className={`w-full px-4 py-2 rounded-lg border focus:outline-none focus:ring-2 ${
                    theme === "dark"
                      ? "bg-slate-700 border-slate-600 text-slate-100 focus:ring-blue-500"
                      : "bg-white border-stone-300 text-stone-900 focus:ring-blue-500"
                  }`}
                />
                {currentProjectName && (
                  <p className={`text-xs mt-1 ${
                    theme === "dark" ? "text-slate-400" : "text-stone-600"
                  }`}>
                    Currently editing: {currentProjectName}
                  </p>
                )}
              </div>

              <div className={`mb-4 p-3 rounded-lg ${
                theme === "dark" ? "bg-slate-700/50" : "bg-stone-100"
              }`}>
                <div className={`text-sm ${
                  theme === "dark" ? "text-slate-300" : "text-stone-700"
                }`}>
                  <div className="flex justify-between mb-1">
                    <span>Nodes:</span>
                    <span className="font-mono font-bold">{nodes.length}</span>
                  </div>
                  <div className="flex justify-between mb-1">
                    <span>Edges:</span>
                    <span className="font-mono font-bold">{edges.length}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Fences:</span>
                    <span className="font-mono font-bold">{fences.length}</span>
                  </div>
                </div>
              </div>

              <div className="flex gap-3">
                <button
                  onClick={handleSaveProject}
                  className={`flex-1 px-4 py-2 rounded-lg font-medium transition-all ${
                    theme === "dark"
                      ? "bg-blue-600 text-white hover:bg-blue-700"
                      : "bg-blue-600 text-white hover:bg-blue-700"
                  }`}
                >
                  💾 Save Project
                </button>
                <button
                  onClick={() => {
                    setShowSaveDialog(false);
                    setProjectName('');
                  }}
                  className={`px-4 py-2 rounded-lg font-medium transition-all ${
                    theme === "dark"
                      ? "bg-slate-700 text-slate-200 hover:bg-slate-600"
                      : "bg-stone-200 text-stone-800 hover:bg-stone-300"
                  }`}
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Load Project Dialog */}
        {showLoadDialog && (
          <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-[999]">
            <div 
              ref={loadDialogRef}
              className={`rounded-xl shadow-2xl border p-6 w-[600px] max-h-[80vh] flex flex-col ${
                theme === "dark" 
                  ? "bg-slate-800/100 border-slate-600" 
                  : "bg-white/100 border-stone-300"
              }`}
            >
              <h2 className={`text-xl font-bold mb-4 ${
                theme === "dark" ? "text-slate-100" : "text-stone-900"
              }`}>
                📂 Load Project
              </h2>

              <div className="flex-1 overflow-y-auto mb-4 pr-2">
                {getAllProjects().length === 0 ? (
                  <div className={`text-center py-12 ${
                    theme === "dark" ? "text-slate-400" : "text-stone-600"
                  }`}>
                    <div className="text-4xl mb-2">📁</div>
                    <p>No saved projects yet</p>
                    <p className="text-sm mt-1">Save your first project to get started</p>
                  </div>
                ) : (
                  <div className="space-y-2">
                    {getAllProjects().map((project) => (
                      <div
                        key={project.name}
                        className={`p-4 rounded-lg border cursor-pointer transition-all hover:shadow-lg ${
                          theme === "dark"
                            ? "bg-slate-700/50 border-slate-600 hover:bg-slate-700 hover:border-blue-500"
                            : "bg-stone-50 border-stone-300 hover:bg-stone-100 hover:border-blue-500"
                        } ${currentProjectName === project.name ? 'ring-2 ring-blue-500' : ''}`}
                      >
                        <div className="flex items-start justify-between">
                          <div className="flex-1" onClick={() => handleLoadProject(project.name)}>
                            <h3 className={`font-bold text-lg mb-1 ${
                              theme === "dark" ? "text-slate-100" : "text-stone-900"
                            }`}>
                              {project.name}
                              {currentProjectName === project.name && (
                                <span className="ml-2 text-xs bg-blue-500 text-white px-2 py-1 rounded">
                                  Current
                                </span>
                              )}
                            </h3>
                            <div className={`text-xs mb-2 ${
                              theme === "dark" ? "text-slate-400" : "text-stone-600"
                            }`}>
                              {new Date(project.timestamp).toLocaleString()}
                            </div>
                            <div className={`flex gap-4 text-sm ${
                              theme === "dark" ? "text-slate-300" : "text-stone-700"
                            }`}>
                              <span>📊 {project.nodeCount} nodes</span>
                              <span>🔗 {project.edgeCount} edges</span>
                              <span>🏷️ {project.fenceCount} fences</span>
                            </div>
                          </div>
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              handleDeleteProject(project.name);
                            }}
                            className={`ml-3 px-3 py-1 rounded text-sm font-medium transition-all ${
                              theme === "dark"
                                ? "bg-red-600/20 text-red-200 hover:bg-red-600/30"
                                : "bg-red-100 text-red-700 hover:bg-red-200"
                            }`}
                            title="Delete project"
                          >
                            🗑️
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="flex gap-3 pt-4 border-t border-slate-600">
                <button
                  onClick={() => setShowLoadDialog(false)}
                  className={`flex-1 px-4 py-2 rounded-lg font-medium transition-all ${
                    theme === "dark"
                      ? "bg-slate-700 text-slate-200 hover:bg-slate-600"
                      : "bg-stone-200 text-stone-800 hover:bg-stone-300"
                  }`}
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </ReactFlowProvider>
  );
};

// Main App component with ThemeProvider
export default function App() {
  return (
    <ThemeProvider>
      <AppContent />
    </ThemeProvider>
  );
}
