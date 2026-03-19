import React, { useState, useRef, useCallback } from 'react';

interface PortraitPhotoCropperProps {
  image: string;
  onSave: (croppedImage: string) => void;
  onCancel: () => void;
}

interface CropArea {
  x: number;
  y: number;
  width: number;
  height: number;
}

const PortraitPhotoCropper: React.FC<PortraitPhotoCropperProps> = ({ image, onSave, onCancel }) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const imageRef = useRef<HTMLImageElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [cropArea, setCropArea] = useState<CropArea>({ x: 0, y: 0, width: 200, height: 250 });
  const [isDragging, setIsDragging] = useState(false);
  const [isResizing, setIsResizing] = useState(false);
  const [dragStart, setDragStart] = useState({ x: 0, y: 0 });
  const [resizeStart, setResizeStart] = useState({ x: 0, y: 0, width: 0, height: 0 });
  const [imageLoaded, setImageLoaded] = useState(false);
  const [imageScale, setImageScale] = useState({ scaleX: 1, scaleY: 1 });

  const handleImageLoad = useCallback(() => {
    const img = imageRef.current;
    const container = containerRef.current;
    if (!img || !container) return;
    
    // Calculate scale between displayed image and natural image
    const displayRect = img.getBoundingClientRect();
    const scaleX = img.naturalWidth / displayRect.width;
    const scaleY = img.naturalHeight / displayRect.height;
    setImageScale({ scaleX, scaleY });
    
    // Center the crop area and make it portrait-oriented
    const aspectRatio = 4 / 5; // Portrait aspect ratio
    const maxWidth = Math.min(displayRect.width * 0.8, 400); // Increased from 0.6 and 300
    const maxHeight = maxWidth / aspectRatio;
    
    setCropArea({
      x: (displayRect.width - maxWidth) / 2,
      y: (displayRect.height - maxHeight) / 2,
      width: maxWidth,
      height: maxHeight
    });
    setImageLoaded(true);
  }, []);

  const handleMouseDown = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    const container = containerRef.current;
    if (!container) return;
    
    const rect = container.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    
    // Check if clicking near resize handle (bottom-right corner)
    const resizeHandleSize = 10;
    const cropRight = cropArea.x + cropArea.width;
    const cropBottom = cropArea.y + cropArea.height;
    
    if (x >= cropRight - resizeHandleSize && x <= cropRight + resizeHandleSize &&
        y >= cropBottom - resizeHandleSize && y <= cropBottom + resizeHandleSize) {
      // Start resizing
      setIsResizing(true);
      setResizeStart({ 
        x: e.clientX, 
        y: e.clientY, 
        width: cropArea.width, 
        height: cropArea.height 
      });
    } else if (x >= cropArea.x && x <= cropArea.x + cropArea.width &&
               y >= cropArea.y && y <= cropArea.y + cropArea.height) {
      // Start dragging
      setIsDragging(true);
      setDragStart({ x: x - cropArea.x, y: y - cropArea.y });
    }
  }, [cropArea]);

  const handleMouseMove = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    const container = containerRef.current;
    const img = imageRef.current;
    if (!container || !img) return;
    
    const rect = container.getBoundingClientRect();
    const displayWidth = img.offsetWidth;
    const displayHeight = img.offsetHeight;
    
    if (isResizing) {
      const deltaX = e.clientX - resizeStart.x;
      const deltaY = e.clientY - resizeStart.y;
      
      // Maintain 4:5 aspect ratio
      const aspectRatio = 4 / 5;
      let newWidth = Math.max(50, resizeStart.width + deltaX);
      let newHeight = newWidth / aspectRatio;
      
      // If height would go beyond image bounds, constrain by height
      if (cropArea.y + newHeight > displayHeight) {
        newHeight = displayHeight - cropArea.y;
        newWidth = newHeight * aspectRatio;
      }
      
      // If width would go beyond image bounds, constrain by width
      if (cropArea.x + newWidth > displayWidth) {
        newWidth = displayWidth - cropArea.x;
        newHeight = newWidth / aspectRatio;
      }
      
      setCropArea(prev => ({
        ...prev,
        width: newWidth,
        height: newHeight
      }));
    } else if (isDragging) {
      const x = e.clientX - rect.left - dragStart.x;
      const y = e.clientY - rect.top - dragStart.y;
      
      // Constrain to image bounds
      const maxX = displayWidth - cropArea.width;
      const maxY = displayHeight - cropArea.height;
      
      setCropArea(prev => ({
        ...prev,
        x: Math.max(0, Math.min(maxX, x)),
        y: Math.max(0, Math.min(maxY, y))
      }));
    }
  }, [isDragging, isResizing, dragStart, resizeStart, cropArea]);

  const handleMouseUp = useCallback((e: React.MouseEvent) => {
    e.preventDefault();
    setIsDragging(false);
    setIsResizing(false);
  }, []);

  const handleSave = useCallback(() => {
    const canvas = canvasRef.current;
    const img = imageRef.current;
    if (!canvas || !img) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    // Convert display coordinates to natural image coordinates
    const naturalX = cropArea.x * imageScale.scaleX;
    const naturalY = cropArea.y * imageScale.scaleY;
    const naturalWidth = cropArea.width * imageScale.scaleX;
    const naturalHeight = cropArea.height * imageScale.scaleY;
    
    // Set canvas size to target portrait size (384x480) for high quality
    const targetWidth = 384;
    const targetHeight = 480;
    canvas.width = targetWidth;
    canvas.height = targetHeight;
    
    // Draw the cropped image at target size
    ctx.drawImage(
      img,
      naturalX, naturalY, naturalWidth, naturalHeight,
      0, 0, targetWidth, targetHeight
    );
    
    // Convert to base64
    const croppedImage = canvas.toDataURL('image/jpeg', 0.9);
    onSave(croppedImage);
  }, [cropArea, imageScale, onSave]);

  return (
    <div className="fixed inset-0 bg-black bg-opacity-75 flex items-center justify-center z-50">
      <div className="bg-slate-800 rounded-lg p-6 max-w-4xl max-h-[90vh] overflow-auto">
        <h3 className="text-xl font-bold text-white mb-4">Crop Portrait Photo</h3>
        
        <div 
          ref={containerRef}
          className="relative inline-block cursor-crosshair select-none"
          onMouseDown={handleMouseDown}
          onMouseMove={handleMouseMove}
          onMouseUp={handleMouseUp}
          onMouseLeave={handleMouseUp}
        >
          <img
            ref={imageRef}
            src={image}
            alt="Photo to crop"
            className="max-w-full max-h-[60vh] object-contain pointer-events-none"
            onLoad={handleImageLoad}
            draggable={false}
          />
          
          {imageLoaded && (
            <>
              {/* Crop overlay */}
              <div
                className="absolute border-2 border-amber-400 bg-amber-400 bg-opacity-20 cursor-move"
                style={{
                  left: `${cropArea.x}px`,
                  top: `${cropArea.y}px`,
                  width: `${cropArea.width}px`,
                  height: `${cropArea.height}px`,
                }}
              >
                <div className="absolute -top-6 left-0 text-amber-400 text-sm font-medium whitespace-nowrap">
                  Portrait Crop Area ({Math.round(cropArea.width)} × {Math.round(cropArea.height)})
                </div>
                
                {/* Resize handle */}
                <div 
                  className="absolute bottom-0 right-0 w-3 h-3 bg-amber-400 cursor-se-resize transform translate-x-1 translate-y-1"
                  style={{ 
                    borderRadius: '0 0 2px 0'
                  }}
                />
              </div>
              
              {/* Dark overlay for non-crop areas */}
              <div 
                className="absolute inset-0 bg-black bg-opacity-50 pointer-events-none"
                style={{
                  clipPath: `polygon(
                    0% 0%, 
                    0% 100%, 
                    ${cropArea.x}px 100%, 
                    ${cropArea.x}px ${cropArea.y}px, 
                    ${cropArea.x + cropArea.width}px ${cropArea.y}px, 
                    ${cropArea.x + cropArea.width}px ${cropArea.y + cropArea.height}px, 
                    ${cropArea.x}px ${cropArea.y + cropArea.height}px, 
                    ${cropArea.x}px 100%, 
                    100% 100%, 
                    100% 0%
                  )`
                }}
              />
            </>
          )}
        </div>
        
        <canvas
          ref={canvasRef}
          className="hidden"
        />
        
        <div className="flex gap-3 mt-6">
          <button
            onClick={handleSave}
            disabled={!imageLoaded}
            className="px-4 py-2 bg-amber-500 text-white rounded-md hover:bg-amber-600 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Save Portrait
          </button>
          <button
            onClick={onCancel}
            className="px-4 py-2 bg-slate-600 text-white rounded-md hover:bg-slate-700"
          >
            Cancel
          </button>
        </div>
        
        <div className="mt-4 text-sm text-slate-400">
          <p>• <strong>Drag</strong> the highlighted area to position the portrait crop</p>
          <p>• <strong>Drag the corner handle</strong> to resize (maintains 4:5 portrait ratio)</p>
          <p>• The crop area is optimized for face/portrait photos</p>
        </div>
      </div>
    </div>
  );
};

export default PortraitPhotoCropper;