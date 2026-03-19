import React from 'react';
import { DossierToggle } from './DossierToggle';
import { NoteIcon, MediaIcon, LinkIcon, TimelineIcon } from './icons';
import { createDefaultDossier, NodeDossier } from '../types/dossier';

/**
 * EXAMPLE 1: Basic DossierToggle Usage
 * 
 * Drop this into any component to add compact dossier modules
 */
export const Example1_BasicUsage = () => {
  // Create or fetch a dossier
  const dossier = createDefaultDossier('node-123', 'John Doe');
  
  // Add some sample data
  dossier.notes = [
    { id: '1', content: 'Initial contact made', author: 'Agent Smith', timestamp: new Date().toISOString(), isPinned: false }
  ];
  dossier.media.images = ['https://via.placeholder.com/150'];
  dossier.references = [
    { id: '1', title: 'LinkedIn Profile', url: 'https://linkedin.com/in/johndoe', category: 'social', addedAt: new Date().toISOString() }
  ];

  return (
    <div className="p-6 max-w-md">
      <h2 className="text-xl font-bold mb-4">Node: {dossier.name}</h2>
      <p className="text-sm opacity-70 mb-4">{dossier.summary || 'No summary yet...'}</p>
      
      {/* Compact module toggle */}
      <DossierToggle dossier={dossier} />
    </div>
  );
};

/**
 * EXAMPLE 2: Icons in Custom Buttons
 * 
 * Use the animated icons anywhere in your UI
 */
export const Example2_CustomIcons = () => {
  const [activeTab, setActiveTab] = React.useState('notes');

  return (
    <div className="flex gap-2">
      <button 
        className={`button-accent ${activeTab === 'notes' ? 'shadow-glow' : ''}`}
        onClick={() => setActiveTab('notes')}
      >
        <NoteIcon active={activeTab === 'notes'} />
        <span className="ml-2">Notes</span>
      </button>
      
      <button 
        className={`button-accent ${activeTab === 'media' ? 'shadow-glow' : ''}`}
        onClick={() => setActiveTab('media')}
      >
        <MediaIcon active={activeTab === 'media'} />
        <span className="ml-2">Media</span>
      </button>
      
      <button 
        className={`button-accent ${activeTab === 'links' ? 'shadow-glow' : ''}`}
        onClick={() => setActiveTab('links')}
      >
        <LinkIcon active={activeTab === 'links'} />
        <span className="ml-2">Links</span>
      </button>
      
      <button 
        className={`button-accent ${activeTab === 'timeline' ? 'shadow-glow' : ''}`}
        onClick={() => setActiveTab('timeline')}
      >
        <TimelineIcon active={activeTab === 'timeline'} />
        <span className="ml-2">Timeline</span>
      </button>
    </div>
  );
};

/**
 * EXAMPLE 3: Node Card with DossierToggle
 * 
 * Complete node card implementation
 */
export const Example3_NodeCard = ({ nodeId }: { nodeId: string }) => {
  const dossier = createDefaultDossier(nodeId, 'Sample Node');
  
  // Add sample data
  dossier.summary = 'Person of interest identified during investigation';
  dossier.tags = ['suspect', 'witness', 'key-figure'];
  dossier.notes = [
    { id: '1', content: 'First sighting at location A', author: 'Detective', timestamp: new Date().toISOString(), isPinned: true },
    { id: '2', content: 'Associated with organization X', author: 'Analyst', timestamp: new Date().toISOString(), isPinned: false }
  ];
  dossier.media.images = [
    'https://via.placeholder.com/200',
    'https://via.placeholder.com/200/ff0000'
  ];

  return (
    <div className="p-4 bg-[var(--panel)] border border-[var(--border)] rounded-lg shadow-dossier dossier-fade">
      {/* Header */}
      <div className="flex items-start justify-between mb-3">
        <div className="flex-1">
          <h3 className="text-lg font-bold text-[var(--accent)]">
            {dossier.name}
          </h3>
          <p className="text-sm opacity-70 mt-1">
            {dossier.summary}
          </p>
        </div>
        <button className="text-xs opacity-60 hover:opacity-100 transition-opacity">
          ⋮
        </button>
      </div>

      {/* Tags */}
      {dossier.tags && dossier.tags.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-3">
          {dossier.tags.map((tag: string) => (
            <span 
              key={tag}
              className="px-2 py-1 bg-[var(--accent)]/20 rounded text-xs text-[var(--accent)]"
            >
              {tag}
            </span>
          ))}
        </div>
      )}

      {/* Compact Dossier Modules */}
      <DossierToggle dossier={dossier} />
      
      {/* Footer Actions */}
      <div className="flex gap-2 mt-3 pt-3 border-t border-[var(--border)]">
        <button className="flex-1 button-accent text-xs">
          📝 Edit
        </button>
        <button className="flex-1 button-accent text-xs">
          🔗 Link
        </button>
        <button className="flex-1 button-accent text-xs">
          📤 Share
        </button>
      </div>
    </div>
  );
};

