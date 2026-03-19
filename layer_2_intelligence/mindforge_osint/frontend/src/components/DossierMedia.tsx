import React, { useState } from 'react';
import { useTheme } from '../hooks/useTheme';
import { NodeDossier, addTimelineEvent } from '../types/dossier';

interface DossierMediaProps {
  dossier: NodeDossier;
  onUpdate: (updates: Partial<NodeDossier>) => void;
}

export const DossierMedia: React.FC<DossierMediaProps> = ({ dossier, onUpdate }) => {
  const { theme } = useTheme();
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [uploadingType, setUploadingType] = useState<'image' | 'video' | 'document' | null>(null);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>, type: 'image' | 'video' | 'document') => {
    const files = e.target.files;
    if (!files || files.length === 0) return;

    Array.from(files).forEach(file => {
      const reader = new FileReader();
      reader.onload = (event) => {
        const dataUrl = event.target?.result as string;
        
        const updatedMedia = { ...dossier.media };
        if (type === 'image') {
          updatedMedia.images = [...updatedMedia.images, dataUrl];
        } else if (type === 'video') {
          updatedMedia.videos = [...updatedMedia.videos, dataUrl];
        } else {
          updatedMedia.documents = [...updatedMedia.documents, dataUrl];
        }

        const withEvent = addTimelineEvent(
          { ...dossier, media: updatedMedia },
          'media_added',
          `${type} file added: ${file.name}`
        );

        onUpdate({ media: updatedMedia, timeline: withEvent.timeline });
      };
      reader.readAsDataURL(file);
    });

    setUploadingType(null);
  };

  const handleDeleteMedia = (type: 'images' | 'videos' | 'documents', index: number) => {
    if (!confirm('Delete this file?')) return;

    const updatedMedia = { ...dossier.media };
    updatedMedia[type] = updatedMedia[type].filter((_, i) => i !== index);
    onUpdate({ media: updatedMedia });
  };

  return (
    <div className="space-y-4">
      {/* Upload Buttons */}
      <div className="grid grid-cols-3 gap-2">
        <label className={`cursor-pointer px-3 py-2 rounded text-xs font-medium text-center transition-colors ${
          theme === 'dark'
            ? 'bg-blue-600/20 text-blue-300 hover:bg-blue-600/30'
            : 'bg-blue-600/80 text-white hover:bg-blue-700/80'
        }`}>
          🖼️ Image
          <input
            type="file"
            accept="image/*"
            multiple
            className="hidden"
            onChange={(e) => handleFileUpload(e, 'image')}
          />
        </label>
        <label className={`cursor-pointer px-3 py-2 rounded text-xs font-medium text-center transition-colors ${
          theme === 'dark'
            ? 'bg-purple-600/20 text-purple-300 hover:bg-purple-600/30'
            : 'bg-purple-600/80 text-white hover:bg-purple-700/80'
        }`}>
          🎬 Video
          <input
            type="file"
            accept="video/*"
            multiple
            className="hidden"
            onChange={(e) => handleFileUpload(e, 'video')}
          />
        </label>
        <label className={`cursor-pointer px-3 py-2 rounded text-xs font-medium text-center transition-colors ${
          theme === 'dark'
            ? 'bg-green-600/20 text-green-300 hover:bg-green-600/30'
            : 'bg-green-600/80 text-white hover:bg-green-700/80'
        }`}>
          📄 Doc
          <input
            type="file"
            accept=".pdf,.doc,.docx,.txt"
            multiple
            className="hidden"
            onChange={(e) => handleFileUpload(e, 'document')}
          />
        </label>
      </div>

      {/* Images Grid */}
      {dossier.media.images.length > 0 && (
        <div>
          <h4 className={`text-sm font-semibold mb-2 ${
            theme === 'dark' ? 'text-slate-200' : 'text-stone-800'
          }`}>
            🖼️ Images ({dossier.media.images.length})
          </h4>
          <div className="grid grid-cols-2 gap-2">
            {dossier.media.images.map((img, idx) => (
              <div key={idx} className="relative group">
                <img
                  src={img}
                  alt={`Media ${idx}`}
                  className="media-thumb w-full h-32 object-cover rounded cursor-pointer shadow-subtle"
                  onClick={() => setSelectedImage(img)}
                />
                <button
                  onClick={() => handleDeleteMedia('images', idx)}
                  className="absolute top-1 right-1 bg-red-600 text-white rounded-full w-5 h-5 text-xs opacity-0 group-hover:opacity-100 transition-opacity"
                >
                  ×
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Videos List */}
      {dossier.media.videos.length > 0 && (
        <div>
          <h4 className={`text-sm font-semibold mb-2 ${
            theme === 'dark' ? 'text-slate-200' : 'text-stone-800'
          }`}>
            🎬 Videos ({dossier.media.videos.length})
          </h4>
          <div className="space-y-2">
            {dossier.media.videos.map((video, idx) => (
              <div key={idx} className={`flex items-center justify-between p-2 rounded ${
                theme === 'dark' ? 'bg-slate-800/50' : 'bg-stone-200/50'
              }`}>
                <span className={`text-xs truncate ${
                  theme === 'dark' ? 'text-slate-300' : 'text-stone-700'
                }`}>
                  Video {idx + 1}
                </span>
                <button
                  onClick={() => handleDeleteMedia('videos', idx)}
                  className="text-red-400 hover:text-red-300 text-xs"
                >
                  🗑️
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Documents List */}
      {dossier.media.documents.length > 0 && (
        <div>
          <h4 className={`text-sm font-semibold mb-2 ${
            theme === 'dark' ? 'text-slate-200' : 'text-stone-800'
          }`}>
            📄 Documents ({dossier.media.documents.length})
          </h4>
          <div className="space-y-2">
            {dossier.media.documents.map((doc, idx) => (
              <div key={idx} className={`flex items-center justify-between p-2 rounded ${
                theme === 'dark' ? 'bg-slate-800/50' : 'bg-stone-200/50'
              }`}>
                <span className={`text-xs truncate ${
                  theme === 'dark' ? 'text-slate-300' : 'text-stone-700'
                }`}>
                  Document {idx + 1}
                </span>
                <button
                  onClick={() => handleDeleteMedia('documents', idx)}
                  className="text-red-400 hover:text-red-300 text-xs"
                >
                  🗑️
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Empty State */}
      {dossier.media.images.length === 0 && 
       dossier.media.videos.length === 0 && 
       dossier.media.documents.length === 0 && (
        <div className={`text-center py-8 ${
          theme === 'dark' ? 'text-slate-500' : 'text-stone-500'
        }`}>
          <p className="text-sm italic">No media files yet...</p>
        </div>
      )}

      {/* Image Lightbox */}
      {selectedImage && (
        <div
          className="fixed inset-0 z-50 bg-black/90 flex items-center justify-center p-4"
          onClick={() => setSelectedImage(null)}
        >
          <img
            src={selectedImage}
            alt="Full size"
            className="max-w-full max-h-full object-contain"
            onClick={(e) => e.stopPropagation()}
          />
          <button
            onClick={() => setSelectedImage(null)}
            className="absolute top-4 right-4 text-white text-2xl bg-black/50 rounded-full w-10 h-10"
          >
            ×
          </button>
        </div>
      )}
    </div>
  );
};
