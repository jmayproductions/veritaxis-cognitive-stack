import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';

interface MediaFile {
  file: File;
  preview: string;
  type: 'image' | 'video' | 'audio' | 'document';
}

interface MediaUploaderProps {
  onFilesAdded: (files: MediaFile[]) => void;
  maxFiles?: number;
  acceptedTypes?: string[];
}

const MediaUploader = ({ 
  onFilesAdded, 
  maxFiles = 10,
  acceptedTypes = ['image/*', 'video/*', 'audio/*', 'application/pdf', '.doc', '.docx', '.txt', '.md']
}: MediaUploaderProps) => {
  const [uploadingFiles, setUploadingFiles] = useState<MediaFile[]>([]);

  const getFileType = (file: File): 'image' | 'video' | 'audio' | 'document' => {
    if (file.type.startsWith('image/')) return 'image';
    if (file.type.startsWith('video/')) return 'video';
    if (file.type.startsWith('audio/')) return 'audio';
    return 'document';
  };

  const onDrop = useCallback((acceptedFiles: File[]) => {
    const mediaFiles: MediaFile[] = acceptedFiles.map(file => ({
      file,
      preview: URL.createObjectURL(file),
      type: getFileType(file)
    }));

    setUploadingFiles(mediaFiles);
    onFilesAdded(mediaFiles);
  }, [onFilesAdded]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    maxFiles,
    accept: acceptedTypes.reduce((acc, type) => {
      acc[type] = [];
      return acc;
    }, {} as Record<string, string[]>)
  });

  const removeFile = (index: number) => {
    const newFiles = uploadingFiles.filter((_, i) => i !== index);
    setUploadingFiles(newFiles);
    onFilesAdded(newFiles);
  };

  const renderFilePreview = (mediaFile: MediaFile, index: number) => {
    const { file, preview, type } = mediaFile;
    
    return (
      <div key={index} className="relative group">
        <div className="w-20 h-20 rounded-lg overflow-hidden border-2 border-slate-600 bg-slate-800">
          {type === 'image' && (
            <img 
              src={preview} 
              alt={file.name}
              className="w-full h-full object-cover"
            />
          )}
          {type === 'video' && (
            <div className="w-full h-full flex items-center justify-center text-2xl">
              🎥
            </div>
          )}
          {type === 'audio' && (
            <div className="w-full h-full flex items-center justify-center text-2xl">
              🎵
            </div>
          )}
          {type === 'document' && (
            <div className="w-full h-full flex items-center justify-center text-2xl">
              📄
            </div>
          )}
        </div>
        
        <button
          onClick={() => removeFile(index)}
          className="absolute -top-2 -right-2 w-6 h-6 bg-red-500 text-white rounded-full text-xs hover:bg-red-600 opacity-0 group-hover:opacity-100 transition-opacity"
        >
          ✕
        </button>
        
        <div className="mt-1 text-xs text-slate-400 truncate w-20">
          {file.name}
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-4">
      {/* Drop zone */}
      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors ${
          isDragActive 
            ? 'border-primary bg-primary/10 text-primary' 
            : 'border-slate-600 hover:border-slate-500 text-slate-400'
        }`}
      >
        <input {...getInputProps()} />
        <div className="space-y-2">
          <div className="text-3xl">📎</div>
          <div className="text-sm font-medium">
            {isDragActive ? 'Drop files here...' : 'Drag & drop media files'}
          </div>
          <div className="text-xs text-slate-500">
            Images, videos, audio, documents • Max {maxFiles} files
          </div>
          <button
            type="button"
            className="mt-2 px-4 py-2 bg-slate-700 text-white rounded hover:bg-slate-600 text-sm"
          >
            Browse Files
          </button>
        </div>
      </div>

      {/* File previews */}
      {uploadingFiles.length > 0 && (
        <div className="space-y-2">
          <h4 className="text-sm font-medium text-slate-200">
            Uploaded Files ({uploadingFiles.length})
          </h4>
          <div className="flex flex-wrap gap-3">
            {uploadingFiles.map((mediaFile, index) => renderFilePreview(mediaFile, index))}
          </div>
        </div>
      )}
    </div>
  );
};

export default MediaUploader;