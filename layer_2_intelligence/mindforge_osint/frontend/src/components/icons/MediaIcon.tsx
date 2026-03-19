export const MediaIcon = ({ active }: { active?: boolean }) => (
  <svg width="18" height="18" viewBox="0 0 24 24"
       className={`transition-all ${active ? "animate-neon" : ""}`}>
    <rect x="3" y="3" width="18" height="18" rx="2"
          stroke="var(--accent)" strokeWidth="1.5" fill="none"/>
    <circle cx="9" cy="9" r="2" stroke="var(--accent)" strokeWidth="1"/>
    <path d="M3 17l5-5 4 4 3-3 6 6z"
          stroke="var(--accent)" strokeWidth="1" fill="none"/>
  </svg>
);
