# 🎯 DossierToggle & Animated Icons - Complete Guide

## ✅ Installation Complete

The compact DossierToggle system and animated icon pack have been successfully integrated into MindForge OSINT!

---

## 📦 What Was Created

### New Components (5 files)

**Icon Components** (`src/components/icons/`):
1. **NoteIcon.tsx** - 🗒️ Document with lines
2. **MediaIcon.tsx** - 🖼️ Image gallery icon
3. **LinkIcon.tsx** - 🔗 Chain link icon
4. **TimelineIcon.tsx** - 🕓 Clock/timeline icon
5. **index.ts** - Barrel export for easy imports

**Toggle Component**:
6. **DossierToggle.tsx** - Compact module toggle system

### Updated Files

1. **DossierFX.css** - Added:
   - Icon embossed effect for light mode
   - Icon hover wiggle animation
   - Icon-specific styles

---

## 🎨 Icon Features

### Visual Design

**All Icons:**
- 18x18px compact size
- SVG stroke-based (scalable)
- Use CSS variable `var(--accent)` for theming
- Automatic color adaptation to theme

**Intel Noir (Dark Mode):**
- Cyan stroke color
- Neon glow when active (`animate-neon`)
- High contrast against dark background

**Dossier Grey (Light Mode):**
- Dark accent color
- Embossed drop-shadow effect
- Paper-like subtle depth

### Animation States

**Active State:**
```tsx
<NoteIcon active={true} />
```
- Triggers `animate-neon` class
- 3-second pulsing glow effect
- Only visible in dark mode

**Hover State:**
```tsx
<div className="icon-hover">
  <NoteIcon />
</div>
```
- 5-degree rotation wiggle
- 0.4s duration
- Adds playful interactivity

---

## 🧩 DossierToggle Component

### What It Does

A **compact, toggleable module system** that displays dossier data in bite-sized panels:

- **4 Module Buttons**: Notes, Media, Links, Timeline
- **Click to Toggle**: One module open at a time
- **Smooth Animations**: Framer Motion slide-in/out
- **Theme-Aware**: Automatic dark/light mode styling
- **Auto-Preview**: Shows first 3-6 items from each category

### Component API

```tsx
interface DossierToggleProps {
  dossier: NodeDossier;
  onUpdate?: (updates: Partial<NodeDossier>) => void;
}
```

**Props:**
- `dossier` - The NodeDossier object to display
- `onUpdate` - Optional callback for data changes

### Module Content

Each module shows a preview:

**Notes Module:**
- First 3 notes
- Shows content + timestamp
- Empty state if no notes

**Media Module:**
- First 6 images in grid (3 columns)
- Thumbnail with hover zoom
- Empty state if no images

**Links Module:**
- First 5 references
- Clickable links with titles
- Opens in new tab

**Timeline Module:**
- First 5 events
- Date + description
- Chronological order

---

## 🚀 Usage Examples

### Basic Usage

```tsx
import { DossierToggle } from './components/DossierToggle';

// In your component
<DossierToggle dossier={nodeDossier} />
```

### With Update Callback

```tsx
<DossierToggle 
  dossier={nodeDossier}
  onUpdate={(updates) => {
    console.log('Dossier updated:', updates);
    saveDossier({ ...nodeDossier, ...updates });
  }}
/>
```

### Inside Node Card

```tsx
export const NodeCard = ({ nodeId }: { nodeId: string }) => {
  const dossier = useDossier(nodeId);
  
  return (
    <div className="p-4 bg-[var(--panel)] rounded-lg shadow-dossier">
      <h3>{dossier.name}</h3>
      <p className="text-sm opacity-70">{dossier.summary}</p>
      
      <DossierToggle dossier={dossier} />
    </div>
  );
};
```

### Inside Existing DossierPanel

Add to `DossierOverview.tsx` or any tab for quick access:

```tsx
import { DossierToggle } from './DossierToggle';

export const DossierOverview = ({ dossier, onUpdate }) => (
  <div>
    <h3>Quick Actions</h3>
    <DossierToggle dossier={dossier} onUpdate={onUpdate} />
    
    {/* Rest of overview content */}
  </div>
);
```

---

## 🎯 Icon Usage Examples

