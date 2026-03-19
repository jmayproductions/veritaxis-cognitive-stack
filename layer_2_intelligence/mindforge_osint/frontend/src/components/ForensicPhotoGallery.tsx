import React, { useState, useRef, useCallback } from 'react';
import { useUnifiedFileManager } from '../hooks/useUnifiedFileManager';
import { ForensicPhoto } from '../types/media';

interface ForensicPhotoGalleryProps {
  photos: ForensicPhoto[];
  onPhotosUpdate: (photos: ForensicPhoto[]) => void;
  nodeId?: string;
}

const ForensicPhotoGallery: React.FC<ForensicPhotoGalleryProps> = ({
  photos,
  onPhotosUpdate,
  nodeId
}) => {
  const [selectedPhoto, setSelectedPhoto] = useState<ForensicPhoto | null>(null);
  const [showUploadForm, setShowUploadForm] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [sortBy, setSortBy] = useState<'date' | 'name' | 'evidence'>('date');
  
  const fileInputRef = useRef<HTMLInputElement>(null);
  const fileManager = useUnifiedFileManager();

  const handlePhotoUpload = async (files: FileList) => {
    if (files.length === 0) return;

    setIsUploading(true);
    const newPhotos: ForensicPhoto[] = [];

    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      
      if (!file.type.startsWith('image/')) {
        console.warn(`Skipping non-image file: ${file.name}`);
        continue;
      }

      try {
        // Upload to unified file manager
        const fileMetadata = await fileManager.uploadFile(file, nodeId);
        
        // Create image to get dimensions
        const img = new Image();
        await new Promise((resolve, reject) => {
          img.onload = resolve;
          img.onerror = reject;
          img.src = fileMetadata.base64Data || '';
        });

        const forensicPhoto: ForensicPhoto = {
          id: fileMetadata.id,
          data: fileMetadata.base64Data || '',
          fileName: file.name,
          uploadedAt: fileMetadata.uploadedAt,
          metadata: {
            width: img.width,
            height: img.height,
            size: file.size
          },
          forensicData: {
            description: '',
            tags: ['location', 'evidence'],
            chain_of_custody: [{
              officer: 'System Upload',
              timestamp: new Date().toISOString(),
              action: 'Initial Upload',
              notes: `Uploaded via OSINT interface`
            }]
          },
          analysis: {
            verified: false,
            notes: [],
            anomalies: []
          }
        };

        newPhotos.push(forensicPhoto);
      } catch (error) {
        console.error(`Failed to upload ${file.name}:`, error);
      }
    }

    onPhotosUpdate([...photos, ...newPhotos]);
    setIsUploading(false);
    setShowUploadForm(false);
  };

  const handleFileSelect = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files) {
      handlePhotoUpload(files);
    }
  };

  const updatePhoto = (updatedPhoto: ForensicPhoto) => {
    const updatedPhotos = photos.map(photo => 
      photo.id === updatedPhoto.id ? updatedPhoto : photo
    );
    onPhotosUpdate(updatedPhotos);
    setSelectedPhoto(updatedPhoto);
  };

  const deletePhoto = (photoId: string) => {
    if (confirm('Are you sure you want to delete this photo from the gallery?')) {
      const updatedPhotos = photos.filter(photo => photo.id !== photoId);
      onPhotosUpdate(updatedPhotos);
      if (selectedPhoto?.id === photoId) {
        setSelectedPhoto(null);
      }
    }
  };

  const getSortedPhotos = useCallback(() => {
    const sorted = [...photos];
    
    switch (sortBy) {
      case 'date':
        return sorted.sort((a, b) => new Date(b.uploadedAt).getTime() - new Date(a.uploadedAt).getTime());
      case 'name':
        return sorted.sort((a, b) => a.fileName.localeCompare(b.fileName));
      case 'evidence':
        return sorted.sort((a, b) => (a.forensicData.evidenceTag || '').localeCompare(b.forensicData.evidenceTag || ''));
      default:
        return sorted;
    }
  }, [photos, sortBy]);

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="mb-6">
      <div className="flex items-center justify-between mb-4">
        <label className="text-sm font-medium text-slate-300">
          Forensic Photo Gallery ({photos.length} photos)
        </label>
        
        <div className="flex items-center space-x-2">
          {/* View Mode Toggle */}
          <div className="flex bg-slate-700 rounded">
            <button
              onClick={() => setViewMode('grid')}
              className={`px-3 py-1 text-xs rounded-l ${
                viewMode === 'grid' ? 'bg-slate-600 text-white' : 'text-slate-400'
              }`}
            >
              ⊞ Grid
            </button>
            <button
              onClick={() => setViewMode('list')}
              className={`px-3 py-1 text-xs rounded-r ${
                viewMode === 'list' ? 'bg-slate-600 text-white' : 'text-slate-400'
              }`}
            >
              ☰ List
            </button>
          </div>

          {/* Sort Dropdown */}
          <select
            value={sortBy}
            onChange={(e) => setSortBy(e.target.value as any)}
            className="bg-slate-700 text-slate-300 text-xs px-2 py-1 rounded border border-slate-600"
          >
            <option value="date">Sort by Date</option>
            <option value="name">Sort by Name</option>
            <option value="evidence">Sort by Evidence Tag</option>
          </select>

          {/* Add Photos Button */}
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={isUploading}
            className="px-3 py-1 bg-green-600 text-white text-xs rounded hover:bg-green-700 disabled:opacity-50"
          >
            {isUploading ? 'Uploading...' : '+ Add Photos'}
          </button>
        </div>
      </div>

      {/* Photo Gallery */}
      {photos.length === 0 ? (
        <div className="bg-slate-800 rounded-lg p-8 text-center">
          <div className="text-4xl mb-4">📷</div>
          <h3 className="text-lg font-medium text-slate-300 mb-2">No Photos Yet</h3>
          <p className="text-slate-400 mb-4">
            Build a comprehensive photo gallery for this location with forensic-quality documentation
          </p>
          <button
            onClick={() => fileInputRef.current?.click()}
            className="px-6 py-3 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors"
          >
            📸 Add First Photo
          </button>
        </div>
      ) : (
        <div className={`${
          viewMode === 'grid' 
            ? 'grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3' 
            : 'space-y-2'
        }`}>
          {getSortedPhotos().map((photo) => (
            <div key={photo.id}>
              {viewMode === 'grid' ? (
                <div 
                  className="bg-slate-800 rounded-lg overflow-hidden cursor-pointer hover:bg-slate-750 transition-colors"
                  onClick={() => setSelectedPhoto(photo)}
                >
                  <div className="aspect-square bg-slate-700 relative">
                    <img
                      src={photo.data}
                      alt={photo.fileName}
                      className="w-full h-full object-cover"
                    />
                    
                    {/* Status Badges */}
                    <div className="absolute top-1 right-1 flex space-x-1">
                      {photo.analysis?.verified && (
                        <div className="w-4 h-4 bg-green-500 rounded-full flex items-center justify-center">
                          <span className="text-xs text-white">✓</span>
                        </div>
                      )}
                      {photo.forensicData.evidenceTag && (
                        <div className="bg-blue-500 text-white text-xs px-1 rounded">
                          E#{photo.forensicData.evidenceTag}
                        </div>
                      )}
                    </div>
                  </div>
                  
                  <div className="p-2">
                    <div className="text-xs text-slate-300 truncate font-medium">
                      {photo.fileName}
                    </div>
                    <div className="text-xs text-slate-500">
                      {formatFileSize(photo.metadata.size)}
                    </div>
                  </div>
                </div>
              ) : (
                <div 
                  className="bg-slate-800 rounded-lg p-3 cursor-pointer hover:bg-slate-750 transition-colors flex items-center space-x-3"
                  onClick={() => setSelectedPhoto(photo)}
                >
                  <img
                    src={photo.data}
                    alt={photo.fileName}
                    className="w-12 h-12 object-cover rounded"
                  />
                  
                  <div className="flex-1 min-w-0">
                    <div className="text-sm text-slate-300 truncate font-medium">
                      {photo.fileName}
                    </div>
                    <div className="text-xs text-slate-500">
                      {photo.forensicData.description || 'No description'}
                    </div>
                    <div className="text-xs text-slate-500">
                      {formatFileSize(photo.metadata.size)} • {new Date(photo.uploadedAt).toLocaleDateString()}
                    </div>
                  </div>

                  <div className="flex-shrink-0 flex items-center space-x-2">
                    {photo.analysis?.verified && (
                      <span className="text-green-400 text-xs">✓ Verified</span>
                    )}
                    {photo.forensicData.evidenceTag && (
                      <span className="bg-blue-500 text-white text-xs px-2 py-1 rounded">
                        E#{photo.forensicData.evidenceTag}
                      </span>
                    )}
                  </div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {/* Hidden File Input */}
      <input
        ref={fileInputRef}
        type="file"
        accept="image/*"
        multiple
        onChange={handleFileSelect}
        className="hidden"
      />

      {/* Photo Detail Modal */}
      {selectedPhoto && (
        <PhotoDetailModal
          photo={selectedPhoto}
          onUpdate={updatePhoto}
          onDelete={deletePhoto}
          onClose={() => setSelectedPhoto(null)}
        />
      )}
    </div>
  );
};

// Photo Detail Modal Component
interface PhotoDetailModalProps {
  photo: ForensicPhoto;
  onUpdate: (photo: ForensicPhoto) => void;
  onDelete: (photoId: string) => void;
  onClose: () => void;
}

const PhotoDetailModal: React.FC<PhotoDetailModalProps> = ({
  photo,
  onUpdate,
  onDelete,
  onClose
}) => {
  const [editMode, setEditMode] = useState(false);
  const [formData, setFormData] = useState(photo.forensicData);

  const handleSave = () => {
    const updatedPhoto = {
      ...photo,
      forensicData: formData
    };
    onUpdate(updatedPhoto);
    setEditMode(false);
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div className="bg-slate-900 rounded-lg shadow-xl max-w-4xl w-full max-h-[90vh] overflow-y-auto">
        <div className="sticky top-0 bg-slate-900 border-b border-slate-700 px-6 py-4 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-slate-300">
            Forensic Photo Details
          </h3>
          <div className="flex items-center space-x-3">
            <button
              onClick={() => setEditMode(!editMode)}
              className="px-3 py-1 bg-blue-600 text-white rounded text-sm hover:bg-blue-700"
            >
              {editMode ? 'Cancel' : 'Edit'}
            </button>
            <button
              onClick={() => onDelete(photo.id)}
              className="px-3 py-1 bg-red-600 text-white rounded text-sm hover:bg-red-700"
            >
              Delete
            </button>
            <button
              onClick={onClose}
              className="text-slate-400 hover:text-slate-300 text-xl"
            >
              ×
            </button>
          </div>
        </div>

        <div className="p-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Photo Display */}
            <div>
              <img
                src={photo.data}
                alt={photo.fileName}
                className="w-full rounded-lg border border-slate-700"
              />
              
              <div className="mt-4 bg-slate-800 rounded-lg p-3">
                <h4 className="font-medium text-slate-300 mb-2">Technical Details</h4>
                <div className="grid grid-cols-2 gap-2 text-xs text-slate-400">
                  <div>Dimensions: {photo.metadata.width}×{photo.metadata.height}</div>
                  <div>Size: {formatFileSize(photo.metadata.size)}</div>
                  <div>Uploaded: {new Date(photo.uploadedAt).toLocaleDateString()}</div>
                  <div>Format: {photo.fileName.split('.').pop()?.toUpperCase()}</div>
                </div>
              </div>
            </div>

            {/* Photo Information */}
            <div className="space-y-4">
              {editMode ? (
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-1">
                      Evidence Tag
                    </label>
                    <input
                      type="text"
                      value={formData.evidenceTag || ''}
                      onChange={(e) => setFormData(prev => ({ ...prev, evidenceTag: e.target.value }))}
                      className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded text-slate-300"
                      placeholder="E001, E002, etc."
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-1">
                      Description
                    </label>
                    <textarea
                      value={formData.description}
                      onChange={(e) => setFormData(prev => ({ ...prev, description: e.target.value }))}
                      className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded text-slate-300"
                      rows={3}
                      placeholder="Detailed description of what this photo shows..."
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-1">
                      Tags (comma-separated)
                    </label>
                    <input
                      type="text"
                      value={formData.tags.join(', ')}
                      onChange={(e) => setFormData(prev => ({ 
                        ...prev, 
                        tags: e.target.value.split(',').map(tag => tag.trim()).filter(Boolean)
                      }))}
                      className="w-full px-3 py-2 bg-slate-800 border border-slate-600 rounded text-slate-300"
                      placeholder="location, evidence, exterior, surveillance"
                    />
                  </div>

                  <button
                    onClick={handleSave}
                    className="px-4 py-2 bg-green-600 text-white rounded hover:bg-green-700"
                  >
                    Save Changes
                  </button>
                </div>
              ) : (
                <div className="space-y-4">
                  <div>
                    <h4 className="font-medium text-slate-300 mb-2">Evidence Information</h4>
                    <div className="bg-slate-800 rounded-lg p-3 space-y-2">
                      {photo.forensicData.evidenceTag && (
                        <div className="flex items-center space-x-2">
                          <span className="bg-blue-500 text-white text-xs px-2 py-1 rounded">
                            E#{photo.forensicData.evidenceTag}
                          </span>
                          <span className="text-slate-400 text-sm">Evidence Tag</span>
                        </div>
                      )}
                      
                      <div>
                        <div className="text-sm font-medium text-slate-300">Description</div>
                        <div className="text-sm text-slate-400">
                          {photo.forensicData.description || 'No description provided'}
                        </div>
                      </div>

                      {photo.forensicData.tags.length > 0 && (
                        <div>
                          <div className="text-sm font-medium text-slate-300">Tags</div>
                          <div className="flex flex-wrap gap-1 mt-1">
                            {photo.forensicData.tags.map((tag, index) => (
                              <span key={index} className="bg-slate-700 text-slate-300 text-xs px-2 py-1 rounded">
                                {tag}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Chain of Custody */}
                  <div>
                    <h4 className="font-medium text-slate-300 mb-2">Chain of Custody</h4>
                    <div className="bg-slate-800 rounded-lg p-3">
                      <div className="space-y-2">
                        {photo.forensicData.chain_of_custody.map((entry, index) => (
                          <div key={index} className="text-xs border-l-2 border-slate-600 pl-3">
                            <div className="font-medium text-slate-300">{entry.action}</div>
                            <div className="text-slate-400">
                              {entry.officer} • {new Date(entry.timestamp).toLocaleString()}
                            </div>
                            {entry.notes && (
                              <div className="text-slate-500 italic">{entry.notes}</div>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

const formatFileSize = (bytes: number) => {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

export default ForensicPhotoGallery;