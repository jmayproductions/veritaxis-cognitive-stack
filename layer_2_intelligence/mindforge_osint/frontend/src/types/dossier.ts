/**
 * NODE DOSSIER ARCHITECTURE
 * 
 * Structured metadata + media references + editable notes for each node.
 * Supports rich content, social embeds, evidence attachments, and export.
 */

export interface NodeDossier {
  id: string;                 // node id
  name: string;
  summary: string;
  tags: string[];
  createdAt: string;
  updatedAt: string;
  social: {
    twitter?: string;
    youtube?: string;
    instagram?: string;
    linkedin?: string;
    facebook?: string;
    tiktok?: string;
  };
  media: {
    images: string[];
    videos: string[];
    documents: string[];
  };
  notes: DossierNote[];
  references: DossierReference[];
  evidenceFiles?: string[];   // uploaded local files
  timeline?: DossierTimelineEvent[];
  metadata?: {
    [key: string]: any;       // Extensible metadata
  };
}

export interface DossierNote {
  id: string;
  author: string;
  content: string;            // Markdown or HTML
  timestamp: string;
  lastEdited?: string;
  tags?: string[];
  isPinned?: boolean;
}

export interface DossierReference {
  id: string;
  title: string;
  url: string;
  description?: string;
  favicon?: string;
  addedAt: string;
  category?: 'article' | 'report' | 'video' | 'social' | 'document' | 'other';
}

export interface DossierTimelineEvent {
  id: string;
  type: 'edit' | 'note_added' | 'media_added' | 'reference_added' | 'tag_added' | 'export' | 'custom';
  description: string;
  timestamp: string;
  author?: string;
  metadata?: any;
}

export interface DossierExportOptions {
  includeMedia: boolean;
  includeNotes: boolean;
  includeReferences: boolean;
  includeTimeline: boolean;
  format: 'zip' | 'json' | 'markdown' | 'pdf';
}

export type DossierTab = 'overview' | 'notes' | 'media' | 'links' | 'timeline';

/**
 * Create a default empty dossier for a new node
 */
export const createDefaultDossier = (nodeId: string, nodeName: string): NodeDossier => ({
  id: nodeId,
  name: nodeName,
  summary: '',
  tags: [],
  createdAt: new Date().toISOString(),
  updatedAt: new Date().toISOString(),
  social: {},
  media: {
    images: [],
    videos: [],
    documents: []
  },
  notes: [],
  references: [],
  evidenceFiles: [],
  timeline: [
    {
      id: `timeline_${Date.now()}`,
      type: 'custom',
      description: 'Dossier created',
      timestamp: new Date().toISOString()
    }
  ]
});

/**
 * Add timeline event to dossier
 */
export const addTimelineEvent = (
  dossier: NodeDossier,
  type: DossierTimelineEvent['type'],
  description: string,
  metadata?: any
): NodeDossier => {
  const event: DossierTimelineEvent = {
    id: `timeline_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
    type,
    description,
    timestamp: new Date().toISOString(),
    metadata
  };

  return {
    ...dossier,
    timeline: [...(dossier.timeline || []), event],
    updatedAt: new Date().toISOString()
  };
};

/**
 * Extract tweet ID from Twitter URL
 */
export const extractTweetId = (url: string): string | null => {
  const match = url.match(/status\/(\d+)/);
  return match ? match[1] : null;
};

/**
 * Extract video ID from YouTube URL
 */
export const extractYouTubeId = (url: string): string | null => {
  const match = url.match(/(?:youtube\.com\/(?:[^\/]+\/.+\/|(?:v|e(?:mbed)?)\/|.*[?&]v=)|youtu\.be\/)([^"&?\/\s]{11})/);
  return match ? match[1] : null;
};

/**
 * Sanitize HTML content (basic sanitization - use DOMPurify in production)
 */
export const sanitizeHtml = (html: string): string => {
  // Basic sanitization - in production, use DOMPurify
  return html
    .replace(/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>/gi, '')
    .replace(/on\w+="[^"]*"/g, '')
    .replace(/on\w+='[^']*'/g, '');
};
