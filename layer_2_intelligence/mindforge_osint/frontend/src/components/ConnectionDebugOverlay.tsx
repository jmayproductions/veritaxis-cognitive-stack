import { useState, useEffect } from 'react';
import { useReactFlow, useStoreApi } from 'reactflow';

interface ConnectionDebugOverlayProps {
  enabled?: boolean;
}

interface ConnectionState {
  isConnecting: boolean;
  fromNode?: string;
  fromHandle?: string;
  toNode?: string;
  toHandle?: string;
  timestamp: number;
}

/**
 * Production Debug Overlay for Connection Monitoring
 * 
 * Displays real-time connection state during edge creation and updates.
 * Toggle with enabled prop - should be false in production builds.
 */
export function ConnectionDebugOverlay({ enabled = false }: ConnectionDebugOverlayProps) {
  const [connectionState, setConnectionState] = useState<ConnectionState>({
    isConnecting: false,
    timestamp: Date.now(),
  });
  const [edgeUpdateCount, setEdgeUpdateCount] = useState(0);
  const [ghostTrailEnabled, setGhostTrailEnabled] = useState(true);
  
  const store = useStoreApi();
  const reactFlow = useReactFlow();

  useEffect(() => {
    if (!enabled) return;

    const unsubscribe = store.subscribe((state) => {
      const { connectionNodeId, connectionHandleId } = state;
      
      if (connectionNodeId) {
        setConnectionState({
          isConnecting: true,
          fromNode: connectionNodeId,
          fromHandle: connectionHandleId || undefined,
          timestamp: Date.now(),
        });
      } else {
        setConnectionState(prev => ({
          ...prev,
          isConnecting: false,
        }));
      }
    });

    return unsubscribe;
  }, [enabled, store]);

  // Monitor edge updates
  useEffect(() => {
    if (!enabled) return;

    const handleEdgeUpdate = () => {
      setEdgeUpdateCount(prev => prev + 1);
      console.log('📝 Edge Update Event:', {
        count: edgeUpdateCount + 1,
        timestamp: new Date().toISOString(),
      });
    };

    // Listen for edge changes
    const edges = reactFlow.getEdges();
    const prevEdgeCount = edges.length;

    const interval = setInterval(() => {
      const currentEdges = reactFlow.getEdges();
      if (currentEdges.length !== prevEdgeCount) {
        handleEdgeUpdate();
      }
    }, 100);

    return () => clearInterval(interval);
  }, [enabled, reactFlow, edgeUpdateCount]);

  if (!enabled) return null;

  return (
    <div className="fixed top-4 right-4 z-[10000] bg-black/90 border border-emerald-500/50 rounded-lg p-4 text-xs font-mono text-emerald-400 shadow-2xl max-w-md">
      <div className="flex items-center justify-between mb-3 border-b border-emerald-500/30 pb-2">
        <h3 className="font-bold text-emerald-300">🔗 Connection Debug</h3>
        <button
          onClick={() => setGhostTrailEnabled(!ghostTrailEnabled)}
          className="px-2 py-1 bg-emerald-500/20 hover:bg-emerald-500/30 rounded text-[10px] transition-colors"
        >
          Ghost Trail: {ghostTrailEnabled ? 'ON' : 'OFF'}
        </button>
      </div>
      
      <div className="space-y-2">
        <div className="flex items-center gap-2">
          <div className={`w-2 h-2 rounded-full ${connectionState.isConnecting ? 'bg-emerald-400 animate-pulse' : 'bg-gray-600'}`} />
          <span>Status: {connectionState.isConnecting ? 'CONNECTING' : 'IDLE'}</span>
        </div>
        
        {connectionState.isConnecting && (
          <>
            <div>From Node: <span className="text-blue-400">{connectionState.fromNode}</span></div>
            <div>From Handle: <span className="text-blue-400">{connectionState.fromHandle || 'N/A'}</span></div>
          </>
        )}
        
        <div>Edge Updates: <span className="text-yellow-400">{edgeUpdateCount}</span></div>
        
        <div className="text-[10px] text-gray-500 mt-3 pt-2 border-t border-emerald-500/20">
          Last Update: {new Date(connectionState.timestamp).toLocaleTimeString()}
        </div>
      </div>
      
      {/* Instructions */}
      <div className="mt-4 pt-3 border-t border-emerald-500/20 text-[10px] text-gray-400">
        <p className="mb-1">📋 Instructions:</p>
        <ul className="space-y-1 list-disc list-inside">
          <li>Drag from handle to create connection</li>
          <li>Drag edge updater to reconnect</li>
          <li>Watch status indicator during drag</li>
        </ul>
      </div>
    </div>
  );
}

export default ConnectionDebugOverlay;
