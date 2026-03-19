/**
 * FORENSIC INTELLIGENCE CONNECTION TAXONOMY
 * Industry-standard edge categorization for OSINT, SIGINT, and legal graph analytics
 */

export type EdgeCategory = 
  // PRIMARY CONNECTION TYPES (Core Axes)
  | 'money_flow'
  | 'communication'
  | 'information_leak'
  | 'influence'
  | 'legal_proceedings'
  | 'harassment'
  | 'defamation'
  | 'threat'
  | 'evidence'
  | 'speculation'
  // SECONDARY CONNECTION TYPES (Structural/Contextual)
  | 'organizational_affiliation'
  | 'familial_social'
  | 'ideological_alignment'
  | 'geographical_proximity'
  | 'digital_infrastructure'
  | 'contractual_employment'
  | 'media_amplification'
  | 'proxy_cutout'
  | 'coercion_leverage'
  | 'logistical_support';

export type EdgeStrength = 'weak' | 'medium' | 'strong';
export type EdgeDirection = 'forward' | 'reverse';

export type EdgeConfidence = 'confirmed' | 'unconfirmed' | 'speculative';
export type EdgeDirectness = 'direct' | 'indirect';
export type EdgeIntent = 'intentional' | 'unintentional';
export type EdgeTemporalState = 'active' | 'historical' | 'latent';

/**
 * Forensic metadata classifiers for advanced filtering and automation
 */
export interface EdgeForensicMetadata {
  confidence: EdgeConfidence;
  directness?: EdgeDirectness;
  intent?: EdgeIntent;
  temporalState?: EdgeTemporalState;
  financialDirection?: 'in' | 'out';
  influenceDirection?: 'in' | 'out';
  tags?: string[]; // Custom analyst tags
  caseReference?: string[]; // Cross-case references
  sourceOrigin?: string; // Who originated this connection claim
  verificationDate?: string; // When was this verified
}

export interface EdgeStyle {
  label: string;
  icon: string;
  color: string;
  description: string;
  category: 'primary' | 'secondary' | 'tertiary';
  animationType?: 'flow' | 'pulse' | 'dash' | 'none';
  dashArray?: string;
}

/**
 * Complete forensic edge type taxonomy with metadata
 */