/**
 * EXAMPLE 4: Hover Icons with Wiggle
 * 
 * Add playful hover animations
 */
export const Example4_HoverIcons = () => {
  return (
    <div className="flex gap-4 p-4">
      <div className="icon-hover cursor-pointer">
        <NoteIcon />
      </div>
      <div className="icon-hover cursor-pointer">
        <MediaIcon />
      </div>
      <div className="icon-hover cursor-pointer">
        <LinkIcon />
      </div>
      <div className="icon-hover cursor-pointer">
        <TimelineIcon />
      </div>
    </div>
  );
};

/**
 * EXAMPLE 5: With Update Callback
 * 
 * Handle dossier updates
 */
export const Example5_WithCallback = () => {
  const [dossier, setDossier] = React.useState(
    createDefaultDossier('node-456', 'Jane Smith')
  );

  const handleUpdate = (updates: Partial<NodeDossier>) => {
    console.log('Dossier updated:', updates);
    setDossier((prev: NodeDossier) => ({ ...prev, ...updates }));
    
    // Save to localStorage or backend
    localStorage.setItem(`dossier-${dossier.id}`, JSON.stringify({ ...dossier, ...updates }));
  };

  return (
    <div className="p-6">
      <h2>Editable Dossier</h2>
      <DossierToggle dossier={dossier} onUpdate={handleUpdate} />
    </div>
  );
};

/**
 * EXAMPLE 6: Large Icon Variant
 * 
 * Scale icons for hero sections
 */
export const Example6_LargeIcons = () => {
  return (
    <div className="flex gap-6 p-8">
      <div className="scale-150">
        <NoteIcon active={true} />
      </div>
      <div className="scale-150">
        <MediaIcon active={false} />
      </div>
      <div className="scale-150">
        <LinkIcon active={false} />
      </div>
      <div className="scale-150">
        <TimelineIcon active={true} />
      </div>
    </div>
  );
};

/**
 * EXAMPLE 7: Inline in Graph Node
 * 
 * Add to your ReactFlow node component
 */
export const Example7_GraphNode = ({ data }: any) => {
  const dossier = data.dossier || createDefaultDossier(data.id, data.label);

  return (
    <div className="node-wrapper p-3 bg-[var(--panel)] rounded-lg shadow-dossier min-w-[280px]">
      {/* Node header */}
      <div className="flex items-center gap-2 mb-2">
        <span className="text-2xl">{data.icon || '👤'}</span>
        <div className="flex-1">
          <h4 className="font-bold text-sm">{data.label}</h4>
          <p className="text-xs opacity-60">{data.category || 'Person'}</p>
        </div>
      </div>

      {/* Compact dossier access */}
      <DossierToggle dossier={dossier} />
    </div>
  );
};

// Export all examples
export default {
  Example1_BasicUsage,
  Example2_CustomIcons,
  Example3_NodeCard,
  Example4_HoverIcons,
  Example5_WithCallback,
  Example6_LargeIcons,
  Example7_GraphNode
};
