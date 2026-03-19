/**
 * Simple Save/Load Hook
 * Auto-saves every 30 seconds and on every graph change
 */

import { useEffect, useRef, useCallback } from 'react';
import { useOSINTGraphStore } from './useGraphStore';
import { saveSession, loadSession, SessionData } from '../utils/simpleSaveLoad';

const AUTOSAVE_INTERVAL = 30000; // 30 seconds

export const useSimpleSaveLoad = () => {
  const { nodes, edges, fences, updateGraph } = useOSINTGraphStore();
  const lastSaveHashRef = useRef<string>('');
  const saveIntervalRef = useRef<number | null>(null);

  // Calculate hash of current state
  const getCurrentHash = useCallback(() => {
    return JSON.stringify({ nodes, edges, fences });
  }, [nodes, edges, fences]);

  // Save function
  const save = useCallback(() => {
    const currentHash = getCurrentHash();
    
    // Only save if data has changed
    if (currentHash === lastSaveHashRef.current) {
      return { success: true, unchanged: true, sessionId: '' };
    }

    const result = saveSession(nodes, edges, fences);
    if (result.success) {
      lastSaveHashRef.current = currentHash;
    }
    return result;
  }, [nodes, edges, fences, getCurrentHash]);

  // Load function
  const load = useCallback(() => {
    const sessionData = loadSession();
    if (sessionData) {
      updateGraph({
        nodes: sessionData.nodes,
        edges: sessionData.edges,
        fences: sessionData.fences || []
      });
      
      lastSaveHashRef.current = getCurrentHash();
      return true;
    }
    return false;
  }, [updateGraph, getCurrentHash]);

  // Auto-save effect
  useEffect(() => {
    // Load session on mount
    const loaded = load();
    if (loaded) {
      console.log('📂 Session restored from storage');
    }

    // Set up auto-save interval
    saveIntervalRef.current = window.setInterval(() => {
      const result = save();
      if (result.success && 'unchanged' in result && !result.unchanged) {
        console.log('💾 Auto-saved at', new Date().toLocaleTimeString());
      }
    }, AUTOSAVE_INTERVAL);

    // Save before unload
    const handleBeforeUnload = () => {
      save();
    };
    window.addEventListener('beforeunload', handleBeforeUnload);

    return () => {
      if (saveIntervalRef.current) {
        window.clearInterval(saveIntervalRef.current);
      }
      window.removeEventListener('beforeunload', handleBeforeUnload);
      // Final save on unmount
      save();
    };
  }, []); // Only run once on mount

  // Save whenever data changes (debounced by hash check)
  useEffect(() => {
    const currentHash = getCurrentHash();
    if (currentHash !== lastSaveHashRef.current) {
      // Debounce save - wait 2 seconds after last change
      const timeoutId = setTimeout(() => {
        save();
      }, 2000);

      return () => clearTimeout(timeoutId);
    }
  }, [nodes, edges, fences, getCurrentHash, save]);

  return {
    save,
    load,
    hasUnsavedChanges: getCurrentHash() !== lastSaveHashRef.current
  };
};
