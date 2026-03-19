import React, { useState, useRef, useCallback, useEffect } from 'react';
import { useTheme } from '../hooks/useTheme';
import { Fence, FenceShape, FenceStyle, FenceInteraction, FencePosition } from '../types/fences';
import './FenceComponent.css';

interface FenceComponentProps {
  fence: Fence;
  isSelected: boolean;
  onSelect: (fenceId: string) => void;
  onUpdate: (fenceId: string, updates: Partial<Fence>) => void;
  onDelete: (fenceId: string) => void;
  onInspect?: (fenceId: string) => void;
  scale: number; // Current zoom level
  onHover?: (fence: Fence, event: React.MouseEvent) => void;
  onLeave?: () => void;
  onClick?: (fence: Fence) => void;
}

const FenceComponent: React.FC<FenceComponentProps> = ({
  fence,
  isSelected,
  onSelect,
  onUpdate,
  onDelete,
  onInspect,
  scale,
  onHover,
  onLeave,
  onClick
}) => {
  const { theme } = useTheme();
  
  // Debug font properties with more detail
  console.log('🎨 FenceComponent rendering fence:', fence.id, {
    fontSize: fence.fontSize,
    fontWeight: fence.fontWeight,
    fontFamily: fence.fontFamily,
    fontColor: fence.fontColor,
    title: fence.title,
    style: fence.style,
    blendMode: fence.style.blendMode,
    animation: fence.style.animation,
    hasLogo: !!fence.logo,
    logoOpacity: fence.logo?.opacity,
    logoScale: fence.logo?.scale,
    fullFence: fence
  });
  
  // Extract font properties with fallbacks
  const titleFontSize = fence.fontSize ?? 16;
  const titleFontWeight = fence.fontWeight ?? '700';
  const titleFontFamily = fence.fontFamily ?? 'Inter, system-ui, sans-serif';
  const titleFontColor = fence.fontColor ?? fence.style.strokeColor ?? '#ffffff';
  
  console.log('🔤 Using font values:', {
    titleFontSize,
    titleFontWeight,
    titleFontFamily,
    titleFontColor
  });
  
  const [interaction, setInteraction] = useState<FenceInteraction>({
    isDragging: false,
    isResizing: false,
    isSelected: false
  });
  
  const [dragStart, setDragStart] = useState<{ x: number; y: number } | null>(null);
  const [initialDimensions, setInitialDimensions] = useState(fence.dimensions);
  const [isEditingTitle, setIsEditingTitle] = useState(false);
  const [editedTitle, setEditedTitle] = useState(fence.title);
  const fenceRef = useRef<SVGGElement>(null);

  // Handle fence selection
  const handleSelect = useCallback((e: React.MouseEvent) => {
    e.stopPropagation();
    console.log('🎯 Fence selected:', fence.id);
    onSelect(fence.id);
  }, [fence.id, onSelect]);

  // Handle double-click for inspection
  const handleDoubleClick = useCallback((e: React.MouseEvent) => {
    e.stopPropagation();
    if (onInspect) {
      onInspect(fence.id);
    }
  }, [fence.id, onInspect]);

  // Handle right-click for inspection (prevent browser context menu)
  const handleContextMenu = useCallback((e: React.MouseEvent) => {
    e.preventDefault(); // Prevent browser context menu
    e.stopPropagation();
    if (onInspect) {
      onInspect(fence.id);
    }
  }, [fence.id, onInspect]);

  // Handle title double-click for editing
  const handleTitleDoubleClick = useCallback((e: React.MouseEvent) => {
    e.stopPropagation();
    setIsEditingTitle(true);
    setEditedTitle(fence.title);
  }, [fence.title]);

  // Handle title edit save
  const handleTitleSave = useCallback(() => {
    if (editedTitle.trim() && editedTitle !== fence.title) {
      onUpdate(fence.id, { title: editedTitle.trim() });
    }
    setIsEditingTitle(false);
  }, [editedTitle, fence.id, fence.title, onUpdate]);

  // Handle title edit cancel
  const handleTitleCancel = useCallback(() => {
    setIsEditingTitle(false);
    setEditedTitle(fence.title);
  }, [fence.title]);

  // Handle fence dragging
  const handleMouseDown = useCallback((e: React.MouseEvent) => {
    if (e.target === e.currentTarget || (e.target as Element).classList.contains('fence-body')) {
      e.stopPropagation();
      setDragStart({ x: e.clientX, y: e.clientY });
      setInteraction(prev => ({ ...prev, isDragging: true }));
    }
  }, []);

  // Handle resize start
  const handleResizeStart = useCallback((e: React.MouseEvent, handle: string) => {
    e.stopPropagation();
    setDragStart({ x: e.clientX, y: e.clientY });
    setInitialDimensions(fence.dimensions);
    setInteraction(prev => ({ 
      ...prev, 
      isResizing: true, 
      resizeHandle: handle as any 
    }));
  }, [fence.dimensions]);

  // Mouse move handler for dragging and resizing
  const handleMouseMove = useCallback((e: MouseEvent) => {
    if (!dragStart) return;

    const deltaX = (e.clientX - dragStart.x) / scale;
    const deltaY = (e.clientY - dragStart.y) / scale;

    if (interaction.isDragging) {
      // Update fence position
      onUpdate(fence.id, {
        position: {
          x: fence.position.x + deltaX,
          y: fence.position.y + deltaY
        }
      });
      setDragStart({ x: e.clientX, y: e.clientY });
    } else if (interaction.isResizing && interaction.resizeHandle) {
      // Handle resizing based on which handle is being dragged
      const handle = interaction.resizeHandle;

      if (fence.shape === 'rectangle') {
        let newWidth = fence.dimensions.width;
        let newHeight = fence.dimensions.height;
        let newX = fence.position.x;
        let newY = fence.position.y;

        switch (handle) {
          case 'se': // Southeast corner - only expand width/height
            newWidth = Math.max(100, fence.dimensions.width + deltaX);
            newHeight = Math.max(100, fence.dimensions.height + deltaY);
            break;
          case 'sw': // Southwest corner - expand height, width goes left
            newWidth = Math.max(100, fence.dimensions.width - deltaX);
            newHeight = Math.max(100, fence.dimensions.height + deltaY);
            newX = fence.position.x + deltaX;
            break;
          case 'ne': // Northeast corner - expand width, height goes up
            newWidth = Math.max(100, fence.dimensions.width + deltaX);
            newHeight = Math.max(100, fence.dimensions.height - deltaY);
            newY = fence.position.y + deltaY;
            break;
          case 'nw': // Northwest corner - both go up/left
            newWidth = Math.max(100, fence.dimensions.width - deltaX);
            newHeight = Math.max(100, fence.dimensions.height - deltaY);
            newX = fence.position.x + deltaX;
            newY = fence.position.y + deltaY;
            break;
          case 'e': // East edge - only width
            newWidth = Math.max(100, fence.dimensions.width + deltaX);
            break;
          case 'w': // West edge - width and move x
            newWidth = Math.max(100, fence.dimensions.width - deltaX);
            newX = fence.position.x + deltaX;
            break;
          case 's': // South edge - only height
            newHeight = Math.max(100, fence.dimensions.height + deltaY);
            break;
          case 'n': // North edge - height and move y
            newHeight = Math.max(100, fence.dimensions.height - deltaY);
            newY = fence.position.y + deltaY;
            break;
        }

        onUpdate(fence.id, {
          position: { x: newX, y: newY },
          dimensions: { width: newWidth, height: newHeight }
        });
        // Update drag start for next frame - this is the key fix!
        setDragStart({ x: e.clientX, y: e.clientY });
      } else if (fence.shape === 'circle') {
        // For circles, resize by changing radius
        const newRadius = Math.max(50, (fence.dimensions.radius || 100) + deltaX);
        
        onUpdate(fence.id, {
          dimensions: {
            width: newRadius * 2,
            height: newRadius * 2,
            radius: newRadius
          }
        });
        // Update drag start for next frame
        setDragStart({ x: e.clientX, y: e.clientY });
      }
    }
  }, [dragStart, interaction, fence.id, fence.position, fence.dimensions, fence.shape, onUpdate, scale]);

  // Mouse up handler
  const handleMouseUp = useCallback(() => {
    setDragStart(null);
    setInteraction(prev => ({ 
      ...prev, 
      isDragging: false, 
      isResizing: false, 
      resizeHandle: undefined 
    }));
  }, []);

  // Add global mouse event listeners
  useEffect(() => {
    if (interaction.isDragging || interaction.isResizing) {
      document.addEventListener('mousemove', handleMouseMove);
      document.addEventListener('mouseup', handleMouseUp);
      return () => {
        document.removeEventListener('mousemove', handleMouseMove);
        document.removeEventListener('mouseup', handleMouseUp);
      };
    }
  }, [interaction.isDragging, interaction.isResizing, handleMouseMove, handleMouseUp]);

  // Render resize handles for rectangles
  const renderResizeHandles = () => {
    if (!isSelected || fence.shape !== 'rectangle') return null;

    const { width, height } = fence.dimensions;
    const handleSize = 8;

    return (
      <g className="fence-resize-handles">
        {/* Corner handles */}
        <rect
          x={-handleSize/2}
          y={-handleSize/2}
          width={handleSize}
          height={handleSize}
          fill="#3b82f6"
          stroke="#fff"
          strokeWidth={1}
          className="cursor-nw-resize"
          onMouseDown={(e) => handleResizeStart(e, 'nw')}
        />
        <rect
          x={width - handleSize/2}
          y={-handleSize/2}
          width={handleSize}
          height={handleSize}
          fill="#3b82f6"
          stroke="#fff"
          strokeWidth={1}
          className="cursor-ne-resize"
          onMouseDown={(e) => handleResizeStart(e, 'ne')}
        />
        <rect
          x={-handleSize/2}
          y={height - handleSize/2}
          width={handleSize}
          height={handleSize}
          fill="#3b82f6"
          stroke="#fff"
          strokeWidth={1}
          className="cursor-sw-resize"
          onMouseDown={(e) => handleResizeStart(e, 'sw')}
        />
        <rect
          x={width - handleSize/2}
          y={height - handleSize/2}
          width={handleSize}
          height={handleSize}
          fill="#3b82f6"
          stroke="#fff"
          strokeWidth={1}
          className="cursor-se-resize"
          onMouseDown={(e) => handleResizeStart(e, 'se')}
        />
      </g>
    );
  };

  // Render circle resize handles
  const renderCircleResizeHandles = () => {
    if (!isSelected || fence.shape !== 'circle') return null;

    const radius = fence.dimensions.radius || 100;
    const handleSize = 8;

    return (
      <g className="fence-resize-handles">
        <circle
          cx={radius}
          cy={0}
          r={handleSize/2}
          fill="#3b82f6"
          stroke="#fff"
          strokeWidth={1}
          className="cursor-ew-resize"
          onMouseDown={(e) => handleResizeStart(e, 'e')}
        />
        <circle
          cx={0}
          cy={radius}
          r={handleSize/2}
          fill="#3b82f6"
          stroke="#fff"
          strokeWidth={1}
          className="cursor-ns-resize"
          onMouseDown={(e) => handleResizeStart(e, 's')}
        />
        <circle
          cx={-radius}
          cy={0}
          r={handleSize/2}
          fill="#3b82f6"
          stroke="#fff"
          strokeWidth={1}
          className="cursor-ew-resize"
          onMouseDown={(e) => handleResizeStart(e, 'w')}
        />
        <circle
          cx={0}
          cy={-radius}
          r={handleSize/2}
          fill="#3b82f6"
          stroke="#fff"
          strokeWidth={1}
          className="cursor-ns-resize"
          onMouseDown={(e) => handleResizeStart(e, 'n')}
        />
      </g>
    );
  };

  // Render title entity if it exists
  const renderTitleEntity = () => {
    if (!fence.titleEntity) return null;

    const { titleEntity } = fence;
    const entityStyle = titleEntity.style || {};

    return (
      <g transform={`translate(${titleEntity.position.x}, ${titleEntity.position.y})`}>
        {/* Title background */}
        <rect
          x={-60}
          y={-20}
          width={120}
          height={40}
          rx={8}
          fill={entityStyle.backgroundColor || '#ffffff'}
          stroke="#e5e7eb"
          strokeWidth={1}
          opacity={entityStyle.opacity || 0.9}
          className="drop-shadow-md"
        />
        
        {/* Title photo if available */}
        {titleEntity.photo && (
          <image
            x={-50}
            y={-15}
            width={30}
            height={30}
            href={titleEntity.photo}
            className="rounded"
          />
        )}
        
        {/* Title text */}
        <text
          x={titleEntity.photo ? -15 : 0}
          y={5}
          textAnchor="middle"
          fill={entityStyle.textColor || '#374151'}
          fontSize={entityStyle.fontSize || 12}
          fontWeight="600"
          className="pointer-events-none"
        >
          {titleEntity.title}
        </text>
      </g>
    );
  };

  // Render background logo if it exists
  const renderLogo = () => {
    console.log('🖼️ Fence logo check:', {
      fenceId: fence.id,
      hasLogo: !!fence.logo,
      logoData: fence.logo,
      fullFence: fence
    });
    
    if (!fence.logo || !fence.logo.imageUrl) {
      console.log('❌ No logo found for fence:', fence.id);
      return null;
    }

    const { logo } = fence;
    const { width, height, radius } = fence.dimensions;
    
    // Calculate fence center and size
    const fenceWidth = fence.shape === 'circle' ? (radius || width) * 2 : width;
    const fenceHeight = fence.shape === 'circle' ? (radius || height) * 2 : height;
    
    // Scale logo to be a large watermark that fills most of the fence
    // Use the configured scale (default 0.8 = 80% of fence size)
    const watermarkScale = logo.scale ?? 0.8;
    const logoSize = Math.min(fenceWidth, fenceHeight) * watermarkScale;
    
    // Always center the watermark - ignore position setting for watermarks
    const logoX = (fenceWidth - logoSize) / 2;
    const logoY = (fenceHeight - logoSize) / 2;
    
    // Very faint opacity like main window watermark
    // Use configured opacity (default 0.15)
    const watermarkOpacity = logo.opacity ?? 0.15;

    console.log('✅ Rendering logo with:', {
      imageUrl: logo.imageUrl?.substring(0, 50) + '...',
      logoSize,
      logoX,
      logoY,
      watermarkOpacity,
      watermarkScale,
      configuredOpacity: logo.opacity,
      configuredScale: logo.scale
    });

    return (
      <image
        x={logoX}
        y={logoY}
        width={logoSize}
        height={logoSize}
        href={logo.imageUrl}
        opacity={watermarkOpacity}
        style={{
          mixBlendMode: theme === 'dark' ? 'screen' : 'multiply',
          pointerEvents: 'none',
          userSelect: 'none'
        }}
        preserveAspectRatio="xMidYMid meet"
        className="fence-logo-watermark"
      />
    );
  };

  // Render info block if it exists
  const renderInfoBlock = () => {
    if (!fence.infoBlock) return null;

    const { infoBlock } = fence;
    const blockStyle = infoBlock.style || {};
    const maxWidth = blockStyle.maxWidth || 200;
    
    // Calculate the number of detail lines to determine height
    const detailCount = infoBlock.details?.length || 0;
    const blockHeight = 80 + (detailCount * 20); // Base height + details

    return (
      <g transform={`translate(${infoBlock.position.x}, ${infoBlock.position.y})`}>
        {/* Info block background */}
        <rect
          x={0}
          y={0}
          width={maxWidth}
          height={blockHeight}
          rx={12}
          fill={blockStyle.backgroundColor || '#ffffff'}
          stroke={blockStyle.borderColor || '#e5e7eb'}
          strokeWidth={2}
          opacity={0.95}
          className="drop-shadow-lg"
        />
        
        {/* Photo if available */}
        {infoBlock.photo && (
          <image
            x={15}
            y={15}
            width={50}
            height={50}
            href={infoBlock.photo}
            className="rounded-full"
            style={{ clipPath: 'circle(25px at center)' }}
          />
        )}
        
        {/* Title */}
        <text
          x={infoBlock.photo ? 75 : 15}
          y={25}
          fill={blockStyle.textColor || '#1f2937'}
          fontSize={blockStyle.fontSize || 14}
          fontWeight="700"
          className="pointer-events-none"
        >
          {infoBlock.title}
        </text>
        
        {/* Description */}
        {infoBlock.description && (
          <text
            x={infoBlock.photo ? 75 : 15}
            y={45}
            fill={blockStyle.textColor || '#6b7280'}
            fontSize={(blockStyle.fontSize || 14) - 2}
            className="pointer-events-none"
          >
            {infoBlock.description}
          </text>
        )}
        
        {/* Details */}
        {infoBlock.details?.map((detail, index) => (
          <g key={index} transform={`translate(15, ${70 + index * 20})`}>
            {detail.icon && (
              <text
                x={0}
                y={0}
                fontSize={12}
                className="pointer-events-none"
              >
                {detail.icon}
              </text>
            )}
            <text
              x={detail.icon ? 20 : 0}
              y={0}
              fill={blockStyle.textColor || '#374151'}
              fontSize={(blockStyle.fontSize || 14) - 2}
              fontWeight="600"
              className="pointer-events-none"
            >
              {detail.label}:
            </text>
            <text
              x={detail.icon ? 20 : 0}
              y={15}
              fill={blockStyle.textColor || '#6b7280'}
              fontSize={(blockStyle.fontSize || 14) - 3}
              className="pointer-events-none"
            >
              {detail.value}
            </text>
          </g>
        ))}
      </g>
    );
  };

  const { position, dimensions, style } = fence;

  // Debug logging
  useEffect(() => {
    console.log('FenceComponent render:', {
      id: fence.id,
      title: fence.title,
      category: fence.category,
      fontSize: fence.fontSize,
      fontWeight: fence.fontWeight,
      fontFamily: fence.fontFamily,
      HAS_FONT_SIZE: fence.fontSize !== undefined,
      HAS_FONT_WEIGHT: fence.fontWeight !== undefined,
      HAS_FONT_FAMILY: fence.fontFamily !== undefined,
      style: fence.style,
      styleDetails: {
        strokeColor: style.strokeColor,
        fillColor: style.fillColor,
        strokeWidth: style.strokeWidth,
        strokeDashArray: style.strokeDashArray,
        opacity: style.opacity,
        fillOpacity: style.fillOpacity,
        animation: style.animation,
        shadow: style.shadow,
        blendMode: style.blendMode
      }
    });
  }, [fence, style]);

  return (
    <g
      ref={fenceRef}
      transform={`translate(${position.x}, ${position.y})`}
      className={`fence-group ${isSelected ? 'fence-selected' : ''}`}
      onContextMenu={handleContextMenu}
    >
      {/* Fence shape */}
      {fence.shape === 'rectangle' ? (
        <>
          {/* Fill area - no pointer events to allow node clicking */}
          <rect
            x={0}
            y={0}
            width={dimensions.width}
            height={dimensions.height}
            rx={style.borderRadius || 0}
            className={`fence-body ${style.animation === 'pulse' ? 'animate-pulse' : ''} ${style.animation === 'glow' ? 'animate-glow' : ''}`}
            style={{
              fill: style.fillColor,
              fillOpacity: style.fillOpacity,
              stroke: 'none',
              // Don't set inline opacity if animation is active (let CSS handle it)
              opacity: style.animation && style.animation !== 'none' ? undefined : style.opacity,
              filter: style.shadow ? 'drop-shadow(0 4px 6px rgba(0,0,0,0.1))' : undefined,
              mixBlendMode: style.blendMode || 'normal',
              pointerEvents: 'none'
            }}
          />
          
          {/* Background logo watermark - rendered right after fill */}
          {renderLogo()}
          
          {/* Invisible larger hitbox for easier fence selection */}
          <rect
            x={-5}
            y={-5}
            width={dimensions.width + 10}
            height={dimensions.height + 10}
            rx={style.borderRadius || 0}
            className="fence-hitbox"
            style={{
              fill: 'transparent',
              stroke: 'none',
              strokeWidth: 10,
              opacity: 0,
              pointerEvents: 'all',
              cursor: 'move'
            }}
            onClick={(e) => {
              handleSelect(e);
              if (onClick) onClick(fence);
            }}
            onDoubleClick={handleDoubleClick}
            onContextMenu={handleContextMenu}
            onMouseDown={handleMouseDown}
            onMouseEnter={(e) => onHover && onHover(fence, e as any)}
            onMouseLeave={() => onLeave && onLeave()}
          />
          {/* Visible border */}
          <rect
            x={0}
            y={0}
            width={dimensions.width}
            height={dimensions.height}
            rx={style.borderRadius || 0}
            className="fence-border"
            style={{
              fill: 'none',
              stroke: style.strokeColor,
              strokeWidth: style.strokeWidth,
              strokeDasharray: style.strokeDashArray || 'none',
              opacity: style.opacity,
              pointerEvents: 'none'
            }}
          />
        </>
      ) : (
        <>
          {/* Fill area - no pointer events to allow node clicking */}
          <circle
            cx={dimensions.radius || 50}
            cy={dimensions.radius || 50}
            r={dimensions.radius || 50}
            className={`fence-body ${style.animation === 'pulse' ? 'animate-pulse' : ''} ${style.animation === 'glow' ? 'animate-glow' : ''}`}
            style={{
              fill: style.fillColor,
              fillOpacity: style.fillOpacity,
              stroke: 'none',
              // Don't set inline opacity if animation is active (let CSS handle it)
              opacity: style.animation && style.animation !== 'none' ? undefined : style.opacity,
              filter: style.shadow ? 'drop-shadow(0 4px 6px rgba(0,0,0,0.1))' : undefined,
              mixBlendMode: style.blendMode || 'normal',
              pointerEvents: 'none'
            }}
          />
          
          {/* Background logo watermark - rendered right after fill */}
          {renderLogo()}
          
          {/* Invisible larger hitbox for easier fence selection */}
          <circle
            cx={dimensions.radius || 50}
            cy={dimensions.radius || 50}
            r={(dimensions.radius || 50) + 5}
            className="fence-hitbox"
            style={{
              fill: 'transparent',
              stroke: 'none',
              strokeWidth: 10,
              opacity: 0,
              pointerEvents: 'all',
              cursor: 'move'
            }}
            onClick={(e) => {
              handleSelect(e);
              if (onClick) onClick(fence);
            }}
            onDoubleClick={handleDoubleClick}
            onContextMenu={handleContextMenu}
            onMouseDown={handleMouseDown}
            onMouseEnter={(e) => onHover && onHover(fence, e as any)}
            onMouseLeave={() => onLeave && onLeave()}
          />
          {/* Visible border */}
          <circle
            cx={dimensions.radius || 50}
            cy={dimensions.radius || 50}
            r={dimensions.radius || 50}
            className="fence-border"
            style={{
              fill: 'none',
              stroke: style.strokeColor,
              strokeWidth: style.strokeWidth,
              strokeDasharray: style.strokeDashArray || 'none',
              opacity: style.opacity,
              pointerEvents: 'none'
            }}
          />
        </>
      )}

      {/* Drag Handle Bar - Visible indicator for dragging */}
      <g>
        {fence.shape === 'rectangle' ? (
          <rect
            x={0}
            y={-35}
            width={dimensions.width}
            height={20}
            rx={4}
            fill={isSelected ? "#3b82f6" : "#64748b"}
            fillOpacity={0.9}
            stroke={isSelected ? "#60a5fa" : "#94a3b8"}
            strokeWidth={2}
            className="fence-drag-handle cursor-move"
            onMouseDown={handleMouseDown}
            style={{ pointerEvents: 'auto' }}
          />
        ) : (
          <rect
            x={-(dimensions.radius || 50)}
            y={-35}
            width={(dimensions.radius || 50) * 2}
            height={20}
            rx={10}
            fill={isSelected ? "#3b82f6" : "#64748b"}
            fillOpacity={0.9}
            stroke={isSelected ? "#60a5fa" : "#94a3b8"}
            strokeWidth={2}
            className="fence-drag-handle cursor-move"
            onMouseDown={handleMouseDown}
            style={{ pointerEvents: 'auto' }}
          />
        )}
        
        {/* Drag grip dots */}
        {[...Array(5)].map((_, i) => (
          <circle
            key={i}
            cx={fence.shape === 'rectangle' ? (dimensions.width / 2 - 20 + i * 10) : (i - 2) * 10}
            cy={-25}
            r={2}
            fill="white"
            fillOpacity={0.7}
            className="pointer-events-none"
          />
        ))}
        
        {/* Drag label */}
        <text
          x={fence.shape === 'rectangle' ? dimensions.width / 2 : 0}
          y={-21}
          textAnchor="middle"
          fill="white"
          fontSize={10}
          fontWeight="600"
          className="pointer-events-none select-none"
        >
          DRAG TO MOVE
        </text>
      </g>

      {/* Fence label - editable on double-click */}
      {isEditingTitle ? (
        <foreignObject
          x={fence.shape === 'rectangle' ? dimensions.width / 2 - 100 : (dimensions.radius || 50) - 100}
          y={-60}
          width={200}
          height={40}
        >
          <input
            type="text"
            value={editedTitle}
            onChange={(e) => setEditedTitle(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter') {
                handleTitleSave();
              } else if (e.key === 'Escape') {
                handleTitleCancel();
              }
            }}
            onBlur={handleTitleSave}
            autoFocus
            className="w-full px-3 py-2 bg-slate-800 text-white border-2 border-amber-500 rounded text-center font-bold"
            style={{
              fontSize: `${titleFontSize}px`,
              fontFamily: titleFontFamily,
              fontWeight: titleFontWeight,
            }}
          />
        </foreignObject>
      ) : (
        <text
          x={fence.shape === 'rectangle' ? dimensions.width / 2 : dimensions.radius || 50}
          y={-45}
          textAnchor="middle"
          fill={titleFontColor}
          fontSize={titleFontSize}
          fontWeight={titleFontWeight}
          fontFamily={titleFontFamily}
          className="cursor-text select-none"
          data-fence-title="true"
          onDoubleClick={handleTitleDoubleClick}
          style={{ 
            pointerEvents: 'auto',
            userSelect: 'none',
            textShadow: theme === 'dark' ? '0 0 6px rgba(0,0,0,0.9), 0 0 10px currentColor' : '0 0 6px rgba(255,255,255,0.9), 0 0 10px currentColor',
            fontFamily: titleFontFamily,
            fontSize: titleFontSize,
            fontWeight: titleFontWeight,
            fill: titleFontColor,
            filter: isSelected ? `drop-shadow(0 0 8px ${titleFontColor})` : undefined
          }}
        >
          {fence.title}
        </text>
      )}

      {/* Info block */}
      {renderInfoBlock()}

      {/* Resize handles */}
      {renderResizeHandles()}
      {renderCircleResizeHandles()}

      {/* Delete button when selected */}
      {isSelected && (
        <g transform={`translate(${fence.shape === 'rectangle' ? dimensions.width : (dimensions.radius || 100) * 2}, -30)`}>
          <circle
            cx={0}
            cy={0}
            r={12}
            fill="#ef4444"
            className="cursor-pointer hover:fill-red-600"
            onClick={(e) => {
              e.stopPropagation();
              onDelete(fence.id);
            }}
          />
          <text
            x={0}
            y={4}
            textAnchor="middle"
            fill="white"
            fontSize="12"
            fontWeight="bold"
            className="pointer-events-none"
          >
            ×
          </text>
        </g>
      )}
    </g>
  );
};

export default FenceComponent;