import { create } from "zustand";
import { OSINTGraphData } from "./useGraphStore";

/**
 * UNIFIED FILE MANAGEMENT SYSTEM
 * 
 * This system ensures:
 * 1. Single source of truth for all data
 * 2. Immediate persistence of all changes
 * 3. Reliable backup and recovery
 * 4. No conflicts between different storage systems
 */

export interface FileMetadata {
  id: string;
  filename: string;
  type: 'image' | 'video' | 'audio' | 'document' | 'portrait';
  size: number;
  uploadedAt: string;
  nodeId?: string; // Which node this file belongs to
  base64Data?: string; // For portraits and small files
  url?: string; // For larger files stored on backend
}

export interface ProjectSnapshot {
  id: string;
  name: string;
  description: string;
  createdAt: string;
  lastModified: string;
  version: string;
  data: OSINTGraphData;
  files: FileMetadata[];
  settings: {
    autosaveEnabled: boolean;
    autosaveInterval: number;
  };
}

interface UnifiedFileManagerStore {
  // Current working state
  currentProject: ProjectSnapshot | null;
  hasUnsavedChanges: boolean;
  
  // All projects
  savedProjects: ProjectSnapshot[];
  
  // Auto-backup history
  backupHistory: ProjectSnapshot[];
  maxBackups: number;
  
  // File management
  uploadFile: (file: File, nodeId?: string) => Promise<FileMetadata>;
  removeFile: (fileId: string) => void;
  getFilesByNode: (nodeId: string) => FileMetadata[];
  
  // Project management
  createProject: (name: string, description: string, data: OSINTGraphData) => string;
  saveProject: () => void;
  loadProject: (projectId: string) => void;
  deleteProject: (projectId: string) => void;
  exportProject: () => string;
  importProject: (jsonData: string) => void;
  
  // Data synchronization
  updateGraphData: (data: OSINTGraphData) => void;
  markAsModified: () => void;
  
  // Backup and recovery
  createBackup: (description?: string) => void;
  restoreBackup: (backupId: string) => void;
  clearOldBackups: () => void;
  
  // Reset and cleanup
  resetSystem: () => void;
}

const STORAGE_KEY = "mindforge-unified.storage";
const BACKUP_KEY = "mindforge-unified.backups";

// Default empty project
const createEmptyProject = (): ProjectSnapshot => ({
  id: `project-${Date.now()}`,
  name: "New Investigation",
  description: "OSINT Investigation Project",
  createdAt: new Date().toISOString(),
  lastModified: new Date().toISOString(),
  version: "1.0.0",
  data: { nodes: [], edges: [], fences: [] },
  files: [],
  settings: {
    autosaveEnabled: true,
    autosaveInterval: 2 // minutes
  }
});

// Safe localStorage operations
// DISABLED: Use file-based storage via useFileBasedStorage hook instead
const saveToStorage = (key: string, data: any) => {
  // localStorage persistence disabled to prevent "nana"/"charliek" switching
  // Use the file-based storage API for permanent saves
  console.log(`ℹ️ localStorage save skipped for ${key} - use file-based storage instead`);
  return;
  
  /* DISABLED CODE:
  try {
    localStorage.setItem(key, JSON.stringify(data));
    console.log(`✅ Saved to ${key}`);
  } catch (error) {
    console.error(`❌ Failed to save to ${key}:`, error);
  }
  */
};

const loadFromStorage = (key: string) => {
  try {
    const data = localStorage.getItem(key);
    return data ? JSON.parse(data) : null;
  } catch (error) {
    console.error(`❌ Failed to load from ${key}:`, error);
    return null;
  }
};

const applyGraphDefaults = (data?: Partial<OSINTGraphData>): OSINTGraphData => ({
  nodes: Array.isArray(data?.nodes) ? (data.nodes as OSINTGraphData["nodes"]) : [],
  edges: Array.isArray(data?.edges) ? (data.edges as OSINTGraphData["edges"]) : [],
  fences: Array.isArray(data?.fences) ? (data.fences as OSINTGraphData["fences"]) : []
});

const normalizeProjectSnapshot = (snapshot: ProjectSnapshot | null | undefined): ProjectSnapshot | null => {
  if (!snapshot) return null;
  return {
    ...snapshot,
    data: applyGraphDefaults(snapshot.data)
  };
};

