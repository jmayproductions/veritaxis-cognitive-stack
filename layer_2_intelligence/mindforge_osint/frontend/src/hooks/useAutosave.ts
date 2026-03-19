import { useEffect, useRef } from 'react';
import { useProjectManager } from './useProjectManager';
import { useOSINTGraphStore } from './useGraphStore';

export const useAutosave = () => {
  const intervalRef = useRef<number | null>(null);
  const lastSaveRef = useRef<string>('');
  
  const {
    autosaveEnabled,
    autosaveInterval,
    currentProjectId,
    createAutosaveCheckpoint,
    markProjectModified
  } = useProjectManager();
  
  const { nodes, edges } = useOSINTGraphStore();
  
  // Create a stable reference to the current graph data
  const currentGraphData = { nodes, edges };
  const currentDataStr = JSON.stringify(currentGraphData);
  
  useEffect(() => {
    // Clear existing interval
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
    
    // Only set up autosave if enabled and we have a current project
    if (!autosaveEnabled || !currentProjectId || autosaveInterval <= 0) {
      return;
    }
    
    // Set up new interval
    intervalRef.current = setInterval(() => {
      // Check if data has changed since last save
      if (currentDataStr !== lastSaveRef.current) {
        console.log('Autosaving project...', currentProjectId);
        
        createAutosaveCheckpoint(
          currentProjectId,
          currentGraphData,
          `Auto-save at ${new Date().toLocaleTimeString()}`
        );
        
        lastSaveRef.current = currentDataStr;
      }
    }, autosaveInterval * 60 * 1000); // Convert minutes to milliseconds
    
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, [autosaveEnabled, autosaveInterval, currentProjectId, currentDataStr, createAutosaveCheckpoint]);
  
  // Mark project as modified when data changes
  useEffect(() => {
    if (currentProjectId && currentDataStr !== lastSaveRef.current) {
      markProjectModified();
    }
  }, [currentDataStr, currentProjectId, markProjectModified]);
  
  // Manual save function
  const manualSave = () => {
    if (currentProjectId) {
      createAutosaveCheckpoint(
        currentProjectId,
        currentGraphData,
        `Manual save at ${new Date().toLocaleTimeString()}`
      );
      lastSaveRef.current = currentDataStr;
      console.log('Manual save completed');
    }
  };
  
  return {
    manualSave,
    isAutosaveEnabled: autosaveEnabled,
    autosaveInterval,
    hasUnsavedChanges: currentProjectId ? currentDataStr !== lastSaveRef.current : false
  };
};