export const TimelineIcon = ({ active }: { active?: boolean }) => (
  <svg width="18" height="18" viewBox="0 0 24 24"
       className={`transition-all ${active ? "animate-neon" : ""}`}>
    <circle cx="12" cy="12" r="9"
             stroke="var(--accent)" strokeWidth="1.5" fill="none"/>
    <path d="M12 6v6l3 3"
          stroke="var(--accent)" strokeWidth="1.5" fill="none"/>
  </svg>
);
