/**
 * 🧠 MindForge OSINT - Edge FX Registry
 * Complete 20-channel visual effect system for forensic intelligence connections
 */

export type EdgeFXType = 
  | 'braided'      // Counter-pulsing flows for money
  | 'pulse'        // Dashed radar-pulse scrolling
  | 'drip'         // Droplet particles falling
  | 'glow'         // Breathing neon aura
  | 'scales'       // Balanced flares
  | 'static'       // Flicker jitter
  | 'ripple'       // Distorted echo waves
  | 'hazard'       // Zig-zag with burst particles
  | 'trace'        // Dotted → solid on verify
  | 'ghost'        // Faint opacity flicker
  | 'grid'         // Evenly spaced segments
  | 'bond'         // Rope curve with heartbeat
  | 'wave'         // Sine-wave oscillation
  | 'geo'          // Arc with latitude ticks
  | 'beam'         // Laser core + dash flow
  | 'ledger'       // Parallel lines
  | 'broadcast'    // Radiating pulses
  | 'phantom'      // Visible/invisible segments
  | 'tension'      // Snap oscillation
  | 'convoy';      // Moving convoy dots

export interface EdgeFXConfig {
  fx: EdgeFXType;
  colorDark: string;   // Intel Noir (bright)
  colorLight: string;  // Dossier Grey (desaturated)
  icon: string;
  strokeWidth?: number;
  glowIntensity?: number;
}

/**
 * Complete edge FX registry mapping forensic connection types to visual effects
 */
