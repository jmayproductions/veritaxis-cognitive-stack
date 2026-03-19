import { useTheme } from "../hooks/useTheme";

const ThemeToggle = () => {
  const { theme, toggleTheme } = useTheme();

  return (
    <button
      onClick={toggleTheme}
      className={`
        relative px-4 py-2 rounded-lg text-sm font-medium transition-all duration-300
        flex items-center gap-3 border-2 backdrop-blur-sm hover:scale-105 active:scale-95
        ${theme === "dark" 
          ? "bg-slate-800/80 text-slate-200 border-cyan-500/40 hover:border-cyan-500/80 hover:shadow-lg hover:shadow-cyan-500/20" 
          : "bg-stone-200/80 text-stone-800 border-blue-600/40 hover:border-blue-600/80 hover:shadow-lg hover:shadow-blue-600/20"
        }
      `}
      title={`Switch to ${theme === "dark" ? "Dossier Grey" : "Intel Noir"} mode`}
    >
      <div className="flex items-center gap-2 transition-all duration-300">
        {theme === "dark" ? (
          <>
            <span className="text-lg">☀️</span> 
            <span className="font-semibold">Dossier Grey</span>
          </>
        ) : (
          <>
            <span className="text-lg">🌙</span> 
            <span className="font-semibold">Intel Noir</span>
          </>
        )}
      </div>
      
      {/* Animated background indicator */}
      <div
        className={`
          absolute inset-0 rounded-lg opacity-10 transition-all duration-300
          ${theme === "dark" ? "bg-gradient-to-r from-cyan-400 to-blue-400" : "bg-gradient-to-r from-blue-600 to-indigo-600"}
        `}
      />
    </button>
  );
};

export default ThemeToggle;