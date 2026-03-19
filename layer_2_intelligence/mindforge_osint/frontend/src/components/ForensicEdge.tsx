import React from 'react';
import { BaseEdge, getBezierPath, EdgeProps } from 'reactflow';
import { EdgeCategory } from '../types/edges';
import { getEdgeFXConfig } from './EdgeFXRegistry';
import { useTheme } from '../hooks/useTheme';
import './ForensicEdgeFX.css';

interface ForensicEdgeData {
  type?: EdgeCategory;
  flowSymbol?: string;
  strength?: 'weak' | 'medium' | 'strong';
  direction?: 'bidirectional' | 'forward' | 'reverse';
  bidirectional?: boolean;
  relationshipType?: string;
  color?: string;
  animated?: boolean;
}

interface ForensicEdgeProps extends EdgeProps {
  data?: ForensicEdgeData;
}

export default function ForensicEdge({
  id,
  sourceX,
  sourceY,
  targetX,
  targetY,
  markerEnd,
  data,
  style,
}: ForensicEdgeProps) {
  const { theme } = useTheme();
  const [edgePath] = getBezierPath({
    sourceX,
    sourceY,
    targetX,
    targetY,
  });

  const {
    type = 'communication',
    flowSymbol = '',
    strength = 'medium',
    direction = 'forward',
    bidirectional = false,
    color,
    animated = true
  } = data || {};

  // Get FX config from registry with theme support
  const fxConfig = getEdgeFXConfig(type, theme);
  const edgeColor = color || fxConfig.color;
  const fxType = fxConfig.fx;
  const strokeWidth = fxConfig.strokeWidth || 2;
  const glowIntensity = fxConfig.glowIntensity || 0.6;

  // Determine actual direction for CSS classes
  const actualDirection = bidirectional ? 'bidirectional' : direction;
  
  // Get icon from FX registry
  const getFlowSymbol = () => {
    if (flowSymbol) return flowSymbol;
    return fxConfig.icon || '·';
  };

  // Build CSS class for FX type
  const fxClass = animated ? `fx-${fxType}` : '';
  const edgeClass = `forensic-edge strength-${strength} ${fxClass}`.trim();
  
  const sanitizedStyle = React.useMemo<React.CSSProperties | undefined>(() => {
    if (!style) return undefined;
    const { stroke: _stroke, strokeWidth: _strokeWidth, ...rest } = style;
    return Object.keys(rest).length ? rest : undefined;
  }, [style]);

  return (
    <g className="forensic-edge-group">
      {/* Invisible wide clickable area for easier selection and right-clicking */}
      <path
        d={edgePath}
        stroke="transparent"
        strokeWidth="20"
        fill="none"
        style={{ cursor: 'pointer' }}
        className="react-flow__edge-interaction edge-hitbox"
        pointerEvents="stroke"
      >
        <title>Click to select, right-click to edit connection properties</title>
      </path>
      
      {/* Main edge path */}
      <path
        id={id}
        d={edgePath}
        className={edgeClass}
        markerEnd={markerEnd}
        style={{
          ...sanitizedStyle,
          stroke: edgeColor,
          strokeWidth: strokeWidth,
          opacity: strength === 'weak' ? 0.6 : strength === 'strong' ? 1 : 0.8
        }}
      />
      
      {/* Glow effect layer */}
      <path
        d={edgePath}
        className="forensic-edge-glow"
        markerEnd={markerEnd}
        style={{
          stroke: edgeColor,
          strokeWidth: (strokeWidth || 2) * 3,
          opacity: glowIntensity * 0.3
        }}
      />
      
      {/* Flow symbol along path */}
      <text 
        className="flow-symbol"
        style={{ fill: edgeColor }}
      >
        <textPath href={`#${id}`} startOffset="50%" textAnchor="middle">
          {getFlowSymbol()}
        </textPath>
      </text>
      
      {/* Animated energy dot (for flow/pulse animations) */}
      {animated && strength !== 'weak' && (
        <circle 
          className="energy-dot" 
          r={strength === 'strong' ? 3 : 2}
          style={{ 
            fill: edgeColor,
            opacity: strength === 'strong' ? 1 : 0.8
          }}
        >
          <animateMotion 
            dur="3s" 
            repeatCount="indefinite"
          >
            <mpath href={`#${id}`} />
          </animateMotion>
        </circle>
      )}
      
      {/* Bidirectional reverse dot */}
      {bidirectional && (
        <circle 
          className="energy-dot-reverse" 
          r={strength === 'strong' ? 2.5 : 1.5}
          style={{ fill: edgeColor, opacity: 0.7 }}
        >
          <animateMotion 
            dur="4s" 
            repeatCount="indefinite" 
            keyTimes="0;1" 
            keyPoints="1;0"
          >
            <mpath href={`#${id}`} />
          </animateMotion>
        </circle>
      )}
    </g>
  );
}