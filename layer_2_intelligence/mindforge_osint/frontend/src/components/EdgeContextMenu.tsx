import React, { useState } from 'react';
import { useOSINTGraphStore } from '../hooks/useGraphStore';
import { FORENSIC_EDGE_TYPES, EDGE_STRENGTH_STYLES, getEdgeTypesByCategory, EdgeCategory } from '../types/edges';

interface EdgeContextMenuProps {
  show: boolean;
  x: number;
  y: number;
  edgeId: string | null;
  onClose: () => void;
}

export const EdgeContextMenu: React.FC<EdgeContextMenuProps> = ({ 
  show, 
  x, 
  y, 
  edgeId, 
  onClose 
}) => {
  const { edges, updateEdge, deleteEdge } = useOSINTGraphStore();
  const [showPrimary, setShowPrimary] = useState(true);
  const [showSecondary, setShowSecondary] = useState(false);

  if (!show || !edgeId) return null;

  const currentEdge = edges.find(edge => edge.id === edgeId);
  if (!currentEdge) return null;

  const currentType = currentEdge.data?.type || 'communication';
  const currentStrength = currentEdge.data?.strength || 'medium';
  const currentBidirectional = currentEdge.data?.bidirectional || false;
  const currentDirection = currentEdge.data?.direction || 'forward';

  const updateEdgeData = (dataPatch: Record<string, unknown>) => {
    updateEdge(edgeId, {
      data: {
        ...(currentEdge.data || {}),
        ...dataPatch
      }
    });
  };

  const { primary, secondary } = getEdgeTypesByCategory();

  const strengthLevels = Object.entries(EDGE_STRENGTH_STYLES).map(([key, style]) => ({
    key,
    ...style
  }));

  const handleTypeChange = (newType: EdgeCategory) => {
    const edgeStyle = FORENSIC_EDGE_TYPES[newType];
    updateEdgeData({
      type: newType,
      color: edgeStyle.color,
      animated: edgeStyle.animationType !== 'none',
      style: {
        strokeDasharray: edgeStyle.dashArray
      }
    });

    onClose();
  };

  const handleStrengthChange = (newStrength: string) => {
    updateEdgeData({
      strength: newStrength
    });

    onClose();
  };

  const handleDirectionToggle = () => {
    const newBidirectional = !currentBidirectional;

    updateEdgeData({
      bidirectional: newBidirectional,
      direction: newBidirectional ? 'forward' : currentDirection
    });

    onClose();
  };

  const handleDirectionChange = () => {
    const newDirection = currentDirection === 'forward' ? 'reverse' : 'forward';

    updateEdgeData({
      direction: newDirection
    });

    onClose();
  };

  const handleDelete = () => {
    if (edgeId && confirm('Are you sure you want to delete this connection?')) {
      deleteEdge(edgeId);
      onClose();
    }
  };

  return (
    <div
      className="fixed z-50 bg-slate-900/95 backdrop-blur-sm border border-cyan-500/30 rounded-lg shadow-2xl min-w-[350px] max-w-[400px]"
      style={{
        left: Math.min(x, window.innerWidth - 400),
        top: Math.min(y, window.innerHeight - 600),
        maxHeight: Math.min(650, window.innerHeight - 100),
        overflowY: 'auto'
      }}
    >
      {/* Header */}
      <div className="p-3 border-b border-slate-700/50 bg-gradient-to-r from-cyan-900/20 to-blue-900/20">
        <h3 className="text-sm font-semibold text-cyan-300 flex items-center gap-2">
          🔗 Connection Properties
        </h3>
        <p className="text-xs text-slate-400 mt-1">
          Professional forensic intelligence taxonomy
        </p>
      </div>

      {/* Connection Type Section with Tabs */}
      <div className="p-3 border-b border-slate-700/30">
        <div className="flex gap-2 mb-3">
          <button
            onClick={() => { setShowPrimary(true); setShowSecondary(false); }}
            className={`flex-1 px-3 py-1.5 rounded text-xs font-medium transition-all ${
              showPrimary
                ? 'bg-cyan-500/20 border border-cyan-500/40 text-cyan-300'
                : 'bg-slate-700/30 text-slate-400 hover:text-slate-300'
            }`}
          >
            Primary ({primary.length})
          </button>
          <button
            onClick={() => { setShowPrimary(false); setShowSecondary(true); }}
            className={`flex-1 px-3 py-1.5 rounded text-xs font-medium transition-all ${
              showSecondary
                ? 'bg-purple-500/20 border border-purple-500/40 text-purple-300'
                : 'bg-slate-700/30 text-slate-400 hover:text-slate-300'
            }`}
          >
            Secondary ({secondary.length})
          </button>
        </div>

        {/* Primary Types */}
        {showPrimary && (
          <div className="space-y-1 max-h-80 overflow-y-auto">
            {primary.map(({ key, style }) => (
              <button
                key={key}
                onClick={() => handleTypeChange(key)}
                className={`w-full flex items-center gap-2 px-2 py-2 rounded-md text-xs transition-all duration-200 ${
                  currentType === key
                    ? 'bg-cyan-500/20 border border-cyan-500/40 text-cyan-300'
                    : 'hover:bg-slate-700/30 text-slate-300 hover:text-white'
                }`}
                style={{
                  borderLeft: currentType === key ? `3px solid ${style.color}` : '3px solid transparent'
                }}
              >
                <span className="text-sm">{style.icon}</span>
                <div className="flex flex-col items-start flex-1 min-w-0">
                  <span className="font-medium text-xs truncate w-full">{style.label}</span>
                  <span className="text-[10px] text-slate-400 truncate w-full">{style.description}</span>
                </div>
                {currentType === key && (
                  <div 
                    className="w-2 h-2 rounded-full flex-shrink-0" 
                    style={{ backgroundColor: style.color, boxShadow: `0 0 8px ${style.color}` }}
                  />
                )}
              </button>
            ))}
          </div>
        )}

        {/* Secondary Types */}
        {showSecondary && (
          <div className="space-y-1 max-h-80 overflow-y-auto">
            {secondary.map(({ key, style }) => (
              <button
                key={key}
                onClick={() => handleTypeChange(key)}
                className={`w-full flex items-center gap-2 px-2 py-2 rounded-md text-xs transition-all duration-200 ${
                  currentType === key
                    ? 'bg-purple-500/20 border border-purple-500/40 text-purple-300'
                    : 'hover:bg-slate-700/30 text-slate-300 hover:text-white'
                }`}
                style={{
                  borderLeft: currentType === key ? `3px solid ${style.color}` : '3px solid transparent'
                }}
              >
                <span className="text-sm">{style.icon}</span>
                <div className="flex flex-col items-start flex-1 min-w-0">
                  <span className="font-medium text-xs truncate w-full">{style.label}</span>
                  <span className="text-[10px] text-slate-400 truncate w-full">{style.description}</span>
                </div>
                {currentType === key && (
                  <div 
                    className="w-2 h-2 rounded-full flex-shrink-0" 
                    style={{ backgroundColor: style.color, boxShadow: `0 0 8px ${style.color}` }}
                  />
                )}
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Strength Section */}
      <div className="p-3 border-b border-slate-700/30">
        <h4 className="text-xs font-medium text-slate-300 mb-2 uppercase tracking-wide">
          Connection Strength
        </h4>
        <div className="space-y-1">
          {strengthLevels.map(strength => (
            <button
              key={strength.key}
              onClick={() => handleStrengthChange(strength.key)}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-all duration-200 ${
                currentStrength === strength.key
                  ? 'bg-emerald-500/20 border border-emerald-500/40 text-emerald-300'
                  : 'hover:bg-slate-700/30 text-slate-300 hover:text-white'
              }`}
            >
              <span className="text-base">{strength.label.split(' ')[0]}</span>
              <div className="flex flex-col items-start flex-1">
                <span className="font-medium">{strength.label.split(' ').slice(1).join(' ')}</span>
                <span className="text-xs text-slate-400">{strength.description}</span>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Direction Section */}
      <div className="p-3 border-b border-slate-700/30">
        <h4 className="text-xs font-medium text-slate-300 mb-2 uppercase tracking-wide">
          Direction & Flow
        </h4>
        <button
          onClick={handleDirectionToggle}
          className={`w-full flex items-center gap-3 px-3 py-2 rounded-md text-sm transition-all duration-200 ${
            currentBidirectional
              ? 'bg-orange-500/20 border border-orange-500/40 text-orange-300'
              : 'bg-blue-500/20 border border-blue-500/40 text-blue-300'
          }`}
        >
          <span className="text-base">
            {currentBidirectional ? '↔️' : '→'}
          </span>
          <div className="flex flex-col items-start flex-1">
            <span className="font-medium">
              {currentBidirectional ? 'Bidirectional' : 'Unidirectional'}
            </span>
            <span className="text-xs text-slate-400">
              {currentBidirectional ? 'Flow in both directions' : 'Flow in one direction'}
            </span>
          </div>
        </button>
        
        {/* Direction Control for Unidirectional Edges */}
        {!currentBidirectional && (
          <button
            onClick={handleDirectionChange}
            className="w-full mt-2 flex items-center gap-3 px-3 py-2 rounded-md text-sm bg-indigo-500/20 border border-indigo-500/40 text-indigo-300 hover:bg-indigo-500/30 transition-all duration-200"
          >
            <span className="text-base">
              {currentDirection === 'forward' ? '➡️' : '⬅️'}
            </span>
            <div className="flex flex-col items-start flex-1">
              <span className="font-medium">
                {currentDirection === 'forward' ? 'Forward Flow' : 'Reverse Flow'}
              </span>
              <span className="text-xs text-slate-400">
                {currentDirection === 'forward' ? 'Source → Target' : 'Target ← Source'}
              </span>
            </div>
          </button>
        )}
      </div>

      {/* Actions Section */}
      <div className="p-3">
        <button
          onClick={handleDelete}
          className="w-full flex items-center gap-3 px-3 py-2 rounded-md text-sm bg-red-500/20 border border-red-500/40 text-red-300 hover:bg-red-500/30 transition-all duration-200"
        >
          <span className="text-base">🗑️</span>
          <span className="font-medium">Delete Connection</span>
        </button>
      </div>

      {/* Close instruction */}
      <div className="px-3 pb-2">
        <p className="text-xs text-slate-500">
          Click anywhere outside to close
        </p>
      </div>
    </div>
  );
};

export default EdgeContextMenu;