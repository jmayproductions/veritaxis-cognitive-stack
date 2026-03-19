import React, { useState, useEffect } from 'react';
import { useProjectManager, SavedProject, AutosaveCheckpoint } from '../hooks/useProjectManager';
import { useOSINTGraphStore } from '../hooks/useGraphStore';
import { useAutosave } from '../hooks/useAutosave';
import { exportProjectFile, importProjectFile } from '../utils/exportUtils';
import { debugProjectStorage, createTestProject, clearAllProjectData } from '../utils/debugStorage';

interface ProjectManagerProps {
  isOpen: boolean;
  onClose: () => void;
}

const ProjectManager: React.FC<ProjectManagerProps> = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState<'projects' | 'autosaves' | 'settings'>('projects');
  const [showNewProjectForm, setShowNewProjectForm] = useState(false);
  const [showRenameForm, setShowRenameForm] = useState<string | null>(null);
  const [newProjectName, setNewProjectName] = useState('');
  const [newProjectDescription, setNewProjectDescription] = useState('');
  const [searchQuery, setSearchQuery] = useState('');

  const {
    projects,
    currentProjectId,
    currentProjectName,
    currentProjectDescription,
    lastSaved,
    autosaveEnabled,
    autosaveInterval,
    maxAutosaveCount,
    autosaveCheckpoints,
    createNewProject,
    saveProject,
    loadProject,
    deleteProject,
    duplicateProject,
    updateProjectMetadata,
    getAutosaveCheckpoints,
    loadAutosaveCheckpoint,
    deleteAutosaveCheckpoint,
    setAutosaveEnabled,
    setAutosaveInterval,
    setMaxAutosaveCount,
    setCurrentProject
  } = useProjectManager();

  const { nodes, edges, updateGraph } = useOSINTGraphStore();
  const { manualSave, hasUnsavedChanges } = useAutosave();

  // Expose debug functions globally for console access
  useEffect(() => {
    if (typeof window !== 'undefined') {
      (window as any).mindforgeDebug = {
        debugStorage: debugProjectStorage,
        createTest: createTestProject,
        clearAll: clearAllProjectData
      };
      console.log('MindForge debug functions available: window.mindforgeDebug');
    }
  }, []);

  if (!isOpen) return null;

  const handleCreateProject = () => {
    if (newProjectName.trim()) {
      const projectId = createNewProject(
        newProjectName.trim(),
        newProjectDescription.trim() || 'No description',
        { nodes, edges }
      );
      setShowNewProjectForm(false);
      setNewProjectName('');
      setNewProjectDescription('');
      console.log(`Created new project: ${projectId}`);
    }
  };

  const handleLoadProject = (project: SavedProject) => {
    setCurrentProject(project.id, project.name, project.description);
    updateGraph(project.data);
    onClose();
  };

  const handleSaveCurrentProject = () => {
    if (currentProjectId) {
      saveProject(currentProjectId, { nodes, edges });
    }
  };

  const handleLoadAutosave = (checkpoint: AutosaveCheckpoint) => {
    updateGraph(checkpoint.data);
    onClose();
  };

  const handleExportProject = (project: SavedProject) => {
    exportProjectFile(project.data, project.name);
  };

  const handleImportProject = async () => {
    try {
      const importedData = await importProjectFile();
      if (importedData) {
        updateGraph(importedData);
        onClose();
      }
    } catch (error) {
      console.error('Failed to import project:', error);
      alert('Failed to import project file. Please check the file format.');
    }
  };

  const handleDeleteProject = (projectId: string) => {
    if (confirm('Are you sure you want to delete this project? This action cannot be undone.')) {
      deleteProject(projectId);
    }
  };

  const handleDuplicateProject = (projectId: string) => {
    const originalProject = projects.find(p => p.id === projectId);
    if (originalProject) {
      const newName = prompt('Enter name for duplicated project:', `${originalProject.name} (Copy)`);
      if (newName) {
        duplicateProject(projectId, newName);
      }
    }
  };

  const filteredProjects = projects.filter(project =>
    project.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
    project.description.toLowerCase().includes(searchQuery.toLowerCase())
  );

  const currentProjectAutosaves = currentProjectId ? getAutosaveCheckpoints(currentProjectId) : [];

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50" onClick={onClose}>
      <div 
        className="bg-slate-900 border border-slate-600 rounded-lg shadow-xl max-w-6xl w-full max-h-[90vh] overflow-hidden panel crt-screen"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="p-4 border-b border-slate-600 flex justify-between items-center">
          <div className="flex items-center gap-4">
            <h2 className="text-xl font-bold text-primary">🗂️ Project Manager</h2>
            {currentProjectId && (
              <div className="text-sm text-slate-300">
                <span className="text-accent-primary">{currentProjectName}</span>
                {hasUnsavedChanges && <span className="text-warning ml-2">● Unsaved changes</span>}
                {lastSaved && (
                  <span className="text-slate-400 ml-2">
                    Last saved: {new Date(lastSaved).toLocaleString()}
                  </span>
                )}
              </div>
            )}
          </div>
          
          <div className="flex gap-2">
            {currentProjectId && (
              <button
                onClick={handleSaveCurrentProject}
                className="px-3 py-1 bg-green-600 text-white rounded text-sm hover:bg-green-700 transition-colors interactive-glow"
              >
                💾 Save Current
              </button>
            )}
            <button
              onClick={manualSave}
              disabled={!currentProjectId}
              className="px-3 py-1 bg-blue-600 text-white rounded text-sm hover:bg-blue-700 disabled:opacity-50 transition-colors interactive-glow"
            >
              📋 Quick Save
            </button>
            <button
              onClick={onClose}
              className="px-3 py-1 bg-red-600 text-white rounded text-sm hover:bg-red-700 transition-colors"
            >
              ✕ Close
            </button>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-slate-600">
          {[
            { key: 'projects', label: '📁 Projects', icon: '📁' },
            { key: 'autosaves', label: '🔄 Autosaves', icon: '🔄' },
            { key: 'settings', label: '⚙️ Settings', icon: '⚙️' }
          ].map(tab => (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key as any)}
              className={`px-4 py-3 text-sm font-medium transition-colors interactive-glow ${
                activeTab === tab.key
                  ? 'bg-accent-primary text-black border-b-2 border-accent-secondary'
                  : 'text-slate-300 hover:text-white hover:bg-slate-800'
              }`}
            >
              {tab.icon} {tab.label}
            </button>
          ))}
        </div>

        {/* Content */}
        <div className="p-4 overflow-y-auto max-h-[60vh]">
          {/* Projects Tab */}
          {activeTab === 'projects' && (
            <div className="space-y-4">
              {/* Search and Actions */}
              <div className="flex gap-4 items-center">
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search projects..."
                  className="flex-1 bg-slate-800 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none"
                />
                <button
                  onClick={() => setShowNewProjectForm(true)}
                  className="px-4 py-2 bg-primary text-black rounded font-medium hover:bg-primary/90 transition-colors interactive-glow"
                >
                  ➕ New
                </button>
                <button
                  onClick={handleImportProject}
                  className="px-4 py-2 bg-accent-primary text-black rounded font-medium hover:bg-accent-primary/90 transition-colors interactive-glow"
                >
                  📁 Import
                </button>
              </div>

              {/* New Project Form */}
              {showNewProjectForm && (
                <div className="bg-slate-800 p-4 rounded border border-slate-600 space-y-3">
                  <h3 className="font-semibold text-accent-primary">Create New Project</h3>
                  <input
                    type="text"
                    value={newProjectName}
                    onChange={(e) => setNewProjectName(e.target.value)}
                    placeholder="Project name"
                    className="w-full bg-slate-700 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none"
                    autoFocus
                  />
                  <textarea
                    value={newProjectDescription}
                    onChange={(e) => setNewProjectDescription(e.target.value)}
                    placeholder="Project description (optional)"
                    rows={2}
                    className="w-full bg-slate-700 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none"
                  />
                  <div className="flex gap-2">
                    <button
                      onClick={handleCreateProject}
                      disabled={!newProjectName.trim()}
                      className="px-3 py-1 bg-green-600 text-white rounded text-sm hover:bg-green-700 disabled:opacity-50 transition-colors"
                    >
                      Create
                    </button>
                    <button
                      onClick={() => {
                        setShowNewProjectForm(false);
                        setNewProjectName('');
                        setNewProjectDescription('');
                      }}
                      className="px-3 py-1 bg-gray-600 text-white rounded text-sm hover:bg-gray-700 transition-colors"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              )}

              {/* Projects List */}
              <div className="grid gap-3">
                {filteredProjects.length === 0 ? (
                  <div className="text-center py-8 text-slate-400">
                    {searchQuery ? 'No projects match your search.' : 'No projects yet. Create your first project!'}
                  </div>
                ) : (
                  filteredProjects.map(project => (
                    <div
                      key={project.id}
                      className={`bg-slate-800 p-4 rounded border transition-all hover:border-accent-primary ${
                        project.id === currentProjectId 
                          ? 'border-accent-primary bg-slate-700' 
                          : 'border-slate-600'
                      }`}
                    >
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <h3 className="font-semibold text-accent-primary">{project.name}</h3>
                          <p className="text-sm text-slate-300 mt-1">{project.description}</p>
                          <div className="flex gap-4 text-xs text-slate-400 mt-2">
                            <span>📊 {project.nodeCount} nodes, {project.edgeCount} edges</span>
                            <span>📅 Created: {new Date(project.createdAt).toLocaleDateString()}</span>
                            <span>🕒 Modified: {new Date(project.lastModified).toLocaleString()}</span>
                          </div>
                        </div>
                        
                        <div className="flex gap-2 ml-4">
                          <button
                            onClick={() => handleLoadProject(project)}
                            className="px-3 py-1 bg-blue-600 text-white rounded text-sm hover:bg-blue-700 transition-colors interactive-glow"
                          >
                            📂 Load
                          </button>
                          <button
                            onClick={() => handleExportProject(project)}
                            className="px-3 py-1 bg-green-600 text-white rounded text-sm hover:bg-green-700 transition-colors interactive-glow"
                          >
                            💾 Export
                          </button>
                          <button
                            onClick={() => handleDuplicateProject(project.id)}
                            className="px-3 py-1 bg-yellow-600 text-white rounded text-sm hover:bg-yellow-700 transition-colors"
                          >
                            📋 Copy
                          </button>
                          <button
                            onClick={() => handleDeleteProject(project.id)}
                            className="px-3 py-1 bg-red-600 text-white rounded text-sm hover:bg-red-700 transition-colors"
                          >
                            🗑️ Delete
                          </button>
                        </div>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}

          {/* Autosaves Tab */}
          {activeTab === 'autosaves' && (
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <h3 className="font-semibold text-accent-primary">
                  🔄 Autosave Checkpoints
                  {currentProjectId && ` (${currentProjectName})`}
                </h3>
                <span className="text-sm text-slate-400">
                  {currentProjectAutosaves.length} checkpoints
                </span>
              </div>

              {!currentProjectId ? (
                <div className="text-center py-8 text-slate-400">
                  Load a project to view its autosave checkpoints.
                </div>
              ) : currentProjectAutosaves.length === 0 ? (
                <div className="text-center py-8 text-slate-400">
                  No autosave checkpoints yet.
                </div>
              ) : (
                <div className="space-y-2">
                  {currentProjectAutosaves.map(checkpoint => (
                    <div
                      key={checkpoint.id}
                      className="bg-slate-800 p-3 rounded border border-slate-600 hover:border-accent-primary transition-colors"
                    >
                      <div className="flex justify-between items-center">
                        <div>
                          <div className="font-medium text-slate-200">{checkpoint.description}</div>
                          <div className="text-sm text-slate-400">
                            🕒 {new Date(checkpoint.timestamp).toLocaleString()}
                          </div>
                        </div>
                        <div className="flex gap-2">
                          <button
                            onClick={() => handleLoadAutosave(checkpoint)}
                            className="px-3 py-1 bg-blue-600 text-white rounded text-sm hover:bg-blue-700 transition-colors interactive-glow"
                          >
                            📂 Load
                          </button>
                          <button
                            onClick={() => deleteAutosaveCheckpoint(checkpoint.id)}
                            className="px-3 py-1 bg-red-600 text-white rounded text-sm hover:bg-red-700 transition-colors"
                          >
                            🗑️ Delete
                          </button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Settings Tab */}
          {activeTab === 'settings' && (
            <div className="space-y-6">
              <h3 className="font-semibold text-accent-primary">⚙️ Autosave Settings</h3>
              
              <div className="space-y-4">
                <div className="flex items-center gap-3">
                  <input
                    type="checkbox"
                    id="autosave-enabled"
                    checked={autosaveEnabled}
                    onChange={(e) => setAutosaveEnabled(e.target.checked)}
                    className="w-4 h-4 text-primary bg-slate-800 border-slate-600 rounded focus:ring-primary"
                  />
                  <label htmlFor="autosave-enabled" className="text-slate-200">
                    Enable automatic saving
                  </label>
                </div>

                <div className="space-y-2">
                  <label className="block text-sm text-slate-300">
                    Autosave interval: {autosaveInterval} minutes
                  </label>
                  <input
                    type="range"
                    min="1"
                    max="30"
                    value={autosaveInterval}
                    onChange={(e) => setAutosaveInterval(parseInt(e.target.value))}
                    disabled={!autosaveEnabled}
                    className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer"
                  />
                  <div className="flex justify-between text-xs text-slate-500">
                    <span>1 min</span>
                    <span>15 min</span>
                    <span>30 min</span>
                  </div>
                </div>

                <div className="space-y-2">
                  <label className="block text-sm text-slate-300">
                    Maximum autosave checkpoints: {maxAutosaveCount}
                  </label>
                  <input
                    type="range"
                    min="5"
                    max="50"
                    value={maxAutosaveCount}
                    onChange={(e) => setMaxAutosaveCount(parseInt(e.target.value))}
                    className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer"
                  />
                  <div className="flex justify-between text-xs text-slate-500">
                    <span>5</span>
                    <span>25</span>
                    <span>50</span>
                  </div>
                </div>
              </div>

              <div className="bg-orange-900/20 p-4 rounded border border-orange-600/30">
                <h4 className="font-medium text-orange-400 mb-3">🔧 Debug & Recovery Tools</h4>
                <div className="space-y-2">
                  <button
                    onClick={() => {
                      debugProjectStorage();
                      alert('Check browser console (F12) for storage debug info');
                    }}
                    className="w-full px-3 py-2 bg-blue-600/20 text-blue-300 border border-blue-600/30 rounded text-sm hover:bg-blue-600/30 transition-colors"
                  >
                    🔍 Debug Storage State
                  </button>
                  
                  <button
                    onClick={() => {
                      const test = createTestProject();
                      if (test) {
                        alert(`Test project created: ${test.name}`);
                        window.location.reload(); // Refresh to show new project
                      }
                    }}
                    className="w-full px-3 py-2 bg-green-600/20 text-green-300 border border-green-600/30 rounded text-sm hover:bg-green-600/30 transition-colors"
                  >
                    ➕ Create Test Project
                  </button>
                  
                  <button
                    onClick={() => {
                      clearAllProjectData();
                      window.location.reload();
                    }}
                    className="w-full px-3 py-2 bg-red-600/20 text-red-300 border border-red-600/30 rounded text-sm hover:bg-red-600/30 transition-colors"
                  >
                    🗑️ Clear All Data (Careful!)
                  </button>
                </div>
                <p className="text-xs text-orange-300 mt-2">
                  Use these tools if projects aren't saving or loading correctly
                </p>
              </div>

              <div className="bg-slate-800 p-4 rounded border border-slate-600">
                <h4 className="font-medium text-accent-primary mb-2">ℹ️ Information</h4>
                <ul className="text-sm text-slate-300 space-y-1">
                  <li>• Autosave automatically creates checkpoints of your work</li>
                  <li>• Projects are saved locally in your browser</li>
                  <li>• Old autosaves are automatically cleaned up when the limit is reached</li>
                  <li>• Use "Quick Save" to manually create a checkpoint anytime</li>
                </ul>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default ProjectManager;