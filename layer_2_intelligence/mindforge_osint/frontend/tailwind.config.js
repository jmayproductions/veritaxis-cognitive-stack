/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // MindForge Logo Color Palette (preserved)
        primary: "#00D9FF",      // Bright cyan (main accent)
        secondary: "#FF6B35",    // Vibrant orange (highlights)
        tertiary: "#9D4EDD",     // Deep purple (depth)
        accent: "#00FFC3",       // Neon teal (CRT glow)
        danger: "#FF006E",       // Hot pink (warnings)
        success: "#06FFA5",      // Bright green (confirmed)
        warning: "#FFB627",      // Amber (caution)
        surface: "#0A0E27",      // Deep blue-black (backgrounds)
        panel: "#141B3D",        // Dark blue panel
        card: "#1A2247",         // Card background
        
        // Intel Noir (Dark) Theme
        noir: {
          bg: "#0E1118",
          panel: "#141820",
          grid: "#1B2230",
          text: "#E4E8EE",
          accent: "#64D2FF",
          accent2: "#FF4F81",
          border: "rgba(255,255,255,0.08)"
        },
        
        // Dossier Grey (Light) Theme
        dossier: {
          bg: "#E7E6E1",
          panel: "#F1F0EC",
          paper: "#DCDAD3",
          grid: "#C8C6BE",
          text: "#1A1A1A",
          accent: "#005A7A",
          accent2: "#8A0033",
          border: "rgba(0,0,0,0.1)"
        }
      },
      boxShadow: {
        'glow': '0 0 20px rgba(100, 210, 255, 0.3), 0 0 40px rgba(100, 210, 255, 0.1)',
        'dossier': '0 2px 8px rgba(0, 0, 0, 0.15), inset 0 1px 0 rgba(255, 255, 255, 0.1)',
        'inset': 'inset 0 2px 4px rgba(0, 0, 0, 0.1)'
      },
      animation: {
        'theme-fade': 'themeFade 0.4s ease-in-out',
        'glow-pulse': 'glowPulse 2s ease-in-out infinite alternate'
      },
      keyframes: {
        themeFade: {
          '0%': { opacity: '0.8' },
          '50%': { opacity: '0.5' },
          '100%': { opacity: '1' }
        },
        glowPulse: {
          '0%': { boxShadow: '0 0 20px rgba(100, 210, 255, 0.3)' },
          '100%': { boxShadow: '0 0 30px rgba(100, 210, 255, 0.6)' }
        }
      }
    }
  },
  darkMode: ['class', '[data-theme="dark"]'],
  plugins: []
};