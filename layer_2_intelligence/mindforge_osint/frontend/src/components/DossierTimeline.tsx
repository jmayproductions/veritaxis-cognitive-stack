import React from 'react';
import { useTheme } from '../hooks/useTheme';
import { NodeDossier, DossierTimelineEvent } from '../types/dossier';

interface DossierTimelineProps {
  dossier: NodeDossier;
}

export const DossierTimeline: React.FC<DossierTimelineProps> = ({ dossier }) => {
  const { theme } = useTheme();

  const getEventIcon = (type: DossierTimelineEvent['type']) => {
    switch (type) {
      case 'edit': return '✏️';
      case 'note_added': return '📝';
      case 'media_added': return '📎';
      case 'reference_added': return '🔗';
      case 'tag_added': return '🏷️';
      case 'export': return '💾';
      default: return '📌';
    }
  };

  const getEventColor = (type: DossierTimelineEvent['type']) => {
    switch (type) {
      case 'edit': return theme === 'dark' ? 'text-yellow-400' : 'text-yellow-600';
      case 'note_added': return theme === 'dark' ? 'text-blue-400' : 'text-blue-600';
      case 'media_added': return theme === 'dark' ? 'text-purple-400' : 'text-purple-600';
      case 'reference_added': return theme === 'dark' ? 'text-green-400' : 'text-green-600';
      case 'tag_added': return theme === 'dark' ? 'text-pink-400' : 'text-pink-600';
      case 'export': return theme === 'dark' ? 'text-cyan-400' : 'text-cyan-600';
      default: return theme === 'dark' ? 'text-slate-400' : 'text-stone-600';
    }
  };

  const sortedEvents = [...(dossier.timeline || [])].sort(
    (a, b) => new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
  );

  return (
    <div className="space-y-3">
      <div className={`text-sm font-semibold ${
        theme === 'dark' ? 'text-slate-200' : 'text-stone-800'
      }`}>
        ⏱️ Activity Timeline ({sortedEvents.length} events)
      </div>

      {sortedEvents.length === 0 ? (
        <div className={`text-center py-8 ${
          theme === 'dark' ? 'text-slate-500' : 'text-stone-500'
        }`}>
          <p className="text-sm italic">No timeline events yet...</p>
        </div>
      ) : (
        <div className="relative">
          {/* Timeline line */}
          <div className={`absolute left-4 top-0 bottom-0 w-px ${
            theme === 'dark' ? 'bg-slate-700' : 'bg-stone-300'
          }`} />

          {/* Events */}
          <div className="space-y-3">
            {sortedEvents.map((event, idx) => (
              <div key={event.id} className="relative pl-10">
                {/* Event dot */}
                <div className={`absolute left-2.5 top-2 w-3 h-3 rounded-full border-2 ${
                  theme === 'dark'
                    ? 'bg-slate-900 border-cyan-500'
                    : 'bg-white border-cyan-600'
                }`} />

                {/* Event card */}
                <div className={`rounded-lg p-3 ${
                  theme === 'dark'
                    ? 'bg-slate-800/50 border border-slate-700'
                    : 'bg-stone-100 border border-stone-300'
                }`}>
                  <div className="flex items-start gap-2">
                    <span className="text-lg">{getEventIcon(event.type)}</span>
                    <div className="flex-1">
                      <p className={`text-sm ${
                        theme === 'dark' ? 'text-slate-300' : 'text-stone-700'
                      }`}>
                        {event.description}
                      </p>
                      {event.author && (
                        <p className={`text-xs mt-1 ${
                          theme === 'dark' ? 'text-slate-500' : 'text-stone-500'
                        }`}>
                          by {event.author}
                        </p>
                      )}
                      <p className={`text-xs mt-1 ${getEventColor(event.type)}`}>
                        {new Date(event.timestamp).toLocaleString()}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
