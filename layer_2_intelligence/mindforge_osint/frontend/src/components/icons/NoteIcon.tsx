export const NoteIcon = ({ active }: { active?: boolean }) => (
  <svg width="18" height="18" viewBox="0 0 24 24"
       className={`transition-all ${active ? "animate-neon" : ""}`}>
    <path d="M5 3h14v18H5z" stroke="var(--accent)" strokeWidth="1.5" fill="none"/>
    <line x1="8" y1="8" x2="16" y2="8" stroke="var(--accent)" strokeWidth="1"/>
    <line x1="8" y1="12" x2="16" y2="12" stroke="var(--accent)" strokeWidth="1"/>
    <line x1="8" y1="16" x2="13" y2="16" stroke="var(--accent)" strokeWidth="1"/>
  </svg>
);