### Direct Import

```tsx
import { NoteIcon, MediaIcon, LinkIcon, TimelineIcon } from './components/icons';

// Basic usage
<NoteIcon />

// With active state
<NoteIcon active={isActive} />

// With hover animation
<div className="icon-hover">
  <MediaIcon />
</div>
```

### In Buttons

```tsx
<button className="button-accent">
  <MediaIcon active={activeTab === 'media'} />
  <span className="ml-2">Media</span>
</button>
```

### Custom Styling

```tsx
// Larger size
<div className="scale-150">
  <TimelineIcon />
</div>

// Custom color (override --accent)
<div style={{ '--accent': 'red' } as React.CSSProperties}>
  <LinkIcon />
</div>
```

---

## 🎨 Styling & Customization

### Change Icon Size

Edit each icon component's SVG:
```tsx
<svg width="24" height="24" viewBox="0 0 24 24">
  {/* Keep viewBox at 24 24 for proper scaling */}
</svg>
```

### Change Glow Color

Edit `DossierFX.css`:
```css
.animate-neon {
  animation: neonPulse 3s ease-in-out infinite;
}

@keyframes neonPulse {
  0%, 100% { 
    box-shadow: 0 0 4px rgba(255,0,255,0.4);  /* Magenta glow */
  }
  50% { 
    box-shadow: 0 0 12px rgba(255,0,255,0.6); 
  }
}
```

### Adjust Toggle Animation Speed

In `DossierToggle.tsx`:
```tsx
<motion.div
  transition={{ duration: 0.15 }}  // Faster (was 0.25)
>
```

### Add New Module

In `DossierToggle.tsx`:
```tsx
const modules: ModuleToggle[] = [
  // ...existing modules
  {
    id: "tags",
    label: "Tags",
    icon: <TagIcon active={active === "tags"} />,
    content: (
      <div className="flex flex-wrap gap-2">
        {dossier.tags?.map(tag => (
          <span key={tag} className="px-2 py-1 bg-[var(--accent)]/20 rounded text-xs">
            {tag}
          </span>
        ))}
      </div>
    )
  }
];
```

---

## 🔥 Advanced Features

### Module State Persistence

Save which module is open:

```tsx
const [active, setActive] = useState<string | null>(() => {
  return localStorage.getItem(`dossier-toggle-${dossier.id}`) || null;
});

useEffect(() => {
  if (active) {
    localStorage.setItem(`dossier-toggle-${dossier.id}`, active);
  }
}, [active, dossier.id]);
```

### Keyboard Shortcuts

Add hotkeys for each module:

```tsx
useEffect(() => {
  const handleKey = (e: KeyboardEvent) => {
    if (e.ctrlKey || e.metaKey) {
      switch(e.key) {
        case 'n': setActive('notes'); break;
        case 'm': setActive('media'); break;
        case 'l': setActive('links'); break;
        case 't': setActive('timeline'); break;
      }
    }
  };
  
  window.addEventListener('keydown', handleKey);
  return () => window.removeEventListener('keydown', handleKey);
}, []);
```

### Multi-Module View

Allow multiple modules open at once:

```tsx
const [activeModules, setActiveModules] = useState<string[]>([]);

const toggleModule = (id: string) => {
  setActiveModules(prev => 
    prev.includes(id) 
      ? prev.filter(m => m !== id)
      : [...prev, id]
  );
};
```

### Export with Toggle

Add export button alongside toggles:

```tsx
<div className="flex flex-wrap gap-2 mb-2">
  {modules.map((m) => (
    <button key={m.id} /* ... */ />
  ))}
  
  {/* Export button */}
  <button 
    className="button-accent"
    onClick={() => exportDossierZip(dossier)}
  >
    📦 Export ZIP
  </button>
</div>
```

---

## 📊 Visual Flow

```
User clicks "Media" button
  ↓
Icon glows with animate-neon (dark mode)
  ↓
Active module content slides in (0.25s)
  ↓
Shows first 6 images in grid
  ↓
Images have media-thumb hover zoom
  ↓
User clicks "Notes" button
  ↓
Media content slides out
  ↓
Notes content slides in
  ↓
Shows first 3 notes with timestamps
```