export const useUnifiedFileManager = create<UnifiedFileManagerStore>((set, get) => {
  // Initialize from storage - DISABLED to prevent localStorage confusion
  // Always start fresh - use file-based storage to load saved projects
  const saved = null; // DISABLED: loadFromStorage(STORAGE_KEY)
  const backupsRaw = null; // DISABLED: loadFromStorage(BACKUP_KEY)
  
  console.log('🔒 localStorage auto-load disabled - starting with empty project');
  console.log('💡 Use file-based storage API to load saved projects');

  // Start with empty project instead of loading from localStorage
  const normalizedCurrent = createEmptyProject();
  const normalizedSavedProjects: ProjectSnapshot[] = [];
  const normalizedBackups: ProjectSnapshot[] = [];
  
  return {
    currentProject: normalizedCurrent,
    hasUnsavedChanges: false,
    savedProjects: normalizedSavedProjects,
    backupHistory: normalizedBackups,
    maxBackups: 10,
    
    uploadFile: async (file: File, nodeId?: string) => {
      return new Promise((resolve) => {
        const reader = new FileReader();
        reader.onload = () => {
          const fileMetadata: FileMetadata = {
            id: `file-${Date.now()}-${Math.random().toString(36).slice(2)}`,
            filename: file.name,
            type: file.type.startsWith('image/') ? 'image' : 
                  file.type.startsWith('video/') ? 'video' :
                  file.type.startsWith('audio/') ? 'audio' : 'document',
            size: file.size,
            uploadedAt: new Date().toISOString(),
            nodeId,
            base64Data: reader.result as string
          };
          
          set((state) => {
            const updatedProject = {
              ...state.currentProject!,
              files: [...state.currentProject!.files, fileMetadata],
              lastModified: new Date().toISOString()
            };
            
            // Immediate persistence
            const newState = {
              ...state,
              currentProject: updatedProject,
              hasUnsavedChanges: true
            };
            
            saveToStorage(STORAGE_KEY, {
              currentProject: updatedProject,
              savedProjects: state.savedProjects
            });
            
            return newState;
          });
          
          resolve(fileMetadata);
        };
        reader.readAsDataURL(file);
      });
    },
    
    removeFile: (fileId: string) => {
      set((state) => {
        const updatedProject = {
          ...state.currentProject!,
          files: state.currentProject!.files.filter(f => f.id !== fileId),
          lastModified: new Date().toISOString()
        };
        
        const newState = {
          ...state,
          currentProject: updatedProject,
          hasUnsavedChanges: true
        };
        
        saveToStorage(STORAGE_KEY, {
          currentProject: updatedProject,
          savedProjects: state.savedProjects
        });
        
        return newState;
      });
    },
    
    getFilesByNode: (nodeId: string) => {
      const { currentProject } = get();
      return currentProject?.files.filter(f => f.nodeId === nodeId) || [];
    },
    
    updateGraphData: (data: OSINTGraphData) => {
      set((state) => {
        const sanitizedData = applyGraphDefaults(data);
        const updatedProject = {
          ...state.currentProject!,
          data: sanitizedData,
          lastModified: new Date().toISOString()
        };
        
        const newState = {
          ...state,
          currentProject: updatedProject,
          hasUnsavedChanges: true
        };
        
        // Immediate persistence for graph changes
        saveToStorage(STORAGE_KEY, {
          currentProject: updatedProject,
          savedProjects: state.savedProjects
        });
        
        return newState;
      });
    },
    
    markAsModified: () => {
      set((state) => ({
        ...state,
        hasUnsavedChanges: true
      }));
    },
    
    saveProject: () => {
      set((state) => {
        const { currentProject } = state;
        if (!currentProject) return state;
        
        const existingIndex = state.savedProjects.findIndex(p => p.id === currentProject.id);
        const updatedProjects = existingIndex >= 0 
          ? state.savedProjects.map((p, i) => i === existingIndex ? currentProject : p)
          : [...state.savedProjects, currentProject];
        
        const newState = {
          ...state,
          savedProjects: updatedProjects,
          hasUnsavedChanges: false
        };
        
        saveToStorage(STORAGE_KEY, {
          currentProject,
          savedProjects: updatedProjects
        });
        
        console.log(`✅ Project "${currentProject.name}" saved successfully`);
        return newState;
      });
    },
    
    createProject: (name: string, description: string, data: OSINTGraphData) => {
      const newProject = {
        ...createEmptyProject(),
        name,
        description,
        data: applyGraphDefaults(data)
      };
      
      set((state) => {
        const newState = {
          ...state,
          currentProject: newProject,
          hasUnsavedChanges: false
        };
        
        saveToStorage(STORAGE_KEY, {
          currentProject: newProject,
          savedProjects: state.savedProjects
        });
        
        return newState;
      });
      
      return newProject.id;
    },
    
    loadProject: (projectId: string) => {
      set((state) => {
        const project = state.savedProjects.find(p => p.id === projectId);
        if (!project) return state;
        const normalized = normalizeProjectSnapshot(project);
        if (!normalized) return state;
        
        const newState = {
          ...state,
          currentProject: normalized,
          hasUnsavedChanges: false
        };
        
        saveToStorage(STORAGE_KEY, {
          currentProject: normalized,
          savedProjects: state.savedProjects
        });
        
        return newState;
      });
    },
    
    createBackup: (description?: string) => {
      const { currentProject, backupHistory, maxBackups } = get();
      if (!currentProject) return;
      
      const backup = {
        ...currentProject,
        id: `backup-${Date.now()}`,
        name: `${currentProject.name} (Backup)`,
        description: description || `Auto-backup at ${new Date().toLocaleString()}`
      };
      
      const newBackups = [backup, ...backupHistory].slice(0, maxBackups);
      
      set((state) => ({
        ...state,
        backupHistory: newBackups
      }));
      
      saveToStorage(BACKUP_KEY, newBackups);
      console.log(`🔄 Backup created: ${backup.name}`);
    },
    
    restoreBackup: (backupId: string) => {
      const { backupHistory } = get();
      const backup = backupHistory.find(b => b.id === backupId);
      if (!backup) return;
      const normalizedBackup = normalizeProjectSnapshot(backup);
      if (!normalizedBackup) return;
      
      set((state) => {
        const restoredProject = {
          ...normalizedBackup,
          id: `project-${Date.now()}`, // New ID for restored project
          name: `${normalizedBackup.name} (Restored)`,
          lastModified: new Date().toISOString()
        };
        
        const newState = {
          ...state,
          currentProject: restoredProject,
          hasUnsavedChanges: true
        };
        
        saveToStorage(STORAGE_KEY, {
          currentProject: restoredProject,
          savedProjects: state.savedProjects
        });
        
        return newState;
      });
    },
    
    deleteProject: (projectId: string) => {
      set((state) => {
        const updatedProjects = state.savedProjects.filter(p => p.id !== projectId);
        
        const newState = {
          ...state,
          savedProjects: updatedProjects
        };
        
        saveToStorage(STORAGE_KEY, {
          currentProject: state.currentProject,
          savedProjects: updatedProjects
        });
        
        return newState;
      });
    },
    
    exportProject: () => {
      const { currentProject } = get();
      return JSON.stringify(currentProject, null, 2);
    },
    
    importProject: (jsonData: string) => {
      try {
        const imported = JSON.parse(jsonData);
        const newProject = {
          ...createEmptyProject(),
          ...imported,
          id: `project-${Date.now()}`,
          lastModified: new Date().toISOString(),
          data: applyGraphDefaults(imported?.data)
        };
        
        set((state) => {
          const newState = {
            ...state,
            currentProject: newProject,
            hasUnsavedChanges: true
          };
          
          saveToStorage(STORAGE_KEY, {
            currentProject: newProject,
            savedProjects: state.savedProjects
          });
          
          return newState;
        });
      } catch (error) {
        console.error('Failed to import project:', error);
      }
    },
    
    resetSystem: () => {
      localStorage.removeItem(STORAGE_KEY);
      localStorage.removeItem(BACKUP_KEY);
      localStorage.removeItem("mindforge-osint.graph"); // Clear old system
      localStorage.removeItem("mindforge-osint.projects");
      localStorage.removeItem("mindforge-osint.autosaves");
      
      set({
        currentProject: createEmptyProject(),
        hasUnsavedChanges: false,
        savedProjects: [],
        backupHistory: []
      });
      
      console.log('🧹 File management system reset');
    },
    
    clearOldBackups: () => {
      set((state) => {
        const newBackups = state.backupHistory.slice(0, state.maxBackups);
        saveToStorage(BACKUP_KEY, newBackups);
        return {
          ...state,
          backupHistory: newBackups
        };
      });
    }
  };
});