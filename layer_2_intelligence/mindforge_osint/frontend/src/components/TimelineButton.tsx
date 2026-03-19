import React from "react";

interface TimelineButtonProps {
  onClick: () => void;
}

const TimelineButton: React.FC<TimelineButtonProps> = ({ onClick }) => {
  return (
    <button
      onClick={onClick}
      className="px-3 py-2 bg-indigo-500/20 text-indigo-300 border border-indigo-500/30 rounded-md text-sm font-medium hover:bg-indigo-500/30 transition-all duration-200 flex items-center gap-2"
      title="Open timeline to save/restore investigation snapshots"
    >
      <span>⏰</span>
      <span>Timeline</span>
    </button>
  );
};

export default TimelineButton;