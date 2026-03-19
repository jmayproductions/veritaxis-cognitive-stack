import { create } from "zustand";
import { OSINTGraphData } from "./useGraphStore";

export interface ProjectMetadata {
  id: string;
  name: string;
  description: string;
  createdAt: string;
  lastModified: string;
  version: string;
  nodeCount: number;
  edgeCount: number;
}

export interface SavedProject extends ProjectMetadata {
  data: OSINTGraphData;
}

export interface AutosaveCheckpoint {
  id: string;
  projectId: string;
  timestamp: string;
  data: OSINTGraphData;
  description: string;
}

interface ProjectManagerStore {
  // Project management
  projects: SavedProject[];
  currentProjectId: string | null;
  currentProjectName: string;
  currentProjectDescription: string;
  lastSaved: string | null;
  
  // Autosave settings
  autosaveEnabled: boolean;
  autosaveInterval: number; // minutes
  maxAutosaveCount: number;
  autosaveCheckpoints: AutosaveCheckpoint[];
  
  // Actions
  createNewProject: (name: string, description: string, data: OSINTGraphData) => string;
  saveProject: (projectId: string, data: OSINTGraphData) => void;
  loadProject: (projectId: string) => SavedProject | null;
  deleteProject: (projectId: string) => void;
  duplicateProject: (projectId: string, newName: string) => string;
  updateProjectMetadata: (projectId: string, name: string, description: string) => void;
  
  // Autosave
  createAutosaveCheckpoint: (projectId: string, data: OSINTGraphData, description?: string) => void;
  getAutosaveCheckpoints: (projectId: string) => AutosaveCheckpoint[];
  loadAutosaveCheckpoint: (checkpointId: string) => AutosaveCheckpoint | null;
  deleteAutosaveCheckpoint: (checkpointId: string) => void;
  cleanupOldAutosaves: (projectId: string) => void;
  
  // Settings
  setAutosaveEnabled: (enabled: boolean) => void;
  setAutosaveInterval: (minutes: number) => void;
  setMaxAutosaveCount: (count: number) => void;
  
  // Current project tracking
  setCurrentProject: (projectId: string | null, name: string, description: string) => void;
  markProjectModified: () => void;
}

const STORAGE_KEY_PROJECTS = "mindforge-osint.projects";
const STORAGE_KEY_AUTOSAVES = "mindforge-osint.autosaves";
const STORAGE_KEY_SETTINGS = "mindforge-osint.project-settings";

const generateId = () => `project-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;

const toISOString = (value: unknown, fallback?: string): string => {
  if (value instanceof Date && !Number.isNaN(value.getTime())) {
    return value.toISOString();
  }

  if (typeof value === "number" && Number.isFinite(value)) {
    const parsed = new Date(value);
    if (!Number.isNaN(parsed.getTime())) {
      return parsed.toISOString();
    }
  }

  if (typeof value === "string" && value.trim().length > 0) {
    const parsed = new Date(value);
    if (!Number.isNaN(parsed.getTime())) {
      return parsed.toISOString();
    }
  }

  if (fallback) {
    return fallback;
  }

  return new Date().toISOString();
};

const normalizeGraphData = (input: any): OSINTGraphData => {
  const nodes = Array.isArray(input?.nodes) ? input.nodes : [];
  const edges = Array.isArray(input?.edges) ? input.edges : [];
  return { nodes, edges };
};

const cloneGraphData = (data: OSINTGraphData): OSINTGraphData => ({
  nodes: data.nodes.map((node) => ({
    ...node,
    data: node.data ? { ...(node.data as any) } : node.data
  })),
  edges: data.edges.map((edge) => ({
    ...edge,
    data: edge.data ? { ...(edge.data as any) } : edge.data
  }))
});

const normalizeProject = (input: any): SavedProject | null => {
  if (!input || typeof input !== "object") {
    return null;
  }

  const id = typeof input.id === "string" && input.id.trim().length > 0
    ? input.id
    : generateId();

  const name = typeof input.name === "string" && input.name.trim().length > 0
    ? input.name.trim()
    : "Untitled Project";

  const description = typeof input.description === "string" && input.description.trim().length > 0
    ? input.description.trim()
    : (typeof input.summary === "string" && input.summary.trim().length > 0
      ? input.summary.trim()
      : "No description");

  const rawData =
    input.data ??
    input.project ??
    { nodes: input.nodes, edges: input.edges };

  const data = normalizeGraphData(rawData);
  const createdAt = toISOString(
    input.createdAt ?? input.created_at ?? input.timestamp ?? input.created ?? Date.now()
  );
  const lastModified = toISOString(
    input.lastModified ?? input.updatedAt ?? input.updated_at ?? input.timestamp ?? createdAt,
    createdAt
  );

  const nodeCount = typeof input.nodeCount === "number" ? input.nodeCount : data.nodes.length;
  const edgeCount = typeof input.edgeCount === "number" ? input.edgeCount : data.edges.length;
  const version = typeof input.version === "string" ? input.version : "1.0.0";

  return {
    id,
    name,
    description,
    createdAt,
    lastModified,
    version,
    nodeCount,
    edgeCount,
    data
  };
};

const normalizeAutosave = (input: any): AutosaveCheckpoint | null => {
  if (!input || typeof input !== "object") {
    return null;
  }

  const projectId = typeof input.projectId === "string" && input.projectId.trim().length > 0
    ? input.projectId.trim()
    : (typeof input.project_id === "string" && input.project_id.trim().length > 0
      ? input.project_id.trim()
      : null);

  if (!projectId) {
    return null;
  }

  const rawData = input.data ?? { nodes: input.nodes, edges: input.edges };
  const data = normalizeGraphData(rawData);

  const id = typeof input.id === "string" && input.id.trim().length > 0
    ? input.id.trim()
    : `autosave-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;

  const timestamp = toISOString(input.timestamp ?? input.createdAt ?? Date.now());
  const description = typeof input.description === "string" && input.description.trim().length > 0
    ? input.description.trim()
    : "Auto-save checkpoint";

  return {
    id,
    projectId,
    timestamp,
    data,
    description
  };
};

