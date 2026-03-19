import { useCallback } from 'react';
import { Node, useReactFlow } from 'reactflow';
import { snapPosition, snapDimensions } from '../utils/snapToGrid';
import { ENABLE_NODE_SNAP, ENABLE_FENCE_SNAP, SNAP_GRID_SIZE } from '../config/editorSettings';

interface FenceNodeData {
  width?: number;
  height?: number;
  containedNodes?: string[];
}

export const SNAP_THRESHOLD = 20; // pixels - snap distance for auto-grouping

/**
 * Hook for fence snapping and grouping logic
 * Handles:
 * - Auto-snapping nodes to fences
 * - Moving contained nodes with fence
 * - Updating containedNodes tracking
 */
export function useFenceSnapping() {
  const { setNodes, getNodes } = useReactFlow();

  /**
   * Check if a point is inside a fence
   */
  const isPointInFence = useCallback(
    (x: number, y: number, fence: Node<FenceNodeData>) => {
      const { width = 400, height = 300 } = fence.data;
      return (
        x >= fence.position.x &&
        x <= fence.position.x + width &&
        y >= fence.position.y &&
        y <= fence.position.y + height
      );
    },
    []
  );

  /**
   * Check if a node is fully contained within a fence
   */
  const isNodeInFence = useCallback(
    (node: Node, fence: Node<FenceNodeData>) => {
      const { width = 400, height = 300 } = fence.data;
      
      // Assume node is ~100x100 for containment check
      const nodeWidth = 100;
      const nodeHeight = 100;

      const nodeRight = node.position.x + nodeWidth;
      const nodeBottom = node.position.y + nodeHeight;
      const fenceRight = fence.position.x + width;
      const fenceBottom = fence.position.y + height;

      return (
        node.position.x >= fence.position.x &&
        node.position.y >= fence.position.y &&
        nodeRight <= fenceRight &&
        nodeBottom <= fenceBottom
      );
    },
    []
  );

  /**
   * Handle fence drag - move all contained nodes with snapping
   */
  const onFenceDrag = useCallback(
    (fenceId: string, deltaX: number, deltaY: number) => {
      setNodes((nds) => {
        const fence = nds.find((n) => n.id === fenceId);
        if (!fence || fence.type !== 'fence') return nds;

        const containedIds = fence.data.containedNodes || [];

        return nds.map((node) => {
          // Move the fence itself
          if (node.id === fenceId) {
            const newPosition = {
              x: node.position.x + deltaX,
              y: node.position.y + deltaY,
            };

            return {
              ...node,
              position: ENABLE_FENCE_SNAP ? snapPosition(newPosition) : newPosition,
            };
          }

          // Move contained nodes with the fence
          if (containedIds.includes(node.id)) {
            const newPosition = {
              x: node.position.x + deltaX,
              y: node.position.y + deltaY,
            };

            return {
              ...node,
              position: ENABLE_NODE_SNAP ? snapPosition(newPosition) : newPosition,
            };
          }

          return node;
        });
      });
    },
    [setNodes]
  );

  /**
   * Update fence containment after any node move
   */
  const updateFenceContainment = useCallback(() => {
    setNodes((nds) => {
      const fences = nds.filter((n) => n.type === 'fence');
      const regularNodes = nds.filter((n) => n.type !== 'fence');

      // For each fence, recalculate contained nodes
      const updatedFences = fences.map((fence) => {
        const containedIds = regularNodes
          .filter((node) => isNodeInFence(node, fence as Node<FenceNodeData>))
          .map((n) => n.id);

        return {
          ...fence,
          data: {
            ...fence.data,
            containedNodes: containedIds,
          },
        };
      });

      // Merge updated fences with regular nodes
      return [
        ...updatedFences,
        ...regularNodes,
      ];
    });
  }, [setNodes, isNodeInFence]);

  /**
   * Snap node to nearest fence if within threshold
   */
  const snapToFence = useCallback(
    (nodeId: string) => {
      const nodes = getNodes();
      const node = nodes.find((n) => n.id === nodeId);
      if (!node || node.type === 'fence') return;

      const fences = nodes.filter((n) => n.type === 'fence') as Node<FenceNodeData>[];

      for (const fence of fences) {
        const { width = 400, height = 300 } = fence.data;
        const centerX = node.position.x;
        const centerY = node.position.y;

        // Check if node center is near fence border
        const nearLeft = Math.abs(centerX - fence.position.x) < SNAP_THRESHOLD;
        const nearRight = Math.abs(centerX - (fence.position.x + width)) < SNAP_THRESHOLD;
        const nearTop = Math.abs(centerY - fence.position.y) < SNAP_THRESHOLD;
        const nearBottom = Math.abs(centerY - (fence.position.y + height)) < SNAP_THRESHOLD;

        if (nearLeft || nearRight || nearTop || nearBottom) {
          // Snap to fence interior
          setNodes((nds) =>
            nds.map((n) => {
              if (n.id === nodeId) {
                return {
                  ...n,
                  position: {
                    x: nearLeft
                      ? fence.position.x + 20
                      : nearRight
                      ? fence.position.x + width - 120
                      : n.position.x,
                    y: nearTop
                      ? fence.position.y + 40
                      : nearBottom
                      ? fence.position.y + height - 140
                      : n.position.y,
                  },
                };
              }
              return n;
            })
          );

          // Update containment after snap
          setTimeout(updateFenceContainment, 100);
          break;
        }
      }
    },
    [getNodes, setNodes, updateFenceContainment]
  );

  return {
    isPointInFence,
    isNodeInFence,
    onFenceDrag,
    updateFenceContainment,
    snapToFence,
  };
}
