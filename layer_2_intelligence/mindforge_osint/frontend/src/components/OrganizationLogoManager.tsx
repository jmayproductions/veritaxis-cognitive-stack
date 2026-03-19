import React, { useState, useRef } from 'react';
import { useUnifiedFileManager } from '../hooks/useUnifiedFileManager';
import { OrganizationLogo, LogoType } from '../types/media';

interface OrganizationLogoManagerProps {
  logo: OrganizationLogo | null;
  onLogoUpdate: (logo: OrganizationLogo) => void;
  onLogoRemove: () => void;
  nodeId?: string;
}

const OrganizationLogoManager: React.FC<OrganizationLogoManagerProps> = ({
  logo,
  onLogoUpdate,
  onLogoRemove,
  nodeId
}) => {
  const [logoType, setLogoType] = useState<LogoType>('square');
  const [isUploading, setIsUploading] = useState(false);
  const squareInputRef = useRef<HTMLInputElement>(null);
  const bannerInputRef = useRef<HTMLInputElement>(null);
  const fileManager = useUnifiedFileManager();

  const handleLogoUpload = async (file: File, type: LogoType) => {
    if (!file.type.startsWith('image/')) {
      alert('Please select an image file');
      return;
    }

    setIsUploading(true);

    try {
      // Upload to unified file manager
      const fileMetadata = await fileManager.uploadFile(file, nodeId);
      
      // Create image to get dimensions
      const img = new Image();
      img.onload = () => {
        const newLogo: OrganizationLogo = {
          id: fileMetadata.id,
          type,
          data: fileMetadata.base64Data || '',
          fileName: file.name,
          uploadedAt: fileMetadata.uploadedAt,
          metadata: {
            width: img.width,
            height: img.height,
            size: file.size
          }
        };

        onLogoUpdate(newLogo);
        setIsUploading(false);
      };
      
      img.onerror = () => {
        console.error('Failed to load image for dimensions');
        setIsUploading(false);
      };
      
      img.src = fileMetadata.base64Data || '';
      
    } catch (error) {
      console.error('Failed to upload logo:', error);
      
      // Fallback to direct base64 conversion
      const reader = new FileReader();
      reader.onload = (event) => {
        const result = event.target?.result as string;
        
        const img = new Image();
        img.onload = () => {
          const newLogo: OrganizationLogo = {
            id: `logo-${Date.now()}`,
            type,
            data: result,
            fileName: file.name,
            uploadedAt: new Date().toISOString(),
            metadata: {
              width: img.width,
              height: img.height,
              size: file.size
            }
          };

          onLogoUpdate(newLogo);
          setIsUploading(false);
        };
        
        img.src = result;
      };
      
      reader.readAsDataURL(file);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>, type: LogoType) => {
    const file = e.target.files?.[0];
    if (file) {
      handleLogoUpload(file, type);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const getAspectRatioText = (logo: OrganizationLogo) => {
    if (!logo.metadata) return '';
    const { width, height } = logo.metadata;
    const ratio = width / height;
    
    if (Math.abs(ratio - 1) < 0.1) return '1:1 (Square)';
    if (ratio > 1.5) return `${(ratio).toFixed(1)}:1 (Banner)`;
    return `${width}×${height}`;
  };

  return (
    <div className="mb-6">
      <label className="block text-sm font-medium text-slate-300 mb-3">
        Organization Logo
      </label>

      {/* Current Logo Display */}
      {logo && (
        <div className="mb-4 bg-slate-800 rounded-lg p-4">
          <div className="flex items-start space-x-4">
            {/* Logo Preview */}
            <div className="flex-shrink-0">
              <div className={`relative ${
                logo.type === 'square' 
                  ? 'w-20 h-20' 
                  : 'w-32 h-16'
              } bg-white rounded border border-slate-600 overflow-hidden`}>
                <img
                  src={logo.data}
                  alt="Organization logo"
                  className="w-full h-full object-contain"
                />
              </div>
              <div className="text-xs text-slate-400 mt-1 text-center">
                {logo.type === 'square' ? '1:1 Square' : 'Banner'}
              </div>
            </div>

            {/* Logo Info */}
            <div className="flex-1 min-w-0">
              <div className="text-sm text-slate-200 font-medium truncate">
                {logo.fileName}
              </div>
              <div className="text-xs text-slate-400 space-y-1 mt-1">
                <div>Type: {logo.type.charAt(0).toUpperCase() + logo.type.slice(1)}</div>
                {logo.metadata && (
                  <>
                    <div>Size: {formatFileSize(logo.metadata.size)}</div>
                    <div>Ratio: {getAspectRatioText(logo)}</div>
                  </>
                )}
                <div>Uploaded: {new Date(logo.uploadedAt).toLocaleDateString()}</div>
              </div>
            </div>

            {/* Remove Button */}
            <button
              onClick={onLogoRemove}
              className="flex-shrink-0 w-8 h-8 bg-red-500 text-white rounded-full text-sm hover:bg-red-600 flex items-center justify-center"
              title="Remove logo"
            >
              ×
            </button>
          </div>
        </div>
      )}

      {/* Upload Options */}
      <div className="space-y-4">
        {/* Logo Type Selection */}
        <div className="grid grid-cols-2 gap-3">
          <button
            onClick={() => {
              setLogoType('square');
              squareInputRef.current?.click();
            }}
            disabled={isUploading}
            className={`p-4 border-2 border-dashed rounded-lg transition-colors ${
              isUploading 
                ? 'border-slate-600 text-slate-500 cursor-not-allowed'
                : 'border-slate-600 text-slate-300 hover:border-slate-500 hover:text-slate-200'
            }`}
          >
            <div className="flex flex-col items-center space-y-2">
              <div className="w-8 h-8 border border-current"></div>
              <div className="text-sm font-medium">Square Logo</div>
              <div className="text-xs text-slate-400">1:1 Ratio</div>
              <div className="text-xs text-slate-500">Best for: Icons, badges</div>
            </div>
          </button>

          <button
            onClick={() => {
              setLogoType('banner');
              bannerInputRef.current?.click();
            }}
            disabled={isUploading}
            className={`p-4 border-2 border-dashed rounded-lg transition-colors ${
              isUploading 
                ? 'border-slate-600 text-slate-500 cursor-not-allowed'
                : 'border-slate-600 text-slate-300 hover:border-slate-500 hover:text-slate-200'
            }`}
          >
            <div className="flex flex-col items-center space-y-2">
              <div className="w-12 h-6 border border-current"></div>
              <div className="text-sm font-medium">Banner Logo</div>
              <div className="text-xs text-slate-400">Wide Format</div>
              <div className="text-xs text-slate-500">Best for: Company names</div>
            </div>
          </button>
        </div>

        {/* Hidden File Inputs */}
        <input
          ref={squareInputRef}
          type="file"
          accept="image/*"
          onChange={(e) => handleFileSelect(e, 'square')}
          className="hidden"
        />
        
        <input
          ref={bannerInputRef}
          type="file"
          accept="image/*"
          onChange={(e) => handleFileSelect(e, 'banner')}
          className="hidden"
        />

        {/* Upload Status */}
        {isUploading && (
          <div className="flex items-center justify-center p-4 bg-slate-800 rounded-lg">
            <div className="flex items-center space-x-3">
              <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-amber-500"></div>
              <span className="text-slate-300">Uploading logo...</span>
            </div>
          </div>
        )}

        {/* Usage Guidelines */}
        <div className="bg-slate-800 rounded-lg p-3">
          <h4 className="text-sm font-medium text-slate-200 mb-2">📋 Logo Guidelines</h4>
          <ul className="text-xs text-slate-400 space-y-1">
            <li>• <strong>Square:</strong> Company logos, icons, badges (1:1 ratio)</li>
            <li>• <strong>Banner:</strong> Wide company logos, text-based logos</li>
            <li>• <strong>Formats:</strong> PNG, JPG, GIF, SVG supported</li>
            <li>• <strong>Size:</strong> Recommended 200x200px (square) or 400x200px (banner)</li>
            <li>• <strong>Background:</strong> Transparent PNG works best</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

export default OrganizationLogoManager;