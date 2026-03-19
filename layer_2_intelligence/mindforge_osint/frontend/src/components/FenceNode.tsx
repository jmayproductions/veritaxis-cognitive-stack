import React, { useCallback, useState, useEffect } from 'react';
import { Handle, Position, NodeProps, useReactFlow } from 'reactflow';
import clsx from 'clsx';
import { snapDimensions } from '../utils/snapToGrid';
import { ENABLE_FENCE_RESIZE_SNAP } from '../config/editorSettings';
import './FenceComponent.css';

interface FenceNodeData {
  title?: string;
  color?: string;
  width?: number;
  height?: number;
  containedNodes?: string[]; // IDs of nodes inside this fence
  fontSize?: number;
  fontWeight?: 'normal' | 'bold' | '600' | '700';
  fontFamily?: string;
}

export default function FenceNode({ id, data, selected }: NodeProps<FenceNodeData>) {
  const { 
    title = 'Fence', 
    color = '#3b82f6', 
    width = 400, 
    height = 300,
    fontSize = 14,
    fontWeight = '600',
    fontFamily = 'Inter, system-ui, sans-serif'
  } = data;
  
  // Debug font properties
  console.log('🎨 FenceNode rendering:', id, {
    fontSize,
    fontWeight,
    fontFamily,
    title,
    rawData: data
  });
  
  const { setNodes, getNodes } = useReactFlow();
  const [isResizing, setIsResizing] = useState(false);

  // Handle resize via corner handle
  const onResizeStart = useCallback((e: React.MouseEvent) => {
    e.stopPropagation();
    setIsResizing(true);

    const startX = e.clientX;
    const startY = e.clientY;
    const startWidth = width;
    const startHeight = height;

    const onMouseMove = (moveEvent: MouseEvent) => {
      const deltaX = moveEvent.clientX - startX;
      const deltaY = moveEvent.clientY - startY;

      const newDimensions = {
        width: Math.max(200, startWidth + deltaX),
        height: Math.max(150, startHeight + deltaY),
      };

      // Apply snapping if enabled
      const finalDimensions = ENABLE_FENCE_RESIZE_SNAP
        ? snapDimensions(newDimensions)
        : newDimensions;

      setNodes((nds) =>
        nds.map((n) =>
          n.id === id
            ? {
                ...n,
                data: {
                  ...n.data,
                  width: finalDimensions.width,
                  height: finalDimensions.height,
                },
              }
            : n
        )
      );
    };

    const onMouseUp = () => {
      setIsResizing(false);
      window.removeEventListener('mousemove', onMouseMove);
      window.removeEventListener('mouseup', onMouseUp);
    };

    window.addEventListener('mousemove', onMouseMove);
    window.addEventListener('mouseup', onMouseUp);
  }, [id, width, height, setNodes]);

  return (
    <g className={clsx('fence-group', { 'fence-selected': selected })}>
      {/* Fence body - translucent fill */}
      <rect
        className="fence-body"
        x={0}
        y={0}
        rx={8}
        width={width}
        height={height}
        fill={color}
        style={{ pointerEvents: 'fill' }}
      />

      {/* Fence border - visible outline */}
      <rect
        className="fence-border"
        x={0}
        y={0}
        rx={8}
        width={width}
        height={height}
        fill="none"
        stroke={color}
        strokeWidth={2}
        style={{ pointerEvents: 'none' }}
      />

      {/* Title text */}
      <text
        className="fence-title"
        x={12}
        y={24}
        fill="#fff"
        fontSize={fontSize}
        fontWeight={fontWeight}
        fontFamily={fontFamily}
        style={{ 
          pointerEvents: 'none', 
          userSelect: 'none',
          fontFamily: fontFamily // Ensure it's also in style
        }}
      >
        {title}
      </text>

      {/* Contained nodes count badge */}
      {data.containedNodes && data.containedNodes.length > 0 && (
        <g transform={`translate(${width - 60}, 8)`}>
          <rect
            x={0}
            y={0}
            width={50}
            height={20}
            rx={10}
            fill="rgba(59, 130, 246, 0.8)"
            stroke={color}
            strokeWidth={1}
          />
          <text
            x={25}
            y={14}
            fill="#fff"
            fontSize="11"
            fontWeight="600"
            textAnchor="middle"
            style={{ pointerEvents: 'none', userSelect: 'none' }}
          >
            {data.containedNodes.length} nodes
          </text>
        </g>
      )}

      {/* Resize handle (bottom-right corner) */}
      <rect
        className="fence-resize-handle"
        x={width - 12}
        y={height - 12}
        width={10}
        height={10}
        rx={2}
        fill="rgba(59, 130, 246, 0.3)"
        stroke={color}
        strokeWidth={1}
        style={{ cursor: 'nwse-resize' }}
        onMouseDown={onResizeStart}
      />

      {/* Invisible handle for React Flow connections (hidden) */}
      <Handle
        type="source"
        position={Position.Right}
        style={{ opacity: 0, pointerEvents: 'none' }}
      />
    </g>
  );
}
