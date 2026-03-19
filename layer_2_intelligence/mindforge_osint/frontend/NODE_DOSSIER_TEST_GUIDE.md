# 🧪 Node Dossier - Quick Test Guide

## How to Test the Node Dossier Feature

### 1. Start the Application

```bash
cd "s:\dev\mind forge\mindforge-osint-v01.3\frontend"
npm run dev
```

Open browser to `http://localhost:5173`

### 2. Create a Test Node

1. Click any node creation button in the left pod (e.g., "Person", "Organization", "Event")
2. A new node will appear on the canvas

### 3. Open the Dossier

**Double-click the node** you just created.

The dossier panel should slide in from the right.

### 4. Test Each Tab

#### ✅ Overview Tab

- [ ] Click on summary text → Edit the summary
- [ ] Click "Save" → Summary updates
- [ ] Type in tag input → Add a tag
- [ ] Press Enter → Tag appears
- [ ] Click ❌ on a tag → Tag is removed
- [ ] Check metadata section → Shows creation date, counts

#### ✅ Notes Tab

- [ ] Type in "New Note" textarea
- [ ] Click "Add Note" → Note appears in list
- [ ] Click 📌 pin icon → Note moves to top
- [ ] Click ✏️ edit icon → Edit mode activates
- [ ] Modify text and save → Note updates
- [ ] Click 🗑️ delete → Note is removed

#### ✅ Media Tab

- [ ] Drag & drop an image file → Upload shows in grid
- [ ] Click "Select Image" → File picker opens
- [ ] Upload image → Appears in grid
- [ ] Click image → Lightbox view opens
- [ ] Click ❌ on media item → Item is deleted
- [ ] Try video (MP4) → Uploads successfully
- [ ] Try document (PDF) → Uploads successfully

#### ✅ Links Tab

**Social Media:**
- [ ] Paste Twitter URL → Click "Add Twitter"
- [ ] Tweet embeds properly
- [ ] Paste YouTube URL → Click "Add YouTube"
- [ ] Video player appears
- [ ] Try Instagram, LinkedIn, Facebook, TikTok

**References:**
- [ ] Enter title and URL
- [ ] Select category
- [ ] Click "Add Reference" → Link appears
- [ ] Click 🗑️ → Reference removed

#### ✅ Timeline Tab

- [ ] View timeline → Shows "Dossier created" event
- [ ] Add a note → Timeline shows "Note added"
- [ ] Upload media → Timeline shows "Media added"
- [ ] Events are chronologically ordered
- [ ] Color-coding matches event types

### 5. Test Auto-Save

1. Make a change (e.g., add a note)
2. Watch top-right corner → "Saving..." appears
3. Wait 5 seconds
4. Should show "Last saved: X seconds ago"
5. Refresh the page
6. Double-click node again
7. Changes should persist ✅

### 6. Test Export

1. Click "Export" button in header
2. JSON file should download
3. Open JSON file
4. Verify it contains:
   - Node name
   - Summary
   - Tags
   - Notes
   - Media (Base64)
   - Social links
   - Timeline events

### 7. Test Close

- [ ] Click ❌ button → Panel closes
- [ ] Re-open dossier → Click Escape key → Panel closes
- [ ] Re-open dossier → Double-click canvas → Panel stays open

### 8. Test Multi-Node Workflow

1. Create 3 different nodes
2. Double-click Node 1 → Add summary and tags
3. Close dossier
4. Double-click Node 2 → Add notes
5. Close dossier
6. Double-click Node 3 → Upload media
7. Close dossier
8. Re-open Node 1 → Summary and tags should be there ✅
9. Re-open Node 2 → Notes should be there ✅
10. Re-open Node 3 → Media should be there ✅

### 9. Test Theme Switching

1. Open a dossier
2. Toggle theme (dark ↔ light)
3. Panel colors should update
4. Text remains readable
5. Buttons have proper contrast

### 10. Stress Test

1. Add 20 notes
2. Upload 10 images
3. Add all 6 social media types
4. Add 15 references
5. Check timeline has all events
6. Export → JSON file size reasonable?
7. Auto-save still works?

## Expected Behavior Checklist

### Visual

- [ ] Panel slides in smoothly (0.3s animation)
- [ ] Width is 420px
- [ ] Tabs are clearly visible
- [ ] Active tab is highlighted
- [ ] Theme colors match Intel Noir/Dossier Grey

### Functionality

- [ ] Double-click opens dossier
- [ ] All tabs are clickable
- [ ] All CRUD operations work (Create, Read, Update, Delete)
- [ ] Auto-save every 5 seconds
- [ ] LocalStorage persistence
- [ ] Export downloads JSON
- [ ] Close button works
- [ ] Escape key closes panel

### Data Integrity

- [ ] No data loss on page refresh
- [ ] Multiple nodes have independent dossiers
- [ ] Timeline tracks all changes
- [ ] Media files encode/decode correctly
- [ ] Social media embeds load properly

## Common Issues

### Panel Doesn't Open

**Fix:** Make sure you're **double-clicking** (not single click)

**Check:** Browser console for errors

### Auto-Save Not Working

**Fix:** Clear localStorage if quota exceeded

**Check:** Browser console → Application → Local Storage

### Media Won't Upload

**Fix:** Keep files under 2MB

**Check:** File types (JPG, PNG, WebP, MP4, PDF supported)

### Export Button Does Nothing

**Fix:** Check browser pop-up blocker

**Check:** Browser console for download errors

## Success Criteria

✅ **Feature is working correctly if:**

1. You can double-click any node to open its dossier
2. All 5 tabs display correctly
3. You can add/edit/delete content in each tab
4. Changes auto-save every 5 seconds
5. Data persists across page refreshes
6. Export produces valid JSON file
7. Theme switcher updates panel colors
8. Panel animates smoothly on open/close

## Debugging Tips

**Enable Console Logging:**

Open browser DevTools (F12) and watch for:
- "Opening dossier for node: {id}"
- "Dossier auto-saved"
- "Exporting dossier: {name}"

**Check LocalStorage:**

F12 → Application → Local Storage → http://localhost:5173

Look for keys like: `mindforge_dossier_node_xyz`

**Verify State:**

In React DevTools, check:
- `selectedNodeForDossier` state in App
- `dossier` state in NodeDossierPanel
- `activeTab` shows correct tab

---

**Happy Testing! 🎉**

If you encounter any issues, check the console logs and ensure all dependencies are installed.
