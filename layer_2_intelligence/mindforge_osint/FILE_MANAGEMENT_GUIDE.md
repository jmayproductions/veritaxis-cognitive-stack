# File Management System - MindForge 1.5+

## Overview

MindForge now includes a comprehensive **Media Library** system for managing all your investigation files, images, and videos in one centralized location. This is designed as part of the larger SaaS suite architecture.

---

## 🎯 Features

### Core Capabilities

✅ **Batch Upload**
- Drag & drop multiple files at once
- Browse and select from file picker
- Support for images, videos, audio, and documents
- Real-time upload progress indicator

✅ **File Types Supported**
- **Images**: PNG, JPG, JPEG, GIF, WebP
- **Videos**: MP4, WebM, MOV
- **Audio**: MP3, WAV, OGG
- **Documents**: PDF, DOC, DOCX

✅ **Centralized Storage**
- All files stored in browser localStorage
- Persistent across sessions
- Base64-encoded for portability
- Automatic thumbnail generation for images

✅ **Advanced Organization**
- Search by filename
- Filter by type (all, image, video, audio, document)
- Grid and list view modes
- File selection and batch operations

✅ **File Operations**
- View files in preview modal
- Copy URLs to clipboard
- Delete individual files
- Batch delete selected files
- Select all/deselect all

---

## 🚀 How to Use

### Accessing the Media Library

1. **Open**: Click the **📁 Files** button in the top-right corner (next to Projects)
2. **Upload**: Drag files into the drop zone or click to browse
3. **Organize**: Use filters and search to find files
4. **Attach**: Copy URLs and paste into node media fields

### Uploading Files

**Method 1: Drag & Drop**
```
1. Open Media Library (📁 Files button)
2. Drag files from your computer onto the drop zone
3. Wait for upload progress to complete
4. Files appear in the library automatically
```

**Method 2: Click to Browse**
```
1. Click the upload drop zone
2. Select files from file picker dialog
3. Choose multiple files with Ctrl/Cmd+Click
4. Click "Open" to upload
```

### Batch Operations

**Upload Multiple Files**
- Select multiple files in file picker
- Or drag multiple files at once
- Progress bar shows upload status

**Delete Multiple Files**
1. Click files to select (checkmark appears)
2. Click "Select All" to select all filtered files
3. Click "🗑️ Delete Selected" button
4. Confirm deletion

**Filter and Search**
- Use search box to find files by name
- Click filter buttons: All, Image, Video, Audio, Document
- Filters and search work together

### Viewing Files

**Grid View** (default)
- Thumbnail previews
- Quick actions: 👁️ View, 📋 Copy, 🗑️ Delete
- Click to select/deselect

**List View**
- Detailed file information
- File size and upload date
- Action buttons on the right

**Preview Modal**
- Click 👁️ View button
- Full-size preview for images/videos
- Playback controls for audio/video
- File metadata display

---

## 💡 Use Cases

### OSINT Investigations

**Evidence Collection**
```
1. Upload screenshots of social media posts
2. Save profile pictures
3. Store video evidence
4. Document PDFs
5. Attach to relevant nodes via EventInspector
```

**Organizing Case Files**
```
- Create investigation "Operation Moonlight"
- Upload all related media to library
- Tag nodes with media references
- Export project with embedded files
```

### Intelligence Analysis

**Source Material Management**
- Store intercepted communications (images)
- Save surveillance video clips
- Archive documents and PDFs
- Audio recordings from wiretaps

**Report Generation**
- Keep all evidence in one place
- Easy access during analysis
- Copy URLs to attach to nodes
- Include in exported reports

---

## 🔧 Technical Details

### Storage Architecture

**Location**: Browser LocalStorage
**Key**: `mindforge.media-library`
**Format**: JSON array of MediaFile objects

**MediaFile Interface**:
```typescript
interface MediaFile {
  id: string;              // Unique identifier
  name: string;            // Original filename
  type: 'image' | 'video' | 'document' | 'audio';
  url: string;             // Base64 data URL
  size: number;            // File size in bytes
  uploadedAt: number;      // Unix timestamp
  tags: string[];          // For future tagging feature
  description?: string;    // For future metadata
  thumbnail?: string;      // Auto-generated for images
}
```

