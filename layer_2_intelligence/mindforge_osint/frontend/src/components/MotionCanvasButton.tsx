import React from "react";

interface MotionCanvasButtonProps {
  onClick: () => void;
}

const MotionCanvasButton: React.FC<MotionCanvasButtonProps> = ({ onClick }) => {
  return (
    <button
      onClick={onClick}
      className="px-3 py-2 bg-pink-500/20 text-pink-300 border border-pink-500/30 rounded-md text-sm font-medium hover:bg-pink-500/30 transition-all duration-200 flex items-center gap-2"
      title="Open motion canvas for cinematic investigation presentations"
    >
      <span>🎬</span>
      <span>Motion</span>
    </button>
  );
};

export default MotionCanvasButton;