// Load saved data from localStorage
const loadProjects = (): SavedProject[] => {
  if (typeof window === "undefined") {
    return [];
  }

  try {
    const saved = window.localStorage.getItem(STORAGE_KEY_PROJECTS);
    if (!saved) {
      return [];
    }

    const parsed = JSON.parse(saved);
    if (!Array.isArray(parsed)) {
      return [];
    }

    const normalized = parsed
      .map(normalizeProject)
      .filter((project): project is SavedProject => project !== null);

    return normalized;
  } catch (error) {
    console.error("Failed to parse project storage:", error);
    return [];
  }
};

const loadAutosaves = (): AutosaveCheckpoint[] => {
  if (typeof window === "undefined") {
    return [];
  }

  try {
    const saved = window.localStorage.getItem(STORAGE_KEY_AUTOSAVES);
    if (!saved) {
      return [];
    }

    const parsed = JSON.parse(saved);
    if (!Array.isArray(parsed)) {
      return [];
    }

    return parsed
      .map(normalizeAutosave)
      .filter((checkpoint): checkpoint is AutosaveCheckpoint => checkpoint !== null);
  } catch (error) {
    console.error("Failed to parse autosave storage:", error);
    return [];
  }
};

const loadSettings = () => {
  if (typeof window === "undefined") {
    return {
      autosaveEnabled: true,
      autosaveInterval: 5,
      maxAutosaveCount: 10
    };
  }

  try {
    const saved = window.localStorage.getItem(STORAGE_KEY_SETTINGS);
    if (!saved) {
      return {
        autosaveEnabled: true,
        autosaveInterval: 5,
        maxAutosaveCount: 10
      };
    }

    const parsed = JSON.parse(saved);
    return {
      autosaveEnabled: typeof parsed.autosaveEnabled === "boolean" ? parsed.autosaveEnabled : true,
      autosaveInterval: typeof parsed.autosaveInterval === "number" ? parsed.autosaveInterval : 5,
      maxAutosaveCount: typeof parsed.maxAutosaveCount === "number" ? parsed.maxAutosaveCount : 10
    };
  } catch (error) {
    console.error("Failed to parse project settings:", error);
    return {
      autosaveEnabled: true,
      autosaveInterval: 5,
      maxAutosaveCount: 10
    };
  }
};

// Persist data to localStorage
const persistProjects = (projects: SavedProject[]) => {
  try {
    if (typeof window !== "undefined") {
      window.localStorage.setItem(STORAGE_KEY_PROJECTS, JSON.stringify(projects));
    }
  } catch (error) {
    console.error("Failed to save projects:", error);
  }
};

