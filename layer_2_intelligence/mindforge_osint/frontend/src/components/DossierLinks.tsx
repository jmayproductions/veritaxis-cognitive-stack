import React, { useState } from 'react';
import { useTheme } from '../hooks/useTheme';
import { NodeDossier, DossierReference, addTimelineEvent } from '../types/dossier';

interface DossierLinksProps {
  dossier: NodeDossier;
  onUpdate: (updates: Partial<NodeDossier>) => void;
}

export const DossierLinks: React.FC<DossierLinksProps> = ({ dossier, onUpdate }) => {
  const { theme } = useTheme();
  const [isAddingLink, setIsAddingLink] = useState(false);
  const [newLinkTitle, setNewLinkTitle] = useState('');
  const [newLinkUrl, setNewLinkUrl] = useState('');
  const [newSocial, setNewSocial] = useState<{ platform: keyof typeof dossier.social; url: string } | null>(null);

  const handleAddReference = () => {
    if (!newLinkTitle.trim() || !newLinkUrl.trim()) return;

    const newRef: DossierReference = {
      id: `ref_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      title: newLinkTitle,
      url: newLinkUrl,
      addedAt: new Date().toISOString(),
      category: 'other'
    };

    const withEvent = addTimelineEvent(
      { ...dossier, references: [...dossier.references, newRef] },
      'reference_added',
      `Reference added: ${newLinkTitle}`
    );

    onUpdate({ references: withEvent.references, timeline: withEvent.timeline });
    setNewLinkTitle('');
    setNewLinkUrl('');
    setIsAddingLink(false);
  };

  const handleDeleteReference = (refId: string) => {
    if (!confirm('Delete this reference?')) return;
    onUpdate({ references: dossier.references.filter(r => r.id !== refId) });
  };

  const handleUpdateSocial = (platform: keyof typeof dossier.social, url: string) => {
    onUpdate({ social: { ...dossier.social, [platform]: url } });
    setNewSocial(null);
  };

  const socialPlatforms: Array<{ key: keyof typeof dossier.social; label: string; icon: string; placeholder: string }> = [
    { key: 'twitter', label: 'Twitter/X', icon: '🐦', placeholder: 'https://twitter.com/username' },
    { key: 'youtube', label: 'YouTube', icon: '📺', placeholder: 'https://youtube.com/@channel' },
    { key: 'instagram', label: 'Instagram', icon: '📷', placeholder: 'https://instagram.com/username' },
    { key: 'linkedin', label: 'LinkedIn', icon: '💼', placeholder: 'https://linkedin.com/in/username' },
    { key: 'facebook', label: 'Facebook', icon: '📘', placeholder: 'https://facebook.com/profile' },
    { key: 'tiktok', label: 'TikTok', icon: '🎵', placeholder: 'https://tiktok.com/@username' }
  ];

  return (
    <div className="space-y-4">
      {/* Social Media Links */}
      <div className={`rounded-lg p-4 ${
        theme === 'dark' 
          ? 'bg-slate-800/50 border border-slate-700' 
          : 'bg-stone-200/50 border border-stone-300'
      }`}>
        <h3 className={`text-sm font-semibold mb-3 ${
          theme === 'dark' ? 'text-slate-200' : 'text-stone-800'
        }`}>
          🌐 Social Media
        </h3>

        <div className="space-y-2">
          {socialPlatforms.map(platform => (
            <div key={platform.key}>
              {dossier.social[platform.key] ? (
                <div className={`flex items-center justify-between p-2 rounded ${
                  theme === 'dark' ? 'bg-slate-900/50' : 'bg-white'
                }`}>
                  <a
                    href={dossier.social[platform.key]}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={`text-xs flex items-center gap-2 hover:underline ${
                      theme === 'dark' ? 'text-cyan-400' : 'text-cyan-600'
                    }`}
                  >
                    {platform.icon} {platform.label}
                  </a>
                  <button
                    onClick={() => handleUpdateSocial(platform.key, '')}
                    className="text-red-400 hover:text-red-300 text-xs"
                  >
                    ×
                  </button>
                </div>
              ) : (
                newSocial?.platform === platform.key ? (
                  <div className="flex gap-2">
                    <input
                      type="url"
                      value={newSocial.url}
                      onChange={(e) => setNewSocial({ ...newSocial, url: e.target.value })}
                      placeholder={platform.placeholder}
                      className={`flex-1 px-2 py-1 rounded text-xs ${
                        theme === 'dark'
                          ? 'bg-slate-900 border border-slate-600 text-slate-200'
                          : 'bg-white border border-stone-300 text-stone-800'
                      }`}
                    />
                    <button
                      onClick={() => handleUpdateSocial(platform.key, newSocial.url)}
                      className={`px-2 py-1 rounded text-xs ${
                        theme === 'dark'
                          ? 'bg-green-600/20 text-green-300'
                          : 'bg-green-600/80 text-white'
                      }`}
                    >
                      ✓
                    </button>
                    <button
                      onClick={() => setNewSocial(null)}
                      className={`px-2 py-1 rounded text-xs ${
                        theme === 'dark'
                          ? 'bg-slate-700 text-slate-300'
                          : 'bg-stone-300 text-stone-700'
                      }`}
                    >
                      ×
                    </button>
                  </div>
                ) : (
                  <button
                    onClick={() => setNewSocial({ platform: platform.key, url: '' })}
                    className={`w-full text-left px-2 py-1 rounded text-xs ${
                      theme === 'dark'
                        ? 'text-slate-400 hover:bg-slate-800/50'
                        : 'text-stone-600 hover:bg-stone-100'
                    }`}
                  >
                    {platform.icon} Add {platform.label}
                  </button>
                )
              )}
            </div>
          ))}
        </div>
      </div>

      {/* References */}
      <div className={`rounded-lg p-4 ${
        theme === 'dark' 
          ? 'bg-slate-800/50 border border-slate-700' 
          : 'bg-stone-200/50 border border-stone-300'
      }`}>
        <h3 className={`text-sm font-semibold mb-3 ${
          theme === 'dark' ? 'text-slate-200' : 'text-stone-800'
        }`}>
          🔗 References & Sources
        </h3>

        {!isAddingLink && (
          <button
            onClick={() => setIsAddingLink(true)}
            className={`w-full px-3 py-2 rounded border-2 border-dashed text-xs mb-3 ${
              theme === 'dark'
                ? 'border-slate-600 text-slate-400 hover:border-cyan-500 hover:text-cyan-400'
                : 'border-stone-400 text-stone-600 hover:border-cyan-600 hover:text-cyan-700'
            }`}
          >
            + Add Reference
          </button>
        )}

        {isAddingLink && (
          <div className="space-y-2 mb-3">
            <input
              type="text"
              value={newLinkTitle}
              onChange={(e) => setNewLinkTitle(e.target.value)}
              placeholder="Title..."
              className={`w-full px-3 py-2 rounded text-sm ${
                theme === 'dark'
                  ? 'bg-slate-900 border border-slate-600 text-slate-200'
                  : 'bg-white border border-stone-300 text-stone-800'
              }`}
            />
            <input
              type="url"
              value={newLinkUrl}
              onChange={(e) => setNewLinkUrl(e.target.value)}
              placeholder="URL..."
              className={`w-full px-3 py-2 rounded text-sm ${
                theme === 'dark'
                  ? 'bg-slate-900 border border-slate-600 text-slate-200'
                  : 'bg-white border border-stone-300 text-stone-800'
              }`}
            />
            <div className="flex gap-2">
              <button
                onClick={handleAddReference}
                className={`px-3 py-1 rounded text-xs ${
                  theme === 'dark'
                    ? 'bg-green-600/20 text-green-300 hover:bg-green-600/30'
                    : 'bg-green-600/80 text-white hover:bg-green-700/80'
                }`}
              >
                Add
              </button>
              <button
                onClick={() => {
                  setIsAddingLink(false);
                  setNewLinkTitle('');
                  setNewLinkUrl('');
                }}
                className={`px-3 py-1 rounded text-xs ${
                  theme === 'dark'
                    ? 'bg-slate-700 text-slate-300'
                    : 'bg-stone-300 text-stone-700'
                }`}
              >
                Cancel
              </button>
            </div>
          </div>
        )}

        {dossier.references.length === 0 ? (
          <p className={`text-xs italic ${
            theme === 'dark' ? 'text-slate-500' : 'text-stone-500'
          }`}>
            No references yet...
          </p>
        ) : (
          <div className="space-y-2">
            {dossier.references.map(ref => (
              <div
                key={ref.id}
                className={`p-3 rounded ${
                  theme === 'dark' ? 'bg-slate-900/50' : 'bg-white'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <a
                      href={ref.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="dossier-link text-sm font-medium"
                    >
                      {ref.title}
                    </a>
                    <p className={`text-xs mt-1 break-all ${
                      theme === 'dark' ? 'text-slate-500' : 'text-stone-500'
                    }`}>
                      {ref.url}
                    </p>
                    <p className={`text-xs mt-1 ${
                      theme === 'dark' ? 'text-slate-600' : 'text-stone-600'
                    }`}>
                      Added {new Date(ref.addedAt).toLocaleDateString()}
                    </p>
                  </div>
                  <button
                    onClick={() => handleDeleteReference(ref.id)}
                    className="text-red-400 hover:text-red-300 text-xs ml-2"
                  >
                    🗑️
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
