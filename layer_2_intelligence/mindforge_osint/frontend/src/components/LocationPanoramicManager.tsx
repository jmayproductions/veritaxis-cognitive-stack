import React, { useState, useRef } from 'react';
import { useUnifiedFileManager } from '../hooks/useUnifiedFileManager';
import { PanoramicPhoto } from '../types/media';

interface LocationPanoramicManagerProps {
  panoramicPhoto: PanoramicPhoto | null;
  onPhotoUpdate: (photo: PanoramicPhoto) => void;
  onPhotoRemove: () => void;
  nodeId?: string;
}

const LocationPanoramicManager: React.FC<LocationPanoramicManagerProps> = ({
  panoramicPhoto,
  onPhotoUpdate,
  onPhotoRemove,
  nodeId
}) => {
  const [isUploading, setIsUploading] = useState(false);
  const [showDetails, setShowDetails] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const fileManager = useUnifiedFileManager();

  const handlePhotoUpload = async (file: File) => {
    if (!file.type.startsWith('image/')) {
      alert('Please select an image file');
      return;
    }

    setIsUploading(true);

    try {
      // Upload to unified file manager
      const fileMetadata = await fileManager.uploadFile(file, nodeId);
      
      // Create image to get dimensions and validate aspect ratio
      const img = new Image();
      img.onload = () => {
        const aspectRatio = img.width / img.height;
        
        // Warn if not panoramic (16:9 or wider)
        if (aspectRatio < 1.5) {
          const proceed = confirm(
            `This image has an aspect ratio of ${aspectRatio.toFixed(2)}:1. ` +
            'Panoramic photos typically have wider ratios (16:9 or 21:9). Continue anyway?'
          );
          
          if (!proceed) {
            setIsUploading(false);
            return;
          }
        }

        // Extract GPS coordinates if available (would need EXIF library in real implementation)
        // For now, we'll just create the photo object
        const newPhoto: PanoramicPhoto = {
          id: fileMetadata.id,
          data: fileMetadata.base64Data || '',
          fileName: file.name,
          uploadedAt: fileMetadata.uploadedAt,
          metadata: {
            width: img.width,
            height: img.height,
            size: file.size,
            aspectRatio
          },
          tags: ['panoramic', 'location']
        };

        onPhotoUpdate(newPhoto);
        setIsUploading(false);
      };
      
      img.onerror = () => {
        console.error('Failed to load image for analysis');
        setIsUploading(false);
      };
      
      img.src = fileMetadata.base64Data || '';
      
    } catch (error) {
      console.error('Failed to upload panoramic photo:', error);
      
      // Fallback to direct base64 conversion
      const reader = new FileReader();
      reader.onload = (event) => {
        const result = event.target?.result as string;
        
        const img = new Image();
        img.onload = () => {
          const aspectRatio = img.width / img.height;
          
          const newPhoto: PanoramicPhoto = {
            id: `panoramic-${Date.now()}`,
            data: result,
            fileName: file.name,
            uploadedAt: new Date().toISOString(),
            metadata: {
              width: img.width,
              height: img.height,
              size: file.size,
              aspectRatio
            },
            tags: ['panoramic', 'location']
          };

          onPhotoUpdate(newPhoto);
          setIsUploading(false);
        };
        
        img.src = result;
      };
      
      reader.readAsDataURL(file);
    }
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      handlePhotoUpload(file);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const getAspectRatioCategory = (ratio: number) => {
    if (ratio >= 2.3) return '21:9 (Ultra-wide)';
    if (ratio >= 1.7) return '16:9 (Panoramic)';
    if (ratio >= 1.4) return '3:2 (Wide)';
    if (ratio >= 1.2) return '4:3 (Standard)';
    return '1:1 (Square)';
  };

  return (
    <div className="mb-6">
      <label className="block text-sm font-medium text-slate-300 mb-3">
        Panoramic Photo (16:9)
      </label>

      {/* Current Photo Display */}
      {panoramicPhoto && (
        <div className="mb-4 bg-slate-800 rounded-lg overflow-hidden">
          {/* Photo Display */}
          <div className="aspect-video bg-slate-700 relative group">
            <img
              src={panoramicPhoto.data}
              alt="Location panoramic"
              className="w-full h-full object-cover"
            />
            
            {/* Overlay Controls */}
            <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-30 transition-all duration-200 flex items-center justify-center">
              <div className="opacity-0 group-hover:opacity-100 transition-opacity duration-200 flex space-x-2">
                <button
                  onClick={() => setShowDetails(!showDetails)}
                  className="px-3 py-2 bg-black bg-opacity-70 text-white rounded text-sm hover:bg-opacity-90"
                >
                  ℹ️ Details
                </button>
                <button
                  onClick={onPhotoRemove}
                  className="px-3 py-2 bg-red-500 bg-opacity-70 text-white rounded text-sm hover:bg-opacity-90"
                >
                  🗑️ Remove
                </button>
              </div>
            </div>

            {/* Aspect Ratio Badge */}
            <div className="absolute top-2 right-2 bg-black bg-opacity-70 text-white px-2 py-1 rounded text-xs">
              {panoramicPhoto.metadata?.aspectRatio.toFixed(1)}:1
            </div>
          </div>

          {/* Photo Details */}
          {showDetails && (
            <div className="p-4 border-t border-slate-700">
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <h4 className="font-medium text-slate-200 mb-2">File Information</h4>
                  <div className="space-y-1 text-slate-400">
                    <div>Name: {panoramicPhoto.fileName}</div>
                    {panoramicPhoto.metadata && (
                      <>
                        <div>Size: {formatFileSize(panoramicPhoto.metadata.size)}</div>
                        <div>Dimensions: {panoramicPhoto.metadata.width}×{panoramicPhoto.metadata.height}</div>
                        <div>Ratio: {getAspectRatioCategory(panoramicPhoto.metadata.aspectRatio)}</div>
                      </>
                    )}
                    <div>Uploaded: {new Date(panoramicPhoto.uploadedAt).toLocaleDateString()}</div>
                  </div>
                </div>
                
                <div>
                  <h4 className="font-medium text-slate-200 mb-2">Location Data</h4>
                  <div className="space-y-1 text-slate-400">
                    {panoramicPhoto.gpsCoordinates ? (
                      <>
                        <div>Lat: {panoramicPhoto.gpsCoordinates.latitude.toFixed(6)}</div>
                        <div>Lng: {panoramicPhoto.gpsCoordinates.longitude.toFixed(6)}</div>
                      </>
                    ) : (
                      <div>No GPS coordinates</div>
                    )}
                    <div>Tags: {panoramicPhoto.tags.join(', ')}</div>
                  </div>
                </div>
              </div>

              {panoramicPhoto.description && (
                <div className="mt-3 pt-3 border-t border-slate-700">
                  <h4 className="font-medium text-slate-200 mb-1">Description</h4>
                  <p className="text-slate-400 text-sm">{panoramicPhoto.description}</p>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Upload Section */}
      <div className="space-y-4">
        {/* Upload Button */}
        <button
          onClick={() => fileInputRef.current?.click()}
          disabled={isUploading}
          className={`w-full p-6 border-2 border-dashed rounded-lg transition-colors ${
            isUploading 
              ? 'border-slate-600 text-slate-500 cursor-not-allowed'
              : 'border-slate-600 text-slate-300 hover:border-slate-500 hover:text-slate-200'
          }`}
        >
          <div className="flex flex-col items-center space-y-3">
            <div className="text-3xl">🏞️</div>
            <div className="text-lg font-medium">
              {panoramicPhoto ? 'Replace Panoramic Photo' : 'Add Panoramic Photo'}
            </div>
            <div className="text-sm text-slate-400 text-center max-w-md">
              Upload a wide-angle photo showing the complete location view. 
              Best with 16:9 or 21:9 aspect ratios.
            </div>
            {isUploading && (
              <div className="flex items-center space-x-2 text-amber-500">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-current"></div>
                <span>Uploading...</span>
              </div>
            )}
          </div>
        </button>

        {/* Hidden File Input */}
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          onChange={handleFileSelect}
          className="hidden"
        />

        {/* Guidelines */}
        <div className="bg-slate-800 rounded-lg p-3">
          <h4 className="text-sm font-medium text-slate-200 mb-2">📐 Panoramic Photo Guidelines</h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs text-slate-400">
            <div>
              <div className="font-medium text-slate-300 mb-1">Best Aspect Ratios:</div>
              <ul className="space-y-1">
                <li>• <strong>21:9</strong> - Ultra-wide panoramic</li>
                <li>• <strong>16:9</strong> - Standard panoramic</li>
                <li>• <strong>3:2</strong> - Wide landscape</li>
              </ul>
            </div>
            <div>
              <div className="font-medium text-slate-300 mb-1">Best Practices:</div>
              <ul className="space-y-1">
                <li>• Capture complete location view</li>
                <li>• Include surrounding context</li>
                <li>• High resolution preferred</li>
                <li>• GPS data preserved if available</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LocationPanoramicManager;