import { useTheme } from "../hooks/useTheme";

interface ThemeSelectorProps {
  className?: string;
}

export const ThemeSelector = ({ className = "" }: ThemeSelectorProps) => {
  const { theme, setTheme } = useTheme();

  const themes = [
    { id: "dark", name: "Dark", icon: "🌙" },
    { id: "light", name: "Light", icon: "☀️" },
    { id: "neon-noir", name: "Neon Noir", icon: "🌆" }
  ] as const;

  return (
    <div className={`flex gap-2 items-center ${className}`}>
      <span className="text-sm font-medium opacity-70">Theme:</span>
      <div className="flex gap-1 bg-slate-800/50 rounded-lg p-1">
        {themes.map((t) => (
          <button
            key={t.id}
            onClick={() => setTheme(t.id as "dark" | "light" | "neon-noir")}
            className={`
              px-3 py-1.5 rounded text-sm font-medium transition-all
              flex items-center gap-2
              ${theme === t.id 
                ? "bg-green-500 text-slate-900 shadow-lg shadow-green-500/50" 
                : "text-slate-300 hover:bg-slate-700/50 hover:text-white"
              }
            `}
            title={`Switch to ${t.name} theme`}
          >
            <span className="text-base">{t.icon}</span>
            <span className="hidden sm:inline">{t.name}</span>
          </button>
        ))}
      </div>
    </div>
  );
};
