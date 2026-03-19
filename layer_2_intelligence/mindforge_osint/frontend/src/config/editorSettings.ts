/**
 * MindForge OSINT - Editor Settings
 * Global configuration for graph editor behavior
 */

// Grid Snapping
export const SNAP_GRID_SIZE = 20; // Grid cell size in pixels
export const SNAP_THRESHOLD = 8; // Distance to trigger snap (pixels)

// Feature Toggles
export const ENABLE_NODE_SNAP = true; // Auto-snap nodes to grid
export const ENABLE_FENCE_SNAP = true; // Auto-snap fences to grid
export const ENABLE_FENCE_RESIZE_SNAP = true; // Snap fence dimensions to grid
export const ENABLE_SNAP_GUIDES = false; // Show visual grid overlay (optional)

// Snap Behavior
export const SNAP_ON_DRAG = true; // Snap while dragging
export const SNAP_ON_DROP = true; // Snap when releasing
export const SNAP_NODE_TO_NODE = false; // Magnetic node-to-node alignment (future)
export const SNAP_FENCE_TO_FENCE = false; // Magnetic fence-to-fence alignment (future)

// Visual Feedback
export const SHOW_SNAP_INDICATOR = true; // Visual feedback when snapping
export const SNAP_INDICATOR_DURATION = 300; // ms
