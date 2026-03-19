# MindForge 1.5# 🕵️‍♂️ MindForge OSINT v1.0 - Event Intelligence Graph



![Version](https://img.shields.io/badge/version-1.5.0-green) ![By](https://img.shields.io/badge/by-JMAYsoft-purple) ![License](https://img.shields.io/badge/license-MIT-blue)A cutting-edge open-sou**Access Points:**

- **Frontend**: http://localhost:5173 (OSINT Analysis Interface)

**Professional OSINT Intelligence Graph Platform**- **Backend API**: http://localhost:8000 (Intelligence Data API)

- **API Doc## 📄 License & Attribution

---

**MIT License** - Open source for research, education, and operational use.

## 🧠 What is MindForge?

Built on the foundation of:

MindForge is a professional-grade visual intelligence analysis platform designed for OSINT (Open-Source Intelligence) investigations. It combines graph-based node visualization with a revolutionary **20-channel forensic edge effect system** to create stunning, informative intelligence networks.- **React Flow** - Interactive node graphs

- **FastAPI** - High-performance API framework

### Key Features- **Zustand** - Lightweight state management

- **jsPDF** - Client-side report generation

✨ **20-Channel Forensic Edge FX System**- **Vite** - Lightning-fast build tool

- Unique visual signatures for each connection type- **TailwindCSS** - Utility-first styling

- Theme-aware color palettes (Intel Noir & Dossier Grey)

- Professional animations: braided, pulse, drip, glow, ripple, and 15 more---



🗂️ **Named Project Management**## 🎓 Usage Guide

- Save investigations with custom names

- Project browser with metadata and statistics### Getting Started

- Full CRUD operations (Create, Read, Update, Delete)1. Launch both backend and frontend servers (see Quick Setup above)

2. Open http://localhost:5173 (or assigned port)

📊 **Professional Node Types**3. Click **➕ New Event** to create your first investigation node

- 16+ node categories from Person to Campaign/Operation4. Click nodes to open the Event Inspector and add evidence

- Rich metadata support

- Tag-based organization### Creating Investigations

- **Add Events**: Use header buttons or right-click → Add Child Event

🎨 **Dual Theme System**- **Connect Events**: Drag from one node handle to another

- **Intel Noir**: Bright, cyberpunk aesthetic for tactical analysis- **Customize Edges**: Right-click edges to set flow type, strength, direction

- **Dossier Grey**: Professional, desaturated for reports- **Upload Media**: Drag & drop files directly into Event Inspector

- **Add Sources**: Paste URLs in the Sources tab for link tracking

🔒 **Privacy-First**

- All data stored locally in browser### Saving Your Work

- No cloud services, no data collection- **Quick Save**: Click **💾 Files** → Save (or Ctrl+S)

- Export/import for backup and sharing- **New Project**: **🗂️ Projects** → Create New Project with name/description

- **Autosave**: Enable in Project Manager settings (default: 5 min intervals)

---- **Export**: Use **📤 Export Current** for `.mindforge` bundles

- **Import**: **📥 Import** to load saved investigations

## 🚀 Quick Start

### Forensic Analysis

### Installation- **Load Test Scenario**: Click **🔬 Forensic Test** for sample investigation

- **Edge Types**: Right-click edges to categorize relationships:

```bash  - 💰 Money flows

# Navigate to frontend directory  - ⚖️ Legal connections

cd mindforge-osint-v01.3/frontend  - 📢 Harassment patterns

  - 📄 Evidence chains

# Install dependencies  - ✅ Confirmed links

npm install  - ❓ Speculation

- **Visual Indicators**: Edge thickness = strength, animation = direction

# Start development server

npm run dev### Layouts & Visualization

- **Family Tree**: Best for hierarchical investigations

# Build for production- **Timeline**: Chronological event ordering

npm run build- **Web**: Hub-and-spoke relationship patterns

```- **Auto Layout**: Force-directed graph organization



### First Investigation### Exporting Intelligence

- **PDF Reports**: Professional formatted summaries

1. **Start the app** → Opens at `http://localhost:5173`- **Markdown**: Plain-text documentation

2. **Add a node** → Click "Add Node" or right-click canvas- **JSON**: Raw data for API integration

3. **Create connections** → Drag from node handles- **PNG/SVG**: Visual graph exports

4. **Right-click edges** → Select connection type (Money Flow, Communication, etc.)- **.mindforge**: Complete project bundles

5. **Save project** → Click 💾 → Enter project name

---

---

**⚡ Ready for Intelligence Analysis**

## 📚 Documentation

MindForge OSINT v1.0 transforms scattered information into structured intelligence. Perfect for researchers, journalists, analysts, and investigators who need to make sense of complex, multi-source data.

### Core Guides

- **[CHANGELOG.md](./CHANGELOG.md)** - Full version history and release notes**Start mapping your intelligence today.** 🕵️‍♂️

- **[EDGE_FX_GUIDE.md](./EDGE_FX_GUIDE.md)** - Complete edge effect system documentation

- **[VERSION_LOCK.md](./VERSION_LOCK.md)** - Version 1.5.0 release details---



### Edge FX System**Changelog**: See [CHANGELOG.md](./CHANGELOG.md) for version historyhost:8000/docs (Swagger Documentation)



MindForge 1.5 features **20 distinct forensic connection types**:> **Note**: Vite may auto-assign ports 5174, 5175, etc. if 5173 is occupied.



| Type | Icon | FX | Use Case |## 💾 Investigation Persistence (v1.0)

|------|------|----|---------| 

| Money Flow | 💸 | Braided | Financial transactions, crypto |MindForge OSINT v1.0 includes a robust, production-ready document saving system:

| Communication | 📡 | Pulse | Phone, email, encrypted messages |

| Information Leak | 💧 | Drip | Data breaches, whistleblowing |### **Project Manager** (Header: 🗂️ Projects)

| Influence | 🌟 | Glow | Political power, manipulation |- **Full metadata management**: Name, description, creation/modification timestamps

| Legal Relationship | ⚖️ | Scales | Lawsuits, contracts |- **Autosave settings**: Toggle autosave, set intervals (minutes), max checkpoint count

| Covert Operation | 👁️ | Static | Espionage, black ops |- **Project operations**: Create, save, load, duplicate, delete, export, import

| Compromised System | 🌊 | Ripple | Hacked systems, malware |- **Checkpoint history**: View and restore autosave checkpoints per project

| Threat Vector | ⚠️ | Hazard | Attack vectors, vulnerabilities |- **Unsaved changes indicator**: Visual alert (●) when graph has modifications

| Evidence Chain | 🔍 | Trace | Chain of custody, forensics |

| Suspected Link | 👻 | Ghost | Unconfirmed connections |### **File Manager Panel** (Graph toolbar: 💾 Files)

| *...and 10 more* | | | See [EDGE_FX_GUIDE.md](./EDGE_FX_GUIDE.md) |- **Quick save/load**: Rapid access to common save operations

- **Emergency backup**: Automatic graph-level backup on every change

---- **Import/Export**: `.mindforge` bundle format for sharing investigations

- **Quick checkpoint**: Manual snapshot creation independent of autosave

## 🏗️ Architecture- **Backup recovery**: One-click restore from emergency backup



### Tech Stack### **Storage Architecture**

- **React 18** - UI framework- **Unified persistence**: Single source of truth via `useProjectManager` Zustand store

- **TypeScript** - Type safety- **Legacy migration**: Automatic normalization of older project formats

- **ReactFlow 11** - Graph visualization- **Cloned snapshots**: Deep-copied graph data prevents shared-reference bugs

- **Zustand 5** - State management- **Browser-safe**: All persistence guards against missing `window`/`localStorage`

- **Vite 5** - Build tool- **Three storage keys**:

- **Tailwind CSS** - Styling  - `mindforge-osint.projects` — Named projects with full metadata

  - `mindforge-osint.autosaves` — Per-project checkpoint history

### Project Structure  - `mindforge-osint.graph-backup` — Latest emergency backup

```

mindforge-osint-v01.3/### **Forensic Edge Analysis** (v1.0)

├── frontend/- **12 Flow Types**: Money, defamation, harassment, info, legal, influence, communication, evidence, confirmed, speculation, threat, custom

│   ├── src/- **Animated directions**: Left-to-right, right-to-left, bidirectional flows with particle animations

│   │   ├── components/- **Relationship strength**: Weak (1px), medium (2px), strong (3px) visual indicators

│   │   │   ├── ForensicEdge.tsx          # Edge renderer- **Context menu**: Right-click edges to modify type, strength, direction on-the-fly

│   │   │   ├── EdgeFXRegistry.ts         # FX configuration- **Auto-detection**: Intelligent flow type inference based on node tags and metadatatelligence (OSINT) analysis platform that transforms mind mapping into a powerful multimedia investigation tool. Every node represents an event capsule containing rich evidence, sources, and analysis capabilities.

│   │   │   ├── ForensicEdgeFX.css        # Animation library

│   │   │   ├── GraphCanvas.tsx           # Main canvas**Version 1.0 - Production Ready** ✨  

│   │   │   └── ...Complete document saving system, forensic edge analysis, autosave checkpoints, and professional export capabilities.

│   │   ├── hooks/

│   │   │   ├── useGraphStore.ts          # Graph state## ✨ Key Features

│   │   │   ├── useTheme.tsx              # Theme provider

│   │   │   └── ...### 🧠 **Multimedia Event Nodes**

│   │   ├── types/- **Rich media support**: Images, videos, audio clips, documents

│   │   │   ├── edges.ts                  # Edge types- **Source tracking**: Links, citations, and reference management  

│   │   │   ├── nodes.ts                  # Node types- **Geolocation data**: GPS coordinates and location intelligence

│   │   │   └── ...- **Confidence scoring**: AI-powered reliability assessment

│   │   ├── utils/- **Chronological analysis**: Timestamp tracking and timeline correlation

│   │   │   ├── simpleSaveLoad.ts         # Project persistence- **Auto-save & recovery**: Emergency backups and checkpoint restoration

│   │   │   └── ...

│   │   └── App.tsx                       # Root component### 📊 **Intelligence Analysis**

│   ├── index.html- **Event Inspector**: Full-screen analysis panel with media players

│   ├── package.json- **AI-powered insights**: Automated confidence scoring and key findings

│   └── vite.config.ts- **Report generation**: Professional PDF and Markdown exports

├── CHANGELOG.md- **Cross-source correlation**: Link analysis and source verification

├── EDGE_FX_GUIDE.md- **Tag classification**: Structured event categorization

├── VERSION_LOCK.md- **Forensic edge mapping**: Animated directional relationship flows

└── README.md

```### 🔍 **OSINT Workflow**

- **Drag & drop media upload**: Automatic file processing and storage

---- **Link preview embedding**: Auto-fetch metadata from external sources

- **Evidence chain tracking**: Maintain investigative integrity

## 🎨 Visual Examples- **Export capabilities**: Shareable intelligence reports and `.mindforge` bundles

- **Graph visualization**: Relationship mapping between events

### Intel Noir Theme (Dark)- **Project management**: Full save/load system with autosave checkpoints

```- **Emergency recovery**: Automatic backup every graph change

Money Flow:     Bright gold (#FFD600) braided flows

Communication:  Cyan (#64D2FF) radar pulses## 🗂️ Project Architecture

Threat Vector:  Red (#FF0022) hazard bursts

Influence:      Pink (#FF87B0) breathing glow```

```mindforge-osint-v1.0/

├── frontend/                    # React + Vite OSINT interface

### Dossier Grey Theme (Light)│   ├── src/components/

```│   │   ├── NodeCard.tsx         # Event preview cards with thumbnails

Money Flow:     Muted gold (#B59A00) professional│   │   ├── EventInspector.tsx   # Full analysis panel with media players

Communication:  Deep cyan (#005A7A) desaturated│   │   ├── MediaUploader.tsx    # Drag & drop file handling

Threat Vector:  Dark red (desaturated) subtle│   │   ├── GraphCanvas.tsx      # ReactFlow investigation canvas

Influence:      Soft pink (desaturated) refined│   │   ├── ForensicEdge.tsx     # Animated directional relationship edges

```│   │   ├── EdgeContextMenu.tsx  # Edge customization controls

│   │   ├── ProjectManager.tsx   # Full project management UI

---│   │   └── ProjectFileManager.tsx # Quick save/load panel

│   ├── hooks/

## 🎯 Use Cases│   │   ├── useGraphStore.ts     # Zustand store for OSINT events

│   │   ├── useProjectManager.ts # Project & autosave management

### Law Enforcement│   │   └── useAutosave.ts       # Automatic checkpoint creation

- Criminal network mapping│   └── utils/

- Money laundering investigations│       ├── reportGenerator.ts   # PDF/Markdown export utilities

- Evidence chain tracking│       ├── exportUtils.ts       # Project import/export (.mindforge)

- Suspect relationship analysis│       └── mediaUtils.ts        # File processing and metadata

│

### Intelligence Agencies└── backend/                     # FastAPI + SQLite OSINT API

- Covert operation visualization    ├── main.py                  # API endpoints and routing

- Threat vector analysis    ├── models.py                # Event node database models

- Influence network mapping    ├── file_uploads.py          # Media storage and serving

- Compromised system tracking    ├── ai_report.py             # Intelligence analysis endpoints

    └── storage/                 # Local media file storage

### Journalism```

- Investigative reporting

- Source relationship mapping## 🚀 Quick Setup

- Information leak tracking

- Propaganda network analysis### Backend Setup

```bash

### Corporate Securitycd mindforge-osint-v01.3/backend

- Insider threat detectionpython -m venv .venv

- Supply chain mapping.venv\Scripts\activate  # Windows

- Data flow analysispip install -r requirements.txt

- Risk assessmentuvicorn main:app --reload

```

---

### Frontend Setup

## 📖 Usage Examples```bash

cd mindforge-osint-v01.3/frontend

### Creating a Financial Investigationnpm install

npm run dev

1. Add entity nodes:```

   - Person: "John Doe"

   - Financial Account: "Offshore Account #12345"**Access Points:**

- **Frontend**: http://localhost:5173 (OSINT Analysis Interface)

2. Create connection (drag from handle to handle)- **Backend API**: http://localhost:8000 (Intelligence Data API)

- **API Docs**: http://localhost:8000/docs (Swagger Documentation)

3. Right-click edge → Select **"Money Flow" 💸**

   - Edge renders with braided gold/magenta animation## � Investigation Persistence



4. Set strength to **"strong"** for major transaction- Use the **Projects** button in the header to open the Project Manager for full project metadata, autosave settings, and checkpoint restores.

   - Edge becomes thicker with brighter glow- The **Files** panel inside the graph embeds the same storage, letting you quick-save, export/import `.mindforge` bundles, duplicate investigations, and recover from the latest backup.

- Every manual save captures a snapshot of nodes and edges; autosave checkpoints (toggleable per project) are pruned automatically based on your retention settings.

5. Save project: Click 💾 → Enter "Operation_MoneyTrail"- An emergency backup (`mindforge-osint.graph-backup`) is refreshed whenever the graph changes, giving you a rapid recovery option even before you create a named project.

- Legacy saves stored in earlier versions are normalized on load, so older `.projects` entries continue to open without losing metadata.

### Mapping Communication Network

## �🔧 Core API Endpoints

1. Add suspects:

   - Person: "Suspect A"| Endpoint | Method | Purpose |

   - Person: "Suspect B"|----------|--------|---------|

| `/events` | GET, POST | Event node CRUD operations |

2. Create connection| `/upload/file` | POST | Media file upload and storage |

| `/ai/analyze` | POST | AI-powered event analysis |

3. Right-click → Select **"Communication" 📡**| `/ai/generate_report` | POST | Intelligence report generation |

   - Cyan dashed line with scrolling pulse animation| `/storage/{filename}` | GET | Serve uploaded media files |



4. Toggle **bidirectional** if calls go both ways## 🎯 OSINT Use Cases



---### 🔍 **Investigation Scenarios**

- **Incident analysis**: Document events with multimedia evidence

## 🔧 Configuration- **Social media monitoring**: Track narratives across platforms

- **Geospatial intelligence**: Map events to locations

### LocalStorage Keys- **Timeline reconstruction**: Chronological event sequencing

```- **Source verification**: Cross-reference multiple data points

mindforge.project.{name}        # Individual named projects

mindforge.projects-list         # Project index### 📈 **Intelligence Products**

mindforge-osint.theme           # Current theme preference- **Situation reports**: Comprehensive event summaries

mindforge-osint.graph-backup    # Emergency backup- **Evidence packages**: Structured media collections

```- **Analysis briefings**: AI-generated insights and assessments

- **Link analysis**: Relationship mapping between entities

### No Configuration Needed- **Confidence assessments**: Reliability scoring for intelligence

MindForge runs entirely client-side with no server dependencies or API keys required.

## 🛡️ Data Security

---

- **Local-first storage**: All data remains on your infrastructure

## 🤝 Contributing- **File hashing**: Deduplication and integrity verification  

- **Sanitized exports**: Clean reports for external sharing

Contributions welcome! MindForge is actively developed.- **Encrypted storage ready**: Easy S3/cloud integration

- **Audit trails**: Complete investigation history tracking

### Development Workflow- **Emergency backups**: Automatic disaster recovery system

```bash

# 1. Fork repository## 🎯 Version 1.0 Highlights

# 2. Create feature branch

git checkout -b feature/amazing-feature### ✅ Production-Ready Features

- **Unified Document Saving**: Project Manager + File Manager with autosave

# 3. Make changes and test- **Forensic Edge Analysis**: 12 flow types with animated directional indicators

npm run dev- **Emergency Recovery**: Automatic backups on every graph change

- **Legacy Migration**: Seamlessly upgrade from v0.1.x projects

# 4. Build and verify- **Export Ecosystem**: PNG, SVG, JSON, PDF, Markdown, `.mindforge` bundles

npm run build

### � Performance & Reliability

# 5. Submit pull request- Deep-cloned graph snapshots prevent state corruption

```- Browser-safe persistence with comprehensive error handling

- Configurable autosave intervals and retention policies

---- Production Vite build optimization



## 📝 License### 📊 Full Feature Matrix



MIT License - See LICENSE file for details| Feature | Status | Description |

|---------|--------|-------------|

---| Event Nodes | ✅ Complete | Multimedia evidence capsules with confidence scoring |

| Forensic Edges | ✅ Complete | 12 animated flow types with strength indicators |

## 🙏 Credits| Project Manager | ✅ Complete | Full CRUD operations, metadata, autosave settings |

| File Manager | ✅ Complete | Quick save/load, import/export, backup recovery |

**MindForge 1.5** by **JMAYsoft**| Event Inspector | ✅ Complete | Full-screen analysis with media players |

| Media Upload | ✅ Complete | Drag & drop for images, videos, audio, documents |

### Technologies| Graph Layouts | ✅ Complete | Free, Web, Tree, Family Tree, Timeline, Umbrella |

- React Team - UI framework| Export System | ✅ Complete | Multiple formats including custom `.mindforge` |

- ReactFlow - Graph visualization library| Timeline View | ✅ Complete | Chronological event sequencing panel |

- Zustand - State management| Motion Canvas | ✅ Complete | Alternative timeline visualization |

- Vite - Build tooling| Search | ✅ Complete | Real-time node/tag search |

- Tailwind CSS - Utility-first CSS| Theme Toggle | ✅ Complete | Dark/Light mode support |

| Emergency Backup | ✅ Complete | Automatic disaster recovery |

---

## 🔮 Roadmap (v2.0)

## 📞 Support

| Feature | Description |

### Documentation|---------|-------------|

- [CHANGELOG.md](./CHANGELOG.md) - Version history| **Geo-Intel Mode** | Mapbox integration for geographic event plotting |

- [EDGE_FX_GUIDE.md](./EDGE_FX_GUIDE.md) - Edge effects guide| **Timeline Playback** | D3-based chronological event visualization |

- [VERSION_LOCK.md](./VERSION_LOCK.md) - Release details| **Cross-Source Correlation** | Duplicate detection and similarity analysis |

| **LLM Integration** | Ollama/LangChain for entity extraction |

---| **Collaborative Analysis** | Multi-analyst workspace with permissions |

| **Advanced Export Suite** | HTML dashboards and presentation modes |

## 🗺️ Roadmap

## 🏗️ Extending MindForge OSINT

### Version 1.6 (Planned)

- [ ] Custom FX builder### Adding New Media Types

- [ ] Animation intensity controls```typescript

- [ ] FX export/import// In mediaUtils.ts

- [ ] Performance profilerexport const isSupportedFormat = (filename: string): boolean => {

  const supportedTypes = ['.pdf', '.doc', '.xlsx', '.kml'];

### Version 2.0 (Future)  return supportedTypes.some(ext => filename.toLowerCase().endsWith(ext));

- [ ] Real-time collaboration};

- [ ] Cloud sync (optional)```

- [ ] AI-assisted analysis

- [ ] Mobile companion app### Custom AI Analysis

```python

---# In ai_report.py

@router.post("/ai/custom_analysis")

**MindForge 1.5 by JMAYsoft**async def custom_analysis(payload: EventPayload):

    # Integrate with your preferred LLM provider

🕵️‍♂️ **Analyze. Visualize. Investigate.**    analysis = await your_llm_service.analyze(payload)

    return analysis
```

### Enhanced Export Formats
```typescript
// In reportGenerator.ts
export const exportToHTML = (event: EventNodeData) => {
  // Generate interactive HTML reports
  const html = generateHTMLReport(event);
  downloadHTML(html, event.title);
};
```

## 📄 License & Attribution

**MIT License** - Open source for research, education, and operational use.

Built on the foundation of:
- **React Flow** - Interactive node graphs
- **FastAPI** - High-performance API framework
- **Zustand** - Lightweight state management
- **jsPDF** - Client-side report generation

---

**⚡ Ready for Intelligence Analysis**

MindForge OSINT v01.3 transforms scattered information into structured intelligence. Perfect for researchers, journalists, analysts, and investigators who need to make sense of complex, multi-source data.

**Start mapping your intelligence today.**