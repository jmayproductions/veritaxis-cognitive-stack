# Node Dossier Integration Guide

## ✅ Completed Integration

The Node Dossier system has been successfully integrated into MindForge OSINT!

### Components Created

All 7 components have been created in `frontend/src/components/`:

1. **NodeDossierPanel.tsx** - Main slide-out drawer with tab navigation
2. **DossierOverview.tsx** - Summary, tags, metadata
3. **DossierNotes.tsx** - Note-taking with markdown support
4. **DossierMedia.tsx** - Image/video/document upload
5. **DossierLinks.tsx** - Social media and reference tracking
6. **DossierTimeline.tsx** - Activity timeline display

### Type Definitions

**types/dossier.ts** contains:
- `NodeDossier` - Main dossier data structure
- `DossierNote` - Note with markdown content
- `DossierReference` - URL references
- `DossierTimelineEvent` - Activity log events
- `DossierTab` - Tab types
- Helper functions for dossier management

### Integration Points

#### 1. App.tsx Changes

**State Added:**
```typescript
const [selectedNodeForDossier, setSelectedNodeForDossier] = useState<string | null>(null);
```

**Dossier Panel Rendering:**
```tsx
{selectedNodeForDossier && (
  <NodeDossierPanel
    nodeId={selectedNodeForDossier}
    nodeName={nodes.find(n => n.id === selectedNodeForDossier)?.data?.label || 'Unknown Node'}
    onClose={() => setSelectedNodeForDossier(null)}
  />
)}
```

**GraphCanvas Integration:**
```tsx
<GraphCanvas onNodeDoubleClick={(nodeId) => setSelectedNodeForDossier(nodeId)} />
```

#### 2. GraphCanvas.tsx Changes

**Props Interface:**
```typescript
interface GraphCanvasProps {
  onNodeDoubleClick?: (nodeId: string) => void;
}
```

**ReactFlow Handler:**
```tsx
<ReactFlow
  // ...other props
  onNodeDoubleClick={(event, node) => {
    onNodeDoubleClick?.(node.id);
  }}
  // ...
>
```

## 🎯 How to Use

### Opening a Dossier

**Double-click any node** on the graph to open its dossier panel.

The panel will slide in from the right with all dossier information.

### Dossier Features

**Overview Tab:**
- Edit node summary
- Add/remove tags
- View creation/update dates
- See counts (notes, media, links, events)

**Notes Tab:**
- Create new notes with markdown
- Edit existing notes
- Pin important notes
- Delete notes
- Notes auto-save every 5 seconds

**Media Tab:**
- Upload images (JPG, PNG, WebP)
- Upload videos (MP4, WebM)
- Upload documents (PDF, DOCX, TXT)
- View images in grid layout
- Click to expand images
- Delete uploaded media

**Links Tab:**
- Add social media links (Twitter, YouTube, Instagram, LinkedIn, Facebook, TikTok)
- Embed tweets and videos
- Add reference URLs
- Categorize references (evidence, news, social, academic, other)
- Delete links

**Timeline Tab:**
- View chronological activity log
- See all dossier events (created, updated, notes added, media uploaded, etc.)
- Events color-coded by type

### Auto-Save

The dossier **auto-saves every 5 seconds** to localStorage.

You'll see a "Saving..." indicator when saving.

Last saved time is shown in the panel header.

### Export

Click the **Export** button to download the dossier as JSON.

Future enhancement: ZIP export with media files included.

### Close Dossier

- Click the ❌ close button
- Press **Escape** key
- Click outside the panel (if enabled)

## 🔧 Technical Details

### Data Persistence

Dossiers are stored in localStorage with key pattern:
```
mindforge_dossier_${nodeId}
```

Each dossier contains:
- Basic metadata (id, name, timestamps)
- Summary text
- Tags array
- Social media links
- Media files (Base64 encoded)
- Notes array
- References array
- Timeline events

### Animation

Powered by **Framer Motion**:
- Slide-in/out animation (420px)
- Smooth tab transitions
- Entrance/exit timing: 0.3s ease-out

### Theme Integration

Supports both themes:
- **Intel Noir** (dark mode) - Dark panels with glowing borders
- **Dossier Grey** (light mode) - Light panels with subtle shadows

### File Upload

Images and documents are converted to **Base64** for localStorage.

Maximum recommended file size: **2MB per file** (localStorage limits)

### Social Media Integration

- **Twitter**: Embedded tweets via `react-twitter-embed`
- **YouTube**: Video players via `react-player`
- ID extraction from full URLs (e.g., youtube.com/watch?v=xxx)

## 📝 Next Steps

### Recommended Enhancements

1. **ZIP Export** - Package JSON + media files into downloadable ZIP
2. **Cloud Sync** - Optional Supabase/Firebase sync for team collaboration
3. **Search** - Full-text search across all dossiers
4. **Relationships** - Link dossiers to show connections
5. **Templates** - Pre-configured dossier templates for common use cases
6. **AI Summary** - Auto-generate dossier briefs from content
7. **Version History** - Track changes over time with diff view
8. **Import** - Restore dossiers from shared ZIP files

### API Endpoints (if adding backend)

```
GET  /api/nodes/:id/dossier     → Get full dossier
POST /api/nodes/:id/dossier     → Save dossier
PATCH /api/nodes/:id/dossier    → Update dossier
DELETE /api/nodes/:id/dossier   → Delete dossier
```

## 🐛 Troubleshooting

### Dossier Not Opening

- Make sure you **double-click** the node (not single click)
- Check browser console for errors
- Verify `selectedNodeForDossier` state is being set

### Auto-Save Not Working

- Check browser localStorage quota
- Clear old dossiers if storage is full
- Verify 5-second interval is running

### Media Upload Fails

- Check file size (keep under 2MB)
- Ensure file type is supported
- Check browser console for Base64 conversion errors

### Theme Not Applied

- Verify `useTheme()` hook is working
- Check CSS variables are defined
- Reload page to refresh theme

## 🎨 Customization

### Change Panel Width

Edit `NodeDossierPanel.tsx`:
```tsx
className="... w-[420px] ..."  // Change 420px to desired width
initial={{ x: 420 }}           // Match animation distance
```

### Change Auto-Save Interval

Edit `NodeDossierPanel.tsx`:
```tsx
const AUTO_SAVE_INTERVAL = 5000;  // Change to desired ms
```

### Add New Tab

1. Create new component (e.g., `DossierRelations.tsx`)
2. Add tab to `DossierTab` type in `types/dossier.ts`
3. Import and render in `NodeDossierPanel.tsx`
4. Add tab button in tab navigation section

## 📚 File Reference

**Core Files:**
- `src/App.tsx` - Main app with dossier state
- `src/components/GraphCanvas.tsx` - Graph with double-click handling
- `src/components/NodeDossierPanel.tsx` - Main dossier panel
- `src/types/dossier.ts` - Type definitions

**Tab Components:**
- `src/components/DossierOverview.tsx`
- `src/components/DossierNotes.tsx`
- `src/components/DossierMedia.tsx`
- `src/components/DossierLinks.tsx`
- `src/components/DossierTimeline.tsx`

**Dependencies:**
- `framer-motion` - Animations
- `react-dropzone` - File uploads
- `react-player` - YouTube embeds
- `react-twitter-embed` - Tweet embeds

---

**Status:** ✅ Fully Integrated and Ready to Use

**Version:** 1.0

**Last Updated:** 2024
