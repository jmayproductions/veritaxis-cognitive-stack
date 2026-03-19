import React, { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useTheme } from '../hooks/useTheme';
import { NodeDossier, DossierTab, createDefaultDossier, addTimelineEvent } from '../types/dossier';
import { DossierOverview } from './DossierOverview';
import { DossierNotes } from './DossierNotes';
import { DossierMedia } from './DossierMedia';
import { DossierLinks } from './DossierLinks';
import { DossierTimeline } from './DossierTimeline';

interface NodeDossierPanelProps {
  nodeId: string | null;
  nodeName?: string;
  onClose: () => void;
  onUpdate?: (dossier: NodeDossier) => void;
}

/**
 * NODE DOSSIER PANEL
 * 
 * Slide-out drawer for comprehensive node intelligence.
 * Includes tabs for: Overview, Notes, Media, Links, Timeline
 */
export const NodeDossierPanel: React.FC<NodeDossierPanelProps> = ({
  nodeId,
  nodeName = 'Untitled Node',
  onClose,
  onUpdate
}) => {
  const { theme } = useTheme();
  const [activeTab, setActiveTab] = useState<DossierTab>('overview');
  const [dossier, setDossier] = useState<NodeDossier>(() => 
    createDefaultDossier(nodeId || 'temp', nodeName)
  );
  const [isSaving, setIsSaving] = useState(false);
  const [lastSaved, setLastSaved] = useState<Date | null>(null);

  // Auto-save interval
  useEffect(() => {
    if (!nodeId) return;

    const saveInterval = setInterval(() => {
      saveDossier(dossier);
    }, 5000); // Auto-save every 5 seconds

    return () => clearInterval(saveInterval);
  }, [dossier, nodeId]);

  // Load dossier from localStorage
  useEffect(() => {
    if (!nodeId) return;

    const stored = localStorage.getItem(`dossier_${nodeId}`);
    if (stored) {
      try {
        const parsed = JSON.parse(stored);
        setDossier(parsed);
      } catch (error) {
        console.error('Error loading dossier:', error);
      }
    }
  }, [nodeId]);

  const saveDossier = useCallback(async (dossierToSave: NodeDossier) => {
    if (!nodeId) return;

    setIsSaving(true);
    try {
      // Save to localStorage
      localStorage.setItem(`dossier_${nodeId}`, JSON.stringify(dossierToSave));
      setLastSaved(new Date());
      
      // Callback for parent component
      if (onUpdate) {
        onUpdate(dossierToSave);
      }
    } catch (error) {
      console.error('Error saving dossier:', error);
    } finally {
      setIsSaving(false);
    }
  }, [nodeId, onUpdate]);

  const handleDossierUpdate = useCallback((updates: Partial<NodeDossier>) => {
    setDossier(prev => {
      const updated = {
        ...prev,
        ...updates,
        updatedAt: new Date().toISOString()
      };
      
      // Save immediately on update
      setTimeout(() => saveDossier(updated), 100);
      
      return updated;
    });
  }, [saveDossier]);

  const handleExport = useCallback(async () => {
    // Add export event to timeline
    const withEvent = addTimelineEvent(dossier, 'export', 'Dossier exported');
    setDossier(withEvent);
    
    // TODO: Implement full ZIP export
    const dataStr = JSON.stringify(dossier, null, 2);
    const blob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `${dossier.name.replace(/\s+/g, '_')}_dossier.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }, [dossier]);

  if (!nodeId) return null;

  const tabs: { id: DossierTab; label: string; icon: string }[] = [
    { id: 'overview', label: 'Overview', icon: '📋' },
    { id: 'notes', label: 'Notes', icon: '📝' },
    { id: 'media', label: 'Media', icon: '🖼️' },
    { id: 'links', label: 'Links', icon: '🔗' },
    { id: 'timeline', label: 'Timeline', icon: '⏱️' }
  ];

  return (
    <AnimatePresence>
      <motion.div
        initial={{ x: -420 }}
        animate={{ x: 0 }}
        exit={{ x: -420 }}
        transition={{ type: 'spring', damping: 25, stiffness: 300 }}
        className={`fixed left-0 top-0 h-full w-[420px] z-50 overflow-hidden shadow-dossier dossier-fade ${
          theme === 'dark'
            ? 'bg-slate-900/95 border-r-2 border-cyan-500/30'
            : 'bg-stone-50/95 border-r-2 border-stone-400/50'
        }`}
        style={{ backdropFilter: 'blur(12px)' }}
      >
        {/* Header */}
        <div className={`p-4 border-b ${
          theme === 'dark' 
            ? 'border-slate-700 bg-slate-800/50' 
            : 'border-stone-300 bg-stone-200/50'
        }`}>
          <div className="flex items-start justify-between mb-2">
            <div className="flex-1">
              <h2 className={`text-lg font-bold ${
                theme === 'dark' ? 'text-cyan-400' : 'text-cyan-600'
              }`}>
                {dossier.name}
              </h2>
              <p className={`text-xs ${
                theme === 'dark' ? 'text-slate-400' : 'text-stone-600'
              }`}>
                Node Dossier
              </p>
            </div>
            <div className="flex gap-2">
              <button
                onClick={handleExport}
                className={`button-accent ${theme === 'dark' ? 'animate-neon' : ''}`}
                title="Export Dossier"
              >
                💾 Export
              </button>
              <button
                onClick={onClose}
                className={`px-2 py-1 rounded text-xs font-medium transition-colors ${
                  theme === 'dark'
                    ? 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                    : 'bg-stone-300 text-stone-700 hover:bg-stone-400'
                }`}
              >
                ✕
              </button>
            </div>
          </div>

          {/* Save Status */}
          <div className={`text-xs ${
            theme === 'dark' ? 'text-slate-500' : 'text-stone-500'
          }`}>
            {isSaving ? (
              <span>💾 Saving...</span>
            ) : lastSaved ? (
              <span>✓ Saved {lastSaved.toLocaleTimeString()}</span>
            ) : null}
          </div>
        </div>

        {/* Tabs */}
        <div className={`flex border-b ${
          theme === 'dark' ? 'border-slate-700' : 'border-stone-300'
        }`}>
          {tabs.map(tab => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex-1 px-3 py-2 text-xs font-medium transition-all ${
                activeTab === tab.id
                  ? theme === 'dark'
                    ? 'bg-cyan-500/20 text-cyan-300 border-b-2 border-cyan-400'
                    : 'bg-cyan-600/20 text-cyan-700 border-b-2 border-cyan-600'
                  : theme === 'dark'
                    ? 'text-slate-400 hover:bg-slate-800/50'
                    : 'text-stone-600 hover:bg-stone-200/50'
              }`}
            >
              {tab.icon} {tab.label}
            </button>
          ))}
        </div>

        {/* Tab Content */}
        <div className="h-[calc(100vh-140px)] overflow-y-auto">
          <AnimatePresence mode="wait">
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={{ duration: 0.2 }}
              className="p-4"
            >
              {activeTab === 'overview' && (
                <DossierOverview 
                  dossier={dossier} 
                  onUpdate={handleDossierUpdate} 
                />
              )}
              {activeTab === 'notes' && (
                <DossierNotes 
                  dossier={dossier} 
                  onUpdate={handleDossierUpdate} 
                />
              )}
              {activeTab === 'media' && (
                <DossierMedia 
                  dossier={dossier} 
                  onUpdate={handleDossierUpdate} 
                />
              )}
              {activeTab === 'links' && (
                <DossierLinks 
                  dossier={dossier} 
                  onUpdate={handleDossierUpdate} 
                />
              )}
              {activeTab === 'timeline' && (
                <DossierTimeline 
                  dossier={dossier} 
                />
              )}
            </motion.div>
          </AnimatePresence>
        </div>
      </motion.div>
    </AnimatePresence>
  );
};
