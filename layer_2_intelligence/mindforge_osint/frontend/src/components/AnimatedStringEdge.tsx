import React, { useEffect, useState } from 'react';
import { EdgeProps } from 'reactflow';

// Animated String Edge with subtle physics simulation
const AnimatedStringEdge: React.FC<EdgeProps> = ({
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
  
  // Animate the string with subtle movement
  useEffect(() => {
    const interval = setInterval(() => {
      setAnimationOffset(prev => (prev + 0.1) % (Math.PI * 2));
    }, 50);
    
    return () => clearInterval(interval);
  }, []);
  
  // Calculate the distance between points
  const distance = Math.sqrt(Math.pow(targetX - sourceX, 2) + Math.pow(targetY - sourceY, 2));
  
  // Create natural string sag with subtle animation
  const baseSag = Math.min(distance * 0.15, 80);
  const animatedSag = baseSag + Math.sin(animationOffset) * 3; // Subtle oscillation
  
  // Calculate control points for a more realistic string curve
  const midX = (sourceX + targetX) / 2;
  const midY = (sourceY + targetY) / 2 + animatedSag;
  
  // Add slight horizontal sway
  const swayX = midX + Math.sin(animationOffset * 0.7) * 2;
  
  // Create the string path with multiple control points for more natural curve
  const edgePath = `M ${sourceX},${sourceY} Q ${swayX},${midY} ${targetX},${targetY}`;
  
  // Generate small segments for string texture
  const segments: { x: number; y: number }[] = [];
  const numSegments = Math.max(3, Math.floor(distance / 30));
  
  for (let i = 0; i <= numSegments; i++) {
    const t = i / numSegments;
    const x = sourceX + (targetX - sourceX) * t + Math.sin(animationOffset + t * Math.PI) * 1;
    const y = sourceY + (targetY - sourceY) * t + animatedSag * Math.sin(Math.PI * t);
    segments.push({ x, y });
  }
  
  return (
    <g>
      {/* Invisible interaction path for easier selection (20px wide) */}
      <path
        d={edgePath}
        fill="none"
        stroke="transparent"
        strokeWidth={20}
        className="react-flow__edge-interaction"
        style={{ cursor: 'pointer' }}
      />
      
      {/* String shadow */}
      <path
        style={{
          stroke: 'rgba(0,0,0,0.2)',
          strokeWidth: 3,
          fill: 'none',
          strokeLinecap: 'round',
        }}
        d={edgePath}
        transform="translate(1, 2)"
      />
      
      {/* Main string line */}
      <path
        id={id}
        style={{
          ...style,
          stroke: '#dc2626', // Classic red string
          strokeWidth: 2.5,
          fill: 'none',
          strokeLinecap: 'round',
          strokeLinejoin: 'round',
        }}
        className="react-flow__edge-path"
        d={edgePath}
        markerEnd={markerEnd}
      />
      
      {/* String highlight */}
      <path
        style={{
          stroke: '#fca5a5',
          strokeWidth: 1,
          fill: 'none',
          strokeLinecap: 'round',
          opacity: 0.7,
        }}
        d={edgePath}
        transform="translate(-0.5, -0.5)"
      />
      
      {/* String texture lines */}
      {segments.map((segment, index) => (
        index > 0 && (
          <line
            key={index}
            x1={segments[index - 1].x}
            y1={segments[index - 1].y}
            x2={segment.x}
            y2={segment.y}
            stroke="rgba(220, 38, 38, 0.1)"
            strokeWidth={0.5}
          />
        )
      ))}
      
      {/* Pushpin at source with metallic look */}
      <g transform={`translate(${sourceX}, ${sourceY})`}>
        {/* Pin shadow */}
        <circle
          cx={1}
          cy={1}
          r={5}
          fill="rgba(0,0,0,0.3)"
        />
        {/* Pin body */}
        <circle
          cx={0}
          cy={0}
          r={5}
          fill="linear-gradient(135deg, #6b7280 0%, #374151 50%, #1f2937 100%)"
          stroke="#111827"
          strokeWidth={1}
        />
        {/* Pin head highlight */}
        <circle
          cx={-1}
          cy={-1}
          r={2}
          fill="#9ca3af"
          opacity={0.8}
        />
        {/* Pin needle */}
        <circle
          cx={0}
          cy={0}
          r={1}
          fill="#374151"
        />
      </g>
      
      {/* Pushpin at target */}
      <g transform={`translate(${targetX}, ${targetY})`}>
        {/* Pin shadow */}
        <circle
          cx={1}
          cy={1}
          r={5}
          fill="rgba(0,0,0,0.3)"
        />
        {/* Pin body */}
        <circle
          cx={0}
          cy={0}
          r={5}
          fill="linear-gradient(135deg, #6b7280 0%, #374151 50%, #1f2937 100%)"
          stroke="#111827"
          strokeWidth={1}
        />
        {/* Pin head highlight */}
        <circle
          cx={-1}
          cy={-1}
          r={2}
          fill="#9ca3af"
          opacity={0.8}
        />
        {/* Pin needle */}
        <circle
          cx={0}
          cy={0}
          r={1}
          fill="#374151"
        />
      </g>
    </g>
  );
};

export default AnimatedStringEdge;