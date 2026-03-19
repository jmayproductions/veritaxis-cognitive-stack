import { useState, useCallback, useRef } from 'react';
import { useDropzone } from 'react-dropzone';
import { useTheme } from '../hooks/useTheme';

export interface MediaFile {
  id: string;
  name: string;
  type: 'image' | 'video' | 'document' | 'audio';
  url: string;
  size: number;
  uploadedAt: number;
  tags: string[];
  description?: string;
  thumbnail?: string;
}

interface FileManagementSystemProps {
  isOpen: boolean;
  onClose: () => void;
}

const STORAGE_KEY = 'mindforge.media-library';

// Utility to generate thumbnail for images
const generateThumbnail = (file: File): Promise<string> => {
  return new Promise((resolve) => {
    const reader = new FileReader();
    reader.onload = (e) => {
      const img = new Image();
      img.onload = () => {
        const canvas = document.createElement('canvas');
        const ctx = canvas.getContext('2d');
        const maxSize = 200;
        let width = img.width;
        let height = img.height;

        if (width > height) {
          if (width > maxSize) {
            height = (height * maxSize) / width;
            width = maxSize;
          }
        } else {
          if (height > maxSize) {
            width = (width * maxSize) / height;
            height = maxSize;
          }
        }

        canvas.width = width;
        canvas.height = height;
        ctx?.drawImage(img, 0, 0, width, height);
        resolve(canvas.toDataURL('image/jpeg', 0.7));
      };
      img.src = e.target?.result as string;
    };
    reader.readAsDataURL(file);
  });
};