### Thumbnail Generation

**Images**:
- Automatically generated on upload
- Max dimension: 200px
- JPEG format, 70% quality
- Saves storage space

**Videos/Audio/Documents**:
- Use file type icons (🎥, 🎵, 📄)
- No thumbnail generation

### File Size Limits

**Browser Storage Limits**:
- Chrome: ~10MB total for localStorage
- Firefox: ~10MB total
- Safari: ~5MB total

**Recommendations**:
- Compress images before upload
- Use smaller video clips
- Monitor total storage usage
- Clear old files periodically

### Performance

**Upload Speed**:
- Base64 encoding is CPU-intensive
- Large files may take time to process
- Progress bar shows real-time status

**Search & Filter**:
- Client-side filtering (instant)
- Case-insensitive search
- Multiple filters can combine

---

## 🎨 User Interface

### Header Controls

```
┌─────────────────────────────────────────┐
│  📁 Media Library            [52 files] │
│                        [✖ Close] button │
└─────────────────────────────────────────┘
```

### Toolbar

```
┌─────────────────────────────────────────┐
│ [🔍 Search...]  [▦ Grid] [☰ List]       │
│ [All] [Image] [Video] [Audio] [Document]│
│          [Select All] [🗑️ Delete Selected]│
└─────────────────────────────────────────┘
```

### Upload Zone

```
┌─────────────────────────────────────────┐
│                   📤                     │
│        Drag & drop files here            │
│    or click to browse • Images, Videos  │
│         Audio, Documents                 │
│                                          │
│  [████████░░] Uploading... 80%          │
└─────────────────────────────────────────┘
```

### Grid View

```
┌──────┐ ┌──────┐ ┌──────┐ ┌──────┐
│ IMG  │ │ 🎥   │ │ IMG  │ │ 📄   │
│      │ │      │ │      │ │      │
│file.jpg│ │vid.mp4│ │pic.png│ │doc.pdf│
│ 2.1MB│ │ 5.8MB│ │ 1.3MB│ │ 450KB│
├──────┤ ├──────┤ ├──────┤ ├──────┤
│👁️ 📋 🗑️│ │👁️ 📋 🗑️│ │👁️ 📋 🗑️│ │👁️ 📋 🗑️│
└──────┘ └──────┘ └──────┘ └──────┘
```

### List View

```
┌──────────────────────────────────────────┐
│ 🖼️  screenshot.png                       │
│     2.1 MB • Oct 12, 2025 1:23 PM        │
│            [👁️ View] [📋 Copy] [🗑️ Delete]│
├──────────────────────────────────────────┤
│ 🎥  evidence_clip.mp4                    │
│     5.8 MB • Oct 11, 2025 3:45 PM        │
│            [👁️ View] [📋 Copy] [🗑️ Delete]│
└──────────────────────────────────────────┘
```

---

## 🔮 Future Enhancements

### Version 1.6 (Planned)

**Tagging System**
- Add custom tags to files
- Filter by tags
- Bulk tag operations

**Metadata**
- Add descriptions to files
- Capture date/location
- Source attribution

**Collections**
- Group files into collections
- Per-investigation file sets
- Shared collections across projects

### Version 2.0 (SaaS Integration)

**Cloud Storage**
- Optional cloud backup
- S3-compatible storage
- File sharing between users

**Advanced Features**
- OCR for documents
- Face recognition
- Automatic categorization
- AI-powered tagging

**Collaboration**
- Team file libraries
- Access permissions
- Audit logs
- Version control

---

## 🛡️ Security & Privacy

### Data Privacy

**Local-First Architecture**:
- All files stored in browser
- No cloud uploads (currently)
- No external services called
- Complete user control

**Data Encryption**:
- Currently: Base64 encoding (not encryption)
- Future: Client-side encryption option
- SaaS version will support E2E encryption

### Best Practices

