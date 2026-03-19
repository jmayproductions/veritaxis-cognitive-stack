import { motion, AnimatePresence } from "framer-motion";
import { useState } from "react";
import { NodeDossier } from "../types/dossier";
import { NoteIcon } from "./icons/NoteIcon";
import { MediaIcon } from "./icons/MediaIcon";
import { LinkIcon } from "./icons/LinkIcon";
import { TimelineIcon } from "./icons/TimelineIcon";

interface ModuleToggle {
  id: string;
  label: string;
  icon: React.ReactNode;
  content: React.ReactNode;
}

interface DossierToggleProps {
  dossier: NodeDossier;
  onUpdate?: (updates: Partial<NodeDossier>) => void;
}

export const DossierToggle: React.FC<DossierToggleProps> = ({ dossier, onUpdate }) => {
  const [active, setActive] = useState<string | null>(null);

  const modules: ModuleToggle[] = [
    {
      id: "notes",
      label: "Notes",
      icon: <NoteIcon active={active === "notes"} />,
      content: (
        <div className="space-y-2">
          {dossier.notes && dossier.notes.length > 0 ? (
            dossier.notes.slice(0, 3).map((note) => (
              <div key={note.id} className="p-2 bg-[var(--bg)]/50 rounded text-sm">
                <p className="whitespace-pre-wrap">{note.content}</p>
                <span className="text-xs opacity-60">{new Date(note.timestamp).toLocaleString()}</span>
              </div>
            ))
          ) : (
            <p className="text-xs opacity-60 italic">No notes yet...</p>
          )}
        </div>
      ),
    },
    {
      id: "media",
      label: "Media",
      icon: <MediaIcon active={active === "media"} />,
      content: (
        <div className="grid grid-cols-3 gap-2">
          {dossier.media?.images && dossier.media.images.length > 0 ? (
            dossier.media.images.slice(0, 6).map((img, idx) => (
              <img key={idx} src={img} className="media-thumb rounded shadow-subtle w-full h-20 object-cover" alt={`Media ${idx}`} />
            ))
          ) : (
            <p className="col-span-3 text-xs opacity-60 italic">No media yet...</p>
          )}
        </div>
      ),
    },
    {
      id: "links",
      label: "Links",
      icon: <LinkIcon active={active === "links"} />,
      content: (
        <ul className="space-y-1 text-sm">
          {dossier.references && dossier.references.length > 0 ? (
            dossier.references.slice(0, 5).map((ref) => (
              <li key={ref.id}>
                <a href={ref.url} target="_blank" rel="noopener noreferrer" className="dossier-link">
                  {ref.title || ref.url}
                </a>
              </li>
            ))
          ) : (
            <p className="text-xs opacity-60 italic">No links yet...</p>
          )}
        </ul>
      ),
    },
    {
      id: "timeline",
      label: "Timeline",
      icon: <TimelineIcon active={active === "timeline"} />,
      content: (
        <ul className="space-y-1 text-xs">
          {dossier.timeline && dossier.timeline.length > 0 ? (
            dossier.timeline.slice(0, 5).map((event) => (
              <li key={event.id} className="flex items-start gap-2">
                <span className="opacity-60">{new Date(event.timestamp).toLocaleDateString()}</span>
                <span>—</span>
                <span>{event.description}</span>
              </li>
            ))
          ) : (
            <p className="text-xs opacity-60 italic">No timeline events yet...</p>
          )}
        </ul>
      ),
    },
  ];

  return (
    <div className="mt-3">
      {/* Toggle Buttons */}
      <div className="flex flex-wrap gap-2 mb-2">
        {modules.map((m) => (
          <button
            key={m.id}
            className={`button-accent flex items-center gap-1 ${
              active === m.id ? "shadow-glow" : ""
            }`}
            onClick={() => setActive(active === m.id ? null : m.id)}
          >
            {m.icon}
            <span className="text-xs">{m.label}</span>
          </button>
        ))}
      </div>

      {/* Active Module Content */}
      <AnimatePresence mode="wait">
        {active && (
          <motion.div
            key={active}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 6 }}
            transition={{ duration: 0.25 }}
            className="animate-dossierPop shadow-dossier dossier-fade p-3 rounded-md bg-[var(--panel)]/60 border border-[var(--border)]"
          >
            {modules.find((m) => m.id === active)?.content}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