export const FileManagementSystem = ({ isOpen, onClose }: FileManagementSystemProps) => {
  const { theme } = useTheme();
  const [files, setFiles] = useState<MediaFile[]>(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    return stored ? JSON.parse(stored) : [];
  });
  const [selectedFiles, setSelectedFiles] = useState<Set<string>>(new Set());
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [filterType, setFilterType] = useState<'all' | 'image' | 'video' | 'document' | 'audio'>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedFile, setSelectedFile] = useState<MediaFile | null>(null);
  const [uploadProgress, setUploadProgress] = useState<number>(0);

  // Save files to localStorage
  const saveFiles = (newFiles: MediaFile[]) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(newFiles));
    setFiles(newFiles);
  };

  // Determine file type from MIME
  const getFileType = (mimeType: string): MediaFile['type'] => {
    if (mimeType.startsWith('image/')) return 'image';
    if (mimeType.startsWith('video/')) return 'video';
    if (mimeType.startsWith('audio/')) return 'audio';
    return 'document';
  };

  // Handle file upload
  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    setUploadProgress(0);
    const totalFiles = acceptedFiles.length;
    let processed = 0;

    const newFiles: MediaFile[] = [];

    for (const file of acceptedFiles) {
      const reader = new FileReader();
      
      const fileData = await new Promise<MediaFile>((resolve) => {
        reader.onload = async (e) => {
          const url = e.target?.result as string;
          const type = getFileType(file.type);
          
          let thumbnail: string | undefined;
          if (type === 'image') {
            thumbnail = await generateThumbnail(file);
          }

          resolve({
            id: `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
            name: file.name,
            type,
            url,
            size: file.size,
            uploadedAt: Date.now(),
            tags: [],
            thumbnail
          });
        };
        reader.readAsDataURL(file);
      });

      newFiles.push(fileData);
      processed++;
      setUploadProgress(Math.round((processed / totalFiles) * 100));
    }

    const updatedFiles = [...files, ...newFiles];
    saveFiles(updatedFiles);
    setUploadProgress(0);
  }, [files]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    multiple: true,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.gif', '.webp'],
      'video/*': ['.mp4', '.webm', '.mov'],
      'audio/*': ['.mp3', '.wav', '.ogg'],
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc', '.docx']
    }
  });

  // File actions
  const handleDelete = (fileId: string) => {
    if (confirm('Delete this file? This cannot be undone.')) {
      const updatedFiles = files.filter(f => f.id !== fileId);
      saveFiles(updatedFiles);
      if (selectedFile?.id === fileId) {
        setSelectedFile(null);
      }
    }
  };

  const handleBatchDelete = () => {
    if (selectedFiles.size === 0) return;
    if (confirm(`Delete ${selectedFiles.size} file(s)? This cannot be undone.`)) {
      const updatedFiles = files.filter(f => !selectedFiles.has(f.id));
      saveFiles(updatedFiles);
      setSelectedFiles(new Set());
    }
  };

  const toggleFileSelection = (fileId: string) => {
    const newSelection = new Set(selectedFiles);
    if (newSelection.has(fileId)) {
      newSelection.delete(fileId);
    } else {
      newSelection.add(fileId);
    }
    setSelectedFiles(newSelection);
  };

  const selectAll = () => {
    if (selectedFiles.size === filteredFiles.length) {
      setSelectedFiles(new Set());
    } else {
      setSelectedFiles(new Set(filteredFiles.map(f => f.id)));
    }
  };

  // Filter files
  const filteredFiles = files.filter(file => {
    if (filterType !== 'all' && file.type !== filterType) return false;
    if (searchQuery && !file.name.toLowerCase().includes(searchQuery.toLowerCase())) return false;
    return true;
  });

  // Format file size
  const formatSize = (bytes: number): string => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  // Format date
  const formatDate = (timestamp: number): string => {
    return new Date(timestamp).toLocaleString();
  };

  // Get file icon
  const getFileIcon = (type: MediaFile['type']): string => {
    switch (type) {
      case 'image': return '🖼️';
      case 'video': return '🎥';
      case 'audio': return '🎵';
      case 'document': return '📄';
    }
  };

  // Copy URL to clipboard
  const copyUrl = (url: string) => {
    navigator.clipboard.writeText(url);
    alert('✅ URL copied to clipboard!');
  };

  if (!isOpen) return null;

  const dialogClasses = theme === 'dark'
    ? 'bg-slate-900/95 border-slate-700 text-slate-100'
    : 'bg-white/95 border-stone-300 text-stone-900';

  const buttonClasses = theme === 'dark'
    ? 'bg-slate-700 hover:bg-slate-600 text-slate-100'
    : 'bg-stone-200 hover:bg-stone-300 text-stone-900';

  const inputClasses = theme === 'dark'
    ? 'bg-slate-800 border-slate-600 text-slate-100'
    : 'bg-white border-stone-300 text-stone-900';

  return (
    <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-[10000] p-4">
      <div className={`rounded-xl shadow-2xl border-2 w-full max-w-7xl h-[90vh] flex flex-col ${dialogClasses}`}>
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-slate-700">
          <div className="flex items-center gap-3">
            <h2 className="text-2xl font-bold">📁 Media Library</h2>
            <span className="text-sm opacity-60">{files.length} file(s)</span>
          </div>
          <button
            onClick={onClose}
            className={`px-4 py-2 rounded-lg ${buttonClasses}`}
          >
            ✖ Close
          </button>
        </div>

        {/* Toolbar */}
        <div className="p-4 border-b border-slate-700 space-y-3">
          {/* Search and View Toggle */}
          <div className="flex gap-3">
            <input
              type="text"
              placeholder="🔍 Search files..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className={`flex-1 px-4 py-2 rounded-lg border ${inputClasses}`}
            />
            <div className="flex gap-2">
              <button
                onClick={() => setViewMode('grid')}
                className={`px-4 py-2 rounded-lg ${viewMode === 'grid' ? 'bg-blue-600 text-white' : buttonClasses}`}
              >
                ▦ Grid
              </button>
              <button
                onClick={() => setViewMode('list')}
                className={`px-4 py-2 rounded-lg ${viewMode === 'list' ? 'bg-blue-600 text-white' : buttonClasses}`}
              >
                ☰ List
              </button>
            </div>
          </div>

          {/* Filters and Actions */}
          <div className="flex items-center justify-between">
            <div className="flex gap-2">
              {(['all', 'image', 'video', 'audio', 'document'] as const).map((type) => (
                <button
                  key={type}
                  onClick={() => setFilterType(type)}
                  className={`px-3 py-1 rounded-lg text-sm ${filterType === type ? 'bg-blue-600 text-white' : buttonClasses}`}
                >
                  {type === 'all' ? 'All' : type.charAt(0).toUpperCase() + type.slice(1)}
                </button>
              ))}
            </div>
            <div className="flex gap-2">
              {selectedFiles.size > 0 && (
                <>
                  <span className="text-sm self-center">{selectedFiles.size} selected</span>
                  <button
                    onClick={handleBatchDelete}
                    className="px-3 py-1 rounded-lg bg-red-600 hover:bg-red-700 text-white text-sm"
                  >
                    🗑️ Delete Selected
                  </button>
                </>
              )}
              <button
                onClick={selectAll}
                className={`px-3 py-1 rounded-lg text-sm ${buttonClasses}`}
              >
                {selectedFiles.size === filteredFiles.length ? 'Deselect All' : 'Select All'}
              </button>
            </div>
          </div>
        </div>

        {/* Upload Area */}
        <div className="p-4">
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
              isDragActive
                ? 'border-blue-500 bg-blue-500/10'
                : theme === 'dark'
                ? 'border-slate-600 hover:border-slate-500 bg-slate-800/50'
                : 'border-stone-300 hover:border-stone-400 bg-stone-50'
            }`}
          >
            <input {...getInputProps()} />
            <div className="text-4xl mb-2">📤</div>
            <p className="text-lg font-semibold mb-1">
              {isDragActive ? 'Drop files here...' : 'Drag & drop files here'}
            </p>
            <p className="text-sm opacity-60">
              or click to browse • Images, Videos, Audio, Documents
            </p>
            {uploadProgress > 0 && (
              <div className="mt-4">
                <div className="w-full bg-slate-700 rounded-full h-2">
                  <div
                    className="bg-blue-600 h-2 rounded-full transition-all"
                    style={{ width: `${uploadProgress}%` }}
                  />
                </div>
                <p className="text-sm mt-1">Uploading... {uploadProgress}%</p>
              </div>
            )}
          </div>
        </div>

        {/* File List */}
        <div className="flex-1 overflow-auto p-4">
          {filteredFiles.length === 0 ? (
            <div className="text-center py-12 opacity-60">
              <div className="text-6xl mb-4">📂</div>
              <p className="text-lg">No files yet</p>
              <p className="text-sm">Upload some files to get started</p>
            </div>
          ) : viewMode === 'grid' ? (
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
              {filteredFiles.map((file) => (
                <div
                  key={file.id}
                  className={`border rounded-lg overflow-hidden cursor-pointer transition-all ${
                    selectedFiles.has(file.id)
                      ? 'ring-2 ring-blue-500'
                      : theme === 'dark'
                      ? 'border-slate-700 hover:border-slate-600'
                      : 'border-stone-300 hover:border-stone-400'
                  }`}
                  onClick={() => toggleFileSelection(file.id)}
                >
                  {/* Thumbnail */}
                  <div className="aspect-square bg-slate-800 flex items-center justify-center relative">
                    {file.type === 'image' ? (
                      <img src={file.thumbnail || file.url} alt={file.name} className="w-full h-full object-cover" />
                    ) : (
                      <div className="text-6xl">{getFileIcon(file.type)}</div>
                    )}
                    {selectedFiles.has(file.id) && (
                      <div className="absolute top-2 right-2 bg-blue-600 text-white rounded-full w-6 h-6 flex items-center justify-center">
                        ✓
                      </div>
                    )}
                  </div>
                  {/* Info */}
                  <div className="p-2">
                    <p className="text-sm font-medium truncate">{file.name}</p>
                    <p className="text-xs opacity-60">{formatSize(file.size)}</p>
                  </div>
                  {/* Actions */}
                  <div className="flex border-t border-slate-700">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedFile(file);
                      }}
                      className="flex-1 py-1 text-xs hover:bg-slate-700"
                    >
                      👁️
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        copyUrl(file.url);
                      }}
                      className="flex-1 py-1 text-xs hover:bg-slate-700 border-l border-slate-700"
                    >
                      📋
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(file.id);
                      }}
                      className="flex-1 py-1 text-xs hover:bg-red-600 border-l border-slate-700"
                    >
                      🗑️
                    </button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="space-y-2">
              {filteredFiles.map((file) => (
                <div
                  key={file.id}
                  className={`flex items-center gap-4 p-3 rounded-lg border cursor-pointer ${
                    selectedFiles.has(file.id)
                      ? 'ring-2 ring-blue-500'
                      : theme === 'dark'
                      ? 'border-slate-700 hover:bg-slate-800'
                      : 'border-stone-300 hover:bg-stone-50'
                  }`}
                  onClick={() => toggleFileSelection(file.id)}
                >
                  <div className="text-3xl">{getFileIcon(file.type)}</div>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium truncate">{file.name}</p>
                    <p className="text-sm opacity-60">{formatSize(file.size)} • {formatDate(file.uploadedAt)}</p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        setSelectedFile(file);
                      }}
                      className={`px-3 py-1 rounded-lg text-sm ${buttonClasses}`}
                    >
                      👁️ View
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        copyUrl(file.url);
                      }}
                      className={`px-3 py-1 rounded-lg text-sm ${buttonClasses}`}
                    >
                      📋 Copy
                    </button>
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        handleDelete(file.id);
                      }}
                      className="px-3 py-1 rounded-lg text-sm bg-red-600 hover:bg-red-700 text-white"
                    >
                      🗑️
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* File Preview Modal */}
        {selectedFile && (
          <div
            className="fixed inset-0 bg-black/80 flex items-center justify-center z-[10001] p-4"
            onClick={() => setSelectedFile(null)}
          >
            <div
              className={`rounded-xl p-6 max-w-4xl max-h-[90vh] overflow-auto ${dialogClasses}`}
              onClick={(e) => e.stopPropagation()}
            >
              <div className="flex items-center justify-between mb-4">
                <h3 className="text-xl font-bold">{selectedFile.name}</h3>
                <button
                  onClick={() => setSelectedFile(null)}
                  className={`px-4 py-2 rounded-lg ${buttonClasses}`}
                >
                  ✖ Close
                </button>
              </div>
              {selectedFile.type === 'image' && (
                <img src={selectedFile.url} alt={selectedFile.name} className="w-full rounded-lg" />
              )}
              {selectedFile.type === 'video' && (
                <video src={selectedFile.url} controls className="w-full rounded-lg" />
              )}
              {selectedFile.type === 'audio' && (
                <audio src={selectedFile.url} controls className="w-full" />
              )}
              <div className="mt-4 text-sm opacity-60">
                <p>Size: {formatSize(selectedFile.size)}</p>
                <p>Uploaded: {formatDate(selectedFile.uploadedAt)}</p>
                <p className="mt-2 break-all">URL: {selectedFile.url.substring(0, 100)}...</p>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default FileManagementSystem;
