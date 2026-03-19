/**
 * Save/Load Test Panel
 * Simple UI to test and verify save/load functionality
 */

import React, { useState } from 'react';
import { useTheme } from '../hooks/useTheme';
import { useSimpleSaveLoad } from '../hooks/useSimpleSaveLoad';
import { useOSINTGraphStore } from '../hooks/useGraphStore';
import {
  exportSession,
  importSession,
  clearAllSessions,
  getStorageStats,
  getLastSaveTime
} from '../utils/simpleSaveLoad';

export const SaveLoadTestPanel: React.FC = () => {
  const { theme } = useTheme();
  const { save, load, hasUnsavedChanges } = useSimpleSaveLoad();
  const { nodes, edges, fences } = useOSINTGraphStore();
  const [stats, setStats] = useState(getStorageStats());
  const [testResults, setTestResults] = useState<string[]>([]);

  const addTestResult = (message: string) => {
    setTestResults(prev => [`[${new Date().toLocaleTimeString()}] ${message}`, ...prev].slice(0, 10));
  };

  const handleManualSave = () => {
    const result = save();
    if (result.success) {
      addTestResult(`✅ Save successful - Session ID: ${result.sessionId}`);
    } else {
      addTestResult(`❌ Save failed: ${'error' in result ? result.error : 'Unknown error'}`);
    }
    setStats(getStorageStats());
  };

  const handleManualLoad = () => {
    const success = load();
    if (success) {
      addTestResult('✅ Load successful');
    } else {
      addTestResult('❌ Load failed - no session found');
    }
    setStats(getStorageStats());
  };

  const handleExport = () => {
    try {
      const sessionData = {
        id: `export-${Date.now()}`,
        name: `MindForge Export ${new Date().toLocaleString()}`,
        nodes,
        edges,
        fences,
        timestamp: new Date().toISOString(),
        version: '1.5.0'
      };
      exportSession(sessionData);
      addTestResult('✅ Exported session to file');
    } catch (error) {
      addTestResult(`❌ Export failed: ${error}`);
    }
  };

  const handleImport = () => {
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.json';
    input.onchange = async (e) => {
      const file = (e.target as HTMLInputElement).files?.[0];
      if (file) {
        try {
          const sessionData = await importSession(file);
          addTestResult(`✅ Imported ${sessionData.nodes.length} nodes, ${sessionData.edges.length} edges`);
          // Now save to current session
          const result = save();
          if (result.success) {
            addTestResult('✅ Imported data saved');
            load(); // Reload to apply
          }
        } catch (error) {
          addTestResult(`❌ Import failed: ${error}`);
        }
      }
    };
    input.click();
  };

  const handleClearAll = () => {
    if (confirm('Clear all saved sessions? This cannot be undone!')) {
      clearAllSessions();
      addTestResult('⚠️ All sessions cleared');
      setStats(getStorageStats());
    }
  };

  const lastSave = getLastSaveTime();

  return (
    <div className={`fixed top-20 right-4 w-80 rounded-xl shadow-2xl backdrop-blur-sm border z-50 ${
      theme === 'dark'
        ? 'bg-slate-900/95 border-slate-700/60'
        : 'bg-stone-100/95 border-stone-300/60'
    }`}>
      <div className={`px-4 py-3 rounded-t-xl border-b ${
        theme === 'dark'
          ? 'bg-slate-800/50 border-slate-700'
          : 'bg-stone-200/50 border-stone-300'
      }`}>
        <h3 className={`text-lg font-bold ${
          theme === 'dark' ? 'text-slate-100' : 'text-stone-900'
        }`}>
          💾 Save/Load Test Panel
        </h3>
      </div>

      <div className="p-4 space-y-4">
        {/* Status */}
        <div className={`p-3 rounded-lg ${
          theme === 'dark' ? 'bg-slate-800/50' : 'bg-stone-200/50'
        }`}>
          <div className={`text-sm space-y-1 ${
            theme === 'dark' ? 'text-slate-300' : 'text-stone-700'
          }`}>
            <div className="flex justify-between">
              <span>Nodes:</span>
              <span className="font-mono">{nodes.length}</span>
            </div>
            <div className="flex justify-between">
              <span>Edges:</span>
              <span className="font-mono">{edges.length}</span>
            </div>
            <div className="flex justify-between">
              <span>Fences:</span>
              <span className="font-mono">{fences.length}</span>
            </div>
            <div className="flex justify-between">
              <span>Unsaved:</span>
              <span className={`font-bold ${hasUnsavedChanges ? 'text-orange-500' : 'text-green-500'}`}>
                {hasUnsavedChanges ? 'Yes' : 'No'}
              </span>
            </div>
            <div className="flex justify-between">
              <span>Last Save:</span>
              <span className="font-mono text-xs">
                {lastSave ? lastSave.toLocaleTimeString() : 'Never'}
              </span>
            </div>
            <div className="flex justify-between">
              <span>Storage:</span>
              <span className="font-mono text-xs">
                {(stats.totalSize / 1024).toFixed(2)} KB
              </span>
            </div>
          </div>
        </div>

        {/* Actions */}
        <div className="grid grid-cols-2 gap-2">
          <button
            onClick={handleManualSave}
            className={`px-3 py-2 rounded text-sm font-medium transition-all ${
              theme === 'dark'
                ? 'bg-blue-600/20 text-blue-200 hover:bg-blue-600/30'
                : 'bg-blue-600/80 text-white hover:bg-blue-700/80'
            }`}
          >
            💾 Save
          </button>
          <button
            onClick={handleManualLoad}
            className={`px-3 py-2 rounded text-sm font-medium transition-all ${
              theme === 'dark'
                ? 'bg-green-600/20 text-green-200 hover:bg-green-600/30'
                : 'bg-green-600/80 text-white hover:bg-green-700/80'
            }`}
          >
            📂 Load
          </button>
          <button
            onClick={handleExport}
            className={`px-3 py-2 rounded text-sm font-medium transition-all ${
              theme === 'dark'
                ? 'bg-purple-600/20 text-purple-200 hover:bg-purple-600/30'
                : 'bg-purple-600/80 text-white hover:bg-purple-700/80'
            }`}
          >
            📤 Export
          </button>
          <button
            onClick={handleImport}
            className={`px-3 py-2 rounded text-sm font-medium transition-all ${
              theme === 'dark'
                ? 'bg-orange-600/20 text-orange-200 hover:bg-orange-600/30'
                : 'bg-orange-600/80 text-white hover:bg-orange-700/80'
            }`}
          >
            📥 Import
          </button>
          <button
            onClick={handleClearAll}
            className={`col-span-2 px-3 py-2 rounded text-sm font-medium transition-all ${
              theme === 'dark'
                ? 'bg-red-600/20 text-red-200 hover:bg-red-600/30'
                : 'bg-red-600/80 text-white hover:bg-red-700/80'
            }`}
          >
            🗑️ Clear All
          </button>
        </div>

        {/* Test Results Log */}
        <div className={`p-3 rounded-lg ${
          theme === 'dark' ? 'bg-slate-800/50' : 'bg-stone-200/50'
        }`}>
          <div className="text-xs font-bold mb-2">Test Log:</div>
          <div className={`text-xs space-y-1 max-h-40 overflow-y-auto font-mono ${
            theme === 'dark' ? 'text-slate-400' : 'text-stone-600'
          }`}>
            {testResults.length === 0 ? (
              <div className="italic opacity-50">No tests run yet</div>
            ) : (
              testResults.map((result, i) => (
                <div key={i} className="break-all">{result}</div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default SaveLoadTestPanel;