export const FORENSIC_EDGE_TYPES: Record<EdgeCategory, EdgeStyle> = {
  // PRIMARY CONNECTION TYPES
  money_flow: {
    label: '💸 Money Flow',
    icon: '💸',
    color: '#10b981', // green-500
    description: 'Financial transactions, transfers, payments',
    category: 'primary',
    animationType: 'flow'
  },
  communication: {
    label: '📡 Communication',
    icon: '📡',
    color: '#3b82f6', // blue-500
    description: 'Direct contact, messages, calls, meetings',
    category: 'primary',
    animationType: 'pulse'
  },
  information_leak: {
    label: '🧠 Information Leak',
    icon: '🧠',
    color: '#06b6d4', // cyan-500
    description: 'Data leaks, intel exchange, disinformation',
    category: 'primary',
    animationType: 'flow'
  },
  influence: {
    label: '🌀 Influence',
    icon: '🌀',
    color: '#f59e0b', // amber-500
    description: 'Power dynamics, manipulation, control',
    category: 'primary',
    animationType: 'pulse'
  },
  legal_proceedings: {
    label: '⚖️ Legal Proceedings',
    icon: '⚖️',
    color: '#8b5cf6', // violet-500
    description: 'Lawsuits, court cases, legal actions',
    category: 'primary',
    animationType: 'none'
  },
  harassment: {
    label: '❗ Harassment',
    icon: '❗',
    color: '#f97316', // orange-500
    description: 'Intimidation, stalking, persistent contact',
    category: 'primary',
    animationType: 'pulse'
  },
  defamation: {
    label: '⚠️ Defamation',
    icon: '⚠️',
    color: '#ef4444', // red-500
    description: 'Reputation attacks, libel, slander',
    category: 'primary',
    animationType: 'none'
  },
  threat: {
    label: '💀 Threat',
    icon: '💀',
    color: '#dc2626', // red-600
    description: 'Dangerous activity, violence, coercion',
    category: 'primary',
    animationType: 'pulse'
  },
  evidence: {
    label: '📄 Evidence',
    icon: '📄',
    color: '#14b8a6', // teal-500
    description: 'Documented proof, verified facts',
    category: 'primary',
    animationType: 'none'
  },
  speculation: {
    label: '🤔 Speculation',
    icon: '🤔',
    color: '#a855f7', // purple-500
    description: 'Unconfirmed theory, hypothesis',
    category: 'primary',
    animationType: 'dash',
    dashArray: '5,5'
  },

  // SECONDARY CONNECTION TYPES
  organizational_affiliation: {
    label: '🏢 Organizational',
    icon: '🏢',
    color: '#6366f1', // indigo-500
    description: 'Shared employer, NGO, company, political org',
    category: 'secondary',
    animationType: 'none'
  },
  familial_social: {
    label: '💬 Familial/Social',
    icon: '💬',
    color: '#ec4899', // pink-500
    description: 'Family ties, marriages, friendships, nepotism',
    category: 'secondary',
    animationType: 'none'
  },
  ideological_alignment: {
    label: '🕯️ Ideological',
    icon: '🕯️',
    color: '#8b5cf6', // violet-500
    description: 'Religious, political, philosophical overlap',
    category: 'secondary',
    animationType: 'none'
  },
  geographical_proximity: {
    label: '📍 Geographic',
    icon: '📍',
    color: '#22c55e', // green-500
    description: 'Shared region, travel, event co-attendance',
    category: 'secondary',
    animationType: 'none'
  },
  digital_infrastructure: {
    label: '💾 Digital Infra',
    icon: '💾',
    color: '#0ea5e9', // sky-500
    description: 'Shared servers, domains, emails, phones, handles',
    category: 'secondary',
    animationType: 'flow'
  },
  contractual_employment: {
    label: '🧾 Contractual',
    icon: '🧾',
    color: '#84cc16', // lime-500
    description: 'Paid engagement, consultancy, sponsorship',
    category: 'secondary',
    animationType: 'none'
  },
  media_amplification: {
    label: '📢 Media Amplification',
    icon: '📢',
    color: '#f59e0b', // amber-500
    description: 'Coordinated coverage, repeated amplification',
    category: 'secondary',
    animationType: 'pulse'
  },
  proxy_cutout: {
    label: '🕵️ Proxy/Cutout',
    icon: '🕵️',
    color: '#64748b', // slate-500
    description: 'Intermediaries, layered front entities, shells',
    category: 'secondary',
    animationType: 'dash',
    dashArray: '8,4'
  },
  coercion_leverage: {
    label: '🧨 Coercion',
    icon: '🧨',
    color: '#dc2626', // red-600
    description: 'Blackmail, extortion, control mechanisms',
    category: 'secondary',
    animationType: 'pulse'
  },
  logistical_support: {
    label: '🚚 Logistical',
    icon: '🚚',
    color: '#7c3aed', // violet-600
    description: 'Transport, housing, safehouses, supply lines',
    category: 'secondary',
    animationType: 'flow'
  }
};

/**
 * Edge strength visual styles
 */
export const EDGE_STRENGTH_STYLES = {
  weak: {
    label: '◯ Weak',
    description: 'Suspected connection',
    strokeWidth: 1,
    opacity: 0.4
  },
  medium: {
    label: '◐ Medium',
    description: 'Probable connection',
    strokeWidth: 2,
    opacity: 0.7
  },
  strong: {
    label: '● Strong',
    description: 'Confirmed connection',
    strokeWidth: 3,
    opacity: 1.0
  }
};

/**
 * Helper function to get grouped edge types by category
 */
export function getEdgeTypesByCategory(): {
  primary: Array<{ key: EdgeCategory; style: EdgeStyle }>;
  secondary: Array<{ key: EdgeCategory; style: EdgeStyle }>;
} {
  const entries = Object.entries(FORENSIC_EDGE_TYPES) as Array<[EdgeCategory, EdgeStyle]>;
  
  return {
    primary: entries
      .filter(([_, style]) => style.category === 'primary')
      .map(([key, style]) => ({ key, style })),
    secondary: entries
      .filter(([_, style]) => style.category === 'secondary')
      .map(([key, style]) => ({ key, style }))
  };
}

/**
 * Helper function to get edge style by category
 */
export function getEdgeStyle(category: EdgeCategory): EdgeStyle {
  return FORENSIC_EDGE_TYPES[category];
}
