import React, { useState, useEffect } from "react";
import { TimelineManager, TimelineSnapshot, formatTimestamp, timeAgo } from "../utils/timelineManager";
import { useOSINTGraphStore } from "../hooks/useGraphStore";

interface TimelinePanelProps {
  isOpen: boolean;
  onClose: () => void;
}

const TimelinePanel: React.FC<TimelinePanelProps> = ({ isOpen, onClose }) => {
  const [snapshots, setSnapshots] = useState<TimelineSnapshot[]>([]);
  const [currentSnapshotId, setCurrentSnapshotId] = useState<string | null>(null);
  const [saveTitle, setSaveTitle] = useState("");
  const [saveDescription, setSaveDescription] = useState("");
  const [showSaveForm, setShowSaveForm] = useState(false);
  
  const { nodes, edges, setNodes, setEdges } = useOSINTGraphStore();

  // Load snapshots on mount and when panel opens
  useEffect(() => {
    if (isOpen) {
      loadSnapshots();
    }
  }, [isOpen]);

  const loadSnapshots = () => {
    const allSnapshots = TimelineManager.getSnapshots();
    setSnapshots(allSnapshots);
    
    const current = TimelineManager.getCurrentSnapshot();
    setCurrentSnapshotId(current?.id || null);
  };

  const handleSaveSnapshot = () => {
    if (!saveTitle.trim()) return;
    
    TimelineManager.saveSnapshot(nodes, edges, saveTitle, saveDescription);
    setSaveTitle("");
    setSaveDescription("");
    setShowSaveForm(false);
    loadSnapshots();
  };

  const handleRestoreSnapshot = (snapshotId: string) => {
    const snapshot = TimelineManager.restoreSnapshot(snapshotId);
    if (snapshot) {
      setNodes(snapshot.nodes);
      setEdges(snapshot.edges);
      setCurrentSnapshotId(snapshotId);
    }
  };

  const handleDeleteSnapshot = (snapshotId: string) => {
    if (confirm("Are you sure you want to delete this snapshot?")) {
      TimelineManager.deleteSnapshot(snapshotId);
      loadSnapshots();
    }
  };

  const handleAutoSave = () => {
    TimelineManager.autoSave(nodes, edges);
    loadSnapshots();
  };

  const handleExportTimeline = () => {
    const jsonData = TimelineManager.exportTimeline();
    const blob = new Blob([jsonData], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `mindforge-timeline-${new Date().toISOString().split('T')[0]}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const handleImportTimeline = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        const content = e.target?.result as string;
        if (TimelineManager.importTimeline(content)) {
          loadSnapshots();
          alert("Timeline imported successfully!");
        } else {
          alert("Failed to import timeline. Please check the file format.");
        }
      };
      reader.readAsText(file);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center">
      <div className="bg-slate-800 rounded-lg shadow-2xl w-full max-w-4xl h-5/6 flex flex-col border border-slate-700">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-slate-700">
          <div className="flex items-center gap-3">
            <span className="text-2xl">⏰</span>
            <div>
              <h2 className="text-xl font-bold text-white">Investigation Timeline</h2>
              <p className="text-sm text-slate-400">{snapshots.length} snapshots saved</p>
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            <button
              onClick={handleAutoSave}
              className="px-3 py-2 bg-green-600 text-white rounded-md text-sm font-medium hover:bg-green-700 transition-colors"
              title="Quick save current state"
            >
              💾 Auto Save
            </button>
            
            <button
              onClick={() => setShowSaveForm(true)}
              className="px-3 py-2 bg-blue-600 text-white rounded-md text-sm font-medium hover:bg-blue-700 transition-colors"
            >
              📸 New Snapshot
            </button>
            
            <button
              onClick={onClose}
              className="p-2 text-slate-400 hover:text-white hover:bg-slate-700 rounded-md transition-colors"
            >
              ✕
            </button>
          </div>
        </div>

        {/* Save Form */}
        {showSaveForm && (
          <div className="p-4 bg-slate-900 border-b border-slate-700">
            <div className="space-y-3">
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-1">
                  Snapshot Title *
                </label>
                <input
                  type="text"
                  value={saveTitle}
                  onChange={(e) => setSaveTitle(e.target.value)}
                  placeholder="e.g., Initial lead discovery, Evidence compilation..."
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded-md text-white placeholder-slate-400 focus:border-blue-500 focus:outline-none"
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-slate-300 mb-1">
                  Description (Optional)
                </label>
                <textarea
                  value={saveDescription}
                  onChange={(e) => setSaveDescription(e.target.value)}
                  placeholder="Describe what was discovered or achieved at this point..."
                  className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded-md text-white placeholder-slate-400 focus:border-blue-500 focus:outline-none h-20 resize-none"
                />
              </div>
              
              <div className="flex gap-2">
                <button
                  onClick={handleSaveSnapshot}
                  disabled={!saveTitle.trim()}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  Save Snapshot
                </button>
                <button
                  onClick={() => {
                    setShowSaveForm(false);
                    setSaveTitle("");
                    setSaveDescription("");
                  }}
                  className="px-4 py-2 bg-slate-600 text-white rounded-md text-sm font-medium hover:bg-slate-700 transition-colors"
                >
                  Cancel
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Timeline List */}
        <div className="flex-1 overflow-y-auto p-6">
          {snapshots.length === 0 ? (
            <div className="text-center py-12">
              <div className="text-6xl mb-4">📷</div>
              <h3 className="text-lg font-medium text-white mb-2">No snapshots yet</h3>
              <p className="text-slate-400 mb-4">
                Save investigation milestones to track your progress and return to previous states.
              </p>
              <button
                onClick={() => setShowSaveForm(true)}
                className="px-4 py-2 bg-blue-600 text-white rounded-md font-medium hover:bg-blue-700 transition-colors"
              >
                Create First Snapshot
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              {snapshots.map((snapshot) => (
                <div
                  key={snapshot.id}
                  className={`border rounded-lg p-4 transition-all cursor-pointer ${
                    currentSnapshotId === snapshot.id
                      ? "border-blue-500 bg-blue-500/10"
                      : "border-slate-600 bg-slate-800/50 hover:border-slate-500"
                  }`}
                  onClick={() => handleRestoreSnapshot(snapshot.id)}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-2 mb-1">
                        <h3 className="font-medium text-white">{snapshot.title}</h3>
                        {currentSnapshotId === snapshot.id && (
                          <span className="text-xs bg-blue-500 text-white px-2 py-1 rounded">
                            Current
                          </span>
                        )}
                      </div>
                      
                      {snapshot.description && (
                        <p className="text-sm text-slate-400 mb-2">{snapshot.description}</p>
                      )}
                      
                      <div className="flex items-center gap-4 text-xs text-slate-400">
                        <span>{formatTimestamp(snapshot.timestamp)}</span>
                        <span>•</span>
                        <span>{timeAgo(snapshot.timestamp)}</span>
                        <span>•</span>
                        <span>{snapshot.metadata.nodeCount} nodes</span>
                        <span>•</span>
                        <span>{snapshot.metadata.edgeCount} connections</span>
                      </div>
                    </div>
                    
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDeleteSnapshot(snapshot.id);
                      }}
                      className="p-1 text-slate-400 hover:text-red-400 hover:bg-red-400/10 rounded transition-colors"
                      title="Delete snapshot"
                    >
                      🗑️
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="border-t border-slate-700 p-4">
          <div className="flex items-center justify-between">
            <div className="flex gap-2">
              <button
                onClick={handleExportTimeline}
                className="px-3 py-2 bg-slate-600 text-white rounded-md text-sm font-medium hover:bg-slate-700 transition-colors"
              >
                📤 Export Timeline
              </button>
              
              <label className="px-3 py-2 bg-slate-600 text-white rounded-md text-sm font-medium hover:bg-slate-700 transition-colors cursor-pointer">
                📥 Import Timeline
                <input
                  type="file"
                  accept=".json"
                  onChange={handleImportTimeline}
                  className="hidden"
                />
              </label>
              
              <button
                onClick={() => {
                  if (confirm("This will delete all saved snapshots. Are you sure?")) {
                    TimelineManager.clearTimeline();
                    loadSnapshots();
                  }
                }}
                className="px-3 py-2 bg-red-600 text-white rounded-md text-sm font-medium hover:bg-red-700 transition-colors"
              >
                🗑️ Clear All
              </button>
            </div>
            
            <div className="text-xs text-slate-400">
              Max {TimelineManager["MAX_SNAPSHOTS"]} snapshots
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default TimelinePanel;