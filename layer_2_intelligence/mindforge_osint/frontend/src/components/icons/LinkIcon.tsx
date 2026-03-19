export const LinkIcon = ({ active }: { active?: boolean }) => (
  <svg width="18" height="18" viewBox="0 0 24 24"
       className={`transition-all ${active ? "animate-neon" : ""}`}>
    <path d="M10 14l-2 2a4 4 0 0 1-5.6-5.6l3-3a4 4 0 0 1 5.6 0"
          stroke="var(--accent)" strokeWidth="1.5" fill="none"/>
    <path d="M14 10l2-2a4 4 0 0 1 5.6 5.6l-3 3a4 4 0 0 1-5.6 0"
          stroke="var(--accent)" strokeWidth="1.5" fill="none"/>
  </svg>
);