**Sensitive Investigations**:
1. Use private/incognito mode for temporary storage
2. Export important files separately
3. Clear browser data after investigation
4. Use encrypted containers for sensitive media

**Storage Management**:
1. Regularly export and backup files
2. Delete files no longer needed
3. Compress images before upload
4. Monitor storage usage

---

## 📊 Storage Statistics

### Check Storage Usage

**Browser DevTools Method**:
```javascript
// Open browser console (F12)
const library = localStorage.getItem('mindforge.media-library');
const sizeInBytes = library?.length || 0;
const sizeInMB = (sizeInBytes / (1024 * 1024)).toFixed(2);
console.log(`Media Library: ${sizeInMB} MB`);
```

### Clear All Files

**Warning**: This cannot be undone!
```javascript
// Open browser console (F12)
localStorage.removeItem('mindforge.media-library');
location.reload();
```

---

## 🐛 Troubleshooting

### Upload Fails

**Problem**: Files won't upload
**Solutions**:
- Check file size (must be under storage limit)
- Try smaller files
- Clear some existing files
- Check browser console for errors

### Files Not Showing

**Problem**: Uploaded files don't appear
**Solutions**:
- Refresh the page
- Check localStorage (F12 → Application → Local Storage)
- Verify file was actually uploaded (check progress bar)

### Storage Full

**Problem**: "QuotaExceededError"
**Solutions**:
- Delete old unused files
- Clear other browser data
- Use smaller file sizes
- Compress images before upload

### Slow Performance

**Problem**: Library is slow to load
**Solutions**:
- Reduce number of files
- Use list view instead of grid
- Delete large video files
- Clear browser cache

---

## 💻 Integration with EventInspector

### Attaching Files to Nodes

**Current Method** (Copy URL):
```
1. Open Media Library
2. Find file you want to attach
3. Click 📋 Copy button (copies URL)
4. Open node in EventInspector
5. Go to Media tab
6. Paste URL into image/video field
7. File appears in node
```

**Future Method** (Direct Attach):
```
1. Open node in EventInspector
2. Click "Attach from Library" button
3. Select files from library picker
4. Files automatically attached
```

---

## 📝 Keyboard Shortcuts

*(Future Feature)*

| Shortcut | Action |
|----------|--------|
| `Ctrl/Cmd + U` | Open upload dialog |
| `Ctrl/Cmd + F` | Focus search box |
| `Ctrl/Cmd + A` | Select all files |
| `Delete` | Delete selected files |
| `Escape` | Close modals |
| `G` | Switch to grid view |
| `L` | Switch to list view |

---

## 🎓 Tips & Tricks

### Efficient Workflow

**Batch Upload at Start**:
- Upload all investigation files at once
- Organize with search and filters
- Attach to nodes as needed

**Naming Convention**:
```
[DATE]_[TYPE]_[DESCRIPTION].ext

Examples:
2025-10-12_screenshot_suspect_facebook.png
2025-10-11_video_surveillance_camera3.mp4
2025-10-10_document_bank_statement.pdf
```

### Storage Optimization

**Image Compression**:
- Use tools like TinyPNG before upload
- Reduce dimensions to what you actually need
- JPEG for photos, PNG for screenshots

**Video Clips**:
- Trim to relevant sections only
- Reduce resolution if detail not critical
- Use web-optimized formats (MP4)

---

## 🆘 Support

### Documentation
- Main README: [README.md](../README.md)
- Quick Start: [QUICK_START.md](../QUICK_START.md)
- Changelog: [CHANGELOG.md](../CHANGELOG.md)

### Common Questions

**Q: Can I upload folders?**
A: Not currently. Select multiple files instead.

**Q: Are files synced across devices?**
A: Not in current version. Export/import for backup.

**Q: What's the file size limit?**
A: Limited by browser storage (~5-10MB total). Compress large files.

**Q: Can I organize files into folders?**
A: Not yet. Use tagging (coming in 1.6).

---

**MindForge 1.5+ by JMAYsoft**

*Part of the MindForge SaaS Intelligence Suite*