const persistAutosaves = (autosaves: AutosaveCheckpoint[]) => {
  try {
    if (typeof window !== "undefined") {
      window.localStorage.setItem(STORAGE_KEY_AUTOSAVES, JSON.stringify(autosaves));
    }
  } catch (error) {
    console.error("Failed to save autosaves:", error);
  }
};

const persistSettings = (settings: any) => {
  try {
    if (typeof window !== "undefined") {
      window.localStorage.setItem(STORAGE_KEY_SETTINGS, JSON.stringify(settings));
    }
  } catch (error) {
    console.error("Failed to save settings:", error);
  }
};

export const useProjectManager = create<ProjectManagerStore>((set, get) => {
  const initialSettings = loadSettings();
  
  return {
    // Initial state
    projects: loadProjects(),
    currentProjectId: null,
    currentProjectName: "Untitled Project",
    currentProjectDescription: "",
    lastSaved: null,
    autosaveEnabled: initialSettings.autosaveEnabled,
    autosaveInterval: initialSettings.autosaveInterval,
    maxAutosaveCount: initialSettings.maxAutosaveCount,
    autosaveCheckpoints: loadAutosaves(),

    // Project management
    createNewProject: (name: string, description: string, data: OSINTGraphData) => {
      const id = generateId();
      const now = new Date().toISOString();
      
      const graphClone = cloneGraphData(data);

      const newProject: SavedProject = {
        id,
        name,
        description,
        createdAt: now,
        lastModified: now,
        version: "1.0.0",
        nodeCount: graphClone.nodes.length,
        edgeCount: graphClone.edges.length,
        data: graphClone
      };
      
      set((state) => {
        const updatedProjects = [...state.projects, newProject];
        persistProjects(updatedProjects);
        
        return {
          projects: updatedProjects,
          currentProjectId: id,
          currentProjectName: name,
          currentProjectDescription: description,
          lastSaved: now
        };
      });
      
      console.log(`Created new project: ${name} (${id})`);
      return id;
    },

    saveProject: (projectId: string, data: OSINTGraphData) => {
      const now = new Date().toISOString();
      
      set((state) => {
        const projectIndex = state.projects.findIndex(p => p.id === projectId);
        if (projectIndex === -1) return state;
        
        const updatedProjects = [...state.projects];
        const graphClone = cloneGraphData(data);
        updatedProjects[projectIndex] = {
          ...updatedProjects[projectIndex],
          lastModified: now,
          nodeCount: graphClone.nodes.length,
          edgeCount: graphClone.edges.length,
          data: graphClone
        };
        
        persistProjects(updatedProjects);
        
        return {
          projects: updatedProjects,
          lastSaved: now
        };
      });
      
      console.log(`Saved project: ${projectId}`);
    },

    loadProject: (projectId: string) => {
      const state = get();
      const project = state.projects.find(p => p.id === projectId);
      
      if (project) {
        set({
          currentProjectId: projectId,
          currentProjectName: project.name,
          currentProjectDescription: project.description,
          lastSaved: project.lastModified
        });
        console.log(`Loaded project: ${project.name} (${projectId})`);
      }
      
      return project || null;
    },

    deleteProject: (projectId: string) => {
      set((state) => {
        const updatedProjects = state.projects.filter(p => p.id !== projectId);
        const updatedAutosaves = state.autosaveCheckpoints.filter(a => a.projectId !== projectId);
        
        persistProjects(updatedProjects);
        persistAutosaves(updatedAutosaves);
        
        return {
          projects: updatedProjects,
          autosaveCheckpoints: updatedAutosaves,
          currentProjectId: state.currentProjectId === projectId ? null : state.currentProjectId
        };
      });
      
      console.log(`Deleted project: ${projectId}`);
    },

    duplicateProject: (projectId: string, newName: string) => {
      const state = get();
      const originalProject = state.projects.find(p => p.id === projectId);
      
      if (!originalProject) return "";
      
      const newId = generateId();
      const now = new Date().toISOString();
      
      const duplicatedProject: SavedProject = {
        ...originalProject,
        id: newId,
        name: newName,
        description: originalProject.description
          ? `${originalProject.description} (Copy)`
          : 'Duplicated project',
        createdAt: now,
        lastModified: now,
        data: cloneGraphData(originalProject.data),
        nodeCount: originalProject.data.nodes.length,
        edgeCount: originalProject.data.edges.length
      };
      
      set((state) => {
        const updatedProjects = [...state.projects, duplicatedProject];
        persistProjects(updatedProjects);
        
        return { projects: updatedProjects };
      });
      
      console.log(`Duplicated project: ${newName} (${newId})`);
      return newId;
    },

    updateProjectMetadata: (projectId: string, name: string, description: string) => {
      set((state) => {
        const projectIndex = state.projects.findIndex(p => p.id === projectId);
        if (projectIndex === -1) return state;
        
        const updatedProjects = [...state.projects];
        updatedProjects[projectIndex] = {
          ...updatedProjects[projectIndex],
          name,
          description,
          lastModified: new Date().toISOString()
        };
        
        persistProjects(updatedProjects);
        
        return {
          projects: updatedProjects,
          currentProjectName: state.currentProjectId === projectId ? name : state.currentProjectName,
          currentProjectDescription: state.currentProjectId === projectId ? description : state.currentProjectDescription
        };
      });
    },

    // Autosave functionality
    createAutosaveCheckpoint: (projectId: string, data: OSINTGraphData, description = "Auto-save checkpoint") => {
      const state = get();
      if (!state.autosaveEnabled) return;
      
      const checkpointId = `autosave-${Date.now()}-${Math.random().toString(36).slice(2, 9)}`;
      const now = new Date().toISOString();
      
      const checkpoint: AutosaveCheckpoint = {
        id: checkpointId,
        projectId,
        timestamp: now,
        data: cloneGraphData(data),
        description
      };
      
      set((state) => {
        const updatedCheckpoints = [...state.autosaveCheckpoints, checkpoint];
        persistAutosaves(updatedCheckpoints);
        
        return { autosaveCheckpoints: updatedCheckpoints };
      });
      
      // Clean up old autosaves
      get().cleanupOldAutosaves(projectId);
      
      console.log(`Created autosave checkpoint for project ${projectId}`);
    },

    getAutosaveCheckpoints: (projectId: string) => {
      const state = get();
      return state.autosaveCheckpoints
        .filter(checkpoint => checkpoint.projectId === projectId)
        .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
    },

    loadAutosaveCheckpoint: (checkpointId: string) => {
      const state = get();
      return state.autosaveCheckpoints.find(c => c.id === checkpointId) || null;
    },

    deleteAutosaveCheckpoint: (checkpointId: string) => {
      set((state) => {
        const updatedCheckpoints = state.autosaveCheckpoints.filter(c => c.id !== checkpointId);
        persistAutosaves(updatedCheckpoints);
        
        return { autosaveCheckpoints: updatedCheckpoints };
      });
    },

    cleanupOldAutosaves: (projectId: string) => {
      const state = get();
      const projectCheckpoints = state.autosaveCheckpoints
        .filter(c => c.projectId === projectId)
        .sort((a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime());
      
      if (projectCheckpoints.length > state.maxAutosaveCount) {
        const toKeep = projectCheckpoints.slice(0, state.maxAutosaveCount);
        const allOtherCheckpoints = state.autosaveCheckpoints.filter(c => c.projectId !== projectId);
        const updatedCheckpoints = [...allOtherCheckpoints, ...toKeep];
        
        set({ autosaveCheckpoints: updatedCheckpoints });
        persistAutosaves(updatedCheckpoints);
        
        console.log(`Cleaned up old autosaves for project ${projectId}`);
      }
    },

    // Settings
    setAutosaveEnabled: (enabled: boolean) => {
      set((state) => {
        const newSettings = {
          autosaveEnabled: enabled,
          autosaveInterval: state.autosaveInterval,
          maxAutosaveCount: state.maxAutosaveCount
        };
        persistSettings(newSettings);
        return { autosaveEnabled: enabled };
      });
    },

    setAutosaveInterval: (minutes: number) => {
      set((state) => {
        const newSettings = {
          autosaveEnabled: state.autosaveEnabled,
          autosaveInterval: minutes,
          maxAutosaveCount: state.maxAutosaveCount
        };
        persistSettings(newSettings);
        return { autosaveInterval: minutes };
      });
    },

    setMaxAutosaveCount: (count: number) => {
      set((state) => {
        const newSettings = {
          autosaveEnabled: state.autosaveEnabled,
          autosaveInterval: state.autosaveInterval,
          maxAutosaveCount: count
        };
        persistSettings(newSettings);
        return { maxAutosaveCount: count };
      });
    },

    // Current project tracking
    setCurrentProject: (projectId: string | null, name: string, description: string) => {
      set({
        currentProjectId: projectId,
        currentProjectName: name,
        currentProjectDescription: description
      });
    },

    markProjectModified: () => {
      set({ lastSaved: null });
    }
  };
});