import React, { useState } from 'react';
import { useTheme } from '../hooks/useTheme';
import { NodeDossier } from '../types/dossier';

interface DossierOverviewProps {
  dossier: NodeDossier;
  onUpdate: (updates: Partial<NodeDossier>) => void;
}

export const DossierOverview: React.FC<DossierOverviewProps> = ({ dossier, onUpdate }) => {
  const { theme } = useTheme();
  const [isEditingSummary, setIsEditingSummary] = useState(false);
  const [editSummary, setEditSummary] = useState(dossier.summary);
  const [newTag, setNewTag] = useState('');

  const handleSaveSummary = () => {
    onUpdate({ summary: editSummary });
    setIsEditingSummary(false);
  };

  const handleAddTag = () => {
    if (newTag.trim() && !dossier.tags.includes(newTag.trim())) {
      onUpdate({ tags: [...dossier.tags, newTag.trim()] });
      setNewTag('');
    }
  };

  const handleRemoveTag = (tag: string) => {
    onUpdate({ tags: dossier.tags.filter(t => t !== tag) });
  };

  return (
    <div className="space-y-4">
      {/* Summary Section */}
      <div className={`rounded-lg p-4 ${
        theme === 'dark' 
          ? 'bg-slate-800/50 border border-slate-700' 
          : 'bg-stone-200/50 border border-stone-300'
      }`}>
        <div className="flex items-center justify-between mb-2">
          <h3 className={`text-sm font-semibold ${
            theme === 'dark' ? 'text-slate-200' : 'text-stone-800'
          }`}>
            📄 Summary
          </h3>
          {!isEditingSummary && (
            <button
              onClick={() => {
                setEditSummary(dossier.summary);
                setIsEditingSummary(true);
              }}
              className={`text-xs px-2 py-1 rounded ${
                theme === 'dark'
                  ? 'bg-cyan-500/20 text-cyan-300 hover:bg-cyan-500/30'
                  : 'bg-cyan-600/20 text-cyan-700 hover:bg-cyan-600/30'
              }`}
            >
              ✏️ Edit
            </button>
          )}
        </div>

        {isEditingSummary ? (
          <div className="space-y-2">
            <textarea
              value={editSummary}
              onChange={(e) => setEditSummary(e.target.value)}
              className={`w-full min-h-[100px] px-3 py-2 rounded text-sm ${
                theme === 'dark'
                  ? 'bg-slate-900 border border-slate-600 text-slate-200'
                  : 'bg-white border border-stone-300 text-stone-800'
              }`}
              placeholder="Enter summary..."
            />
            <div className="flex gap-2">
              <button
                onClick={handleSaveSummary}
                className={`px-3 py-1 rounded text-xs font-medium ${
                  theme === 'dark'
                    ? 'bg-green-600/20 text-green-300 hover:bg-green-600/30'
                    : 'bg-green-600/80 text-white hover:bg-green-700/80'
                }`}
              >
                💾 Save
              </button>
              <button
                onClick={() => setIsEditingSummary(false)}
                className={`px-3 py-1 rounded text-xs font-medium ${
                  theme === 'dark'
                    ? 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                    : 'bg-stone-300 text-stone-700 hover:bg-stone-400'
                }`}
              >
                Cancel
              </button>
            </div>
          </div>
        ) : (
          <p className={`text-sm whitespace-pre-wrap ${
            theme === 'dark' ? 'text-slate-300' : 'text-stone-700'
          }`}>
            {dossier.summary || <span className="italic opacity-50">No summary yet...</span>}
          </p>
        )}
      </div>

      {/* Tags Section */}
      <div className={`rounded-lg p-4 ${
        theme === 'dark' 
          ? 'bg-slate-800/50 border border-slate-700' 
          : 'bg-stone-200/50 border border-stone-300'
      }`}>
        <h3 className={`text-sm font-semibold mb-2 ${
          theme === 'dark' ? 'text-slate-200' : 'text-stone-800'
        }`}>
          🏷️ Tags
        </h3>

        <div className="flex flex-wrap gap-2 mb-3">
          {dossier.tags.map(tag => (
            <span
              key={tag}
              className={`inline-flex items-center gap-1 px-2 py-1 rounded text-xs font-medium ${
                theme === 'dark'
                  ? 'bg-cyan-500/20 text-cyan-300'
                  : 'bg-cyan-600/20 text-cyan-700'
              }`}
            >
              {tag}
              <button
                onClick={() => handleRemoveTag(tag)}
                className="hover:text-red-400"
              >
                ×
              </button>
            </span>
          ))}
        </div>

        <div className="flex gap-2">
          <input
            type="text"
            value={newTag}
            onChange={(e) => setNewTag(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleAddTag()}
            placeholder="Add tag..."
            className={`flex-1 px-3 py-1 rounded text-sm ${
              theme === 'dark'
                ? 'bg-slate-900 border border-slate-600 text-slate-200'
                : 'bg-white border border-stone-300 text-stone-800'
            }`}
          />
          <button
            onClick={handleAddTag}
            className={`px-3 py-1 rounded text-xs font-medium ${
              theme === 'dark'
                ? 'bg-cyan-500/20 text-cyan-300 hover:bg-cyan-500/30'
                : 'bg-cyan-600/80 text-white hover:bg-cyan-700/80'
            }`}
          >
            + Add
          </button>
        </div>
      </div>

      {/* Metadata */}
      <div className={`rounded-lg p-4 ${
        theme === 'dark' 
          ? 'bg-slate-800/50 border border-slate-700' 
          : 'bg-stone-200/50 border border-stone-300'
      }`}>
        <h3 className={`text-sm font-semibold mb-3 ${
          theme === 'dark' ? 'text-slate-200' : 'text-stone-800'
        }`}>
          ℹ️ Metadata
        </h3>

        <div className="space-y-2 text-xs">
          <div className={`flex justify-between ${
            theme === 'dark' ? 'text-slate-400' : 'text-stone-600'
          }`}>
            <span>Created:</span>
            <span>{new Date(dossier.createdAt).toLocaleString()}</span>
          </div>
          <div className={`flex justify-between ${
            theme === 'dark' ? 'text-slate-400' : 'text-stone-600'
          }`}>
            <span>Last Updated:</span>
            <span>{new Date(dossier.updatedAt).toLocaleString()}</span>
          </div>
          <div className={`flex justify-between ${
            theme === 'dark' ? 'text-slate-400' : 'text-stone-600'
          }`}>
            <span>Notes:</span>
            <span>{dossier.notes.length}</span>
          </div>
          <div className={`flex justify-between ${
            theme === 'dark' ? 'text-slate-400' : 'text-stone-600'
          }`}>
            <span>Media Files:</span>
            <span>
              {dossier.media.images.length + dossier.media.videos.length + dossier.media.documents.length}
            </span>
          </div>
          <div className={`flex justify-between ${
            theme === 'dark' ? 'text-slate-400' : 'text-stone-600'
          }`}>
            <span>References:</span>
            <span>{dossier.references.length}</span>
          </div>
        </div>
      </div>
    </div>
  );
};
