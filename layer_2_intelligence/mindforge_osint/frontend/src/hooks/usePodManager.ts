import { useState, useEffect } from 'react';

export interface PodConfig {
  id: string;
  title: string;
  icon: string;
  order: number;
  visible: boolean;
}

const STORAGE_KEY = 'mindforge-pod-order';
const DEFAULT_PODS: PodConfig[] = [
  { id: 'node-creation-pod', title: 'Add Nodes', icon: '🧩', order: 0, visible: true },
  { id: 'layout-schema-pod', title: 'Forensic Layout Schema', icon: '🧠', order: 1, visible: true },
  { id: 'advanced-tools-pod', title: 'Advanced Tools', icon: '🛠️', order: 2, visible: true },
];

export const usePodManager = () => {
  const [pods, setPods] = useState<PodConfig[]>(() => {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        // Merge saved with defaults (in case new pods were added)
        const merged = DEFAULT_PODS.map(defaultPod => {
          const savedPod = parsed.find((p: PodConfig) => p.id === defaultPod.id);
          return savedPod || defaultPod;
        });
        return merged.sort((a, b) => a.order - b.order);
      } catch (e) {
        console.warn('Failed to load pod order:', e);
      }
    }
    return DEFAULT_PODS;
  });

  // Save to localStorage whenever pods change
  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(pods));
  }, [pods]);

  const movePodUp = (podId: string) => {
    setPods(current => {
      const index = current.findIndex(p => p.id === podId);
      if (index <= 0) return current; // Already at top or not found
      
      const newPods = [...current];
      // Swap with previous pod
      [newPods[index - 1], newPods[index]] = [newPods[index], newPods[index - 1]];
      
      // Update order numbers
      return newPods.map((pod, idx) => ({ ...pod, order: idx }));
    });
  };

  const movePodDown = (podId: string) => {
    setPods(current => {
      const index = current.findIndex(p => p.id === podId);
      if (index < 0 || index >= current.length - 1) return current; // Already at bottom or not found
      
      const newPods = [...current];
      // Swap with next pod
      [newPods[index], newPods[index + 1]] = [newPods[index + 1], newPods[index]];
      
      // Update order numbers
      return newPods.map((pod, idx) => ({ ...pod, order: idx }));
    });
  };

  const togglePodVisibility = (podId: string) => {
    setPods(current =>
      current.map(pod =>
        pod.id === podId ? { ...pod, visible: !pod.visible } : pod
      )
    );
  };

  const resetPods = () => {
    setPods(DEFAULT_PODS);
    localStorage.removeItem(STORAGE_KEY);
  };

  const getPodPosition = (podId: string) => {
    const pod = pods.find(p => p.id === podId);
    if (!pod || !pod.visible) return null;

    const visiblePodsBeforeThis = pods.filter(
      p => p.visible && p.order < pod.order
    );

    // Auto-calculate vertical position
    const baseY = 80; // Start below header
    const podHeight = 340; // Estimated height of each pod
    const gap = 16; // Gap between pods
    
    const y = baseY + (visiblePodsBeforeThis.length * (podHeight + gap));
    
    return { x: 16, y };
  };

  return {
    pods,
    movePodUp,
    movePodDown,
    togglePodVisibility,
    resetPods,
    getPodPosition,
  };
};
