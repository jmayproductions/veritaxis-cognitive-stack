import React from 'react';
import { EdgeProps, getBezierPath } from 'reactflow';

// Custom String Edge Component that simulates rope/string physics
const StringEdge: React.FC<EdgeProps> = ({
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
  // Calculate the distance between points
  const distance = Math.sqrt(Math.pow(targetX - sourceX, 2) + Math.pow(targetY - sourceY, 2));
  
  // Create a natural string sag based on distance (like gravity pulling down)
  const sag = Math.min(distance * 0.15, 80); // Maximum sag of 80px
  
  // Calculate midpoint
  const midX = (sourceX + targetX) / 2;
  const midY = (sourceY + targetY) / 2 + sag;
  
  // Create a smooth curve path that simulates string hanging
  const edgePath = `M ${sourceX},${sourceY} Q ${midX},${midY} ${targetX},${targetY}`;
  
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
      
      {/* Main string line */}
      <path
        id={id}
        style={{
          ...style,
          stroke: '#dc2626', // Red string color
          strokeWidth: 2,
          fill: 'none',
          strokeLinecap: 'round',
          filter: 'drop-shadow(0 1px 2px rgba(0,0,0,0.3))', // Subtle shadow
        }}
        className="react-flow__edge-path"
        d={edgePath}
        markerEnd={markerEnd}
      />
      
      {/* String texture overlay for more realistic look */}
      <path
        style={{
          stroke: '#fca5a5', // Lighter red for highlight
          strokeWidth: 0.5,
          fill: 'none',
          strokeLinecap: 'round',
          opacity: 0.6,
        }}
        d={edgePath}
        transform="translate(0.5, -0.5)" // Slightly offset for texture
      />
      
      {/* Pushpin at source */}
      <circle
        cx={sourceX}
        cy={sourceY}
        r={4}
        fill="#374151"
        stroke="#1f2937"
        strokeWidth={1}
        style={{
          filter: 'drop-shadow(0 2px 4px rgba(0,0,0,0.4))',
        }}
      />
      
      {/* Pushpin needle at source */}
      <circle
        cx={sourceX}
        cy={sourceY}
        r={1.5}
        fill="#6b7280"
      />
      
      {/* Pushpin at target */}
      <circle
        cx={targetX}
        cy={targetY}
        r={4}
        fill="#374151"
        stroke="#1f2937"
        strokeWidth={1}
        style={{
          filter: 'drop-shadow(0 2px 4px rgba(0,0,0,0.4))',
        }}
      />
      
      {/* Pushpin needle at target */}
      <circle
        cx={targetX}
        cy={targetY}
        r={1.5}
        fill="#6b7280"
      />
    </g>
  );
};

export default StringEdge;