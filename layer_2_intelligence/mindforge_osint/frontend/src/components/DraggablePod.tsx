import React, { useState, useRef, useEffect } from 'react';
import { useTheme } from '../hooks/useTheme';

interface DraggablePodProps {
  id: string;
  title: string;
  icon: string;
  initialX?: number;
  initialY?: number;
  children: React.ReactNode;
  onPositionChange?: (id: string, x: number, y: number) => void;
}

const SNAP_GRID = 4; // Snap to 4px grid
const STORAGE_KEY = 'mindforge-pod-positions';

export const DraggablePod: React.FC<DraggablePodProps> = ({
  id,
  title,
  icon,
  initialX = 16,
  initialY = 16,
  children,
  onPositionChange
}) => {
  const { theme } = useTheme();
  const [position, setPosition] = useState(() => {
    // Load saved position from localStorage
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) {
      try {
        const positions = JSON.parse(saved);
        if (positions[id]) {
          return { x: positions[id].x, y: positions[id].y };
        }
      } catch (e) {
        console.warn('Failed to load pod positions:', e);
      }
    }
    return { x: initialX, y: initialY };
  });
  
  const [isDragging, setIsDragging] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const podRef = useRef<HTMLDivElement>(null);

  // Save position to localStorage
  const savePosition = (x: number, y: number) => {
    const saved = localStorage.getItem(STORAGE_KEY);
    let positions: Record<string, { x: number; y: number }> = {};
    if (saved) {
      try {
        positions = JSON.parse(saved);
      } catch (e) {
        console.warn('Failed to parse saved positions:', e);
      }
    }
    positions[id] = { x, y };
    localStorage.setItem(STORAGE_KEY, JSON.stringify(positions));
  };

  // Snap to grid
  const snapToGrid = (value: number) => {
    return Math.round(value / SNAP_GRID) * SNAP_GRID;
  };

  const handleMouseDown = (e: React.MouseEvent) => {
    // Only drag if clicking the header
    if ((e.target as HTMLElement).closest('.pod-header')) {
      setIsDragging(true);
      setDragStart({
        x: e.clientX - position.x,
        y: e.clientY - position.y
      });
      e.preventDefault();
    }
  };

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      if (isDragging) {
        const newX = snapToGrid(e.clientX - dragStart.x);
        const newY = snapToGrid(e.clientY - dragStart.y);
        
        // Keep within viewport bounds
        const maxX = window.innerWidth - (podRef.current?.offsetWidth || 0);
        const maxY = window.innerHeight - (podRef.current?.offsetHeight || 0);
        
        const boundedX = Math.max(0, Math.min(newX, maxX));
        const boundedY = Math.max(0, Math.min(newY, maxY));
        
        setPosition({ x: boundedX, y: boundedY });
      }
    };

    const handleMouseUp = () => {
      if (isDragging) {
        setIsDragging(false);
        savePosition(position.x, position.y);
        if (onPositionChange) {
          onPositionChange(id, position.x, position.y);
        }
      }
    };

    if (isDragging) {
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
      
      return () => {
        document.removeEventListener('mousemove', handleMouseMove);
        document.removeEventListener('mouseup', handleMouseUp);
      };
    }
  }, [isDragging, dragStart, position, id, onPositionChange]);

  return (
    <div
      ref={podRef}
      className={`absolute z-50 rounded-xl shadow-2xl backdrop-blur-sm border transition-shadow ${
        isDragging ? 'shadow-blue-500/50 scale-[1.02]' : ''
      } ${
        theme === "dark" 
          ? "bg-slate-900/90 border-slate-700/60" 
          : "bg-stone-100/90 border-stone-300/60"
      }`}
      style={{
        left: `${position.x}px`,
        top: `${position.y}px`,
        cursor: isDragging ? 'grabbing' : 'default',
        userSelect: 'none',
        transition: isDragging ? 'none' : 'box-shadow 0.2s ease, transform 0.2s ease'
      }}
      onMouseDown={handleMouseDown}
    >
      <div 
        className={`pod-header px-3 py-2 rounded-t-xl text-sm font-semibold cursor-grab active:cursor-grabbing ${
          theme === "dark" 
            ? "bg-slate-800/50 text-slate-200 border-b border-slate-700" 
            : "bg-stone-200/50 text-stone-800 border-b border-stone-300"
        }`}
        title="Drag to reposition • Double-click to reset"
        onDoubleClick={() => {
          const resetPos = { x: initialX, y: initialY };
          setPosition(resetPos);
          savePosition(resetPos.x, resetPos.y);
          if (onPositionChange) {
            onPositionChange(id, resetPos.x, resetPos.y);
          }
        }}
      >
        {icon} {title}
        {isDragging && (
          <span className="ml-2 text-xs opacity-50">
            ({position.x}, {position.y})
          </span>
        )}
      </div>
      <div className="p-3">
        {children}
      </div>
    </div>
  );
};

export default DraggablePod;
