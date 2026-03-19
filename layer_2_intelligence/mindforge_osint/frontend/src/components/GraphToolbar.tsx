import React, { useState, useEffect } from 'react';
import { 
  Hand, 
  MousePointer2, 
  Link2, 
  Trash2, 
  Maximize2,
  ZoomIn,
  ZoomOut,
  Save,
  FolderOpen
} from 'lucide-react';
import { useReactFlow } from 'reactflow';
import { useOSINTGraphStore } from '../hooks/useGraphStore';

export type ToolMode = 'move' | 'select' | 'connect';

interface SavedProject {
  id: string;
  name: string;
  lastModified: string;
  nodeCount: number;
}

interface GraphToolbarProps {
  activeTool: ToolMode;
  onToolChange: (tool: ToolMode) => void;
  onDelete?: () => void;
  onFitView?: () => void;
}

const GraphToolbar: React.FC<GraphToolbarProps> = ({ 
  activeTool, 
  onToolChange, 
  onDelete,
  onFitView 
}) => {
  const reactFlowInstance = useReactFlow();
  const { nodes, edges, fences, updateGraph } = useOSINTGraphStore();
  const [projects, setProjects] = useState<SavedProject[]>([]);
  const [showLoadMenu, setShowLoadMenu] = useState(false);
  const [saving, setSaving] = useState(false);
  const [loading, setLoading] = useState(false);
  const [currentProjectId, setCurrentProjectId] = useState<string | null>(null);

  // Load project list
  const refreshProjects = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/projects/list');
      const data = await response.json();
      setProjects(data);
    } catch (error) {
      console.error('Failed to load project list:', error);
    }
  };

  useEffect(() => {
    refreshProjects();
  }, []);

  // Quick save
  const handleQuickSave = async () => {
    if (nodes.length === 0) {
      alert('Nothing to save - create some nodes first!');
      return;
    }

    setSaving(true);
    try {
      const projectId = currentProjectId || `project-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
      const isNewProject = !currentProjectId;
      
      const response = await fetch('http://127.0.0.1:8000/projects/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          metadata: {
            id: projectId,
            name: isNewProject ? `Quick Save ${new Date().toLocaleString()}` : projects.find(p => p.id === projectId)?.name || 'Untitled',
            description: 'Quick save from toolbar',
            createdAt: isNewProject ? new Date().toISOString() : projects.find(p => p.id === projectId)?.lastModified || new Date().toISOString(),
            lastModified: new Date().toISOString(),
            nodeCount: nodes.length,
            edgeCount: edges.length,
            fenceCount: fences?.length || 0
          },
          data: { nodes, edges, fences }
        })
      });
      
      const result = await response.json();
      console.log('✅ Saved:', result);
      
      if (!currentProjectId) {
        setCurrentProjectId(projectId);
      }
      
      alert(`✅ Saved ${nodes.length} nodes!`);
      refreshProjects();
    } catch (error) {
      console.error('❌ Save failed:', error);
      alert('❌ Failed to save project');
    } finally {
      setSaving(false);
    }
  };

  // Load a project
  const handleLoad = async (projectId: string) => {
    setLoading(true);
    try {
      const response = await fetch(`http://127.0.0.1:8000/projects/load/${projectId}`);
      const project = await response.json();
      
      updateGraph(project.data);
      setCurrentProjectId(projectId);
      alert(`✅ Loaded "${project.metadata.name}"\n${project.data.nodes.length} nodes restored!`);
      setShowLoadMenu(false);
    } catch (error) {
      console.error('❌ Load failed:', error);
      alert('❌ Failed to load project');
    } finally {
      setLoading(false);
    }
  };

  // Keyboard shortcut: Ctrl+S
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault();
        handleQuickSave();
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [nodes, edges, fences, currentProjectId]);

  const handleFitView = () => {
    reactFlowInstance.fitView({ padding: 0.2, duration: 400 });
    onFitView?.();
  };

  const handleZoomIn = () => {
    reactFlowInstance.zoomIn({ duration: 300 });
  };

  const handleZoomOut = () => {
    reactFlowInstance.zoomOut({ duration: 300 });
  };

  const tools = [
    {
      id: 'move' as ToolMode,
      icon: Hand,
      label: 'Move Canvas (H)',
      tooltip: 'Pan and navigate the canvas'
    },
    {
      id: 'select' as ToolMode,
      icon: MousePointer2,
      label: 'Select (V)',
      tooltip: 'Select nodes and edges with marquee'
    },
    {
      id: 'connect' as ToolMode,
      icon: Link2,
      label: 'Connect (C)',
      tooltip: 'Create connections between nodes'
    }
  ];

  return (
    <div className="graph-toolbar">
      {/* Tool Selection Buttons */}
      <div className="toolbar-section">
        {tools.map((tool) => {
          const Icon = tool.icon;
          const isActive = activeTool === tool.id;
          
          return (
            <button
              key={tool.id}
              className={`toolbar-button ${isActive ? 'active' : ''}`}
              onClick={() => onToolChange(tool.id)}
              title={tool.tooltip}
              aria-label={tool.label}
            >
              <Icon size={20} />
            </button>
          );
        })}
      </div>

      {/* Divider */}
      <div className="toolbar-divider" />

      {/* Action Buttons */}
      <div className="toolbar-section">
        <button
          className="toolbar-button action-button"
          onClick={onDelete}
          title="Delete Selected (Delete)"
          aria-label="Delete Selected"
        >
          <Trash2 size={20} />
        </button>
      </div>

      {/* Divider */}
      <div className="toolbar-divider" />

      {/* View Controls */}
      <div className="toolbar-section">
        <button
          className="toolbar-button view-button"
          onClick={handleZoomIn}
          title="Zoom In (+)"
          aria-label="Zoom In"
        >
          <ZoomIn size={20} />
        </button>
        <button
          className="toolbar-button view-button"
          onClick={handleZoomOut}
          title="Zoom Out (-)"
          aria-label="Zoom Out"
        >
          <ZoomOut size={20} />
        </button>
        <button
          className="toolbar-button view-button"
          onClick={handleFitView}
          title="Fit View (Ctrl+F)"
          aria-label="Fit View"
        >
          <Maximize2 size={20} />
        </button>
      </div>

      {/* Divider */}
      <div className="toolbar-divider" />

      {/* Save/Load Buttons */}
      <div className="toolbar-section">
        <button
          className={`toolbar-button ${saving || nodes.length === 0 ? 'opacity-50 cursor-not-allowed' : 'hover:bg-green-500/20'}`}
          onClick={handleQuickSave}
          disabled={saving || nodes.length === 0}
          title="Save (Ctrl+S)"
          aria-label="Save Project"
        >
          <Save size={20} />
        </button>

        <div className="relative">
          <button
            className={`toolbar-button ${loading ? 'opacity-50' : 'hover:bg-blue-500/20'}`}
            onClick={() => {
              setShowLoadMenu(!showLoadMenu);
              if (!showLoadMenu) refreshProjects();
            }}
            disabled={loading}
            title="Load Project"
            aria-label="Load Project"
          >
            <FolderOpen size={20} />
          </button>

          {/* Load Menu Dropdown */}
          {showLoadMenu && (
            <div className="absolute left-0 top-full mt-2 w-80 bg-white dark:bg-gray-800 rounded-lg shadow-2xl border border-gray-200 dark:border-gray-700 max-h-96 overflow-y-auto z-50">
              <div className="p-3 border-b border-gray-200 dark:border-gray-700">
                <h3 className="font-bold text-gray-900 dark:text-white text-sm">Saved Projects</h3>
                <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  {projects.length} project(s) available
                </p>
              </div>

              {projects.length === 0 ? (
                <div className="p-6 text-center text-gray-500 dark:text-gray-400 text-sm">
                  <p>No saved projects yet</p>
                </div>
              ) : (
                <div className="divide-y divide-gray-200 dark:divide-gray-700">
                  {projects
                    .sort((a, b) => new Date(b.lastModified).getTime() - new Date(a.lastModified).getTime())
                    .map((project) => (
                      <div
                        key={project.id}
                        className="p-3 hover:bg-gray-50 dark:hover:bg-gray-700 cursor-pointer transition-colors"
                        onClick={() => handleLoad(project.id)}
                      >
                        <p className="font-semibold text-gray-900 dark:text-white text-sm truncate">
                          {project.name}
                        </p>
                        <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                          {new Date(project.lastModified).toLocaleString()}
                        </p>
                        <p className="text-xs text-blue-600 dark:text-blue-400 mt-1">
                          {project.nodeCount} nodes
                        </p>
                      </div>
                    ))}
                </div>
              )}

              <div className="p-2 bg-gray-50 dark:bg-gray-900 border-t border-gray-200 dark:border-gray-700">
                <button
                  onClick={() => setShowLoadMenu(false)}
                  className="w-full px-3 py-1 text-xs text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white"
                >
                  Close
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default GraphToolbar;

