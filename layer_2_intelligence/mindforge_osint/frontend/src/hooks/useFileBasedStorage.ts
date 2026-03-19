/**
 * FILE-BASED PROJECT STORAGE HOOK
 * 
 * Uses backend API to save projects as actual JSON files on disk
 * More reliable than localStorage which can be cleared
 */

import { useState, useEffect } from 'react';
import { OSINTGraphData } from './useGraphStore';

const API_BASE = 'http://127.0.0.1:8000/projects';

export interface ProjectMetadata {
  id: string;
  name: string;
  description: string;
  createdAt: string;
  lastModified: string;
  nodeCount: number;
  edgeCount: number;
  fenceCount: number;
}

export interface SavedProject {
  metadata: ProjectMetadata;
  data: OSINTGraphData;
}

export const useFileBasedStorage = () => {
  const [projects, setProjects] = useState<ProjectMetadata[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // List all projects
  const listProjects = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE}/list`);
      if (!response.ok) throw new Error('Failed to list projects');
      const data = await response.json();
      setProjects(data);
      return data;
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error';
      setError(message);
      console.error('Error listing projects:', err);
      return [];
    } finally {
      setLoading(false);
    }
  };

  // Save project to file
  const saveProject = async (
    projectId: string,
    name: string,
    description: string,
    data: OSINTGraphData
  ) => {
    setLoading(true);
    setError(null);
    try {
      const project: SavedProject = {
        metadata: {
          id: projectId,
          name,
          description,
          createdAt: new Date().toISOString(),
          lastModified: new Date().toISOString(),
          nodeCount: data.nodes.length,
          edgeCount: data.edges.length,
          fenceCount: data.fences?.length || 0
        },
        data
      };

      const response = await fetch(`${API_BASE}/save`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(project)
      });

      if (!response.ok) throw new Error('Failed to save project');
      const result = await response.json();
      
      // Refresh project list
      await listProjects();
      
      console.log('✅ Project saved to file:', result.filePath);
      return result;
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error';
      setError(message);
      console.error('Error saving project:', err);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  // Load project from file
  const loadProject = async (projectId: string): Promise<SavedProject | null> => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE}/load/${projectId}`);
      if (!response.ok) throw new Error('Failed to load project');
      const project = await response.json();
      console.log(`✅ Project loaded from file: ${project.metadata.name}`);
      return project;
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error';
      setError(message);
      console.error('Error loading project:', err);
      return null;
    } finally {
      setLoading(false);
    }
  };

  // Delete project file
  const deleteProject = async (projectId: string) => {
    setLoading(true);
    setError(null);
    try {
      const response = await fetch(`${API_BASE}/delete/${projectId}`, {
        method: 'DELETE'
      });
      if (!response.ok) throw new Error('Failed to delete project');
      
      // Refresh project list
      await listProjects();
      
      console.log('✅ Project deleted from disk');
      return true;
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error';
      setError(message);
      console.error('Error deleting project:', err);
      return false;
    } finally {
      setLoading(false);
    }
  };

  // Get storage stats
  const getStats = async () => {
    try {
      const response = await fetch(`${API_BASE}/stats`);
      if (!response.ok) throw new Error('Failed to get stats');
      return await response.json();
    } catch (err) {
      console.error('Error getting stats:', err);
      return null;
    }
  };

  // Auto-load projects on mount
  useEffect(() => {
    listProjects();
  }, []);

  return {
    projects,
    loading,
    error,
    listProjects,
    saveProject,
    loadProject,
    deleteProject,
    getStats
  };
};

// Helper: Generate project ID
export const generateProjectId = () => {
  return `project-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
};

// Helper: Quick save current graph
export const quickSaveToFile = async (
  name: string,
  data: OSINTGraphData
) => {
  const projectId = generateProjectId();
  
  try {
    const response = await fetch(`${API_BASE}/save`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        metadata: {
          id: projectId,
          name,
          description: `Quick save - ${new Date().toLocaleString()}`,
          createdAt: new Date().toISOString(),
          lastModified: new Date().toISOString(),
          nodeCount: data.nodes.length,
          edgeCount: data.edges.length,
          fenceCount: data.fences?.length || 0
        },
        data
      })
    });

    if (!response.ok) throw new Error('Failed to save');
    const result = await response.json();
    console.log('✅ Quick save successful:', result.filePath);
    return projectId;
  } catch (err) {
    console.error('❌ Quick save failed:', err);
    throw err;
  }
};
