import React, { useState, useEffect } from 'react';
import { useUnifiedFileManager } from '../hooks/useUnifiedFileManager';

/**
 * FILE MANAGEMENT STATUS COMPONENT
 * 
 * Shows real-time status of the unified file management system
 * including save status, file counts, and project information.
 */

interface StatusIndicatorProps {
  label: string;
  value: string | number;
  status: 'good' | 'warning' | 'error';
  icon: string;
}

const StatusIndicator: React.FC<StatusIndicatorProps> = ({ label, value, status, icon }) => {
  const statusColors = {
    good: 'text-green-400 bg-green-900/20 border-green-700',
    warning: 'text-yellow-400 bg-yellow-900/20 border-yellow-700',
    error: 'text-red-400 bg-red-900/20 border-red-700'
  };

  return (
    <div className={`flex items-center p-3 rounded-lg border ${statusColors[status]}`}>
      <span className="text-lg mr-3">{icon}</span>
      <div className="flex-1">
        <div className="font-medium text-sm">{label}</div>
        <div className="text-xs opacity-75">{value}</div>
      </div>
    </div>
  );
};

export const FileManagementStatus: React.FC = () => {
  const [isVisible, setIsVisible] = useState(false);
  const fileManager = useUnifiedFileManager();
  
  const {
    currentProject,
    hasUnsavedChanges,
    savedProjects,
    backupHistory
  } = fileManager;

  // Auto-refresh every 5 seconds
  useEffect(() => {
    const interval = setInterval(() => {
      // Force re-render to update timestamps
      setIsVisible(prev => prev);
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  if (!isVisible) {
    return (
      <button
        onClick={() => setIsVisible(true)}
        className="fixed bottom-4 right-4 bg-slate-800 text-white p-3 rounded-full shadow-lg hover:bg-slate-700 transition-colors z-40"
        title="Show file management status"
      >
        📊
      </button>
    );
  }

  const getTimeSince = (timestamp: string) => {
    const diff = Date.now() - new Date(timestamp).getTime();
    const minutes = Math.floor(diff / 60000);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);
    
    if (days > 0) return `${days}d ago`;
    if (hours > 0) return `${hours}h ago`;
    if (minutes > 0) return `${minutes}m ago`;
    return 'Just now';
  };

  const nodeCount = currentProject?.data.nodes.length || 0;
  const edgeCount = currentProject?.data.edges.length || 0;
  const fileCount = currentProject?.files.length || 0;
  const portraitCount = currentProject?.files.filter(f => f.type === 'image' && f.nodeId).length || 0;

  return (
    <div className="fixed bottom-4 right-4 bg-slate-800 rounded-lg shadow-xl border border-slate-600 p-4 z-40 w-80">
      <div className="flex items-center justify-between mb-4">
        <h3 className="font-semibold text-slate-100 flex items-center">
          📊 File Management Status
        </h3>
        <button
          onClick={() => setIsVisible(false)}
          className="text-slate-400 hover:text-slate-200 text-xl leading-none"
        >
          ×
        </button>
      </div>

      <div className="space-y-3">
        {/* Project Info */}
        <StatusIndicator
          label="Current Project"
          value={currentProject?.name || 'No Project'}
          status={currentProject ? 'good' : 'warning'}
          icon="📁"
        />

        {/* Save Status */}
        <StatusIndicator
          label="Save Status"
          value={hasUnsavedChanges ? 'Unsaved Changes' : 'All Saved'}
          status={hasUnsavedChanges ? 'warning' : 'good'}
          icon={hasUnsavedChanges ? '⚠️' : '✅'}
        />

        {/* Last Modified */}
        {currentProject && (
          <StatusIndicator
            label="Last Modified"
            value={getTimeSince(currentProject.lastModified)}
            status="good"
            icon="🕒"
          />
        )}

        {/* Graph Data */}
        <StatusIndicator
          label="Graph Data"
          value={`${nodeCount} nodes, ${edgeCount} edges`}
          status={nodeCount > 0 ? 'good' : 'warning'}
          icon="🌐"
        />

        {/* Files */}
        <StatusIndicator
          label="Files"
          value={`${fileCount} total, ${portraitCount} portraits`}
          status={fileCount > 0 ? 'good' : 'good'}
          icon="📁"
        />

        {/* Saved Projects */}
        <StatusIndicator
          label="Saved Projects"
          value={`${savedProjects.length} projects`}
          status={savedProjects.length > 0 ? 'good' : 'warning'}
          icon="💾"
        />

        {/* Backups */}
        <StatusIndicator
          label="Backups"
          value={`${backupHistory.length} backups`}
          status={backupHistory.length > 0 ? 'good' : 'warning'}
          icon="🔄"
        />
      </div>

      {/* Action Buttons */}
      <div className="mt-4 grid grid-cols-2 gap-2">
        <button
          onClick={() => fileManager.saveProject()}
          disabled={!hasUnsavedChanges}
          className={`px-3 py-2 rounded text-sm font-medium transition-colors ${
            hasUnsavedChanges
              ? 'bg-blue-600 text-white hover:bg-blue-700'
              : 'bg-slate-600 text-slate-400 cursor-not-allowed'
          }`}
        >
          💾 Save
        </button>
        
        <button
          onClick={() => fileManager.createBackup()}
          className="px-3 py-2 bg-green-600 text-white rounded text-sm font-medium hover:bg-green-700 transition-colors"
        >
          🔄 Backup
        </button>
      </div>

      {/* Storage Info */}
      <div className="mt-3 pt-3 border-t border-slate-600">
        <div className="text-xs text-slate-400 text-center">
          Unified File Management System v1.0
          <br />
          {currentProject?.version || 'No Project Loaded'}
        </div>
      </div>
    </div>
  );
};