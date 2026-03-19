import React, { useState, useEffect } from 'react';
import { useOSINTGraphStore } from '../hooks/useGraphStore';

interface SavedProject {
  id: string;
  name: string;
  lastModified: string;
  nodeCount: number;
}

export const QuickSaveLoadButtons: React.FC = () => {
  const { nodes, edges, fences, updateGraph } = useOSINTGraphStore();
  const [projects, setProjects] = useState<SavedProject[]>([]);
  const [showLoadMenu, setShowLoadMenu] = useState(false);
  const [saving, setSaving] = useState(false);
  const [loading, setLoading] = useState(false);
  const [lastSaveTime, setLastSaveTime] = useState<Date | null>(null);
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

  // Quick save current graph
  const handleQuickSave = async (silent = false) => {
    if (nodes.length === 0) {
      if (!silent) alert('Nothing to save - create some nodes first!');
      return;
    }

    setSaving(true);
    try {
      // Use existing project ID if we have one, otherwise create new
      const projectId = currentProjectId || `project-${Date.now()}`;
      const isNewProject = !currentProjectId;
      
      const response = await fetch('http://127.0.0.1:8000/projects/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          metadata: {
            id: projectId,
            name: isNewProject ? `Quick Save ${new Date().toLocaleString()}` : projects.find(p => p.id === projectId)?.name || 'Untitled',
            description: silent ? 'Auto-save' : 'Quick save from toolbar',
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
      
      // Set current project ID and last save time
      if (!currentProjectId) {
        setCurrentProjectId(projectId);
      }
      setLastSaveTime(new Date());
      
      if (!silent) {
        alert(`✅ Saved ${nodes.length} nodes to disk!\n${result.filePath}`);
      }
      refreshProjects();
    } catch (error) {
      console.error('❌ Save failed:', error);
      if (!silent) alert('❌ Failed to save project');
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
      setCurrentProjectId(projectId); // Track which project is loaded
      setLastSaveTime(new Date(project.metadata.lastModified));
      alert(`✅ Loaded "${project.metadata.name}"\n${project.data.nodes.length} nodes restored!`);
      setShowLoadMenu(false);
    } catch (error) {
      console.error('❌ Load failed:', error);
      alert('❌ Failed to load project');
    } finally {
      setLoading(false);
    }
  };

  // Keyboard shortcut: Ctrl+S to save
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault();
        handleQuickSave(false);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [nodes, edges, fences, currentProjectId]); // Re-bind when data changes

  // Auto-save every 5 minutes after first save
  useEffect(() => {
    if (!currentProjectId) {
      // No project created yet, skip auto-save
      return;
    }

    const interval = setInterval(() => {
      console.log('⏰ Auto-saving...');
      handleQuickSave(true); // Silent save
    }, 5 * 60 * 1000); // 5 minutes

    return () => clearInterval(interval);
  }, [currentProjectId, nodes, edges, fences]); // Re-setup interval when project or data changes

  // Delete a project
  const handleDelete = async (projectId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!confirm('Delete this project?')) return;
    
    try {
      await fetch(`http://127.0.0.1:8000/projects/delete/${projectId}`, {
        method: 'DELETE'
      });
      refreshProjects();
    } catch (error) {
      console.error('❌ Delete failed:', error);
    }
  };

  return (
    <div className="fixed top-4 right-4 z-50">
      {/* Last Save Indicator */}
      {lastSaveTime && (
        <div className="text-xs text-gray-500 dark:text-gray-400 text-right mb-1">
          Last saved: {lastSaveTime.toLocaleTimeString()}
          {currentProjectId && <span className="ml-2 text-green-500">● Auto-save on</span>}
        </div>
      )}
      
      <div className="flex gap-2">
        {/* Save Button */}
        <button
          onClick={() => handleQuickSave(false)}
          disabled={saving || nodes.length === 0}
          className={`px-4 py-2 rounded-lg font-semibold text-sm shadow-lg transition-all ${
            saving || nodes.length === 0
              ? 'bg-gray-400 cursor-not-allowed'
              : 'bg-green-500 hover:bg-green-600 text-white hover:shadow-xl'
          }`}
          title="Save current graph to disk (Ctrl+S)"
        >
          {saving ? '💾 Saving...' : `💾 Save (${nodes.length})`}
        </button>

      {/* Load Button */}
      <div className="relative">
        <button
          onClick={() => {
            setShowLoadMenu(!showLoadMenu);
            if (!showLoadMenu) refreshProjects();
          }}
          disabled={loading}
          className="px-4 py-2 rounded-lg font-semibold text-sm shadow-lg bg-blue-500 hover:bg-blue-600 text-white transition-all hover:shadow-xl"
          title="Load saved project from disk"
        >
          {loading ? '📂 Loading...' : `📂 Load (${projects.length})`}
        </button>

        {/* Load Menu Dropdown */}
        {showLoadMenu && (
          <div className="absolute right-0 mt-2 w-80 bg-white dark:bg-gray-800 rounded-lg shadow-2xl border border-gray-200 dark:border-gray-700 max-h-96 overflow-y-auto">
            <div className="p-3 border-b border-gray-200 dark:border-gray-700">
              <h3 className="font-bold text-gray-900 dark:text-white">Saved Projects</h3>
              <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                {projects.length} project(s) on disk
              </p>
            </div>

            {projects.length === 0 ? (
              <div className="p-8 text-center text-gray-500 dark:text-gray-400">
                <p>No saved projects yet</p>
                <p className="text-xs mt-2">Use the Save button to create one</p>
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
                      <div className="flex justify-between items-start">
                        <div className="flex-1 min-w-0">
                          <p className="font-semibold text-gray-900 dark:text-white truncate">
                            {project.name}
                          </p>
                          <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                            {new Date(project.lastModified).toLocaleString()}
                          </p>
                          <p className="text-xs text-blue-600 dark:text-blue-400 mt-1">
                            {project.nodeCount} nodes
                          </p>
                        </div>
                        <button
                          onClick={(e) => handleDelete(project.id, e)}
                          className="ml-2 p-1 text-red-500 hover:text-red-700 hover:bg-red-50 dark:hover:bg-red-900/20 rounded"
                          title="Delete project"
                        >
                          🗑️
                        </button>
                      </div>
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

export default QuickSaveLoadButtons;
