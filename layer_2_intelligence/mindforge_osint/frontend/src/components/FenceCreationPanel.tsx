import React, { useState, useCallback, useEffect } from 'react';
import { useTheme } from '../hooks/useTheme';
import { 
  FenceShape, 
  FenceCategory, 
  FenceCreationParams, 
  FENCE_CATEGORY_STYLES,
  DEFAULT_FENCE_DIMENSIONS,
  Fence
} from '../types/fences';

interface FenceCreationPanelProps {
  isOpen: boolean;
  onClose: () => void;
  onCreateFence: (params: FenceCreationParams) => void;
  mousePosition: { x: number; y: number } | null;
  editingFence?: Fence | null; // Optional fence to edit
  onUpdateFence?: (fenceId: string, updates: Partial<Fence>) => void; // Update callback
}

const FenceCreationPanel: React.FC<FenceCreationPanelProps> = ({
  isOpen,
  onClose,
  onCreateFence,
  mousePosition,
  editingFence,
  onUpdateFence
}) => {
  const { theme } = useTheme();
  const [dragActive, setDragActive] = useState(false);
  const [photoDragActive, setPhotoDragActive] = useState(false);
  const [logoFile, setLogoFile] = useState<File | null>(null);
  const [logoPreview, setLogoPreview] = useState<string>('');
  const [photoFile, setPhotoFile] = useState<File | null>(null);
  const [photoPreview, setPhotoPreview] = useState<string>('');
  
  const [fenceData, setFenceData] = useState<{
    title: string;
    shape: FenceShape;
    category: FenceCategory;
    description: string;
    logoUrl: string;
    logoOpacity: number;
    logoScale: number;
    logoPosition: 'center' | 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right';
    infoTitle: string;
    infoDescription: string;
    infoPhoto: string;
    // Advanced styling options
    strokeColor: string;
    fillColor: string;
    strokeWidth: number;
    fillOpacity: number;
    blendMode: 'normal' | 'multiply' | 'screen' | 'overlay' | 'darken' | 'lighten' | 'color-dodge' | 'color-burn';
    animation: 'pulse' | 'glow' | 'none';
    // Font customization
    fontSize: number;
    fontWeight: 'normal' | 'bold' | '600' | '700';
    fontFamily: string;
    fontColor: string;
  }>({
    title: '',
    shape: 'rectangle',
    category: 'allegiance',
    description: '',
    logoUrl: '',
    logoOpacity: 0.15,
    logoScale: 0.8,
    logoPosition: 'center',
    infoTitle: '',
    infoDescription: '',
    infoPhoto: '',
    // Advanced styling defaults
    strokeColor: '#3b82f6',
    fillColor: '#dbeafe',
    strokeWidth: 2,
    fillOpacity: 0.85,
    blendMode: 'normal',
    animation: 'none',
    // Font defaults
    fontSize: 14,
    fontWeight: '600',
    fontFamily: 'Inter, system-ui, sans-serif',
    fontColor: '#ffffff'
  });

  // Populate form when editing a fence
  useEffect(() => {
    if (editingFence) {
      setFenceData({
        title: editingFence.title,
        shape: editingFence.shape,
        category: editingFence.category,
        description: editingFence.description || '',
        logoUrl: editingFence.logo?.imageUrl || '',
        logoOpacity: editingFence.logo?.opacity || 0.15,
        logoScale: editingFence.logo?.scale || 0.8,
        logoPosition: editingFence.logo?.position || 'center',
        infoTitle: editingFence.infoBlock?.title || '',
        infoDescription: editingFence.infoBlock?.description || '',
        infoPhoto: editingFence.infoBlock?.photo || '',
        // Load advanced styling from fence
        strokeColor: editingFence.style.strokeColor,
        fillColor: editingFence.style.fillColor,
        strokeWidth: editingFence.style.strokeWidth,
        fillOpacity: editingFence.style.fillOpacity,
        blendMode: editingFence.style.blendMode || 'normal',
        animation: editingFence.style.animation || 'none',
        // Load font properties
        fontSize: (editingFence as any).fontSize || 14,
        fontWeight: (editingFence as any).fontWeight || '600',
        fontFamily: (editingFence as any).fontFamily || 'Inter, system-ui, sans-serif',
        fontColor: (editingFence as any).fontColor || '#ffffff'
      });
      setLogoPreview(editingFence.logo?.imageUrl || '');
      setPhotoPreview(editingFence.infoBlock?.photo || '');
    }
  }, [editingFence]);

  // ✅ Live update effect - when editing a fence, push changes immediately
  useEffect(() => {
    if (editingFence && onUpdateFence) {
      // Debounce the updates slightly to avoid too many rapid calls
      const timer = setTimeout(() => {
        const updates: Partial<Fence> = {
          title: fenceData.title.trim(),
          shape: fenceData.shape,
          category: fenceData.category,
          description: fenceData.description.trim() || undefined,
          logo: fenceData.logoUrl ? {
            imageUrl: fenceData.logoUrl,
            opacity: fenceData.logoOpacity,
            scale: fenceData.logoScale,
            position: fenceData.logoPosition
          } : undefined,
          infoBlock: (fenceData.infoTitle || fenceData.infoDescription || fenceData.infoPhoto) ? {
            title: fenceData.infoTitle || fenceData.title,
            description: fenceData.infoDescription,
            photo: fenceData.infoPhoto,
            position: editingFence.infoBlock?.position || { x: 20, y: 20 },
            details: editingFence.infoBlock?.details || []
          } : undefined,
          style: {
            ...editingFence.style,
            strokeColor: fenceData.strokeColor,
            fillColor: fenceData.fillColor,
            strokeWidth: fenceData.strokeWidth,
            fillOpacity: fenceData.fillOpacity,
            blendMode: fenceData.blendMode,
            animation: fenceData.animation
          },
          // ✅ Font customization - live updates!
          fontSize: fenceData.fontSize,
          fontWeight: fenceData.fontWeight,
          fontFamily: fenceData.fontFamily,
          fontColor: fenceData.fontColor
        };
        
        console.log('🔄 Live update fence with ALL data:', updates);
        console.log('🔤 Font values being sent:', {
          fontSize: fenceData.fontSize,
          fontWeight: fenceData.fontWeight,
          fontFamily: fenceData.fontFamily,
          fontColor: fenceData.fontColor,
          raw: { fontSize: updates.fontSize, fontWeight: updates.fontWeight, fontFamily: updates.fontFamily, fontColor: updates.fontColor }
        });
        
        onUpdateFence(editingFence.id, updates);
      }, 150); // Small debounce to prevent excessive updates
      
      return () => clearTimeout(timer);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [
    editingFence?.id,
    fenceData.title,
    fenceData.fontSize,
    fenceData.fontWeight,
    fenceData.fontFamily,
    fenceData.fontColor,
    fenceData.strokeColor,
    fenceData.fillColor,
    fenceData.strokeWidth,
    fenceData.fillOpacity,
    fenceData.blendMode,
    fenceData.animation,
    fenceData.logoUrl,
    fenceData.logoOpacity,
    fenceData.logoScale,
    fenceData.logoPosition,
    onUpdateFence
  ]);

  // File handling utilities
  const fileToBase64 = (file: File): Promise<string> => {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = () => resolve(reader.result as string);
      reader.onerror = error => reject(error);
    });
  };

  // Drag and drop handlers
  const handleDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true);
    } else if (e.type === "dragleave") {
      setDragActive(false);
    }
  }, []);

  const handleDrop = useCallback(async (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      
      // Check if it's an image file
      if (file.type.startsWith('image/')) {
        setLogoFile(file);
        
        try {
          const base64 = await fileToBase64(file);
          setLogoPreview(base64);
          setFenceData(prev => ({ ...prev, logoUrl: base64 }));
        } catch (error) {
          console.error('Error converting file to base64:', error);
        }
      } else {
        alert('Please drop an image file (PNG, JPG, SVG)');
      }
    }
  }, []);

  const handleFileSelect = useCallback(async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setLogoFile(file);
      
      try {
        const base64 = await fileToBase64(file);
        setLogoPreview(base64);
        setFenceData(prev => ({ ...prev, logoUrl: base64 }));
      } catch (error) {
        console.error('Error converting file to base64:', error);
      }
    }
  }, []);

  // Photo drag and drop handlers
  const handlePhotoDrag = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === "dragenter" || e.type === "dragover") {
      setPhotoDragActive(true);
    } else if (e.type === "dragleave") {
      setPhotoDragActive(false);
    }
  }, []);

  const handlePhotoDrop = useCallback(async (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setPhotoDragActive(false);

    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      const file = e.dataTransfer.files[0];
      
      if (file.type.startsWith('image/')) {
        setPhotoFile(file);
        
        try {
          const base64 = await fileToBase64(file);
          setPhotoPreview(base64);
          setFenceData(prev => ({ ...prev, infoPhoto: base64 }));
        } catch (error) {
          console.error('Error converting file to base64:', error);
        }
      } else {
        alert('Please drop an image file (PNG, JPG, SVG)');
      }
    }
  }, []);

  const handlePhotoFileSelect = useCallback(async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setPhotoFile(file);
      
      try {
        const base64 = await fileToBase64(file);
        setPhotoPreview(base64);
        setFenceData(prev => ({ ...prev, infoPhoto: base64 }));
      } catch (error) {
        console.error('Error converting file to base64:', error);
      }
    }
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!fenceData.title.trim()) {
      alert('Please enter a fence title');
      return;
    }

    console.log('🏗️ Creating/Updating fence with logo:', {
      hasLogoUrl: !!fenceData.logoUrl,
      logoUrl: fenceData.logoUrl?.substring(0, 50) + '...',
      logoOpacity: fenceData.logoOpacity,
      logoScale: fenceData.logoScale,
      logoPosition: fenceData.logoPosition
    });

    if (editingFence && onUpdateFence) {
      // Update existing fence
      const updates: Partial<Fence> = {
        title: fenceData.title.trim(),
        shape: fenceData.shape,
        category: fenceData.category,
        description: fenceData.description.trim() || undefined,
        logo: fenceData.logoUrl ? {
          imageUrl: fenceData.logoUrl,
          opacity: fenceData.logoOpacity,
          scale: fenceData.logoScale,
          position: fenceData.logoPosition
        } : undefined,
        infoBlock: (fenceData.infoTitle || fenceData.infoDescription || fenceData.infoPhoto) ? {
          title: fenceData.infoTitle || fenceData.title,
          description: fenceData.infoDescription,
          photo: fenceData.infoPhoto,
          position: editingFence.infoBlock?.position || { x: 20, y: 20 },
          details: editingFence.infoBlock?.details || []
        } : undefined,
        style: {
          ...editingFence.style,
          strokeColor: fenceData.strokeColor,
          fillColor: fenceData.fillColor,
          strokeWidth: fenceData.strokeWidth,
          fillOpacity: fenceData.fillOpacity,
          blendMode: fenceData.blendMode,
          animation: fenceData.animation
        },
        // Font customization
        fontSize: fenceData.fontSize,
        fontWeight: fenceData.fontWeight,
        fontFamily: fenceData.fontFamily,
        fontColor: fenceData.fontColor
      };
      
      console.log('📝 Update fence payload:', updates);
      onUpdateFence(editingFence.id, updates);
      // Don't reset form or close panel for live editing
    } else {
      // Create new fence
      const categoryStyle = FENCE_CATEGORY_STYLES[fenceData.category];
      const params: FenceCreationParams = {
        shape: fenceData.shape,
        category: fenceData.category,
        title: fenceData.title.trim(),
        position: mousePosition || { x: 100, y: 100 },
        description: fenceData.description.trim() || undefined,
        logo: fenceData.logoUrl ? {
          imageUrl: fenceData.logoUrl,
          opacity: fenceData.logoOpacity,
          scale: fenceData.logoScale,
          position: fenceData.logoPosition
        } : undefined,
        infoBlock: (fenceData.infoTitle || fenceData.infoDescription || fenceData.infoPhoto) ? {
          title: fenceData.infoTitle || fenceData.title,
          description: fenceData.infoDescription,
          photo: fenceData.infoPhoto,
          position: { x: 20, y: 20 }, // Default position
          details: []
        } : undefined,
        customStyle: {
          ...categoryStyle,
          strokeColor: fenceData.strokeColor,
          fillColor: fenceData.fillColor,
          strokeWidth: fenceData.strokeWidth,
          fillOpacity: fenceData.fillOpacity,
          blendMode: fenceData.blendMode,
          animation: fenceData.animation
        },
        // Font customization
        fontSize: fenceData.fontSize,
        fontWeight: fenceData.fontWeight,
        fontFamily: fenceData.fontFamily,
        fontColor: fenceData.fontColor
      };

      console.log('✨ Create fence params:', params);
      console.log('✨ Font properties being sent:', {
        fontSize: fenceData.fontSize,
        fontWeight: fenceData.fontWeight,
        fontFamily: fenceData.fontFamily,
        fontColor: fenceData.fontColor
      });
      onCreateFence(params);
      
      // Reset form and close panel after creating
      setFenceData({
        title: '',
        shape: 'rectangle',
        category: 'allegiance',
        description: '',
        logoUrl: '',
        logoOpacity: 0.15,
        logoScale: 0.8,
        logoPosition: 'center',
        infoTitle: '',
        infoDescription: '',
        infoPhoto: '',
        strokeColor: '#3b82f6',
        fillColor: '#dbeafe',
        strokeWidth: 2,
        fillOpacity: 0.85,
        blendMode: 'normal',
        animation: 'none',
        fontSize: 14,
        fontWeight: '600',
        fontFamily: 'Inter, system-ui, sans-serif',
        fontColor: '#ffffff'
      });
      setLogoFile(null);
      setLogoPreview('');
      setPhotoFile(null);
      setPhotoPreview('');
      setDragActive(false);
      setPhotoDragActive(false);
      
      onClose();
    }
  };

  const getCategoryIcon = (category: FenceCategory): string => {
    const icons: Record<FenceCategory, string> = {
      allegiance: '🤝',
      organization: '🏢',
      family: '👨‍👩‍👧‍👦',
      criminal: '🚨',
      geographic: '🗺️',
      temporal: '⏰',
      evidence: '🔍',
      hypothesis: '💭',
      confirmed: '✅',
      custom: '📋'
    };
    return icons[category];
  };

  const getCategoryDescription = (category: FenceCategory): string => {
    const descriptions: Record<FenceCategory, string> = {
      allegiance: 'Political loyalties, alliances, and affiliations',
      organization: 'Corporate structures, teams, and groups',
      family: 'Family relationships and bloodlines',
      criminal: 'Criminal networks and illegal activities',
      geographic: 'Geographic regions and territorial boundaries',
      temporal: 'Time-based groupings and chronological relationships',
      evidence: 'Evidence chains and supporting documentation',
      hypothesis: 'Theoretical connections requiring investigation',
      confirmed: 'Verified and validated relationships',
      custom: 'User-defined custom groupings'
    };
    return descriptions[category];
  };

  if (!isOpen) return null;

  return (
    <>
      {/* Backdrop */}
      <div 
        className="fixed inset-0 bg-black bg-opacity-30 z-40 transition-opacity"
        onClick={onClose}
      />
      
      {/* Sliding Sidebar */}
      <div className={`fixed right-0 top-0 h-full w-[550px] shadow-2xl z-50 transform transition-transform duration-300 ease-in-out overflow-hidden flex flex-col ${
        isOpen ? 'translate-x-0' : 'translate-x-full'
      } ${
        theme === "dark" 
          ? "bg-slate-900" 
          : "bg-white"
      }`}>
        {/* Sticky Header */}
        <div className={`sticky top-0 border-b px-6 py-4 flex-shrink-0 z-10 ${
          theme === "dark" 
            ? "bg-slate-900 border-slate-700" 
            : "bg-white border-gray-200"
        }`}>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <h2 className={`text-xl font-semibold ${
                theme === "dark" ? "text-slate-200" : "text-gray-900"
              }`}>
                {editingFence ? '✏️ Edit Fence/Diagram' : '➕ Create Fence/Diagram'}
              </h2>
              {editingFence && (
                <span className={`text-xs px-2 py-1 rounded-full font-medium ${
                  theme === "dark"
                    ? "bg-green-900/30 text-green-400 border border-green-600/30"
                    : "bg-green-100 text-green-700 border border-green-300"
                }`}>
                  ⚡ Live Preview
                </span>
              )}
            </div>
            <button
              onClick={onClose}
              className={`text-2xl hover:scale-110 transition-transform ${
                theme === "dark" 
                  ? "text-slate-400 hover:text-slate-300" 
                  : "text-gray-400 hover:text-gray-600"
              }`}
            >
              ×
            </button>
          </div>
        </div>

        {/* Scrollable Form Content */}
        <div className="flex-1 overflow-y-auto">
          <form onSubmit={handleSubmit} className="p-6 space-y-6">
            {/* Fence Title */}
            <div>
              <label className={`block text-sm font-medium mb-2 ${
                theme === "dark" ? "text-slate-300" : "text-gray-700"
              }`}>
                Fence Title *
              </label>
              <input
                type="text"
                value={fenceData.title}
                onChange={(e) => setFenceData(prev => ({ ...prev, title: e.target.value }))}
                className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                  theme === "dark" 
                    ? "bg-slate-800 border-slate-600 text-slate-200 placeholder-slate-400" 
                    : "bg-white border-gray-300 text-gray-900 placeholder-gray-500"
                }`}
                placeholder="e.g., 'Russian Intelligence Network', 'Smith Family', 'Corporate Alliance'"
                autoFocus
              />
            </div>

            {/* Font Customization */}
            <div className="space-y-4 p-4 bg-gradient-to-br from-blue-50 to-indigo-50 dark:from-slate-800 dark:to-slate-700 rounded-lg border border-blue-200 dark:border-slate-600">
              <h3 className="text-sm font-bold text-blue-900 dark:text-blue-200 flex items-center">
                <span className="mr-2">🔤</span>
                Title Font Styling
              </h3>
              
              {/* Font Family */}
              <div>
                <label className={`block text-xs font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Font Family
                </label>
                <select
                  value={fenceData.fontFamily}
                  onChange={(e) => {
                    console.log('🔤 Font family changed to:', e.target.value);
                    setFenceData(prev => ({ ...prev, fontFamily: e.target.value }));
                  }}
                  className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 ${
                    theme === "dark" 
                      ? "bg-slate-800 border-slate-600 text-slate-200" 
                      : "bg-white border-gray-300 text-gray-900"
                  }`}
                  style={{ fontFamily: fenceData.fontFamily }}
                >
                  <option value="Inter, system-ui, sans-serif" style={{ fontFamily: 'Inter, system-ui, sans-serif' }}>Inter (Default)</option>
                  <option value="Arial, sans-serif" style={{ fontFamily: 'Arial, sans-serif' }}>Arial</option>
                  <option value="'Courier New', monospace" style={{ fontFamily: "'Courier New', monospace" }}>Courier New</option>
                  <option value="Georgia, serif" style={{ fontFamily: 'Georgia, serif' }}>Georgia</option>
                  <option value="'Times New Roman', serif" style={{ fontFamily: "'Times New Roman', serif" }}>Times New Roman</option>
                  <option value="Verdana, sans-serif" style={{ fontFamily: 'Verdana, sans-serif' }}>Verdana</option>
                  <option value="'Trebuchet MS', sans-serif" style={{ fontFamily: "'Trebuchet MS', sans-serif" }}>Trebuchet MS</option>
                  <option value="Impact, fantasy" style={{ fontFamily: 'Impact, fantasy' }}>Impact (Bold)</option>
                  <option value="'Comic Sans MS', cursive" style={{ fontFamily: "'Comic Sans MS', cursive" }}>Comic Sans</option>
                  <option value="'Brush Script MT', cursive" style={{ fontFamily: "'Brush Script MT', cursive" }}>Brush Script</option>
                </select>
              </div>

              {/* Font Size */}
              <div>
                <label className={`block text-xs font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Font Size: {fenceData.fontSize}px
                </label>
                <input
                  type="range"
                  min="10"
                  max="200"
                  step="1"
                  value={fenceData.fontSize}
                  onChange={(e) => setFenceData(prev => ({ ...prev, fontSize: Number(e.target.value) }))}
                  className="w-full accent-blue-500"
                />
                <div className="flex justify-between text-xs text-slate-400 mt-1">
                  <span>10px</span>
                  <span>200px</span>
                </div>
              </div>

              {/* Font Weight */}
              <div>
                <label className={`block text-xs font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Font Weight
                </label>
                <div className="grid grid-cols-4 gap-2">
                  {(['normal', 'bold', '600', '700'] as const).map((weight) => (
                    <button
                      key={weight}
                      type="button"
                      onClick={() => setFenceData(prev => ({ ...prev, fontWeight: weight }))}
                      className={`px-3 py-2 rounded-md text-sm transition-all ${
                        fenceData.fontWeight === weight
                          ? 'bg-blue-600 text-white shadow-lg scale-105'
                          : theme === "dark"
                            ? 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                            : 'bg-white text-gray-700 hover:bg-gray-100'
                      }`}
                      style={{ fontWeight: weight === 'normal' ? 'normal' : weight === 'bold' ? 'bold' : weight }}
                    >
                      {weight === 'normal' ? 'Normal' : weight === 'bold' ? 'Bold' : weight}
                    </button>
                  ))}
                </div>
              </div>

              {/* Font Color */}
              <div>
                <label className={`block text-xs font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Font Color
                </label>
                <div className="flex gap-2 items-center">
                  <input
                    type="color"
                    value={fenceData.fontColor}
                    onChange={(e) => setFenceData(prev => ({ ...prev, fontColor: e.target.value }))}
                    className="h-10 w-16 rounded cursor-pointer"
                  />
                  <input
                    type="text"
                    value={fenceData.fontColor}
                    onChange={(e) => setFenceData(prev => ({ ...prev, fontColor: e.target.value }))}
                    className={`flex-1 px-3 py-2 border rounded-md font-mono text-sm ${
                      theme === "dark" 
                        ? "bg-slate-800 border-slate-600 text-slate-200" 
                        : "bg-white border-gray-300 text-gray-900"
                    }`}
                    placeholder="#ffffff"
                  />
                </div>
                {/* Quick color presets */}
                <div className="grid grid-cols-8 gap-1 mt-2">
                  {['#ffffff', '#000000', '#ff0000', '#00ff00', '#0000ff', '#ffff00', '#ff00ff', '#00ffff'].map((color) => (
                    <button
                      key={color}
                      type="button"
                      onClick={() => setFenceData(prev => ({ ...prev, fontColor: color }))}
                      className={`w-8 h-8 rounded border-2 ${
                        fenceData.fontColor === color ? 'border-blue-500 scale-110' : 'border-gray-400'
                      }`}
                      style={{ backgroundColor: color }}
                      title={color}
                    />
                  ))}
                </div>
              </div>

              {/* Preview */}
              <div>
                <label className={`block text-xs font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Preview
                </label>
                <div
                  className="w-full px-4 py-3 rounded-md border-2"
                  style={{
                    backgroundColor: `${fenceData.strokeColor}15`,
                    borderColor: fenceData.strokeColor,
                  }}
                >
                  <div
                    style={{
                      color: fenceData.fontColor,
                      fontSize: `${fenceData.fontSize}px`,
                      fontWeight: fenceData.fontWeight,
                      fontFamily: fenceData.fontFamily,
                      lineHeight: '1.2',
                    }}
                  >
                    {fenceData.title || 'Enter title above to preview'}
                  </div>
                </div>
              </div>
            </div>

          {/* Fence Shape */}
          <div>
            <label className={`block text-sm font-medium mb-3 ${
              theme === "dark" ? "text-slate-300" : "text-gray-700"
            }`}>
              Fence Shape
            </label>
            <div className="grid grid-cols-2 gap-4">
              <button
                type="button"
                onClick={() => setFenceData(prev => ({ ...prev, shape: 'rectangle' }))}
                className={`relative p-4 border-4 rounded-lg transition-all flex flex-col items-center font-bold ${
                  fenceData.shape === 'rectangle'
                    ? 'border-orange-500 bg-gradient-to-br from-orange-500 to-orange-600 text-white shadow-2xl scale-105'
                    : theme === "dark"
                      ? 'border-slate-600 bg-slate-800 hover:border-slate-500 text-slate-300'
                      : 'border-gray-300 bg-white hover:border-gray-400 text-gray-700'
                }`}
              >
                {fenceData.shape === 'rectangle' && (
                  <div className="absolute top-2 right-2 text-2xl">✓</div>
                )}
                <div className="w-12 h-8 border-2 border-current rounded mb-2"></div>
                <span className="font-bold text-lg">Rectangle</span>
                <span className={`text-xs ${
                  fenceData.shape === 'rectangle' ? 'text-orange-100' : theme === "dark" ? "text-slate-400" : "text-gray-500"
                }`}>Organizational structures</span>
              </button>
              
              <button
                type="button"
                onClick={() => setFenceData(prev => ({ ...prev, shape: 'circle' }))}
                className={`relative p-4 border-4 rounded-lg transition-all flex flex-col items-center font-bold ${
                  fenceData.shape === 'circle'
                    ? 'border-orange-500 bg-gradient-to-br from-orange-500 to-orange-600 text-white shadow-2xl scale-105'
                    : theme === "dark"
                      ? 'border-slate-600 bg-slate-800 hover:border-slate-500 text-slate-300'
                      : 'border-gray-300 bg-white hover:border-gray-400 text-gray-700'
                }`}
              >
                {fenceData.shape === 'circle' && (
                  <div className="absolute top-2 right-2 text-2xl">✓</div>
                )}
                <div className="w-10 h-10 border-2 border-current rounded-full mb-2"></div>
                <span className="font-bold text-lg">Circle</span>
                <span className={`text-xs ${
                  fenceData.shape === 'circle' ? 'text-orange-100' : theme === "dark" ? "text-slate-400" : "text-gray-500"
                }`}>Natural groupings</span>
              </button>
            </div>
          </div>

          {/* Fence Category */}
          <div>
            <label className={`block text-sm font-medium mb-3 ${
              theme === "dark" ? "text-slate-300" : "text-gray-700"
            }`}>
              Fence Category
            </label>
            <div className="grid grid-cols-2 gap-3 max-h-64 overflow-y-auto">
              {(Object.keys(FENCE_CATEGORY_STYLES) as FenceCategory[]).map((category) => {
                const style = FENCE_CATEGORY_STYLES[category];
                const isSelected = fenceData.category === category;
                return (
                  <button
                    key={category}
                    type="button"
                    onClick={() => {
                      const categoryStyle = FENCE_CATEGORY_STYLES[category];
                      setFenceData(prev => ({ 
                        ...prev, 
                        category,
                        strokeColor: categoryStyle.strokeColor,
                        fillColor: categoryStyle.fillColor,
                        strokeWidth: categoryStyle.strokeWidth || 2,
                        fillOpacity: categoryStyle.fillOpacity || 0.85,
                        blendMode: categoryStyle.blendMode || 'normal',
                      }));
                    }}
                    className={`relative p-3 border-4 rounded-lg transition-all text-left ${
                      isSelected
                        ? 'border-orange-500 bg-gradient-to-br from-orange-500 to-orange-600 text-white shadow-2xl scale-105'
                        : theme === "dark"
                          ? 'border-slate-600 bg-slate-800 hover:border-slate-500'
                          : 'border-gray-300 bg-white hover:border-gray-400'
                    }`}
                  >
                    {isSelected && (
                      <div className="absolute top-2 right-2 text-xl font-bold">✓</div>
                    )}
                    <div className="flex items-center mb-2">
                      <span className="text-lg mr-2">{getCategoryIcon(category)}</span>
                      <span className={`font-bold capitalize text-base ${
                        isSelected ? 'text-white' : theme === "dark" ? "text-slate-200" : "text-gray-900"
                      }`}>{category}</span>
                    </div>
                    <div 
                      className="w-full h-3 rounded mb-2" 
                      style={{ 
                        backgroundColor: style.fillColor,
                        border: `1px solid ${style.strokeColor}`
                      }}
                    ></div>
                    <p className={`text-xs ${
                      isSelected ? 'text-orange-100 font-medium' : theme === "dark" ? "text-slate-400" : "text-gray-600"
                    }`}>
                      {getCategoryDescription(category)}
                    </p>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Fence Description */}
          <div>
            <label className={`block text-sm font-medium mb-2 ${
              theme === "dark" ? "text-slate-300" : "text-gray-700"
            }`}>
              Description (Optional)
            </label>
            <textarea
              value={fenceData.description}
              onChange={(e) => setFenceData(prev => ({ ...prev, description: e.target.value }))}
              className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none ${
                theme === "dark" 
                  ? "bg-slate-800 border-slate-600 text-slate-200 placeholder-slate-400" 
                  : "bg-white border-gray-300 text-gray-900 placeholder-gray-500"
              }`}
              rows={3}
              placeholder="Describe the purpose and scope of this fence grouping..."
            />
          </div>

          {/* Logo Upload Section */}
          <div>
            <label className={`block text-sm font-medium mb-3 ${
              theme === "dark" ? "text-slate-300" : "text-gray-700"
            }`}>
              Logo (PNG, JPG, SVG)
            </label>
            
            {/* Drag and Drop Zone */}
            <div
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              className={`relative border-2 border-dashed rounded-lg p-6 text-center transition-all ${
                dragActive
                  ? theme === "dark"
                    ? "border-blue-400 bg-blue-900/20"
                    : "border-blue-500 bg-blue-50"
                  : theme === "dark"
                    ? "border-slate-600 hover:border-slate-500"
                    : "border-gray-300 hover:border-gray-400"
              }`}
            >
              {logoPreview ? (
                <div className="space-y-3">
                  <img 
                    src={logoPreview} 
                    alt="Logo preview" 
                    className="mx-auto max-h-24 max-w-24 object-contain rounded"
                  />
                  <p className={`text-sm ${
                    theme === "dark" ? "text-slate-300" : "text-gray-600"
                  }`}>
                    {logoFile?.name || "Logo uploaded"}
                  </p>
                  <button
                    type="button"
                    onClick={() => {
                      setLogoFile(null);
                      setLogoPreview('');
                      setFenceData(prev => ({ ...prev, logoUrl: '' }));
                    }}
                    className={`text-sm px-3 py-1 rounded ${
                      theme === "dark"
                        ? "text-red-400 hover:bg-red-900/20"
                        : "text-red-600 hover:bg-red-50"
                    }`}
                  >
                    Remove
                  </button>
                </div>
              ) : (
                <div className="space-y-3">
                  <div className={`text-4xl ${
                    theme === "dark" ? "text-slate-400" : "text-gray-400"
                  }`}>
                    🖼️
                  </div>
                  <div>
                    <p className={`text-sm font-medium ${
                      theme === "dark" ? "text-slate-300" : "text-gray-600"
                    }`}>
                      Drag and drop a logo here, or
                    </p>
                    <label className="inline-block mt-1">
                      <input
                        type="file"
                        accept="image/*"
                        onChange={handleFileSelect}
                        className="hidden"
                      />
                      <span className={`cursor-pointer text-blue-500 hover:text-blue-600 text-sm font-medium ${
                        theme === "dark" ? "text-blue-400 hover:text-blue-300" : ""
                      }`}>
                        browse files
                      </span>
                    </label>
                  </div>
                  <p className={`text-xs ${
                    theme === "dark" ? "text-slate-400" : "text-gray-500"
                  }`}>
                    PNG, JPG, SVG up to 5MB
                  </p>
                </div>
              )}
            </div>

            {/* URL Input Alternative */}
            <div className="mt-3">
              <input
                type="url"
                value={fenceData.logoUrl}
                onChange={(e) => {
                  setFenceData(prev => ({ ...prev, logoUrl: e.target.value }));
                  setLogoPreview(e.target.value);
                }}
                className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm ${
                  theme === "dark" 
                    ? "bg-slate-800 border-slate-600 text-slate-200 placeholder-slate-400" 
                    : "bg-white border-gray-300 text-gray-900 placeholder-gray-500"
                }`}
                placeholder="Or paste image URL here..."
              />
            </div>
          </div>

          {/* Logo Settings */}
          <div className={`border-t pt-4 ${
            theme === "dark" ? "border-slate-600" : "border-gray-200"
          }`}>
            <h4 className={`font-medium mb-3 ${
              theme === "dark" ? "text-slate-300" : "text-gray-700"
            }`}>🎨 Logo Configuration</h4>
            
            
            {fenceData.logoUrl && (
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className={`block text-sm font-medium mb-2 ${
                      theme === "dark" ? "text-slate-300" : "text-gray-700"
                    }`}>
                      Watermark Opacity: {Math.round(fenceData.logoOpacity * 100)}%
                    </label>
                    <input
                      type="range"
                      min="0.03"
                      max="0.4"
                      step="0.01"
                      value={fenceData.logoOpacity}
                      onChange={(e) => setFenceData(prev => ({ ...prev, logoOpacity: parseFloat(e.target.value) }))}
                      className="w-full accent-blue-500"
                    />
                    <div className={`text-xs mt-1 ${
                      theme === "dark" ? "text-slate-400" : "text-gray-500"
                    }`}>
                      Lower values create subtle watermarks
                    </div>
                  </div>
                  
                  <div>
                    <label className={`block text-sm font-medium mb-2 ${
                      theme === "dark" ? "text-slate-300" : "text-gray-700"
                    }`}>
                      Watermark Size: {Math.round(fenceData.logoScale * 100)}%
                    </label>
                    <input
                      type="range"
                      min="0.4"
                      max="1.2"
                      step="0.05"
                      value={fenceData.logoScale}
                      onChange={(e) => setFenceData(prev => ({ ...prev, logoScale: parseFloat(e.target.value) }))}
                      className="w-full accent-blue-500"
                    />
                    <div className={`text-xs mt-1 ${
                      theme === "dark" ? "text-slate-400" : "text-gray-500"
                    }`}>
                      Giant watermarks work best
                    </div>
                  </div>
                </div>

                <div className={`p-3 rounded-lg border-l-4 ${
                  theme === "dark" 
                    ? "bg-blue-900/20 border-blue-400 text-blue-300" 
                    : "bg-blue-50 border-blue-500 text-blue-700"
                }`}>
                  <div className="text-sm font-medium">💡 Watermark Behavior</div>
                  <div className={`text-xs mt-1 ${
                    theme === "dark" ? "text-blue-200" : "text-blue-600"
                  }`}>
                    • Logo is always locked to center and scales with fence size
                    • Very faint opacity (8-15%) for subtle background effect
                    • Works perfectly with PNG and SVG formats
                    • Adapts blend mode automatically based on theme
                    • Stays behind all nodes and text for readability
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Info Block Settings */}
          <div className={`border-t pt-4 ${
            theme === "dark" ? "border-slate-600" : "border-gray-200"
          }`}>
            <h4 className={`font-medium mb-3 ${
              theme === "dark" ? "text-slate-300" : "text-gray-700"
            }`}>📋 Info Block (Optional)</h4>
            
            <div className="space-y-4">
              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Info Block Title
                </label>
                <input
                  type="text"
                  value={fenceData.infoTitle}
                  onChange={(e) => setFenceData(prev => ({ ...prev, infoTitle: e.target.value }))}
                  className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    theme === "dark" 
                      ? "bg-slate-800 border-slate-600 text-slate-200 placeholder-slate-400" 
                      : "bg-white border-gray-300 text-gray-900 placeholder-gray-500"
                  }`}
                  placeholder="e.g., 'Organization Leader', 'Primary Contact'"
                />
              </div>

              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Description
                </label>
                <input
                  type="text"
                  value={fenceData.infoDescription}
                  onChange={(e) => setFenceData(prev => ({ ...prev, infoDescription: e.target.value }))}
                  className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    theme === "dark" 
                      ? "bg-slate-800 border-slate-600 text-slate-200 placeholder-slate-400" 
                      : "bg-white border-gray-300 text-gray-900 placeholder-gray-500"
                  }`}
                  placeholder="Brief description or role"
                />
              </div>

              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Photo
                </label>
                
                {/* Drag and Drop Zone for Photo */}
                <div
                  onDragEnter={handlePhotoDrag}
                  onDragLeave={handlePhotoDrag}
                  onDragOver={handlePhotoDrag}
                  onDrop={handlePhotoDrop}
                  className={`relative border-2 border-dashed rounded-lg p-4 text-center transition-all ${
                    photoDragActive
                      ? theme === "dark"
                        ? "border-blue-400 bg-blue-900/20"
                        : "border-blue-500 bg-blue-50"
                      : theme === "dark"
                        ? "border-slate-600 hover:border-slate-500"
                        : "border-gray-300 hover:border-gray-400"
                  }`}
                >
                  {photoPreview ? (
                    <div className="space-y-2">
                      <img 
                        src={photoPreview} 
                        alt="Photo preview" 
                        className="mx-auto max-h-24 max-w-24 object-cover rounded-lg border-2 border-slate-400"
                      />
                      <p className={`text-xs ${
                        theme === "dark" ? "text-slate-300" : "text-gray-600"
                      }`}>
                        {photoFile?.name || "Photo uploaded"}
                      </p>
                      <button
                        type="button"
                        onClick={() => {
                          setPhotoFile(null);
                          setPhotoPreview('');
                          setFenceData(prev => ({ ...prev, infoPhoto: '' }));
                        }}
                        className={`text-xs px-2 py-1 rounded ${
                          theme === "dark"
                            ? "text-red-400 hover:bg-red-900/20"
                            : "text-red-600 hover:bg-red-50"
                        }`}
                      >
                        Remove
                      </button>
                    </div>
                  ) : (
                    <div className="space-y-2">
                      <div className={`text-2xl ${
                        theme === "dark" ? "text-slate-400" : "text-gray-400"
                      }`}>
                        📷
                      </div>
                      <div>
                        <p className={`text-xs font-medium ${
                          theme === "dark" ? "text-slate-300" : "text-gray-600"
                        }`}>
                          Drag and drop a photo here, or
                        </p>
                        <label className="inline-block mt-1">
                          <input
                            type="file"
                            accept="image/*"
                            onChange={handlePhotoFileSelect}
                            className="hidden"
                          />
                          <span className={`cursor-pointer text-blue-500 hover:text-blue-600 text-xs font-medium ${
                            theme === "dark" ? "text-blue-400 hover:text-blue-300" : ""
                          }`}>
                            browse files
                          </span>
                        </label>
                      </div>
                    </div>
                  )}
                </div>

                {/* URL Input Alternative */}
                <div className="mt-2">
                  <input
                    type="url"
                    value={fenceData.infoPhoto}
                    onChange={(e) => {
                      setFenceData(prev => ({ ...prev, infoPhoto: e.target.value }));
                      setPhotoPreview(e.target.value);
                    }}
                    className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-xs ${
                      theme === "dark" 
                        ? "bg-slate-800 border-slate-600 text-slate-200 placeholder-slate-400" 
                        : "bg-white border-gray-300 text-gray-900 placeholder-gray-500"
                    }`}
                    placeholder="Or paste image URL here..."
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Advanced Styling */}
          <div className={`border-t pt-4 ${
            theme === "dark" ? "border-slate-600" : "border-gray-200"
          }`}>
            <h4 className={`font-medium mb-3 ${
              theme === "dark" ? "text-slate-300" : "text-gray-700"
            }`}>🎨 Advanced Styling</h4>
            
            <div className="space-y-4">
              {/* Stroke Color */}
              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Stroke Color
                </label>
                <div className="flex items-center space-x-2">
                  <input
                    type="color"
                    value={fenceData.strokeColor}
                    onChange={(e) => setFenceData(prev => ({ ...prev, strokeColor: e.target.value }))}
                    className="h-10 w-16 rounded cursor-pointer"
                  />
                  <input
                    type="text"
                    value={fenceData.strokeColor}
                    onChange={(e) => setFenceData(prev => ({ ...prev, strokeColor: e.target.value }))}
                    className={`flex-1 px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm ${
                      theme === "dark" 
                        ? "bg-slate-800 border-slate-600 text-slate-200" 
                        : "bg-white border-gray-300 text-gray-900"
                    }`}
                    placeholder="#3b82f6"
                  />
                </div>
              </div>

              {/* Fill Color */}
              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Fill Color
                </label>
                <div className="flex items-center space-x-2">
                  <input
                    type="color"
                    value={fenceData.fillColor}
                    onChange={(e) => setFenceData(prev => ({ ...prev, fillColor: e.target.value }))}
                    className="h-10 w-16 rounded cursor-pointer"
                  />
                  <input
                    type="text"
                    value={fenceData.fillColor}
                    onChange={(e) => setFenceData(prev => ({ ...prev, fillColor: e.target.value }))}
                    className={`flex-1 px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-sm ${
                      theme === "dark" 
                        ? "bg-slate-800 border-slate-600 text-slate-200" 
                        : "bg-white border-gray-300 text-gray-900"
                    }`}
                    placeholder="#dbeafe"
                  />
                </div>
              </div>

              {/* Stroke Width */}
              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Stroke Width: {fenceData.strokeWidth}px
                </label>
                <input
                  type="range"
                  min="1"
                  max="5"
                  step="0.5"
                  value={fenceData.strokeWidth}
                  onChange={(e) => setFenceData(prev => ({ ...prev, strokeWidth: parseFloat(e.target.value) }))}
                  className="w-full"
                />
              </div>

              {/* Fill Opacity */}
              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Fill Opacity: {(fenceData.fillOpacity * 100).toFixed(0)}%
                </label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={fenceData.fillOpacity}
                  onChange={(e) => setFenceData(prev => ({ ...prev, fillOpacity: parseFloat(e.target.value) }))}
                  className="w-full"
                />
              </div>

              {/* Blend Mode */}
              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Blend Mode
                </label>
                <select
                  value={fenceData.blendMode}
                  onChange={(e) => setFenceData(prev => ({ ...prev, blendMode: e.target.value as any }))}
                  className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    theme === "dark" 
                      ? "bg-slate-800 border-slate-600 text-slate-200" 
                      : "bg-white border-gray-300 text-gray-900"
                  }`}
                >
                  <option value="normal">Normal</option>
                  <option value="multiply">Multiply</option>
                  <option value="screen">Screen</option>
                  <option value="overlay">Overlay</option>
                  <option value="darken">Darken</option>
                  <option value="lighten">Lighten</option>
                  <option value="color-dodge">Color Dodge</option>
                  <option value="color-burn">Color Burn</option>
                </select>
              </div>

              {/* Animation */}
              <div>
                <label className={`block text-sm font-medium mb-2 ${
                  theme === "dark" ? "text-slate-300" : "text-gray-700"
                }`}>
                  Animation FX
                </label>
                <select
                  value={fenceData.animation}
                  onChange={(e) => setFenceData(prev => ({ ...prev, animation: e.target.value as any }))}
                  className={`w-full px-3 py-2 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent ${
                    theme === "dark" 
                      ? "bg-slate-800 border-slate-600 text-slate-200" 
                      : "bg-white border-gray-300 text-gray-900"
                  }`}
                >
                  <option value="none">None</option>
                  <option value="pulse">Pulse</option>
                  <option value="glow">Glow</option>
                </select>
              </div>
            </div>
          </div>

          {/* Preview */}
          <div className={`rounded-lg p-4 ${
            theme === "dark" ? "bg-slate-800" : "bg-gray-50"
          }`}>
            <h4 className={`font-medium mb-3 ${
              theme === "dark" ? "text-slate-300" : "text-gray-700"
            }`}>Preview</h4>
            <div className="flex items-center space-x-4">
              <div className="flex-shrink-0">
                <svg width="60" height="40" viewBox="0 0 60 40">
                  {fenceData.shape === 'rectangle' ? (
                    <rect
                      x="5"
                      y="5"
                      width="50"
                      height="30"
                      fill={fenceData.fillColor}
                      stroke={fenceData.strokeColor}
                      strokeWidth={fenceData.strokeWidth}
                      fillOpacity={fenceData.fillOpacity}
                    />
                  ) : (
                    <circle
                      cx="30"
                      cy="20"
                      r="15"
                      fill={fenceData.fillColor}
                      stroke={fenceData.strokeColor}
                      strokeWidth={fenceData.strokeWidth}
                      fillOpacity={fenceData.fillOpacity}
                    />
                  )}
                </svg>
              </div>
              <div className="flex-1">
                <p className={`font-medium ${
                  theme === "dark" ? "text-slate-200" : "text-gray-900"
                }`}>
                  {fenceData.title || 'Untitled Fence'}
                </p>
                <p className={`text-sm capitalize ${
                  theme === "dark" ? "text-slate-400" : "text-gray-600"
                }`}>
                  {getCategoryIcon(fenceData.category)} {fenceData.category} • {fenceData.shape}
                </p>
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className={`flex justify-end space-x-3 pt-4 border-t ${
            theme === "dark" ? "border-slate-600" : "border-gray-200"
          }`}>
            <button
              type="button"
              onClick={onClose}
              className={`px-4 py-2 rounded-md transition-colors ${
                theme === "dark" 
                  ? "text-slate-300 bg-slate-700 hover:bg-slate-600" 
                  : "text-gray-700 bg-gray-100 hover:bg-gray-200"
              }`}
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors font-medium"
            >
              {editingFence ? '✅ Apply Changes' : '✨ Create Fence'}
            </button>
          </div>
          </form>
        </div>
      </div>
    </>
  );
};

export default FenceCreationPanel;