import React, { useState, useRef } from 'react';
import { FenceTitleEntity } from '../types/fences';
import { useUnifiedFileManager } from '../hooks/useUnifiedFileManager';

interface TitleEntityEditorProps {
  titleEntity: FenceTitleEntity | null;
  fenceId: string;
  onUpdate: (titleEntity: FenceTitleEntity) => void;
  onRemove: () => void;
  isOpen: boolean;
  onClose: () => void;
}

const TitleEntityEditor: React.FC<TitleEntityEditorProps> = ({
  titleEntity,
  fenceId,
  onUpdate,
  onRemove,
  isOpen,
  onClose
}) => {
  const [formData, setFormData] = useState({
    title: titleEntity?.title || '',
    photo: titleEntity?.photo || '',
    backgroundColor: titleEntity?.style?.backgroundColor || '#ffffff',
    textColor: titleEntity?.style?.textColor || '#374151',
    fontSize: titleEntity?.style?.fontSize || 12,
    opacity: titleEntity?.style?.opacity || 0.9
  });

  const fileInputRef = useRef<HTMLInputElement>(null);
  const fileManager = useUnifiedFileManager();

  const handlePhotoUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file && file.type.startsWith('image/')) {
      try {
        // Upload to unified file manager
        const fileMetadata = await fileManager.uploadFile(file, `fence-${fenceId}`);
        
        // Set the base64 data as photo
        setFormData(prev => ({ ...prev, photo: fileMetadata.base64Data || '' }));
        
        console.log(`📸 Fence title photo uploaded:`, fileMetadata.id);
      } catch (error) {
        console.error('Failed to upload fence title photo:', error);
        
        // Fallback to direct base64 conversion
        const reader = new FileReader();
        reader.onload = (event) => {
          const result = event.target?.result as string;
          setFormData(prev => ({ ...prev, photo: result }));
        };
        reader.readAsDataURL(file);
      }
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!formData.title.trim()) {
      alert('Please enter a title');
      return;
    }

    const newTitleEntity: FenceTitleEntity = {
      id: titleEntity?.id || `title-${Date.now()}`,
      title: formData.title.trim(),
      photo: formData.photo || undefined,
      position: titleEntity?.position || { x: 0, y: 0 },
      style: {
        backgroundColor: formData.backgroundColor,
        textColor: formData.textColor,
        fontSize: formData.fontSize,
        opacity: formData.opacity
      }
    };

    onUpdate(newTitleEntity);
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl max-w-md w-full mx-4">
        <div className="border-b border-gray-200 px-6 py-4">
          <div className="flex items-center justify-between">
            <h3 className="text-lg font-semibold text-gray-900">
              {titleEntity ? 'Edit' : 'Add'} Fence Title
            </h3>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 text-xl"
            >
              ×
            </button>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          {/* Title */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Title *
            </label>
            <input
              type="text"
              value={formData.title}
              onChange={(e) => setFormData(prev => ({ ...prev, title: e.target.value }))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="e.g., 'Inner Circle', 'High Command'"
              autoFocus
            />
          </div>

          {/* Photo Upload */}
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Photo (Optional)
            </label>
            
            {formData.photo && (
              <div className="mb-3 flex items-center space-x-3">
                <img
                  src={formData.photo}
                  alt="Title entity"
                  className="w-12 h-12 object-cover rounded border"
                />
                <button
                  type="button"
                  onClick={() => setFormData(prev => ({ ...prev, photo: '' }))}
                  className="text-red-600 text-sm hover:text-red-800"
                >
                  Remove Photo
                </button>
              </div>
            )}
            
            <input
              type="file"
              ref={fileInputRef}
              onChange={handlePhotoUpload}
              accept="image/*"
              className="hidden"
            />
            
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              className="w-full px-4 py-3 border-2 border-dashed border-gray-300 rounded-lg text-gray-600 hover:border-gray-400 hover:text-gray-700 transition-colors"
            >
              <span className="block text-sm">
                📸 {formData.photo ? 'Change Photo' : 'Add Photo'}
              </span>
              <span className="block text-xs text-gray-500 mt-1">
                Logo, icon, or identification image
              </span>
            </button>
          </div>

          {/* Style Options */}
          <div className="grid grid-cols-2 gap-4">
            {/* Background Color */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Background
              </label>
              <div className="flex items-center space-x-2">
                <input
                  type="color"
                  value={formData.backgroundColor}
                  onChange={(e) => setFormData(prev => ({ ...prev, backgroundColor: e.target.value }))}
                  className="w-8 h-8 border border-gray-300 rounded cursor-pointer"
                />
                <input
                  type="text"
                  value={formData.backgroundColor}
                  onChange={(e) => setFormData(prev => ({ ...prev, backgroundColor: e.target.value }))}
                  className="flex-1 px-2 py-1 text-xs border border-gray-300 rounded"
                />
              </div>
            </div>

            {/* Text Color */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Text Color
              </label>
              <div className="flex items-center space-x-2">
                <input
                  type="color"
                  value={formData.textColor}
                  onChange={(e) => setFormData(prev => ({ ...prev, textColor: e.target.value }))}
                  className="w-8 h-8 border border-gray-300 rounded cursor-pointer"
                />
                <input
                  type="text"
                  value={formData.textColor}
                  onChange={(e) => setFormData(prev => ({ ...prev, textColor: e.target.value }))}
                  className="flex-1 px-2 py-1 text-xs border border-gray-300 rounded"
                />
              </div>
            </div>

            {/* Font Size */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Font Size
              </label>
              <input
                type="range"
                min="8"
                max="20"
                value={formData.fontSize}
                onChange={(e) => setFormData(prev => ({ ...prev, fontSize: parseInt(e.target.value) }))}
                className="w-full"
              />
              <div className="text-xs text-gray-500 text-center mt-1">
                {formData.fontSize}px
              </div>
            </div>

            {/* Opacity */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Opacity
              </label>
              <input
                type="range"
                min="0.1"
                max="1"
                step="0.1"
                value={formData.opacity}
                onChange={(e) => setFormData(prev => ({ ...prev, opacity: parseFloat(e.target.value) }))}
                className="w-full"
              />
              <div className="text-xs text-gray-500 text-center mt-1">
                {Math.round(formData.opacity * 100)}%
              </div>
            </div>
          </div>

          {/* Preview */}
          <div className="bg-gray-50 rounded-lg p-4">
            <h4 className="text-sm font-medium text-gray-700 mb-2">Preview</h4>
            <div className="flex justify-center">
              <div 
                className="flex items-center px-4 py-2 rounded-lg shadow-sm"
                style={{
                  backgroundColor: formData.backgroundColor,
                  opacity: formData.opacity
                }}
              >
                {formData.photo && (
                  <img
                    src={formData.photo}
                    alt="Preview"
                    className="w-6 h-6 object-cover rounded mr-2"
                  />
                )}
                <span 
                  style={{
                    color: formData.textColor,
                    fontSize: `${formData.fontSize}px`,
                    fontWeight: 600
                  }}
                >
                  {formData.title || 'Title Preview'}
                </span>
              </div>
            </div>
          </div>

          {/* Action Buttons */}
          <div className="flex justify-between pt-4 border-t border-gray-200">
            <div>
              {titleEntity && (
                <button
                  type="button"
                  onClick={() => {
                    onRemove();
                    onClose();
                  }}
                  className="px-4 py-2 text-red-600 bg-red-50 rounded-md hover:bg-red-100 transition-colors"
                >
                  Remove Title
                </button>
              )}
            </div>
            
            <div className="flex space-x-3">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200 transition-colors"
              >
                Cancel
              </button>
              <button
                type="submit"
                className="px-6 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors font-medium"
              >
                {titleEntity ? 'Update' : 'Add'} Title
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
};

export default TitleEntityEditor;