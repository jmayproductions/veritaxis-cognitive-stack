import React, { useState } from 'react';
import PortraitPhotoCropper from './PortraitPhotoCropper';
import { useUnifiedFileManager } from '../hooks/useUnifiedFileManager';

interface PortraitPhotoBoxProps {
  portrait: string | null;
  onPortraitUpdate: (portrait: string) => void;
  onRemovePortrait: () => void;
  nodeId?: string; // Add nodeId for file tracking
}

const PortraitPhotoBox: React.FC<PortraitPhotoBoxProps> = ({ 
  portrait, 
  onPortraitUpdate, 
  onRemovePortrait,
  nodeId 
}) => {
  const [showCropper, setShowCropper] = useState(false);
  const [tempImage, setTempImage] = useState<string | null>(null);
  const fileManager = useUnifiedFileManager();

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && file.type.startsWith('image/')) {
      const reader = new FileReader();
      reader.onload = (event) => {
        const result = event.target?.result as string;
        setTempImage(result);
        setShowCropper(true);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleCropSave = async (croppedImage: string) => {
    // Save to unified file manager if nodeId is provided
    if (nodeId) {
      try {
        // Convert base64 to blob for file upload
        const response = await fetch(croppedImage);
        const blob = await response.blob();
        const file = new File([blob], `portrait-${nodeId}.png`, { type: 'image/png' });
        
        const fileMetadata = await fileManager.uploadFile(file, nodeId);
        console.log(`📸 Portrait saved for node ${nodeId}:`, fileMetadata.id);
      } catch (error) {
        console.error('Failed to save portrait to unified file manager:', error);
      }
    }
    
    onPortraitUpdate(croppedImage);
    setShowCropper(false);
    setTempImage(null);
  };

  const handleCropCancel = () => {
    setShowCropper(false);
    setTempImage(null);
  };

  return (
    <div className="mb-6">
      <label className="block text-sm font-medium text-slate-300 mb-3">
        Portrait Photo
      </label>
      
      <div className="space-y-4">
        {/* Portrait Display Box */}
        <div className="relative flex justify-center">
          <div className="w-96 h-[30rem] bg-slate-700 border-2 border-slate-600 rounded-lg overflow-hidden flex items-center justify-center">
            {portrait ? (
              <>
                <img
                  src={portrait}
                  alt="Portrait"
                  className="w-full h-full object-cover"
                />
                <button
                  onClick={onRemovePortrait}
                  className="absolute top-2 right-2 w-8 h-8 bg-red-500 text-white rounded-full text-sm hover:bg-red-600 flex items-center justify-center"
                  title="Remove portrait"
                >
                  ×
                </button>
              </>
            ) : (
              <div className="text-center text-slate-500">
                <div className="text-6xl mb-4">🧑</div>
                <div className="text-lg">No Portrait</div>
              </div>
            )}
          </div>
        </div>
        
        <div className="text-sm text-slate-500 text-center">
          Portrait (4:5) - 384×480px
        </div>
        
        {/* Upload Controls */}
        <div className="space-y-3">
          <div className="flex justify-center">
            <div>
              <input
                type="file"
                accept="image/*"
                onChange={handleFileSelect}
                className="hidden"
                id="portrait-upload"
              />
              <label
                htmlFor="portrait-upload"
                className="inline-flex items-center px-6 py-3 bg-amber-500 text-white rounded-md hover:bg-amber-600 cursor-pointer transition-colors text-lg"
              >
                <span className="mr-2">📸</span>
                {portrait ? 'Replace Portrait' : 'Add Portrait'}
              </label>
            </div>
          </div>
          
          <div className="text-sm text-slate-400 text-center max-w-md mx-auto">
            <p>• Upload a photo to create a portrait</p>
            <p>• You'll be able to crop and position the face</p>
            <p>• Ideal for person identification in OSINT</p>
          </div>
          
          {portrait && (
            <div className="text-center">
              <button
                onClick={() => {
                  setTempImage(portrait);
                  setShowCropper(true);
                }}
                className="text-sm text-amber-400 hover:text-amber-300 underline"
              >
                Re-crop Portrait
              </button>
            </div>
          )}
        </div>
      </div>
      
      {showCropper && tempImage && (
        <PortraitPhotoCropper
          image={tempImage}
          onSave={handleCropSave}
          onCancel={handleCropCancel}
        />
      )}
    </div>
  );
};

export default PortraitPhotoBox;