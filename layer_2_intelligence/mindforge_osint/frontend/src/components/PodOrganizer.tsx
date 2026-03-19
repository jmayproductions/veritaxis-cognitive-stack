import { useTheme } from '../hooks/useTheme';
import { PodConfig } from '../hooks/usePodManager';

interface PodOrganizerProps {
  pods: PodConfig[];
  onMoveUp: (podId: string) => void;
  onMoveDown: (podId: string) => void;
  onToggleVisibility: (podId: string) => void;
  onReset: () => void;
}

export const PodOrganizer = ({
  pods,
  onMoveUp,
  onMoveDown,
  onToggleVisibility,
  onReset
}: PodOrganizerProps) => {
  const { theme } = useTheme();

  return (
    <div className={`fixed top-20 right-4 z-50 rounded-lg shadow-xl p-4 ${
      theme === "dark" 
        ? "bg-slate-800/95 border border-slate-700" 
        : theme === "neon-noir"
        ? "bg-panel border border-neon-blue glow-blue"
        : "bg-stone-100/95 border border-stone-300"
    }`}>
      <div className="flex items-center justify-between mb-3">
        <h3 className={`text-sm font-bold flex items-center gap-2 ${
          theme === "dark" 
            ? "text-slate-100" 
            : theme === "neon-noir"
            ? "text-neon-green"
            : "text-stone-900"
        }`}>
          <span>🎛️</span>
          <span>Pod Organizer</span>
        </h3>
        <button
          onClick={onReset}
          className={`px-2 py-1 rounded text-xs transition-all ${
            theme === "dark"
              ? "bg-slate-700 text-slate-300 hover:bg-slate-600"
              : theme === "neon-noir"
              ? "bg-transparent border border-neon-pink text-neon-pink hover:bg-neon-pink hover:text-bg-dark"
              : "bg-stone-200 text-stone-700 hover:bg-stone-300"
          }`}
          title="Reset to default order"
        >
          Reset
        </button>
      </div>

      <div className="space-y-2 min-w-[220px]">
        {pods.map((pod, index) => (
          <div
            key={pod.id}
            className={`flex items-center gap-2 p-2 rounded ${
              theme === "dark"
                ? "bg-slate-700/50"
                : theme === "neon-noir"
                ? "bg-bg-panel border border-neon-blue/30"
                : "bg-stone-200/50"
            }`}
          >
            {/* Visibility Toggle */}
            <button
              onClick={() => onToggleVisibility(pod.id)}
              className={`px-1.5 py-1 rounded text-xs transition-all ${
                pod.visible
                  ? theme === "dark"
                    ? "bg-green-600/30 text-green-300"
                    : theme === "neon-noir"
                    ? "bg-transparent border border-neon-green text-neon-green"
                    : "bg-green-200 text-green-800"
                  : theme === "dark"
                    ? "bg-slate-600/30 text-slate-500"
                    : theme === "neon-noir"
                    ? "bg-transparent border border-text-dim text-text-dim"
                    : "bg-stone-300 text-stone-500"
              }`}
              title={pod.visible ? "Hide pod" : "Show pod"}
            >
              {pod.visible ? "👁️" : "👁️‍🗨️"}
            </button>

            {/* Pod Info */}
            <div className="flex-1 flex items-center gap-2">
              <span className="text-sm">{pod.icon}</span>
              <span className={`text-xs font-medium truncate ${
                theme === "dark"
                  ? pod.visible ? "text-slate-200" : "text-slate-500"
                  : theme === "neon-noir"
                  ? pod.visible ? "text-neon-cyan" : "text-text-dim"
                  : pod.visible ? "text-stone-800" : "text-stone-500"
              }`}>
                {pod.title}
              </span>
            </div>

            {/* Move Up/Down Buttons */}
            <div className="flex flex-col gap-0.5">
              <button
                onClick={() => onMoveUp(pod.id)}
                disabled={index === 0}
                className={`px-1.5 py-0.5 rounded text-xs transition-all ${
                  index === 0
                    ? "opacity-30 cursor-not-allowed"
                    : theme === "dark"
                    ? "bg-slate-600 text-slate-300 hover:bg-slate-500"
                    : theme === "neon-noir"
                    ? "bg-transparent border border-neon-blue text-neon-blue hover:bg-neon-blue hover:text-bg-dark"
                    : "bg-stone-300 text-stone-700 hover:bg-stone-400"
                }`}
                title="Move up"
              >
                ▲
              </button>
              <button
                onClick={() => onMoveDown(pod.id)}
                disabled={index === pods.length - 1}
                className={`px-1.5 py-0.5 rounded text-xs transition-all ${
                  index === pods.length - 1
                    ? "opacity-30 cursor-not-allowed"
                    : theme === "dark"
                    ? "bg-slate-600 text-slate-300 hover:bg-slate-500"
                    : theme === "neon-noir"
                    ? "bg-transparent border border-neon-blue text-neon-blue hover:bg-neon-blue hover:text-bg-dark"
                    : "bg-stone-300 text-stone-700 hover:bg-stone-400"
                }`}
                title="Move down"
              >
                ▼
              </button>
            </div>
          </div>
        ))}
      </div>

      <div className={`mt-3 pt-3 border-t text-xs ${
        theme === "dark"
          ? "border-slate-700 text-slate-400"
          : theme === "neon-noir"
          ? "border-neon-blue/30 text-text-secondary"
          : "border-stone-300 text-stone-600"
      }`}>
        <p>💡 Use ▲▼ to reorder pods</p>
        <p>👁️ Click eye to show/hide</p>
      </div>
    </div>
  );
};