---

## 🎭 Theme Behavior

### Intel Noir (Dark Mode)

**Icons:**
- Cyan stroke (`var(--accent)`)
- Neon glow when active
- High contrast

**Toggles:**
- Dark panel background
- Cyan highlights
- Shadow glow on active

**Content:**
- Dark card backgrounds
- Cyan accents on links
- Glowing media thumbs

### Dossier Grey (Light Mode)

**Icons:**
- Dark stroke
- Embossed drop-shadow
- Subtle depth

**Toggles:**
- Light panel background
- Paper-like texture
- Subtle shadows

**Content:**
- White/light cards
- Dark accents
- Clean, professional look

---

## ✅ Testing Checklist

### Icon Tests
- [ ] Icons render at 18x18px
- [ ] Icons use correct accent color
- [ ] Active icons glow in dark mode
- [ ] Icons have embossed effect in light mode
- [ ] Hover wiggle works when using `.icon-hover`

### Toggle Tests
- [ ] All 4 module buttons appear
- [ ] Clicking toggles module content open/closed
- [ ] Only one module open at a time
- [ ] Content slides in smoothly (0.25s)
- [ ] Active button has glow effect
- [ ] Empty states show correctly

### Theme Tests
- [ ] Toggle panel colors match theme
- [ ] Icons adapt to theme colors
- [ ] Animations work in both themes
- [ ] Transitions are smooth when switching themes

### Content Tests
- [ ] Notes show first 3 entries
- [ ] Media shows first 6 images in grid
- [ ] Links show first 5 references
- [ ] Timeline shows first 5 events
- [ ] All links open in new tab
- [ ] Images have hover zoom

---

## 🔧 Troubleshooting

### Icons Not Glowing

**Check:**
1. `active` prop is passed correctly
2. Theme is set to dark mode
3. `animate-neon` class is in DossierFX.css
4. CSS variable `--accent` is defined

### Embossed Effect Not Showing

**Check:**
1. Theme is set to light mode
2. SVG filter is in DossierFX.css
3. `[data-theme="light"]` attribute exists on body

### Toggle Content Not Animating

**Check:**
1. Framer Motion is installed
2. `AnimatePresence` wraps content
3. `mode="wait"` is set on AnimatePresence
4. `key` prop changes with active state

### Module Content Empty

**Check:**
1. Dossier data is loaded correctly
2. Arrays exist in dossier object
3. Array lengths are > 0
4. Empty state messages appear

---

## 🚀 Production Tips

### Performance

- Icons are lightweight SVGs (~1KB each)
- Animations use GPU acceleration
- Content only renders when module is active
- Limited previews (3-6 items max)

### Accessibility

Add ARIA labels:
```tsx
<button 
  aria-label={`Toggle ${m.label} module`}
  aria-pressed={active === m.id}
>
```

### Mobile Responsive

Adjust button layout for small screens:
```tsx
<div className="flex flex-wrap gap-2 mb-2 md:flex-nowrap">
```

---

## 📈 Next Level Enhancements

### Add Sound Effects

```tsx
const playToggleSound = () => {
  new Audio('/sounds/toggle.mp3').play();
};

onClick={() => {
  playToggleSound();
  setActive(m.id);
}}
```

### Add Loading States

```tsx
{isLoading ? (
  <div className="animate-pulse">Loading...</div>
) : (
  <DossierToggle dossier={dossier} />
)}
```

### Add Edit Mode

```tsx
const [editMode, setEditMode] = useState(false);

{editMode ? (
  <textarea /* inline edit */ />
) : (
  <DossierToggle dossier={dossier} />
)}
```

---

## 🎯 Summary

**DossierToggle provides:**
✅ Compact module access  
✅ Beautiful animations  
✅ Theme-aware styling  
✅ Animated SVG icons  
✅ One-click data preview  
✅ Production-ready code  

**Use it when you need:**
- Quick dossier previews
- Space-efficient UI
- Inline module access
- Professional icon set
- Living, breathing interface

**Your nodes now have:**
- Intelligence-grade visual design
- Forensic precision icons
- Smooth, cinematic animations
- Paper-to-pixel theme transitions

---

**Ready to toggle! 🎉**
