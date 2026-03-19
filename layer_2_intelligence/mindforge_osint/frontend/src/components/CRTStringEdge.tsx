import React, { useEffect, useState } from 'react';
import { EdgeProps } from 'reactflow';

// CRT-themed Neon String Edge with cyberpunk aesthetics
const CRTStringEdge: React.FC<EdgeProps> = ({
  id,
  sourceX,
  sourceY,
  targetX,
  targetY,
  sourcePosition,
  targetPosition,
  style = {},
  markerEnd,
}) => {
  const [animationOffset, setAnimationOffset] = useState(0);
  const [glowIntensity, setGlowIntensity] = useState(1);
  
  // Animate the string with CRT flicker and glow pulse
  useEffect(() => {
    const interval = setInterval(() => {
      setAnimationOffset(prev => (prev + 0.05) % (Math.PI * 2));
      setGlowIntensity(0.8 + Math.sin(Date.now() * 0.003) * 0.2);
    }, 32); // ~60fps for smooth CRT effect
    
    return () => clearInterval(interval);
  }, []);
  
  // Calculate the distance between points
  const distance = Math.sqrt(Math.pow(targetX - sourceX, 2) + Math.pow(targetY - sourceY, 2));
  
  // Create natural string sag with cyberpunk animation
  const sagAmount = Math.min(distance * 0.15, 40) + Math.sin(animationOffset * 2) * 3;
  const midX = (sourceX + targetX) / 2;
  const midY = (sourceY + targetY) / 2 + sagAmount;
  
  // Animated control points for dynamic curve
  const controlX1 = sourceX + (midX - sourceX) * 0.5 + Math.sin(animationOffset) * 2;
  const controlY1 = sourceY + (midY - sourceY) * 0.3 + Math.cos(animationOffset * 1.5) * 1;
  const controlX2 = targetX + (midX - targetX) * 0.5 + Math.sin(animationOffset + Math.PI) * 2;
  const controlY2 = targetY + (midY - targetY) * 0.3 + Math.cos(animationOffset * 1.5 + Math.PI) * 1;
  
  // Generate path with enhanced sag
  const stringPath = `M ${sourceX} ${sourceY} C ${controlX1} ${controlY1}, ${controlX2} ${controlY2}, ${targetX} ${targetY}`;
  
  // Generate multiple path segments for texture effect
  const numSegments = Math.floor(distance / 8);
  const segments = [];
  for (let i = 0; i <= numSegments; i++) {
    const t = i / numSegments;
    const t2 = t * t;
    const t3 = t2 * t;
    const mt = 1 - t;
    const mt2 = mt * mt;
    const mt3 = mt2 * mt;
    
    const x = mt3 * sourceX + 3 * mt2 * t * controlX1 + 3 * mt * t2 * controlX2 + t3 * targetX;
    const y = mt3 * sourceY + 3 * mt2 * t * controlY1 + 3 * mt * t2 * controlY2 + t3 * targetY;
    
    segments.push({ x, y });
  }
  
  return (
    <g className="string-edge crt-flicker">
      {/* Invisible interaction path for easier selection (20px wide) */}
      <path
        d={stringPath}
        fill="none"
        stroke="transparent"
        strokeWidth={20}
        className="react-flow__edge-interaction"
        style={{ cursor: 'pointer' }}
      />
      
      {/* String glow backdrop */}
      <path
        style={{
          stroke: '#00ff88',
          strokeWidth: 8,
          fill: 'none',
          strokeLinecap: 'round',
          filter: `drop-shadow(0 0 10px #00ff88) blur(2px)`,
          opacity: 0.3 * glowIntensity,
        }}
        d={stringPath}
      />
      
      {/* Main string path with neon effect */}
      <path
        id={id}
        style={{
          ...style,
          stroke: `rgb(${Math.floor(255 * glowIntensity)}, 255, ${Math.floor(200 * glowIntensity)})`,
          strokeWidth: 2.5,
          fill: 'none',
          strokeLinecap: 'round',
          filter: `drop-shadow(0 0 5px #00ffc3) drop-shadow(0 0 15px #ff00c8)`,
        }}
        d={stringPath}
        markerEnd={markerEnd}
      />
      
      {/* String highlight with phosphor effect */}
      <path
        style={{
          stroke: '#c8fff0',
          strokeWidth: 1,
          fill: 'none',
          strokeLinecap: 'round',
          opacity: 0.8 * glowIntensity,
          filter: 'drop-shadow(0 0 3px #c8fff0)',
        }}
        d={stringPath}
        transform={`translate(${Math.sin(animationOffset) * 0.5}, ${Math.cos(animationOffset) * 0.5})`}
      />
      
      {/* String texture particles */}
      {segments.map((segment, index) => (
        <circle
          key={index}
          cx={segment.x}
          cy={segment.y}
          r={0.8 + Math.sin(animationOffset + index * 0.3) * 0.3}
          fill="#00ffc3"
          style={{
            filter: 'drop-shadow(0 0 2px #00ffc3)',
            opacity: 0.6 + Math.sin(animationOffset * 2 + index * 0.5) * 0.4,
          }}
        />
      ))}
      
      {/* Source pushpin with cyberpunk glow */}
      <g transform={`translate(${sourceX}, ${sourceY})`} className="pushpin">
        {/* Pushpin glow aura */}
        <circle
          cx="0"
          cy="0"
          r="8"
          fill="rgba(0, 255, 242, 0.2)"
          style={{
            filter: 'blur(4px)',
            opacity: glowIntensity * 0.8,
          }}
        />
        
        {/* Pushpin shadow */}
        <circle cx="2" cy="2" r="4" fill="rgba(0, 0, 0, 0.5)" />
        
        {/* Pushpin base with neon effect */}
        <circle
          cx="0"
          cy="0"
          r="4"
          fill="#00fff2"
          stroke="#ff00c8"
          strokeWidth="1.5"
          style={{
            filter: `drop-shadow(0 0 8px #00fff2)`,
            opacity: glowIntensity,
          }}
        />
        
        {/* Pushpin inner glow */}
        <circle
          cx="0"
          cy="0"
          r="2.5"
          fill="rgba(200, 255, 240, 0.8)"
          style={{
            filter: 'blur(1px)',
          }}
        />
        
        {/* Pushpin highlight */}
        <circle
          cx="-1"
          cy="-1"
          r="1.5"
          fill="#c8fff0"
          opacity="0.9"
          style={{
            filter: 'drop-shadow(0 0 2px #c8fff0)',
          }}
        />
      </g>
      
      {/* Target pushpin with cyberpunk glow */}
      <g transform={`translate(${targetX}, ${targetY})`} className="pushpin">
        {/* Pushpin glow aura */}
        <circle
          cx="0"
          cy="0"
          r="8"
          fill="rgba(0, 255, 242, 0.2)"
          style={{
            filter: 'blur(4px)',
            opacity: glowIntensity * 0.8,
          }}
        />
        
        {/* Pushpin shadow */}
        <circle cx="2" cy="2" r="4" fill="rgba(0, 0, 0, 0.5)" />
        
        {/* Pushpin base with neon effect */}
        <circle
          cx="0"
          cy="0"
          r="4"
          fill="#00fff2"
          stroke="#ff00c8"
          strokeWidth="1.5"
          style={{
            filter: `drop-shadow(0 0 8px #00fff2)`,
            opacity: glowIntensity,
          }}
        />
        
        {/* Pushpin inner glow */}
        <circle
          cx="0"
          cy="0"
          r="2.5"
          fill="rgba(200, 255, 240, 0.8)"
          style={{
            filter: 'blur(1px)',
          }}
        />
        
        {/* Pushpin highlight */}
        <circle
          cx="-1"
          cy="-1"
          r="1.5"
          fill="#c8fff0"
          opacity="0.9"
          style={{
            filter: 'drop-shadow(0 0 2px #c8fff0)',
          }}
        />
      </g>
    </g>
  );
};

export default CRTStringEdge;