/**
 * FENCE/VENN DIAGRAM SYSTEM TYPES
 * 
 * Defines fences for grouping nodes by allegiance, loyalty, organization, etc.
 */

import { Coalition } from './coalition';

export type FenceShape = 'rectangle' | 'circle';

export interface FencePosition {
  x: number;
  y: number;
}

export interface FenceDimensions {
  width: number;
  height: number;
  radius?: number; // For circular fences
}

export interface FenceTitleEntity {
  id: string;
  title: string;
  photo?: string; // Base64 or URL
  position: FencePosition; // Relative to fence
  style?: {
    backgroundColor?: string;
    textColor?: string;
    fontSize?: number;
    opacity?: number;
  };
}

export interface FenceLogo {
  imageUrl: string; // PNG/SVG URL or base64 data URL
  opacity: number; // Logo opacity (0-1)
  scale: number; // Size relative to fence (0-1)
  position: 'center' | 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right'; // Logo placement
  preserveAspectRatio?: boolean; // Whether to maintain aspect ratio
  blend?: 'normal' | 'multiply' | 'screen' | 'overlay' | 'soft-light'; // Blend mode
}

export interface FenceInfoBlock {
  title: string;
  description?: string;
  photo?: string; // Profile photo URL or base64
  details: Array<{
    label: string;
    value: string;
    icon?: string;
  }>;
  position: FencePosition; // Relative to fence
  style?: {
    backgroundColor?: string;
    textColor?: string;
    borderColor?: string;
    fontSize?: number;
    maxWidth?: number;
  };
}

export interface Fence {
  id: string;
  shape: FenceShape;
  position: FencePosition;
  dimensions: FenceDimensions;
  title: string;
  description?: string;
  category: FenceCategory;
  style: FenceStyle;
  fontSize?: number; // Font size for title
  fontWeight?: 'normal' | 'bold' | '600' | '700'; // Font weight for title
  fontFamily?: string; // Font family for title
  fontColor?: string; // Font color for title
  titleEntity?: FenceTitleEntity;
  logo?: FenceLogo; // New logo support
  infoBlock?: FenceInfoBlock; // New info block support
  coalition?: Coalition; // Intel HoverCard coalition data
  containedNodeIds: string[]; // Nodes within this fence
  metadata: {
    createdAt: string;
    lastModified: string;
    confidence?: number; // How certain is this grouping
    source?: string; // Evidence source for this grouping
    tags: string[];
  };
}

export type FenceCategory = 
  | 'allegiance'     // Political/loyalty groupings
  | 'organization'   // Company/group affiliations  
  | 'family'         // Family relationships
  | 'criminal'       // Criminal networks
  | 'geographic'     // Geographic regions
  | 'temporal'       // Time-based groupings
  | 'evidence'       // Evidence relationships
  | 'hypothesis'     // Theoretical connections
  | 'confirmed'      // Verified relationships
  | 'custom';        // User-defined

export interface FenceStyle {
  strokeColor: string;
  fillColor: string;
  strokeWidth: number;
  strokeDashArray?: string; // For dashed lines
  opacity: number;
  fillOpacity: number;
  borderRadius?: number; // For rounded rectangles
  shadow?: boolean;
  animation?: 'pulse' | 'glow' | 'none';
  blendMode?: 'normal' | 'multiply' | 'screen' | 'overlay' | 'darken' | 'lighten' | 'color-dodge' | 'color-burn';
}

// Predefined fence category styles
export const FENCE_CATEGORY_STYLES: Record<FenceCategory, FenceStyle> = {
  allegiance: {
    strokeColor: '#3b82f6', // Blue
    fillColor: '#dbeafe',
    strokeWidth: 2,
    opacity: 0.9,
    fillOpacity: 0.85, // Increased to cover background
    shadow: true,
    blendMode: 'normal' // Changed to normal for better coverage
  },
  organization: {
    strokeColor: '#10b981', // Green
    fillColor: '#d1fae5',
    strokeWidth: 2,
    opacity: 0.9,
    fillOpacity: 0.85,
    shadow: true,
    blendMode: 'normal'
  },
  family: {
    strokeColor: '#f59e0b', // Amber
    fillColor: '#fef3c7',
    strokeWidth: 2,
    opacity: 0.9,
    fillOpacity: 0.85,
    shadow: true,
    blendMode: 'normal'
  },
  criminal: {
    strokeColor: '#ef4444', // Red
    fillColor: '#fee2e2',
    strokeWidth: 3,
    strokeDashArray: '10,5',
    opacity: 0.9,
    fillOpacity: 0.85,
    shadow: true,
    animation: 'pulse',
    blendMode: 'normal'
  },
  geographic: {
    strokeColor: '#8b5cf6', // Purple
    fillColor: '#ede9fe',
    strokeWidth: 2,
    opacity: 0.8,
    fillOpacity: 0.85,
    borderRadius: 8,
    blendMode: 'normal'
  },
  temporal: {
    strokeColor: '#06b6d4', // Cyan
    fillColor: '#cffafe',
    strokeWidth: 2,
    strokeDashArray: '5,5',
    opacity: 0.8,
    fillOpacity: 0.85,
    blendMode: 'normal'
  },
  evidence: {
    strokeColor: '#84cc16', // Lime
    fillColor: '#ecfccb',
    strokeWidth: 2,
    opacity: 0.9,
    fillOpacity: 0.85,
    shadow: true,
    blendMode: 'normal'
  },
  hypothesis: {
    strokeColor: '#f97316', // Orange
    fillColor: '#fed7aa',
    strokeWidth: 1,
    strokeDashArray: '15,10',
    opacity: 0.7,
    fillOpacity: 0.75, // Slightly less for hypothesis
    blendMode: 'normal'
  },
  confirmed: {
    strokeColor: '#059669', // Emerald
    fillColor: '#d1fae5',
    strokeWidth: 3,
    opacity: 1.0,
    fillOpacity: 0.9, // Highest for confirmed
    shadow: true,
    animation: 'glow',
    blendMode: 'normal'
  },
  custom: {
    strokeColor: '#6b7280', // Gray
    fillColor: '#f3f4f6',
    strokeWidth: 2,
    opacity: 0.8,
    fillOpacity: 0.85,
    blendMode: 'normal'
  }
};

// Default fence dimensions
export const DEFAULT_FENCE_DIMENSIONS: Record<FenceShape, FenceDimensions> = {
  rectangle: {
    width: 400,
    height: 300
  },
  circle: {
    width: 350,
    height: 350,
    radius: 175
  }
};

export interface FenceInteraction {
  isDragging: boolean;
  isResizing: boolean;
  isSelected: boolean;
  resizeHandle?: 'nw' | 'ne' | 'sw' | 'se' | 'n' | 's' | 'e' | 'w'; // Resize handles
}

export interface FenceCreationParams {
  shape: FenceShape;
  category: FenceCategory;
  title: string;
  position: FencePosition;
  description?: string;
  fontSize?: number; // Font size for title
  fontWeight?: 'normal' | 'bold' | '600' | '700'; // Font weight for title
  fontFamily?: string; // Font family for title
  fontColor?: string; // Font color for title
  customStyle?: Partial<FenceStyle>;
  logo?: Partial<FenceLogo>;
  infoBlock?: Partial<FenceInfoBlock>;
}