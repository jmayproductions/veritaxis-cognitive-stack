# 🖼️ Fence Logo & Info Block Features

## Overview
MindForge OSINT now supports enhanced fence visualization with PNG logo backgrounds and detailed information blocks for professional OSINT investigations.

## 🎨 Logo Features

### Supported Image Formats
- **PNG**: Full transparency support with alpha channels
- **JPG/JPEG**: Standard photos and graphics
- **SVG**: Vector graphics (base64 encoded)
- **Base64**: Embedded image data

### Logo Configuration
- **Opacity**: 0.1 to 1.0 (adjustable transparency)
- **Scale**: 0.1 to 2.0 (size relative to fence)
- **Position**: Center, Top-Left, Top-Right, Bottom-Left, Bottom-Right
- **Blend Mode**: Normal, Multiply, Screen, Overlay

### Usage Example
```typescript
logo: {
  imageUrl: "https://example.com/logo.png",
  opacity: 0.25,
  scale: 0.4,
  position: 'center',
  blend: 'multiply'
}
```

## 📋 Info Block Features

### Information Display
- **Title**: Main heading (e.g., "CEO: John Smith")
- **Description**: Subtitle or role description
- **Photo**: Profile picture or relevant image
- **Details**: Array of key-value pairs with icons

### Detail Fields
Each detail entry includes:
- **Label**: Field name (e.g., "Founded")
- **Value**: Field data (e.g., "2015")
- **Icon**: Optional emoji icon (e.g., "📅")

### Usage Example
```typescript
infoBlock: {
  title: 'CEO: Marcus Blackwood',
  description: 'Chief Executive Officer since 2019',
  photo: 'https://example.com/profile.jpg',
  position: { x: 15, y: 15 },
  details: [
    { label: 'Founded', value: '2015', icon: '📅' },
    { label: 'Employees', value: '10,000+', icon: '👥' },
    { label: 'Revenue', value: '$2.5B', icon: '💰' },
    { label: 'Locations', value: '45 countries', icon: '🌍' }
  ]
}
```

## 🧪 Testing

### Forensic Test Button
Click the **🔬 Test** button in the Advanced Tools pod to:
1. Load a complete forensic investigation scenario
2. Create a sample fence with logo and info block
3. Demonstrate all new visualization features

### Creating Custom Fences
1. Click **🪢 Fence** in Advanced Tools
2. Fill in the basic fence information
3. Add logo URL and configure opacity/scale
4. Add info block with profile photo and details
5. Click **Create Fence** to add to the canvas

## 💡 Best Practices

### Logo Selection
- Use transparent PNGs for best blending
- Keep logos simple and recognizable
- Use low opacity (0.2-0.3) for subtle backgrounds
- Scale appropriately to fence size

### Info Block Design
- Use high-contrast photos for profile images
- Keep titles concise and informative
- Include relevant icons for visual scanning
- Limit details to 3-6 key data points

### OSINT Applications
- **Organizations**: Company logos with executive info
- **Locations**: Landmark photos with facility details
- **Events**: Event graphics with participant data
- **Networks**: Group symbols with relationship info

## 🔧 Technical Implementation

### Type Definitions
- `FenceLogo`: Logo configuration interface
- `FenceInfoBlock`: Info block structure interface
- `FenceCreationParams`: Extended fence parameters

### Rendering
- SVG-based logo rendering with transform scaling
- CSS blend modes for logo integration
- Responsive info block positioning
- Photo/icon SVG embedding

### File Structure
- `types/fences.ts`: Type definitions
- `components/FenceComponent.tsx`: Rendering logic
- `components/FenceCreationPanel.tsx`: UI controls
- `utils/forensicTestScenario.ts`: Sample data

## 🚀 Future Enhancements
- Drag-and-drop logo uploading
- Logo rotation and positioning
- Multi-photo info blocks
- Custom info block themes
- Logo library integration