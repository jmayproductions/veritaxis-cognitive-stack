# Quick Start Guide - MindForge 1.5

**Version:** 1.5.0 by JMAYsoft

---

## ⚡ Installation (2 Minutes)

### Prerequisites
- Node.js 18+ and npm installed
- Modern web browser (Chrome, Firefox, Edge, Safari)

### Steps

```bash
# 1. Navigate to project
cd mindforge-osint-v01.3/frontend

# 2. Install dependencies
npm install

# 3. Start development server
npm run dev
```

**That's it!** Open your browser to `http://localhost:5173`

---

## 🎯 First Investigation (5 Minutes)

### Step 1: Add Your First Nodes

1. Click the **"Add Node"** button in the top toolbar
2. Or right-click anywhere on the canvas
3. Choose a node type (e.g., "Person", "Organization", "Event")
4. Click to place the node

### Step 2: Create Connections

1. Hover over a node - you'll see connection handles (small circles)
2. Click and drag from one node's handle to another node
3. A connection line appears!

### Step 3: Style Your Connection

1. **Right-click the edge** (connection line)
2. Choose connection type from the menu:
   - 💸 **Money Flow** - Financial transactions
   - 📡 **Communication** - Phone/email
   - 🌟 **Influence** - Power dynamics
   - ⚖️ **Legal Relationship** - Lawsuits/contracts
   - ...and 16 more!
3. Watch the edge transform with unique animations!

### Step 4: Adjust Settings

- **Strength**: Choose weak/medium/strong (affects line thickness)
- **Direction**: Forward, reverse, or bidirectional
- **Animated**: Toggle animation on/off

### Step 5: Save Your Work

1. Click the **💾 disk icon** in the top-right
2. Select **"Save Project"**
3. Enter a project name (e.g., "My First Investigation")
4. Click **Save**

---

## 🎨 Try Different Themes

Click the **theme toggle** button (sun/moon icon) to switch between:

- **Intel Noir** (Dark) - Bright glows, cyberpunk aesthetic
- **Dossier Grey** (Light) - Professional, report-ready

Watch your edge effects automatically adapt colors!

---

## 💡 Pro Tips

### Organize with Tags
- Click any node to open the inspector
- Add tags to categorize (e.g., "suspect", "witness", "evidence")

### Use Layouts
- Click **"Auto Layout"** to organize nodes automatically
- Try **"OSINT Layout"** for forensic-optimized arrangement

### Export Your Work
- **PNG** - Save as image
- **PDF** - Generate report
- **JSON** - Export data for backup

---

## 🔥 Advanced Features

### Fences (Grouping)
1. Click **"Create Fence"** 
2. Select multiple nodes to group
3. Perfect for organizing by case/operation/timeframe

### Timeline
1. Add timestamps to nodes
2. Click **"Timeline"** button
3. View chronological analysis

### Motion Canvas
1. Click **"Motion Canvas"**
2. Visualize network dynamics over time

---

## 📚 Learn More

- **[README.md](./README.md)** - Full documentation
- **[EDGE_FX_GUIDE.md](./EDGE_FX_GUIDE.md)** - Complete edge effects reference
- **[CHANGELOG.md](./CHANGELOG.md)** - Version history

---

## 🐛 Troubleshooting

### Port Already in Use
If you see "Port 5173 already in use":
```bash
# Kill the existing process or use a different port
npm run dev -- --port 3000
```

### Module Not Found
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Blank Screen
- Check browser console (F12)
- Ensure you're using a modern browser
- Try clearing browser cache

---

## 🎓 Example Investigation Scenario

**Scenario:** Mapping a financial fraud network

```
1. Add Nodes:
   - Person: "John Doe" (CEO)
   - Organization: "Acme Corp"
   - Financial Account: "Offshore Account A"
   - Financial Account: "Shell Company B"

2. Create Connections:
   - John Doe → Offshore Account A
     Type: 💸 Money Flow, Strength: Strong

   - Offshore Account A → Shell Company B
     Type: 💸 Money Flow, Strength: Medium

   - Shell Company B → Acme Corp
     Type: 📒 Transaction Record, Strength: Weak

3. Add Evidence:
   - Click John Doe
   - Add documents, screenshots, URLs

4. Save:
   - Name: "Operation Clean Sweep"
   - Export as PDF for reporting
```

---

## ✅ You're Ready!

You now know enough to start using MindForge 1.5 for professional intelligence analysis.

**Explore the 20 edge types** and discover which animations best represent your investigation connections!

---

**MindForge 1.5 by JMAYsoft**

🕵️‍♂️ **Start investigating!**
