# Paper Grain Texture

For the Dossier Grey theme's paper grain effect, you can:

1. **Use a subtle paper texture PNG** (recommended)
   - Place `paper-grain.png` in this directory
   - Download from: https://www.transparenttextures.com/
   - Recommended: "Paper" or "White Paper" texture

2. **Or use CSS-only approach** (no file needed)
   - The app will work fine without the texture file
   - The grain effect will be subtle CRT scan lines only

## Quick Setup

Download a paper texture and rename it to `paper-grain.png`, then place it here:
```
frontend/public/textures/paper-grain.png
```

The texture should be:
- Subtle and tileable
- Low opacity (opacity is controlled by CSS at 0.25)
- Preferably 512x512px or smaller
- PNG format with transparency

## Fallback

If no texture file exists, the app will still work perfectly - it just won't have the paper grain overlay in light mode.
