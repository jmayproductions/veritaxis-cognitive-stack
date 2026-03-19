import React, { useState } from 'react';
import { useTheme } from '../hooks/useTheme';
import { NodeDossier, DossierNote, addTimelineEvent } from '../types/dossier';

interface DossierNotesProps {
  dossier: NodeDossier;
  onUpdate: (updates: Partial<NodeDossier>) => void;
}

export const DossierNotes: React.FC<DossierNotesProps> = ({ dossier, onUpdate }) => {
  const { theme } = useTheme();
  const [isAdding, setIsAdding] = useState(false);
  const [newNoteContent, setNewNoteContent] = useState('');
  const [editingNoteId, setEditingNoteId] = useState<string | null>(null);
  const [editContent, setEditContent] = useState('');

  const handleAddNote = () => {
    if (!newNoteContent.trim()) return;

    const newNote: DossierNote = {
      id: `note_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
      author: 'Analyst', // TODO: Get from user context
      content: newNoteContent,
      timestamp: new Date().toISOString(),
      tags: [],
      isPinned: false
    };

    const updatedDossier = addTimelineEvent(
      { ...dossier, notes: [...dossier.notes, newNote] },
      'note_added',
      `Note added: "${newNoteContent.substring(0, 50)}${newNoteContent.length > 50 ? '...' : ''}"`
    );

    onUpdate({ 
      notes: updatedDossier.notes,
      timeline: updatedDossier.timeline
    });
    setNewNoteContent('');
    setIsAdding(false);
  };

  const handleEditNote = (noteId: string) => {
    const note = dossier.notes.find(n => n.id === noteId);
    if (note) {
      setEditingNoteId(noteId);
      setEditContent(note.content);
    }
  };

  const handleSaveEdit = () => {
    if (!editingNoteId) return;

    const updatedNotes = dossier.notes.map(note =>
      note.id === editingNoteId
        ? { ...note, content: editContent, lastEdited: new Date().toISOString() }
        : note
    );

    onUpdate({ notes: updatedNotes });
    setEditingNoteId(null);
    setEditContent('');
  };

  const handleDeleteNote = (noteId: string) => {
    if (!confirm('Delete this note?')) return;

    onUpdate({ notes: dossier.notes.filter(n => n.id !== noteId) });
  };

  const handleTogglePin = (noteId: string) => {
    const updatedNotes = dossier.notes.map(note =>
      note.id === noteId ? { ...note, isPinned: !note.isPinned } : note
    );
    onUpdate({ notes: updatedNotes });
  };

  // Sort notes: pinned first, then by date
  const sortedNotes = [...dossier.notes].sort((a, b) => {
    if (a.isPinned && !b.isPinned) return -1;
    if (!a.isPinned && b.isPinned) return 1;
    return new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime();
  });

  return (
    <div className="space-y-3">
      {/* Add Note Button */}
      {!isAdding && (
        <button
          onClick={() => setIsAdding(true)}
          className={`w-full px-4 py-3 rounded-lg border-2 border-dashed text-sm font-medium transition-colors ${
            theme === 'dark'
              ? 'border-slate-600 text-slate-400 hover:border-cyan-500 hover:text-cyan-400 hover:bg-cyan-500/10'
              : 'border-stone-400 text-stone-600 hover:border-cyan-600 hover:text-cyan-700 hover:bg-cyan-600/10'
          }`}
        >
          + Add New Note
        </button>
      )}

      {/* New Note Form */}
      {isAdding && (
        <div className={`rounded-lg p-4 ${
          theme === 'dark' 
            ? 'bg-slate-800/70 border border-slate-600' 
            : 'bg-stone-100 border border-stone-300'
        }`}>
          <textarea
            value={newNoteContent}
            onChange={(e) => setNewNoteContent(e.target.value)}
            placeholder="Write your note... (Markdown supported)"
            className={`w-full min-h-[120px] px-3 py-2 rounded text-sm mb-3 ${
              theme === 'dark'
                ? 'bg-slate-900 border border-slate-600 text-slate-200'
                : 'bg-white border border-stone-300 text-stone-800'
            }`}
            autoFocus
          />
          <div className="flex gap-2">
            <button
              onClick={handleAddNote}
              disabled={!newNoteContent.trim()}
              className={`px-3 py-1.5 rounded text-xs font-medium transition-colors ${
                newNoteContent.trim()
                  ? theme === 'dark'
                    ? 'bg-green-600/20 text-green-300 hover:bg-green-600/30'
                    : 'bg-green-600/80 text-white hover:bg-green-700/80'
                  : theme === 'dark'
                    ? 'bg-slate-700 text-slate-500 cursor-not-allowed'
                    : 'bg-stone-300 text-stone-500 cursor-not-allowed'
              }`}
            >
              💾 Save Note
            </button>
            <button
              onClick={() => {
                setIsAdding(false);
                setNewNoteContent('');
              }}
              className={`px-3 py-1.5 rounded text-xs font-medium ${
                theme === 'dark'
                  ? 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                  : 'bg-stone-300 text-stone-700 hover:bg-stone-400'
              }`}
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      {/* Notes List */}
      {sortedNotes.length === 0 ? (
        <div className={`text-center py-8 ${
          theme === 'dark' ? 'text-slate-500' : 'text-stone-500'
        }`}>
          <p className="text-sm italic">No notes yet...</p>
        </div>
      ) : (
        sortedNotes.map(note => (
          <div
            key={note.id}
            className={`rounded-lg p-4 ${
              note.isPinned
                ? theme === 'dark'
                  ? 'bg-yellow-900/20 border-2 border-yellow-600/40'
                  : 'bg-yellow-50 border-2 border-yellow-400/50'
                : theme === 'dark'
                  ? 'bg-slate-800/50 border border-slate-700'
                  : 'bg-stone-100 border border-stone-300'
            }`}
          >
            {editingNoteId === note.id ? (
              <>
                <textarea
                  value={editContent}
                  onChange={(e) => setEditContent(e.target.value)}
                  className={`w-full min-h-[100px] px-3 py-2 rounded text-sm mb-2 ${
                    theme === 'dark'
                      ? 'bg-slate-900 border border-slate-600 text-slate-200'
                      : 'bg-white border border-stone-300 text-stone-800'
                  }`}
                />
                <div className="flex gap-2">
                  <button
                    onClick={handleSaveEdit}
                    className={`px-2 py-1 rounded text-xs font-medium ${
                      theme === 'dark'
                        ? 'bg-green-600/20 text-green-300 hover:bg-green-600/30'
                        : 'bg-green-600/80 text-white hover:bg-green-700/80'
                    }`}
                  >
                    Save
                  </button>
                  <button
                    onClick={() => setEditingNoteId(null)}
                    className={`px-2 py-1 rounded text-xs font-medium ${
                      theme === 'dark'
                        ? 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                        : 'bg-stone-300 text-stone-700 hover:bg-stone-400'
                    }`}
                  >
                    Cancel
                  </button>
                </div>
              </>
            ) : (
              <>
                <div className="flex items-start justify-between mb-2">
                  <div className="flex items-center gap-2">
                    {note.isPinned && <span title="Pinned">📌</span>}
                    <span className={`text-xs font-medium ${
                      theme === 'dark' ? 'text-cyan-400' : 'text-cyan-600'
                    }`}>
                      {note.author}
                    </span>
                  </div>
                  <div className="flex gap-1">
                    <button
                      onClick={() => handleTogglePin(note.id)}
                      className={`text-xs px-1.5 py-0.5 rounded ${
                        theme === 'dark'
                          ? 'hover:bg-slate-700 text-slate-400'
                          : 'hover:bg-stone-300 text-stone-600'
                      }`}
                      title={note.isPinned ? 'Unpin' : 'Pin'}
                    >
                      {note.isPinned ? '📍' : '📌'}
                    </button>
                    <button
                      onClick={() => handleEditNote(note.id)}
                      className={`text-xs px-1.5 py-0.5 rounded ${
                        theme === 'dark'
                          ? 'hover:bg-slate-700 text-slate-400'
                          : 'hover:bg-stone-300 text-stone-600'
                      }`}
                      title="Edit"
                    >
                      ✏️
                    </button>
                    <button
                      onClick={() => handleDeleteNote(note.id)}
                      className={`text-xs px-1.5 py-0.5 rounded ${
                        theme === 'dark'
                          ? 'hover:bg-red-900/20 text-red-400'
                          : 'hover:bg-red-100 text-red-600'
                      }`}
                      title="Delete"
                    >
                      🗑️
                    </button>
                  </div>
                </div>

                <p className={`text-sm whitespace-pre-wrap mb-2 ${
                  theme === 'dark' ? 'text-slate-300' : 'text-stone-700'
                }`}>
                  {note.content}
                </p>

                <div className={`text-xs ${
                  theme === 'dark' ? 'text-slate-500' : 'text-stone-500'
                }`}>
                  {new Date(note.timestamp).toLocaleString()}
                  {note.lastEdited && (
                    <span className="ml-2 italic">
                      (edited {new Date(note.lastEdited).toLocaleString()})
                    </span>
                  )}
                </div>
              </>
            )}
          </div>
        ))
      )}
    </div>
  );
};
