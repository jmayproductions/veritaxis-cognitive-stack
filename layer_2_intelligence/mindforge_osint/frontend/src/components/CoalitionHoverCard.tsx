import React from "react";
import { motion } from "framer-motion";
import { Coalition } from "../types/coalition";
import { useTheme } from "../hooks/useTheme";

interface CoalitionHoverCardProps {
  coalition: Coalition;
  position?: { x: number; y: number };
  isPinned?: boolean;
}

/**
 * INTEL HOVERCARD COMPONENT
 * 
 * Contextual dossier overlay for coalition/fence metadata.
 * Surfaces intelligence about clusters, their goals, members, and verification status.
 */
export const CoalitionHoverCard: React.FC<CoalitionHoverCardProps> = ({ 
  coalition, 
  position,
  isPinned = false 
}) => {
  const { theme } = useTheme();

  // Type color mapping
  const getTypeColor = (type: Coalition["type"]) => {
    const colors = {
      political: theme === "dark" ? "text-blue-400" : "text-blue-600",
      religious: theme === "dark" ? "text-purple-400" : "text-purple-600",
      financial: theme === "dark" ? "text-green-400" : "text-green-600",
      media: theme === "dark" ? "text-orange-400" : "text-orange-600",
      military: theme === "dark" ? "text-red-400" : "text-red-600",
      hybrid: theme === "dark" ? "text-cyan-400" : "text-cyan-600",
    };
    return colors[type];
  };

  // Confidence color
  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return theme === "dark" ? "text-green-400" : "text-green-600";
    if (confidence >= 0.5) return theme === "dark" ? "text-yellow-400" : "text-yellow-600";
    return theme === "dark" ? "text-red-400" : "text-red-600";
  };

  const confidencePercent = Math.round(coalition.confidence * 100);

  // Position styling
  const positionStyle = position 
    ? { 
        position: "fixed" as const, 
        left: position.x + 20, 
        top: position.y - 100,
        maxWidth: "20rem"
      }
    : { 
        position: "absolute" as const, 
        top: 16, 
        right: 16,
        maxWidth: "20rem"
      };

  return (
    <motion.div
      initial={{ opacity: 0, y: 6, scale: 0.95 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      exit={{ opacity: 0, y: 6, scale: 0.95 }}
      transition={{ duration: 0.2, ease: "easeOut" }}
      style={positionStyle}
      className={`z-50 p-4 rounded-xl shadow-2xl backdrop-blur-md border-2 transition-all duration-200 ${
        theme === "dark"
          ? "bg-slate-900/95 border-cyan-500/30 shadow-cyan-500/10"
          : "bg-stone-50/95 border-stone-400/50 shadow-stone-900/20"
      } ${isPinned ? "ring-2 ring-cyan-400/50" : ""}`}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-2">
        <h3 className={`text-lg font-bold ${getTypeColor(coalition.type)} leading-tight`}>
          {coalition.name}
        </h3>
        {isPinned && (
          <div className={`text-xs px-2 py-0.5 rounded ${
            theme === "dark" ? "bg-cyan-500/20 text-cyan-300" : "bg-cyan-600/20 text-cyan-700"
          }`}>
            📌 PINNED
          </div>
        )}
      </div>

      {/* Type & Confidence Badge */}
      <div className="flex items-center gap-2 mb-3">
        <span className={`text-xs uppercase font-semibold tracking-wide ${
          theme === "dark" ? "text-slate-400" : "text-stone-600"
        }`}>
          {coalition.type} coalition
        </span>
        <span className="text-slate-500 dark:text-slate-600">•</span>
        <span className={`text-xs font-bold ${getConfidenceColor(coalition.confidence)}`}>
          {confidencePercent}% verified
        </span>
      </div>

      {/* Confidence Bar */}
      <div className={`w-full h-1.5 rounded-full mb-3 overflow-hidden ${
        theme === "dark" ? "bg-slate-700" : "bg-stone-300"
      }`}>
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${confidencePercent}%` }}
          transition={{ duration: 0.5, ease: "easeOut" }}
          className={`h-full rounded-full ${
            coalition.confidence >= 0.8 
              ? "bg-gradient-to-r from-green-500 to-green-400"
              : coalition.confidence >= 0.5
                ? "bg-gradient-to-r from-yellow-500 to-yellow-400"
                : "bg-gradient-to-r from-red-500 to-red-400"
          }`}
        />
      </div>

      {/* Summary */}
      <p className={`text-sm mb-3 leading-relaxed ${
        theme === "dark" ? "text-slate-300" : "text-stone-700"
      }`}>
        {coalition.summary}
      </p>

      {/* Operational Details */}
      {coalition.operationalScope && (
        <div className={`text-xs mb-2 ${
          theme === "dark" ? "text-slate-400" : "text-stone-600"
        }`}>
          <span className="font-semibold">Operational Scope:</span> {coalition.operationalScope}
        </div>
      )}

      {coalition.region && (
        <div className={`text-xs mb-2 ${
          theme === "dark" ? "text-slate-400" : "text-stone-600"
        }`}>
          <span className="font-semibold">Region:</span> {coalition.region}
        </div>
      )}

      {coalition.ideology && (
        <div className={`text-xs mb-3 ${
          theme === "dark" ? "text-slate-400" : "text-stone-600"
        }`}>
          <span className="font-semibold">Ideology:</span> {coalition.ideology}
        </div>
      )}

      {/* Primary Goals */}
      {coalition.goals && coalition.goals.length > 0 && (
        <div className="mb-3">
          <div className={`text-xs font-semibold mb-1.5 uppercase tracking-wide ${
            theme === "dark" ? "text-slate-400" : "text-stone-600"
          }`}>
            Primary Goals
          </div>
          <ul className={`text-xs space-y-1 ${
            theme === "dark" ? "text-slate-300" : "text-stone-700"
          }`}>
            {coalition.goals.slice(0, 3).map((goal, i) => (
              <li key={i} className="flex items-start">
                <span className={`mr-2 ${getTypeColor(coalition.type)}`}>▸</span>
                <span className="flex-1">{goal}</span>
              </li>
            ))}
            {coalition.goals.length > 3 && (
              <li className={`text-xs italic ${
                theme === "dark" ? "text-slate-500" : "text-stone-500"
              }`}>
                +{coalition.goals.length - 3} more...
              </li>
            )}
          </ul>
        </div>
      )}

      {/* Members Count */}
      <div className={`text-xs mb-3 px-3 py-2 rounded-lg ${
        theme === "dark" 
          ? "bg-slate-800/50 text-slate-300 border border-slate-700" 
          : "bg-stone-200/50 text-stone-700 border border-stone-300"
      }`}>
        <span className="font-semibold">Known Members:</span> {coalition.members.length} entities
      </div>

      {/* Last Verified */}
      {coalition.lastVerified && (
        <div className={`text-xs mb-3 ${
          theme === "dark" ? "text-slate-500" : "text-stone-500"
        }`}>
          <span className="font-semibold">Last Verified:</span> {coalition.lastVerified}
        </div>
      )}

      {/* Sources */}
      {coalition.sources && coalition.sources.length > 0 && (
        <div className={`text-xs pt-3 border-t ${
          theme === "dark" ? "border-slate-700 text-slate-400" : "border-stone-300 text-stone-600"
        }`}>
          <span className="font-semibold">Sources:</span>{" "}
          <div className="mt-1 space-y-1">
            {coalition.sources.slice(0, 2).map((source, i) => (
              <a
                key={i}
                href={source.url}
                target="_blank"
                rel="noopener noreferrer"
                className={`block underline transition-colors ${
                  theme === "dark" 
                    ? "text-cyan-400 hover:text-cyan-300" 
                    : "text-cyan-600 hover:text-cyan-700"
                }`}
              >
                {source.title}
              </a>
            ))}
            {coalition.sources.length > 2 && (
              <span className={theme === "dark" ? "text-slate-500" : "text-stone-500"}>
                +{coalition.sources.length - 2} more sources
              </span>
            )}
          </div>
        </div>
      )}

      {/* Footer Indicator */}
      <div className={`mt-3 pt-3 border-t text-center text-xs ${
        theme === "dark" ? "border-slate-700 text-slate-600" : "border-stone-300 text-stone-500"
      }`}>
        {isPinned ? "Click outside to unpin" : "Click fence to pin dossier"}
      </div>
    </motion.div>
  );
};
