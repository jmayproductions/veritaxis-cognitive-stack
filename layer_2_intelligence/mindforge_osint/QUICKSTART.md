# MindForge OSINT v1.0 - Quick Reference

## 🚀 Quick Start

### Launch Commands
```bash
# Backend (Terminal 1)
cd mindforge-osint-v01.3/backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000

# Frontend (Terminal 2)
cd mindforge-osint-v01.3/frontend
npm run dev
```

### Access URLs
- **Frontend**: http://localhost:5173 (or 5174, 5175 if auto-assigned)
- **Backend API**: http://127.0.0.1:8000
- **API Docs**: http://127.0.0.1:8000/docs

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+S` | Quick save current project |
| `Ctrl+Z` | Undo (graph changes) |
| `Ctrl+C` | Copy selected nodes |
| `Ctrl+V` | Paste nodes |
| `Delete` or `Backspace` | Delete selected nodes/edges |
| `Space` | Pan canvas (hold and drag) |
| `Scroll` | Zoom in/out |

---

## 🎯 Common Workflows

### Starting a New Investigation
1. **🗂️ Projects** → Create New Project
2. Enter project name and description
3. **➕ New Event** to add first node
4. Click node → Event Inspector → Add evidence
5. Auto-save handles persistence

### Building Relationship Maps
1. Create multiple event nodes
2. Drag from one node's handle to another
3. Right-click edge → Select flow type
4. Set strength (weak/medium/strong)
5. Choose direction (L→R, R→L, bidirectional)

### Media Evidence Management
1. Click node to open Event Inspector
2. **Media** tab → Drag & drop files
3. Supported: Images, videos, audio, documents
4. Files stored in `backend/storage/`
5. Viewable directly in inspector

### Exporting Intelligence
1. **📋 Generate Report** → PDF/Markdown
2. **💾 Files** → **📤 Export Current** → `.mindforge`
3. **Export Toolbar** (bottom-right) → PNG/SVG/JSON
4. Share `.mindforge` bundles with team

---

## 🔬 Forensic Edge Types

| Icon | Type | Color | Use Case |
|------|------|-------|----------|
| 💰 | Money | Cyan | Financial transactions, payments |
| ⚖️ | Legal | Purple | Court proceedings, legal actions |
| 📢 | Harassment | Orange | Threatening behavior patterns |
| 📄 | Evidence | Amber | Documented proof, records |
| 💬 | Communication | Light Blue | Messages, calls, contacts |
| 🎯 | Influence | Red-Orange | Power relationships, control |
| ℹ️ | Info | Blue | Information flow, data sharing |
| ✅ | Confirmed | Green | Verified connections |
| ❓ | Speculation | Purple | Unverified theories |
| ⚠️ | Threat | Red |危险 indicators |
| 👥 | Defamation | Pink | Reputation damage |
| 🔧 | Custom | Default | User-defined relationships |

---

## 💾 Storage Locations

### Browser (localStorage)
- `mindforge-osint.projects` — Project metadata + graph data
- `mindforge-osint.autosaves` — Checkpoint history
- `mindforge-osint.graph-backup` — Emergency recovery
- `mindforge-osint.graph` — Current session state
- `mindforge-osint.project-settings` — Autosave config

### File System
- `backend/storage/` — Uploaded media files
- `backend/osint_events.db` — SQLite database (optional API persistence)

---

## 🛠️ Troubleshooting

### Port Already in Use
- Frontend auto-assigns next available port (5173 → 5174 → 5175)
- Backend: Change port in launch command `--port 8001`

### Can't Upload Files
- Ensure backend is running on port 8000
- Check `backend/storage/` folder exists
- Verify CORS settings in `backend/main.py`

### Lost Project Data
1. **🗂️ Projects** → Check saved projects list
2. **💾 Files** → **🔄 Recover Backup**
3. Browser DevTools → Application → localStorage → `mindforge-osint.graph-backup`

### Edge Changes Not Showing
- Right-click edge → Change properties
- Changes save automatically to store
- Reload page if visual doesn't update

### Autosave Not Working
- **🗂️ Projects** → Settings tab
- Enable autosave toggle
- Set interval (default: 5 minutes)
- Create a named project first

---

## 📊 Best Practices

### Investigation Organization
- **One project per case**: Keeps data isolated
- **Descriptive names**: Use case numbers or dates
- **Regular exports**: Backup to `.mindforge` files
- **Tag consistently**: Establishes taxonomy

### Evidence Management
- **Source everything**: Add links for all claims
- **Timestamp entries**: Use Event Inspector date/time
- **Confidence scores**: Mark reliability (0-100%)
- **Media metadata**: Original filenames preserved

### Performance
- **Limit nodes**: 100-200 nodes per graph for best performance
- **Clear old autosaves**: Delete unused checkpoints
- **Export periodically**: Offload to files for long-term storage

### Collaboration
- **Export/Import**: Share `.mindforge` bundles via secure channels
- **JSON exports**: Use for API integration or database import
- **PDF reports**: Sanitized summaries for stakeholders

---

## 🔗 Resources

- **Full Documentation**: [README.md](./README.md)
- **Version History**: [CHANGELOG.md](./CHANGELOG.md)
- **API Reference**: http://127.0.0.1:8000/docs (when running)
- **GitHub Issues**: Report bugs and request features

---

**MindForge OSINT v1.0** - Intelligence Through Visualization 🕵️‍♂️
