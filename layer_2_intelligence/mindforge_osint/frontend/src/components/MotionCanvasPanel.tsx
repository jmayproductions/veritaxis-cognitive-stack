import React, { useState, useEffect, useRef } from "react";
import { useReactFlow } from "reactflow";
import { 
  MotionCanvasManager, 
  MotionSequence, 
  MotionKeyframe,
  formatDuration 
} from "../utils/motionCanvas";
import { useOSINTGraphStore } from "../hooks/useGraphStore";

interface MotionCanvasPanelProps {
  isOpen: boolean;
  onClose: () => void;
}

const MotionCanvasPanel: React.FC<MotionCanvasPanelProps> = ({ isOpen, onClose }) => {
  const [sequences, setSequences] = useState<MotionSequence[]>([]);
  const [currentSequence, setCurrentSequence] = useState<MotionSequence | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [playbackSpeed, setPlaybackSpeed] = useState(1);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [newSequenceTitle, setNewSequenceTitle] = useState("");
  const [newSequenceDescription, setNewSequenceDescription] = useState("");

  const intervalRef = useRef<number | null>(null);
  const { setCenter, getViewport } = useReactFlow();
  const { nodes, edges } = useOSINTGraphStore();

  // Load sequences on mount
  useEffect(() => {
    if (isOpen) {
      loadSequences();
    }
  }, [isOpen]);

  // Playback control
  useEffect(() => {
    if (isPlaying && currentSequence) {
      intervalRef.current = window.setInterval(() => {
        setCurrentTime(prevTime => {
          const newTime = prevTime + (50 * playbackSpeed);
          
          if (newTime >= currentSequence.totalDuration) {
            setIsPlaying(false);
            return currentSequence.totalDuration;
          }
          
          // Update camera position
          const { camera, currentKeyframe } = MotionCanvasManager.getCameraAtTime(currentSequence, newTime);
          setCenter(camera.x, camera.y, { zoom: camera.zoom, duration: 0 });
          
          return newTime;
        });
      }, 50);
    } else {
      if (intervalRef.current) {
        window.clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
    }

    return () => {
      if (intervalRef.current) {
        window.clearInterval(intervalRef.current);
      }
    };
  }, [isPlaying, currentSequence, playbackSpeed, setCenter]);

  const loadSequences = () => {
    const allSequences = MotionCanvasManager.getSequences();
    setSequences(allSequences);
  };

  const handleCreateSequence = () => {
    if (!newSequenceTitle.trim()) return;

    const sequence = MotionCanvasManager.createSequence(
      newSequenceTitle,
      nodes,
      edges,
      newSequenceDescription
    );

    MotionCanvasManager.saveSequence(sequence);
    setNewSequenceTitle("");
    setNewSequenceDescription("");
    setShowCreateForm(false);
    loadSequences();
    setCurrentSequence(sequence);
  };

  const handleCreateAutoTour = () => {
    const sequence = MotionCanvasManager.createAutoTour(nodes, edges);
    MotionCanvasManager.saveSequence(sequence);
    loadSequences();
    setCurrentSequence(sequence);
  };

  const handleAddKeyframe = () => {
    if (!currentSequence) return;

    const viewport = getViewport();
    const camera = {
      x: -viewport.x,
      y: -viewport.y,
      zoom: viewport.zoom,
    };

    MotionCanvasManager.addKeyframe(
      currentSequence,
      camera,
      undefined,
      `Keyframe ${currentSequence.keyframes.length + 1}`,
      "Auto-captured camera position",
      3000,
      "smooth",
      1000
    );

    MotionCanvasManager.saveSequence(currentSequence);
    setCurrentSequence({ ...currentSequence });
  };

  const handlePlay = () => {
    if (!currentSequence) return;
    setIsPlaying(true);
  };

  const handlePause = () => {
    setIsPlaying(false);
  };

  const handleStop = () => {
    setIsPlaying(false);
    setCurrentTime(0);
  };

  const handleSeek = (time: number) => {
    if (!currentSequence) return;
    
    setCurrentTime(time);
    const { camera } = MotionCanvasManager.getCameraAtTime(currentSequence, time);
    setCenter(camera.x, camera.y, { zoom: camera.zoom, duration: 300 });
  };

  const handleDeleteSequence = (sequenceId: string) => {
    if (confirm("Are you sure you want to delete this sequence?")) {
      MotionCanvasManager.deleteSequence(sequenceId);
      loadSequences();
      if (currentSequence?.id === sequenceId) {
        setCurrentSequence(null);
      }
    }
  };

  const handleExportSequence = (sequence: MotionSequence) => {
    const script = MotionCanvasManager.exportSequenceScript(sequence);
    const blob = new Blob([script], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `motion-sequence-${sequence.title.replace(/[^a-z0-9]/gi, '-')}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center">
      <div className="bg-slate-800 rounded-lg shadow-2xl w-full max-w-6xl h-5/6 flex flex-col border border-slate-700">
        {/* Header */}
        <div className="flex items-center justify-between p-6 border-b border-slate-700">
          <div className="flex items-center gap-3">
            <span className="text-2xl">🎬</span>
            <div>
              <h2 className="text-xl font-bold text-white">Motion Canvas</h2>
              <p className="text-sm text-slate-400">Cinematic Investigation Presentations</p>
            </div>
          </div>
          
          <div className="flex items-center gap-2">
            <button
              onClick={handleCreateAutoTour}
              className="px-3 py-2 bg-purple-600 text-white rounded-md text-sm font-medium hover:bg-purple-700 transition-colors"
              title="Auto-generate tour of all investigation events"
            >
              🎯 Auto Tour
            </button>
            
            <button
              onClick={() => setShowCreateForm(true)}
              className="px-3 py-2 bg-blue-600 text-white rounded-md text-sm font-medium hover:bg-blue-700 transition-colors"
            >
              🎬 New Sequence
            </button>
            
            <button
              onClick={onClose}
              className="p-2 text-slate-400 hover:text-white hover:bg-slate-700 rounded-md transition-colors"
            >
              ✕
            </button>
          </div>
        </div>

        <div className="flex flex-1 overflow-hidden">
          {/* Sequence List */}
          <div className="w-1/3 border-r border-slate-700 flex flex-col">
            <div className="p-4 border-b border-slate-700">
              <h3 className="font-medium text-white mb-2">Sequences ({sequences.length})</h3>
            </div>
            
            <div className="flex-1 overflow-y-auto p-4 space-y-3">
              {sequences.map((sequence) => (
                <div
                  key={sequence.id}
                  className={`p-3 rounded-lg cursor-pointer transition-all ${
                    currentSequence?.id === sequence.id
                      ? "bg-blue-500/20 border border-blue-500/30"
                      : "bg-slate-800/50 border border-slate-600 hover:border-slate-500"
                  }`}
                  onClick={() => {
                    setCurrentSequence(sequence);
                    setCurrentTime(0);
                    setIsPlaying(false);
                  }}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h4 className="font-medium text-white text-sm">{sequence.title}</h4>
                      {sequence.description && (
                        <p className="text-xs text-slate-400 mt-1">{sequence.description}</p>
                      )}
                      <div className="flex items-center gap-3 mt-2 text-xs text-slate-400">
                        <span>{formatDuration(sequence.totalDuration)}</span>
                        <span>•</span>
                        <span>{sequence.keyframes.length} keyframes</span>
                      </div>
                    </div>
                    
                    <div className="flex gap-1">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleExportSequence(sequence);
                        }}
                        className="p-1 text-slate-400 hover:text-green-400 rounded"
                        title="Export sequence"
                      >
                        📤
                      </button>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDeleteSequence(sequence.id);
                        }}
                        className="p-1 text-slate-400 hover:text-red-400 rounded"
                        title="Delete sequence"
                      >
                        🗑️
                      </button>
                    </div>
                  </div>
                </div>
              ))}
              
              {sequences.length === 0 && (
                <div className="text-center py-8">
                  <div className="text-4xl mb-2">🎬</div>
                  <p className="text-slate-400 text-sm">No sequences yet</p>
                  <button
                    onClick={() => setShowCreateForm(true)}
                    className="mt-2 px-3 py-1 bg-blue-600 text-white rounded text-sm hover:bg-blue-700"
                  >
                    Create First Sequence
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Main Panel */}
          <div className="flex-1 flex flex-col">
            {/* Create Form */}
            {showCreateForm && (
              <div className="p-4 bg-slate-900 border-b border-slate-700">
                <h3 className="font-medium text-white mb-3">Create New Sequence</h3>
                <div className="space-y-3">
                  <input
                    type="text"
                    value={newSequenceTitle}
                    onChange={(e) => setNewSequenceTitle(e.target.value)}
                    placeholder="Sequence title..."
                    className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded text-white placeholder-slate-400 focus:border-blue-500 focus:outline-none"
                  />
                  <textarea
                    value={newSequenceDescription}
                    onChange={(e) => setNewSequenceDescription(e.target.value)}
                    placeholder="Description (optional)..."
                    className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded text-white placeholder-slate-400 focus:border-blue-500 focus:outline-none h-20 resize-none"
                  />
                  <div className="flex gap-2">
                    <button
                      onClick={handleCreateSequence}
                      disabled={!newSequenceTitle.trim()}
                      className="px-4 py-2 bg-blue-600 text-white rounded text-sm font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      Create Sequence
                    </button>
                    <button
                      onClick={() => {
                        setShowCreateForm(false);
                        setNewSequenceTitle("");
                        setNewSequenceDescription("");
                      }}
                      className="px-4 py-2 bg-slate-600 text-white rounded text-sm font-medium hover:bg-slate-700"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              </div>
            )}

            {/* Current Sequence Controls */}
            {currentSequence ? (
              <div className="flex-1 flex flex-col">
                {/* Playback Controls */}
                <div className="p-4 border-b border-slate-700">
                  <div className="flex items-center justify-between mb-3">
                    <div>
                      <h3 className="font-medium text-white">{currentSequence.title}</h3>
                      <p className="text-sm text-slate-400">
                        {formatDuration(currentTime)} / {formatDuration(currentSequence.totalDuration)}
                      </p>
                    </div>
                    
                    <div className="flex items-center gap-2">
                      <select
                        value={playbackSpeed}
                        onChange={(e) => setPlaybackSpeed(Number(e.target.value))}
                        className="px-2 py-1 bg-slate-700 border border-slate-600 rounded text-white text-sm"
                      >
                        <option value={0.5}>0.5x</option>
                        <option value={1}>1x</option>
                        <option value={1.5}>1.5x</option>
                        <option value={2}>2x</option>
                      </select>
                      
                      <button
                        onClick={isPlaying ? handlePause : handlePlay}
                        className="px-3 py-2 bg-green-600 text-white rounded text-sm font-medium hover:bg-green-700"
                      >
                        {isPlaying ? "⏸️ Pause" : "▶️ Play"}
                      </button>
                      
                      <button
                        onClick={handleStop}
                        className="px-3 py-2 bg-red-600 text-white rounded text-sm font-medium hover:bg-red-700"
                      >
                        ⏹️ Stop
                      </button>
                      
                      <button
                        onClick={handleAddKeyframe}
                        className="px-3 py-2 bg-blue-600 text-white rounded text-sm font-medium hover:bg-blue-700"
                      >
                        📍 Add Keyframe
                      </button>
                    </div>
                  </div>
                  
                  {/* Timeline Scrubber */}
                  <div className="w-full">
                    <input
                      type="range"
                      min={0}
                      max={currentSequence.totalDuration}
                      value={currentTime}
                      onChange={(e) => handleSeek(Number(e.target.value))}
                      className="w-full h-2 bg-slate-700 rounded-lg appearance-none cursor-pointer slider"
                    />
                  </div>
                </div>

                {/* Keyframes List */}
                <div className="flex-1 overflow-y-auto p-4">
                  <div className="space-y-3">
                    {currentSequence.keyframes.map((keyframe, index) => (
                      <div
                        key={keyframe.id}
                        className="p-3 bg-slate-800/50 border border-slate-600 rounded-lg cursor-pointer hover:border-slate-500 transition-all"
                        onClick={() => handleSeek(keyframe.timestamp)}
                      >
                        <div className="flex items-center justify-between">
                          <div className="flex-1">
                            <div className="flex items-center gap-2">
                              <span className="text-sm font-medium text-white">
                                #{index + 1} {keyframe.title || `Keyframe ${index + 1}`}
                              </span>
                              <span className="text-xs bg-slate-700 text-slate-300 px-2 py-1 rounded">
                                {formatDuration(keyframe.timestamp)}
                              </span>
                            </div>
                            {keyframe.description && (
                              <p className="text-xs text-slate-400 mt-1">{keyframe.description}</p>
                            )}
                            <div className="flex items-center gap-3 mt-2 text-xs text-slate-400">
                              <span>Duration: {formatDuration(keyframe.duration)}</span>
                              <span>•</span>
                              <span>Transition: {keyframe.transition.type}</span>
                              <span>•</span>
                              <span>Zoom: {keyframe.camera.zoom.toFixed(2)}x</span>
                            </div>
                          </div>
                        </div>
                      </div>
                    ))}
                    
                    {currentSequence.keyframes.length === 0 && (
                      <div className="text-center py-8">
                        <div className="text-4xl mb-2">📍</div>
                        <p className="text-slate-400 text-sm mb-2">No keyframes yet</p>
                        <p className="text-slate-500 text-xs mb-4">
                          Position the camera where you want and click "Add Keyframe"
                        </p>
                        <button
                          onClick={handleAddKeyframe}
                          className="px-4 py-2 bg-blue-600 text-white rounded text-sm font-medium hover:bg-blue-700"
                        >
                          Add First Keyframe
                        </button>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ) : (
              <div className="flex-1 flex items-center justify-center">
                <div className="text-center">
                  <div className="text-6xl mb-4">🎬</div>
                  <h3 className="text-lg font-medium text-white mb-2">No sequence selected</h3>
                  <p className="text-slate-400 mb-4">
                    Select a sequence from the list or create a new one to start creating cinematic presentations.
                  </p>
                  <button
                    onClick={() => setShowCreateForm(true)}
                    className="px-4 py-2 bg-blue-600 text-white rounded font-medium hover:bg-blue-700"
                  >
                    Create New Sequence
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default MotionCanvasPanel;