/**
 * Snap Guides Component
 * Optional visual grid overlay for snap-to-grid system
 */

import React, { useMemo } from 'react';
import { SNAP_GRID_SIZE } from '../config/editorSettings';
import { useViewport } from 'reactflow';

interface SnapGuidesProps {
  width?: number;
  height?: number;
  color?: string;
  opacity?: number;
}

export default function SnapGuides({
  width = 5000,
  height = 5000,
  color = '#00ffc6',
  opacity = 0.05,
}: SnapGuidesProps) {
  const { zoom } = useViewport();

  // Generate grid lines
  const lines = useMemo(() => {
    const gridLines: React.ReactNode[] = [];
    
    // Only show grid when zoomed in enough (performance optimization)
    if (zoom < 0.5) return [];

    // Vertical lines
    for (let x = 0; x < width; x += SNAP_GRID_SIZE) {
      gridLines.push(
        <line
          key={`v${x}`}
          x1={x}
          y1={0}
          x2={x}
          y2={height}
          stroke={color}
          strokeWidth={0.5}
          strokeOpacity={opacity}
        />
      );
    }

    // Horizontal lines
    for (let y = 0; y < height; y += SNAP_GRID_SIZE) {
      gridLines.push(
        <line
          key={`h${y}`}
          x1={0}
          y1={y}
          x2={width}
          y2={y}
          stroke={color}
          strokeWidth={0.5}
          strokeOpacity={opacity}
        />
      );
    }

    // Major grid lines every 100px
    for (let x = 0; x < width; x += 100) {
      gridLines.push(
        <line
          key={`vm${x}`}
          x1={x}
          y1={0}
          x2={x}
          y2={height}
          stroke={color}
          strokeWidth={1}
          strokeOpacity={opacity * 2}
        />
      );
    }

    for (let y = 0; y < height; y += 100) {
      gridLines.push(
        <line
          key={`hm${y}`}
          x1={0}
          y1={y}
          x2={width}
          y2={y}
          stroke={color}
          strokeWidth={1}
          strokeOpacity={opacity * 2}
        />
      );
    }

    return gridLines;
  }, [width, height, color, opacity, zoom]);

  return (
    <g className="snap-guides" style={{ pointerEvents: 'none' }}>
      {lines}
    </g>
  );
}