export const edgeFXRegistry: Record<string, EdgeFXConfig> = {
  // 1. Money Flow 💸 - Braided gold and magenta strand
  money_flow: {
    fx: 'braided',
    colorDark: '#FFD600',
    colorLight: '#B59A00',
    icon: '💸',
    strokeWidth: 2.5,
    glowIntensity: 0.8
  },

  // 2. Communication 📡 - PulseEdge signal line
  communication: {
    fx: 'pulse',
    colorDark: '#64D2FF',
    colorLight: '#005A7A',
    icon: '📡',
    strokeWidth: 2,
    glowIntensity: 0.6
  },

  // 3. Information Leak 🧠 - DripEdge with particles
  information_leak: {
    fx: 'drip',
    colorDark: '#B896FF',
    colorLight: '#7E6BB3',
    icon: '🧠',
    strokeWidth: 2,
    glowIntensity: 0.7
  },

  // 4. Influence / Manipulation 🌀 - GlowEdge breathing aura
  influence: {
    fx: 'glow',
    colorDark: '#FF4F81',
    colorLight: '#8A0033',
    icon: '🌀',
    strokeWidth: 2,
    glowIntensity: 1.0
  },

  // 5. Legal Proceedings ⚖️ - ScalesEdge with balanced flares
  legal_proceedings: {
    fx: 'scales',
    colorDark: '#FF87B0',
    colorLight: '#AA5C70',
    icon: '⚖️',
    strokeWidth: 2,
    glowIntensity: 0.5
  },

  // 6. Harassment ❗ - StaticEdge flicker jitter
  harassment: {
    fx: 'static',
    colorDark: '#FF2C55',
    colorLight: '#B32C32',
    icon: '❗',
    strokeWidth: 2,
    glowIntensity: 0.7
  },

  // 7. Defamation ⚠️ - RippleEdge distorted echoes
  defamation: {
    fx: 'ripple',
    colorDark: '#FF9900',
    colorLight: '#CC8840',
    icon: '⚠️',
    strokeWidth: 2,
    glowIntensity: 0.6
  },

  // 8. Threat 💀 - HazardEdge zig-zag with bursts
  threat: {
    fx: 'hazard',
    colorDark: '#FF0022',
    colorLight: '#A3001B',
    icon: '💀',
    strokeWidth: 2.5,
    glowIntensity: 0.9
  },

  // 9. Evidence 📄 - TraceEdge dotted → solid
  evidence: {
    fx: 'trace',
    colorDark: '#E4E8EE',
    colorLight: '#444444',
    icon: '📄',
    strokeWidth: 2,
    glowIntensity: 0.3
  },

  // 10. Speculation 🤔 - GhostEdge faint flicker
  speculation: {
    fx: 'ghost',
    colorDark: '#AAAAAA',
    colorLight: '#666666',
    icon: '🤔',
    strokeWidth: 1.5,
    glowIntensity: 0.4
  },

  // 11. Organizational Affiliation 🏢 - GridEdge segments
  organizational_affiliation: {
    fx: 'grid',
    colorDark: '#00A6A6',
    colorLight: '#336666',
    icon: '🏢',
    strokeWidth: 2,
    glowIntensity: 0.5
  },

  // 12. Familial / Social 💬 - BondEdge rope with heartbeat
  familial_social: {
    fx: 'bond',
    colorDark: '#FF7B00',
    colorLight: '#AA6622',
    icon: '💬',
    strokeWidth: 2,
    glowIntensity: 0.6
  },

  // 13. Ideological Alignment 🕯️ - WaveEdge sine oscillation
  ideological_alignment: {
    fx: 'wave',
    colorDark: '#00C48C',
    colorLight: '#3E7560',
    icon: '🕯️',
    strokeWidth: 2,
    glowIntensity: 0.5
  },

  // 14. Geographical Proximity 📍 - GeoEdge arc with ticks
  geographical_proximity: {
    fx: 'geo',
    colorDark: '#7CFC00',
    colorLight: '#59794E',
    icon: '📍',
    strokeWidth: 2,
    glowIntensity: 0.4
  },

  // 15. Digital Infrastructure 💾 - BeamEdge laser core
  digital_infrastructure: {
    fx: 'beam',
    colorDark: '#0099FF',
    colorLight: '#005A7A',
    icon: '💾',
    strokeWidth: 2,
    glowIntensity: 0.8
  },

  // 16. Contractual / Employment 🧾 - LedgerEdge parallel lines
  contractual_employment: {
    fx: 'ledger',
    colorDark: '#FFD480',
    colorLight: '#B5A16E',
    icon: '🧾',
    strokeWidth: 2,
    glowIntensity: 0.4
  },

  // 17. Media Amplification 📢 - BroadcastEdge radiating pulses
  media_amplification: {
    fx: 'broadcast',
    colorDark: '#FFB700',
    colorLight: '#B38800',
    icon: '📢',
    strokeWidth: 2,
    glowIntensity: 0.7
  },

  // 18. Proxy / Cutout 🕵️ - PhantomEdge alternating segments
  proxy_cutout: {
    fx: 'phantom',
    colorDark: '#8888FF',
    colorLight: '#666699',
    icon: '🕵️',
    strokeWidth: 2,
    glowIntensity: 0.5
  },

  // 19. Coercion / Leverage 🧨 - TensionEdge snap oscillation
  coercion_leverage: {
    fx: 'tension',
    colorDark: '#FF004C',
    colorLight: '#AA3344',
    icon: '🧨',
    strokeWidth: 2.5,
    glowIntensity: 0.8
  },

  // 20. Logistical Support 🚚 - SupplyEdge convoy dots
  logistical_support: {
    fx: 'convoy',
    colorDark: '#00FF9D',
    colorLight: '#4E7B63',
    icon: '🚚',
    strokeWidth: 2,
    glowIntensity: 0.6
  }
};

/**
 * Get edge FX config by type with theme support
 */
export const getEdgeFXConfig = (
  edgeType: string, 
  theme: 'dark' | 'light' = 'dark'
): EdgeFXConfig & { color: string } => {
  const config = edgeFXRegistry[edgeType] || edgeFXRegistry.communication;
  
  return {
    ...config,
    color: theme === 'dark' ? config.colorDark : config.colorLight
  };
};

/**
 * Get all available FX types
 */
export const getAllEdgeFXTypes = (): string[] => {
  return Object.keys(edgeFXRegistry);
};
