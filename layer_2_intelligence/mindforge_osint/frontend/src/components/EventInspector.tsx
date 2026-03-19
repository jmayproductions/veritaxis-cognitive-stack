import { useState, useEffect, useMemo, useCallback, useRef } from "react";
import { GraphNodeData, NodeAttribute } from "../types/nodes";
import { exportEventReport, generateMarkdownReport } from "../utils/reportGenerator";
import { useOSINTGraphStore } from "../hooks/useGraphStore";
import PortraitPhotoBox from "./PortraitPhotoBox";
import OrganizationLogoManager from "./OrganizationLogoManager";
import LocationPanoramicManager from "./LocationPanoramicManager";
import ForensicPhotoGallery from "./ForensicPhotoGallery";

interface EventInspectorProps {
  event: GraphNodeData | null;
  onClose: () => void;
}

const CATEGORY_DETAILS: Record<GraphNodeData["category"], { label: string; icon: string; accent: string }> = {
  // Core entities
  event: { label: "Event", icon: "📅", accent: "text-sky-300" },
  person: { label: "Person", icon: "🧑", accent: "text-amber-300" },
  organization: { label: "Organization", icon: "🏢", accent: "text-violet-300" },
  location: { label: "Location", icon: "📍", accent: "text-emerald-300" },
  
  // Asset/Resource nodes
  financial_account: { label: "Financial Account", icon: "💳", accent: "text-green-300" },
  digital_infrastructure: { label: "Digital Infrastructure", icon: "🌐", accent: "text-cyan-300" },
  property: { label: "Property", icon: "🏠", accent: "text-orange-300" },
  document: { label: "Document", icon: "📄", accent: "text-slate-300" },
  
  // Legal/Administrative nodes
  case_docket: { label: "Legal Case", icon: "⚖️", accent: "text-red-300" },
  evidence_item: { label: "Evidence", icon: "�", accent: "text-teal-300" },
  
  // Information/Narrative nodes
  narrative_claim: { label: "Narrative/Claim", icon: "💭", accent: "text-purple-300" },
  media_outlet: { label: "Media Outlet", icon: "📺", accent: "text-indigo-300" },
  campaign_operation: { label: "Campaign/Operation", icon: "🎯", accent: "text-yellow-300" },
  
  // Identity/Evidence nodes
  alias_identity: { label: "Alias/Identity", icon: "🎭", accent: "text-gray-300" },
  pattern_signature: { label: "Pattern/Signature", icon: "🧬", accent: "text-lime-300" },
  relationship_cluster: { label: "Relationship Cluster", icon: "🔗", accent: "text-blue-300" },
};

const GenericNodeInspector = ({ node, onClose }: { node: GraphNodeData; onClose: () => void }) => {
  const { updateNode } = useOSINTGraphStore();
  const [formState, setFormState] = useState({
    title: node.title ?? "",
    summary: node.summary ?? "",
    attributes: (node.attributes ?? []) as NodeAttribute[],
    tags: [...(node.tags ?? [])],
    links: [...(node.links ?? [])],
    images: [...(node.images ?? [])],
    videos: [...(node.videos ?? [])],
    audio: [...(node.audio ?? [])],
    files: [...(node.files ?? [])],
    confidence: node.confidence ?? 0.5,
    portrait: node.portrait ?? null,
    portraitSize: node.portraitSize ?? 128,
    factionColor: node.factionColor ?? null,
    eventThumbnail: node.eventThumbnail ?? null,
    nodeBackgroundColor: node.nodeBackgroundColor ?? null,
    nodeGlowColor: node.nodeGlowColor ?? null,
    organizationLogo: node.organizationLogo ?? null,
    panoramicPhoto: node.panoramicPhoto ?? null,
    forensicGallery: node.forensicGallery ?? []
  });
  const [tagInput, setTagInput] = useState("");
  const [linkInput, setLinkInput] = useState("");
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [lastSaved, setLastSaved] = useState<Date | null>(null);
  const prevNodeIdRef = useRef<string | undefined>(node.nodeId);

  useEffect(() => {
    // Only reset form state if the node ID has changed (different node selected)
    if (node.nodeId !== prevNodeIdRef.current) {
      setFormState({
        title: node.title ?? "",
        summary: node.summary ?? "",
        attributes: (node.attributes ?? []) as NodeAttribute[],
        tags: [...(node.tags ?? [])],
        links: [...(node.links ?? [])],
        images: [...(node.images ?? [])],
        videos: [...(node.videos ?? [])],
        audio: [...(node.audio ?? [])],
        files: [...(node.files ?? [])],
        confidence: node.confidence ?? 0.5,
        portrait: node.portrait ?? null,
        portraitSize: node.portraitSize ?? 128,
        factionColor: node.factionColor ?? null,
        eventThumbnail: node.eventThumbnail ?? null,
        nodeBackgroundColor: node.nodeBackgroundColor ?? null,
        nodeGlowColor: node.nodeGlowColor ?? null,
        organizationLogo: node.organizationLogo ?? null,
        panoramicPhoto: node.panoramicPhoto ?? null,
        forensicGallery: node.forensicGallery ?? []
      });
      setTagInput("");
      setLinkInput("");
      prevNodeIdRef.current = node.nodeId;
    }
  }, [node.nodeId]); // Only depend on nodeId, not the entire node object

  const categoryMeta = useMemo(() => CATEGORY_DETAILS[node.category], [node.category]);

  const updateAttribute = (index: number, key: keyof NodeAttribute, value: string) => {
    setFormState((prev) => {
      const nextAttributes = [...prev.attributes];
      const target = nextAttributes[index] ?? { label: "", value: "" };
      nextAttributes[index] = { ...target, [key]: value } as NodeAttribute;
      return { ...prev, attributes: nextAttributes };
    });
  };

  const addAttribute = () => {
    setFormState((prev) => ({
      ...prev,
      attributes: [...prev.attributes, { label: "Attribute", value: "" }]
    }));
  };

  const removeAttribute = (index: number) => {
    setFormState((prev) => ({
      ...prev,
      attributes: prev.attributes.filter((_, i) => i !== index)
    }));
  };

  const addTag = () => {
    const trimmed = tagInput.trim();
    if (!trimmed || formState.tags.includes(trimmed)) return;
    setFormState((prev) => ({ ...prev, tags: [...prev.tags, trimmed] }));
    setTagInput("");
    // Auto-save after adding tag
    setTimeout(() => {
      autoSave();
    }, 100);
  };

  const removeTag = (index: number) => {
    setFormState((prev) => ({
      ...prev,
      tags: prev.tags.filter((_, i) => i !== index)
    }));
    // Auto-save after removing tag
    setTimeout(() => {
      autoSave();
    }, 100);
  };

  const addLink = () => {
    const trimmed = linkInput.trim();
    if (!trimmed || formState.links.includes(trimmed)) return;
    setFormState((prev) => ({ ...prev, links: [...prev.links, trimmed] }));
    setLinkInput("");
    // Auto-save after adding link
    setTimeout(() => {
      autoSave();
    }, 100);
  };

  const removeLink = (index: number) => {
    setFormState((prev) => ({
      ...prev,
      links: prev.links.filter((_, i) => i !== index)
    }));
    // Auto-save after removing link
    setTimeout(() => {
      autoSave();
    }, 100);
  };

  // File upload handler
  const handleFileUpload = async (files: FileList) => {
    setUploading(true);
    try {
      for (const file of Array.from(files)) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch('http://127.0.0.1:8000/upload/file', {
          method: 'POST',
          body: formData
        });

        if (response.ok) {
          const result = await response.json();
          const filename = result.filename;
          
          // Categorize file by type and update formState
          if (file.type.startsWith('image/')) {
            setFormState(prev => {
              const newState = {
                ...prev,
                images: [...prev.images, filename]
              };
              // Save immediately with the new state
              updateNode(node.nodeId, {
                title: newState.title,
                summary: newState.summary,
                attributes: newState.attributes,
                tags: newState.tags,
                links: newState.links,
                images: newState.images,
                videos: newState.videos,
                audio: newState.audio,
                files: newState.files,
                confidence: newState.confidence,
                portrait: newState.portrait || undefined
              });
              return newState;
            });
          } else if (file.type.startsWith('video/')) {
            setFormState(prev => {
              const newState = {
                ...prev,
                videos: [...prev.videos, filename]
              };
              updateNode(node.nodeId, {
                title: newState.title,
                summary: newState.summary,
                attributes: newState.attributes,
                tags: newState.tags,
                links: newState.links,
                images: newState.images,
                videos: newState.videos,
                audio: newState.audio,
                files: newState.files,
                confidence: newState.confidence,
                portrait: newState.portrait || undefined
              });
              return newState;
            });
          } else if (file.type.startsWith('audio/')) {
            setFormState(prev => {
              const newState = {
                ...prev,
                audio: [...prev.audio, filename]
              };
              updateNode(node.nodeId, {
                title: newState.title,
                summary: newState.summary,
                attributes: newState.attributes,
                tags: newState.tags,
                links: newState.links,
                images: newState.images,
                videos: newState.videos,
                audio: newState.audio,
                files: newState.files,
                confidence: newState.confidence,
                portrait: newState.portrait || undefined
              });
              return newState;
            });
          } else {
            setFormState(prev => {
              const newState = {
                ...prev,
                files: [...prev.files, filename]
              };
              updateNode(node.nodeId, {
                title: newState.title,
                summary: newState.summary,
                attributes: newState.attributes,
                tags: newState.tags,
                links: newState.links,
                images: newState.images,
                videos: newState.videos,
                audio: newState.audio,
                files: newState.files,
                confidence: newState.confidence,
                portrait: newState.portrait || undefined
              });
              return newState;
            });
          }
        } else {
          const errorText = await response.text();
          alert(`Upload failed: ${errorText}`);
        }
      }
      
      // No delayed auto-save needed since we save immediately above
    } catch (error) {
      console.error('Upload error:', error);
      alert('Upload failed. Please make sure the backend server is running on http://127.0.0.1:8000');
    } finally {
      setUploading(false);
    }
  };

  const handleSave = () => {
    console.log("GenericNodeInspector - Saving node:", node.nodeId, formState);
    setSaving(true);
    
    try {
      updateNode(node.nodeId, {
        title: formState.title,
        summary: formState.summary,
        attributes: formState.attributes,
        tags: formState.tags,
        links: formState.links,
        images: formState.images,
        videos: formState.videos,
        audio: formState.audio,
        files: formState.files,
        confidence: formState.confidence,
        portrait: formState.portrait || undefined
      });
      setLastSaved(new Date());
      console.log("GenericNodeInspector - Save completed");
    } catch (error) {
      console.error("GenericNodeInspector - Save failed:", error);
      alert("Failed to save changes. Please try again.");
    } finally {
      setSaving(false);
    }
  };

  // Auto-save function for immediate updates
  const autoSave = useCallback(() => {
    console.log("GenericNodeInspector - Auto-saving node:", node.nodeId);
    updateNode(node.nodeId, {
      title: formState.title,
      summary: formState.summary,
      attributes: formState.attributes,
      tags: formState.tags,
      links: formState.links,
      images: formState.images,
      videos: formState.videos,
      audio: formState.audio,
      files: formState.files,
      confidence: formState.confidence,
      portrait: formState.portrait || undefined,
      portraitSize: formState.portraitSize || undefined,
      factionColor: formState.factionColor || undefined,
      eventThumbnail: formState.eventThumbnail || undefined
    });
    setLastSaved(new Date());
  }, [node.nodeId, formState, updateNode]);

  const handleReset = () => {
    setFormState({
      title: node.title ?? "",
      summary: node.summary ?? "",
      attributes: (node.attributes ?? []) as NodeAttribute[],
      tags: [...(node.tags ?? [])],
      links: [...(node.links ?? [])],
      images: [...(node.images ?? [])],
      videos: [...(node.videos ?? [])],
      audio: [...(node.audio ?? [])],
      files: [...(node.files ?? [])],
      confidence: node.confidence ?? 0.5,
      portrait: node.portrait ?? null,
      portraitSize: node.portraitSize ?? 128,
      factionColor: node.factionColor ?? null,
      eventThumbnail: node.eventThumbnail ?? null,
      nodeBackgroundColor: node.nodeBackgroundColor ?? null,
      nodeGlowColor: node.nodeGlowColor ?? null,
      organizationLogo: node.organizationLogo ?? null,
      panoramicPhoto: node.panoramicPhoto ?? null,
      forensicGallery: node.forensicGallery ?? []
    });
    setTagInput("");
    setLinkInput("");
  };

  return (
    <div className="fixed right-0 top-0 h-full w-96 bg-slate-950 border-l border-slate-700 text-white overflow-hidden flex flex-col z-50 panel crt-screen">
      <div className="p-4 border-b border-slate-700 flex justify-between items-start">
        <div className="flex-1 pr-2 space-y-2">
          <div className="text-xs uppercase tracking-wide text-slate-400 flex items-center gap-2">
            <span className={categoryMeta.accent}>{categoryMeta.icon}</span>
            <span>{categoryMeta.label} Node</span>
            {lastSaved && (
              <span className="text-green-400 text-xs ml-auto">
                ✓ {lastSaved.toLocaleTimeString()}
              </span>
            )}
          </div>
          <input
            type="text"
            value={formState.title}
            onChange={(e) => setFormState((prev) => ({ ...prev, title: e.target.value }))}
            onBlur={() => {
              // Auto-save when user finishes editing title
              setTimeout(() => {
                autoSave();
              }, 200);
            }}
            className="w-full bg-slate-900 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none text-sm font-semibold"
            placeholder="Node title"
          />
        </div>
        <button onClick={onClose} className="text-slate-400 hover:text-white text-xl leading-none">
          ✕
        </button>
      </div>

      <div className="flex-1 overflow-y-auto custom-scrollbar p-4 space-y-4">
        <div>
          <label className="text-xs text-slate-400 uppercase tracking-wide">Summary</label>
          <textarea
            value={formState.summary}
            onChange={(e) => setFormState((prev) => ({ ...prev, summary: e.target.value }))}
            onBlur={() => {
              // Auto-save when user finishes editing summary
              setTimeout(() => {
                autoSave();
              }, 200);
            }}
            className="w-full bg-slate-900 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none text-sm mt-1"
            rows={4}
            placeholder="Describe this node"
          />
        </div>

        {/* Portrait Photo Box for Person Nodes */}
        {node.category === 'person' && (
          <>
            <PortraitPhotoBox
              portrait={formState.portrait}
              nodeId={node.nodeId} // Pass nodeId for file tracking
              onPortraitUpdate={(portrait) => {
                setFormState(prev => ({ ...prev, portrait }));
                // Auto-save when portrait is updated
                setTimeout(() => {
                  autoSave();
                }, 200);
              }}
              onRemovePortrait={() => {
                setFormState(prev => ({ ...prev, portrait: null }));
                // Auto-save when portrait is removed
                setTimeout(() => {
                  autoSave();
                }, 200);
              }}
            />
            
            {/* Portrait Size Slider - Custom Sizing for Hierarchy */}
            {formState.portrait && (
              <div className="mb-6">
                <label className="block text-sm font-medium text-slate-300 mb-3">
                  Portrait Display Size
                  <span className="text-xs text-slate-500 ml-2">(Drag to adjust hierarchy importance)</span>
                </label>
                
                {/* Size Preview */}
                <div className="mb-4 flex items-center justify-center">
                  <div 
                    className="relative overflow-hidden rounded-lg bg-slate-700 border-2 border-amber-500/50"
                    style={{ 
                      height: `${formState.portraitSize}px`,
                      width: `${Math.floor(formState.portraitSize * 0.8)}px`,
                      maxWidth: '100%'
                    }}
                  >
                    <img
                      src={formState.portrait}
                      alt="Size preview"
                      className="h-full w-full object-cover"
                    />
                    <div className="absolute bottom-2 right-2 bg-black/70 rounded px-2 py-1 text-xs text-amber-300">
                      {formState.portraitSize}px
                    </div>
                  </div>
                </div>
                
                {/* Slider Control */}
                <div className="space-y-3">
                  <input
                    type="range"
                    min="64"
                    max="320"
                    step="8"
                    value={formState.portraitSize}
                    onChange={(e) => {
                      const newSize = parseInt(e.target.value);
                      setFormState(prev => ({ ...prev, portraitSize: newSize }));
                      setTimeout(() => autoSave(), 200);
                    }}
                    className="w-full h-2 bg-slate-600 rounded-lg appearance-none cursor-pointer slider-thumb"
                    style={{
                      background: `linear-gradient(to right, #f59e0b 0%, #f59e0b ${((formState.portraitSize - 64) / (320 - 64)) * 100}%, #475569 ${((formState.portraitSize - 64) / (320 - 64)) * 100}%, #475569 100%)`
                    }}
                  />
                  
                  {/* Size Labels */}
                  <div className="flex justify-between text-xs text-slate-400">
                    <span>64px (Smallest)</span>
                    <span className="font-bold text-amber-400">{formState.portraitSize}px</span>
                    <span>320px (Largest)</span>
                  </div>
                  
                  {/* Quick Presets */}
                  <div className="flex gap-2 flex-wrap">
                    <button
                      type="button"
                      onClick={() => {
                        setFormState(prev => ({ ...prev, portraitSize: 80 }));
                        setTimeout(() => autoSave(), 200);
                      }}
                      className="px-3 py-1 text-xs bg-slate-700 hover:bg-slate-600 text-slate-300 rounded border border-slate-600"
                    >
                      80px Underling
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setFormState(prev => ({ ...prev, portraitSize: 128 }));
                        setTimeout(() => autoSave(), 200);
                      }}
                      className="px-3 py-1 text-xs bg-slate-700 hover:bg-slate-600 text-slate-300 rounded border border-slate-600"
                    >
                      128px Regular
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setFormState(prev => ({ ...prev, portraitSize: 192 }));
                        setTimeout(() => autoSave(), 200);
                      }}
                      className="px-3 py-1 text-xs bg-slate-700 hover:bg-slate-600 text-slate-300 rounded border border-slate-600"
                    >
                      192px Senior
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setFormState(prev => ({ ...prev, portraitSize: 256 }));
                        setTimeout(() => autoSave(), 200);
                      }}
                      className="px-3 py-1 text-xs bg-slate-700 hover:bg-slate-600 text-slate-300 rounded border border-slate-600"
                    >
                      256px Boss
                    </button>
                  </div>
                  
                  <div className="text-xs text-slate-400 text-center mt-2">
                    💡 Larger sizes for bosses/leaders, smaller for subordinates
                  </div>
                </div>
              </div>
            )}

            {/* Faction Color Picker - for Person Nodes */}
            {node.category === 'person' && (
              <div className="space-y-3">
                <label className="text-xs text-slate-400 uppercase tracking-wide flex items-center gap-2">
                  🎨 Faction/Group Color
                  <span className="text-slate-500 text-[10px]">(Shows allegiance)</span>
                </label>
                <div className="space-y-3">
                  <div className="flex items-center gap-3">
                    <input
                      type="color"
                      value={formState.factionColor || '#64748b'}
                      onChange={(e) => {
                        setFormState(prev => ({ ...prev, factionColor: e.target.value }));
                        setTimeout(() => autoSave(), 200);
                      }}
                      className="w-12 h-12 rounded cursor-pointer border-2 border-slate-600"
                    />
                    <div className="flex-1">
                      <div className="text-sm text-slate-300 font-medium">
                        {formState.factionColor ? formState.factionColor.toUpperCase() : 'None'}
                      </div>
                      <div className="text-xs text-slate-500">
                        Used for node border highlighting
                      </div>
                    </div>
                    {formState.factionColor && (
                      <button
                        type="button"
                        onClick={() => {
                          setFormState(prev => ({ ...prev, factionColor: null }));
                          setTimeout(() => autoSave(), 200);
                        }}
                        className="px-2 py-1 text-xs bg-red-900/20 text-red-400 hover:bg-red-900/30 rounded border border-red-800/50"
                      >
                        Clear
                      </button>
                    )}
                  </div>
                  
                  {/* Preset Faction Colors */}
                  <div className="grid grid-cols-8 gap-2">
                    {[
                      { color: '#ef4444', name: 'Red' },
                      { color: '#f97316', name: 'Orange' },
                      { color: '#f59e0b', name: 'Amber' },
                      { color: '#eab308', name: 'Yellow' },
                      { color: '#22c55e', name: 'Green' },
                      { color: '#06b6d4', name: 'Cyan' },
                      { color: '#3b82f6', name: 'Blue' },
                      { color: '#8b5cf6', name: 'Purple' },
                      { color: '#ec4899', name: 'Pink' },
                      { color: '#f43f5e', name: 'Rose' },
                      { color: '#14b8a6', name: 'Teal' },
                      { color: '#84cc16', name: 'Lime' },
                      { color: '#6366f1', name: 'Indigo' },
                      { color: '#a855f7', name: 'Violet' },
                      { color: '#d946ef', name: 'Fuchsia' },
                      { color: '#64748b', name: 'Slate' }
                    ].map((preset) => (
                      <button
                        key={preset.color}
                        type="button"
                        onClick={() => {
                          setFormState(prev => ({ ...prev, factionColor: preset.color }));
                          setTimeout(() => autoSave(), 200);
                        }}
                        className="w-8 h-8 rounded border-2 border-slate-700 hover:border-slate-500 hover:scale-110 transition-transform"
                        style={{ backgroundColor: preset.color }}
                        title={preset.name}
                      />
                    ))}
                  </div>
                  
                  <div className="text-xs text-slate-400 text-center">
                    💡 Color-code people by faction, team, or organization
                  </div>
                </div>
              </div>
            )}

            {/* Node Background & Glow Color - All Node Types */}
            <div className="space-y-4 p-4 bg-slate-900/50 rounded-lg border border-slate-700">
              <div className="text-xs text-slate-400 uppercase tracking-wide font-semibold flex items-center gap-2">
                🎨 Custom Node Colors
                <span className="text-slate-500 text-[10px]">(Override category defaults)</span>
              </div>
              
              {/* Background Color */}
              <div className="space-y-3">
                <label className="text-xs text-slate-400 uppercase tracking-wide flex items-center gap-2">
                  Background Color
                </label>
                <div className="flex items-center gap-3">
                  <input
                    type="color"
                    value={formState.nodeBackgroundColor || '#1e293b'}
                    onChange={(e) => {
                      setFormState(prev => ({ ...prev, nodeBackgroundColor: e.target.value }));
                      setTimeout(() => autoSave(), 200);
                    }}
                    className="w-12 h-12 rounded cursor-pointer border-2 border-slate-600"
                  />
                  <div className="flex-1">
                    <div className="text-sm text-slate-300 font-medium">
                      {formState.nodeBackgroundColor ? formState.nodeBackgroundColor.toUpperCase() : 'Default'}
                    </div>
                    <div className="text-xs text-slate-500">
                      Card background color
                    </div>
                  </div>
                  {formState.nodeBackgroundColor && (
                    <button
                      type="button"
                      onClick={() => {
                        setFormState(prev => ({ ...prev, nodeBackgroundColor: null }));
                        setTimeout(() => autoSave(), 200);
                      }}
                      className="px-2 py-1 text-xs text-red-400 hover:text-red-300 hover:bg-red-500/10 rounded"
                    >
                      Clear
                    </button>
                  )}
                </div>
              </div>

              {/* Glow/Border Color */}
              <div className="space-y-3">
                <label className="text-xs text-slate-400 uppercase tracking-wide flex items-center gap-2">
                  Border/Glow Color
                </label>
                <div className="flex items-center gap-3">
                  <input
                    type="color"
                    value={formState.nodeGlowColor || '#3b82f6'}
                    onChange={(e) => {
                      setFormState(prev => ({ ...prev, nodeGlowColor: e.target.value }));
                      setTimeout(() => autoSave(), 200);
                    }}
                    className="w-12 h-12 rounded cursor-pointer border-2 border-slate-600"
                  />
                  <div className="flex-1">
                    <div className="text-sm text-slate-300 font-medium">
                      {formState.nodeGlowColor ? formState.nodeGlowColor.toUpperCase() : 'Default'}
                    </div>
                    <div className="text-xs text-slate-500">
                      Border and glow effect
                    </div>
                  </div>
                  {formState.nodeGlowColor && (
                    <button
                      type="button"
                      onClick={() => {
                        setFormState(prev => ({ ...prev, nodeGlowColor: null }));
                        setTimeout(() => autoSave(), 200);
                      }}
                      className="px-2 py-1 text-xs text-red-400 hover:text-red-300 hover:bg-red-500/10 rounded"
                    >
                      Clear
                    </button>
                  )}
                </div>
              </div>

              <div className="text-xs text-slate-400 text-center">
                💡 Custom colors override category-based styling
              </div>
            </div>
          </>
        )}

        {/* Event Thumbnail for Event Nodes */}
        {node.category === 'event' && (
          <div className="space-y-3">
            <label className="text-xs text-slate-400 uppercase tracking-wide flex items-center gap-2">
              🖼️ Event Thumbnail
              <span className="text-slate-500 text-[10px]">(16:9 recommended)</span>
            </label>
            <div className="space-y-3">
              {formState.eventThumbnail ? (
                <div className="space-y-2">
                  <div className="relative aspect-video rounded-lg overflow-hidden border-2 border-slate-700">
                    <img 
                      src={formState.eventThumbnail} 
                      alt="Event thumbnail" 
                      className="w-full h-full object-cover"
                    />
                    <button
                      type="button"
                      onClick={() => {
                        setFormState(prev => ({ ...prev, eventThumbnail: null }));
                        setTimeout(() => autoSave(), 200);
                      }}
                      className="absolute top-2 right-2 p-1 bg-red-900/80 hover:bg-red-800 text-white rounded-full text-xs"
                    >
                      ✕
                    </button>
                  </div>
                </div>
              ) : (
                <label className="block cursor-pointer">
                  <div className="aspect-video rounded-lg border-2 border-dashed border-slate-600 hover:border-slate-500 flex flex-col items-center justify-center gap-2 bg-slate-900/50 transition-all">
                    <div className="text-3xl">📷</div>
                    <div className="text-xs text-slate-400">Click to upload thumbnail</div>
                    <div className="text-[10px] text-slate-500">Drag & drop also works</div>
                  </div>
                  <input
                    type="file"
                    accept="image/*"
                    className="hidden"
                    onChange={async (e) => {
                      const file = e.target.files?.[0];
                      if (file) {
                        const reader = new FileReader();
                        reader.onload = (event) => {
                          const base64 = event.target?.result as string;
                          setFormState(prev => ({ ...prev, eventThumbnail: base64 }));
                          setTimeout(() => autoSave(), 200);
                        };
                        reader.readAsDataURL(file);
                      }
                    }}
                  />
                </label>
              )}
              <div className="text-xs text-slate-400 text-center">
                💡 Add a key image that represents this event
              </div>
            </div>
          </div>
        )}

        {/* Organization Logo Manager for Organization Nodes */}
        {node.category === 'organization' && (
          <OrganizationLogoManager
            logo={formState.organizationLogo || null}
            nodeId={node.nodeId}
            onLogoUpdate={(logo) => {
              setFormState(prev => ({ ...prev, organizationLogo: logo }));
              setTimeout(() => {
                autoSave();
              }, 200);
            }}
            onLogoRemove={() => {
              setFormState(prev => ({ ...prev, organizationLogo: null }));
              setTimeout(() => {
                autoSave();
              }, 200);
            }}
          />
        )}

        {/* Panoramic Photo Manager for Location Nodes */}
        {node.category === 'location' && (
          <LocationPanoramicManager
            panoramicPhoto={formState.panoramicPhoto || null}
            nodeId={node.nodeId}
            onPhotoUpdate={(photo) => {
              setFormState(prev => ({ ...prev, panoramicPhoto: photo }));
              setTimeout(() => {
                autoSave();
              }, 200);
            }}
            onPhotoRemove={() => {
              setFormState(prev => ({ ...prev, panoramicPhoto: null }));
              setTimeout(() => {
                autoSave();
              }, 200);
            }}
          />
        )}

        {/* Forensic Photo Gallery for Location Nodes */}
        {node.category === 'location' && (
          <ForensicPhotoGallery
            photos={formState.forensicGallery || []}
            nodeId={node.nodeId}
            onPhotosUpdate={(photos) => {
              setFormState(prev => ({ ...prev, forensicGallery: photos }));
              setTimeout(() => {
                autoSave();
              }, 200);
            }}
          />
        )}

        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <h4 className="text-sm font-semibold text-slate-200">Attributes</h4>
            <button
              onClick={addAttribute}
              className="text-xs text-primary hover:text-primary/80"
            >
              + Add Attribute
            </button>
          </div>
          <div className="space-y-2">
            {formState.attributes.length === 0 && (
              <div className="text-xs text-slate-500">No attributes yet. Add key facts about this node.</div>
            )}
            {formState.attributes.map((attr, index) => (
              <div key={`${attr.label}-${index}`} className="flex gap-2">
                <input
                  type="text"
                  value={attr.label}
                  onChange={(e) => updateAttribute(index, "label", e.target.value)}
                  className="w-24 bg-slate-900 text-white px-2 py-1 rounded border border-slate-700 text-xs"
                  placeholder="Label"
                />
                <input
                  type="text"
                  value={attr.value}
                  onChange={(e) => updateAttribute(index, "value", e.target.value)}
                  className="flex-1 bg-slate-900 text-white px-2 py-1 rounded border border-slate-700 text-xs"
                  placeholder="Value"
                />
                <button
                  onClick={() => removeAttribute(index)}
                  className="text-slate-500 hover:text-red-400 text-xs"
                >
                  ✕
                </button>
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-2">
          <label className="text-xs text-slate-400 uppercase tracking-wide">Tags</label>
          <div className="flex gap-2">
            <input
              type="text"
              value={tagInput}
              onChange={(e) => setTagInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  e.preventDefault();
                  addTag();
                }
              }}
              className="flex-1 bg-slate-900 text-white px-2 py-1 rounded border border-slate-700 text-xs"
              placeholder="Add tag"
            />
            <button
              onClick={addTag}
              className="px-2 py-1 bg-primary text-black rounded text-xs hover:bg-primary/90"
            >
              Add
            </button>
          </div>
          <div className="flex flex-wrap gap-2">
            {formState.tags.length === 0 && (
              <span className="text-xs text-slate-500">No tags</span>
            )}
            {formState.tags.map((tag, index) => (
              <span
                key={`${tag}-${index}`}
                className="px-2 py-1 bg-primary/10 text-primary text-xs rounded border border-primary/30 flex items-center gap-1"
              >
                {tag}
                <button onClick={() => removeTag(index)} className="text-primary/80 hover:text-primary text-xs">
                  ✕
                </button>
              </span>
            ))}
          </div>
        </div>

        <div className="space-y-2">
          <label className="text-xs text-slate-400 uppercase tracking-wide">Links</label>
          <div className="flex gap-2">
            <input
              type="url"
              value={linkInput}
              onChange={(e) => setLinkInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  e.preventDefault();
                  addLink();
                }
              }}
              className="flex-1 bg-slate-900 text-white px-2 py-1 rounded border border-slate-700 text-xs"
              placeholder="https://source" 
            />
            <button
              onClick={addLink}
              className="px-2 py-1 bg-blue-500/20 text-blue-300 border border-blue-500/40 rounded text-xs hover:bg-blue-500/30"
            >
              Add
            </button>
          </div>
          <div className="space-y-1">
            {formState.links.length === 0 && (
              <div className="text-xs text-slate-500">No sources linked</div>
            )}
            {formState.links.map((link, index) => (
              <div key={`${link}-${index}`} className="flex items-center justify-between bg-slate-900 border border-slate-700 rounded px-2 py-1 text-xs">
                <a href={link} target="_blank" rel="noreferrer" className="text-blue-400 hover:text-blue-300 truncate pr-2">
                  {link}
                </a>
                <button onClick={() => removeLink(index)} className="text-slate-500 hover:text-red-400 text-xs">
                  ✕
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* File Upload and Media Management */}
        <div className="space-y-4">
          {/* Upload Area */}
          <div 
            className={`border-2 border-dashed rounded-lg p-4 text-center transition-colors ${
              dragOver 
                ? 'border-primary bg-primary/10' 
                : 'border-slate-600 hover:border-slate-500'
            }`}
            onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
            onDragLeave={(e) => { e.preventDefault(); setDragOver(false); }}
            onDrop={(e) => {
              e.preventDefault();
              setDragOver(false);
              const files = e.dataTransfer.files;
              if (files.length > 0) {
                handleFileUpload(files);
              }
            }}
          >
            <div className="flex flex-col items-center gap-2">
              <div className="text-2xl">📎</div>
              <div className="text-slate-300 text-sm font-medium">
                Drop files here or click to upload
              </div>
              <div className="text-slate-500 text-xs">
                Images, videos, audio, documents
              </div>
              <input
                type="file"
                multiple
                accept="image/*,video/*,audio/*,.pdf,.doc,.docx,.txt"
                onChange={(e) => e.target.files && handleFileUpload(e.target.files)}
                className="hidden"
                id="generic-file-upload"
              />
              <label
                htmlFor="generic-file-upload"
                className="bg-primary text-black px-3 py-1 rounded text-xs font-medium hover:bg-primary/90 cursor-pointer"
              >
                {uploading ? 'Uploading...' : 'Choose Files'}
              </label>
            </div>
          </div>

          {/* Media Display */}
          {(formState.images.length > 0 || formState.videos.length > 0 || formState.audio.length > 0 || formState.files.length > 0) && (
            <div className="space-y-3">
              {/* Images */}
              {formState.images.length > 0 && (
                <div>
                  <h5 className="text-xs text-slate-400 uppercase tracking-wide mb-2">
                    Images ({formState.images.length})
                  </h5>
                  <div className="grid grid-cols-2 gap-2">
                    {formState.images.map((image, index) => (
                      <div key={index} className="relative group">
                        <img 
                          src={`http://127.0.0.1:8000/upload/file/${image}`}
                          alt={`Evidence ${index + 1}`}
                          className="w-full h-20 object-cover rounded border border-slate-700 cursor-pointer hover:opacity-90"
                          onClick={() => window.open(`http://127.0.0.1:8000/upload/file/${image}`, '_blank')}
                        />
                        <button
                          onClick={() => {
                            setFormState(prev => ({
                              ...prev,
                              images: prev.images.filter((_, i) => i !== index)
                            }));
                            // Auto-save after removing image
                            setTimeout(() => {
                              autoSave();
                            }, 100);
                          }}
                          className="absolute -top-1 -right-1 bg-red-500 text-white rounded-full w-4 h-4 flex items-center justify-center text-xs opacity-0 group-hover:opacity-100 transition-opacity"
                        >
                          ×
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Videos */}
              {formState.videos.length > 0 && (
                <div>
                  <h5 className="text-xs text-slate-400 uppercase tracking-wide mb-2">
                    Videos ({formState.videos.length})
                  </h5>
                  <div className="space-y-2">
                    {formState.videos.map((video, index) => (
                      <div key={index} className="relative group">
                        <video 
                          src={`http://127.0.0.1:8000/upload/file/${video}`}
                          controls
                          className="w-full h-32 object-cover rounded border border-slate-700"
                        />
                        <button
                          onClick={() => {
                            setFormState(prev => ({
                              ...prev,
                              videos: prev.videos.filter((_, i) => i !== index)
                            }));
                            // Auto-save after removing video
                            setTimeout(() => {
                              autoSave();
                            }, 100);
                          }}
                          className="absolute top-1 right-1 bg-red-500 text-white rounded-full w-5 h-5 flex items-center justify-center text-xs opacity-0 group-hover:opacity-100 transition-opacity"
                        >
                          ×
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Files */}
              {formState.files.length > 0 && (
                <div>
                  <h5 className="text-xs text-slate-400 uppercase tracking-wide mb-2">
                    Files ({formState.files.length})
                  </h5>
                  <div className="space-y-1">
                    {formState.files.map((file, index) => (
                      <div key={index} className="flex items-center justify-between bg-slate-900 border border-slate-700 rounded px-2 py-1 text-xs">
                        <a 
                          href={`http://127.0.0.1:8000/upload/file/${file}`} 
                          target="_blank" 
                          rel="noreferrer" 
                          className="text-blue-400 hover:text-blue-300 truncate pr-2"
                        >
                          📄 {file}
                        </a>
                        <button 
                          onClick={() => {
                            setFormState(prev => ({
                              ...prev,
                              files: prev.files.filter((_, i) => i !== index)
                            }));
                            // Auto-save after removing file
                            setTimeout(() => {
                              autoSave();
                            }, 100);
                          }}
                          className="text-slate-500 hover:text-red-400 text-xs"
                        >
                          ✕
                        </button>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        <div>
          <label className="text-xs text-slate-400 uppercase tracking-wide">Confidence</label>
          <div className="flex items-center gap-3 mt-2">
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={formState.confidence}
              onChange={(e) => setFormState((prev) => ({ ...prev, confidence: parseFloat(e.target.value) }))}
              className="flex-1"
            />
            <span className="text-sm font-semibold text-primary">
              {Math.round(formState.confidence * 100)}%
            </span>
          </div>
        </div>
      </div>

      <div className="border-t border-slate-700 p-4 flex items-center justify-between bg-slate-900/60">
        <button
          onClick={handleReset}
          className="text-xs text-slate-400 hover:text-slate-200"
        >
          Reset
        </button>
        <div className="flex gap-2">
          <button
            onClick={handleSave}
            disabled={saving}
            className="px-3 py-2 bg-primary text-black rounded text-xs font-semibold hover:bg-primary/90 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
          >
            {saving ? (
              <>
                <div className="w-3 h-3 border border-black border-t-transparent rounded-full animate-spin"></div>
                Saving...
              </>
            ) : (
              'Save Changes'
            )}
          </button>
          <button
            onClick={onClose}
            className="px-3 py-2 bg-slate-700 text-white rounded text-xs hover:bg-slate-600"
          >
            Close
          </button>
        </div>
        
        {lastSaved && (
          <div className="text-xs text-green-400 mt-1">
            ✓ Saved at {lastSaved.toLocaleTimeString()}
          </div>
        )}
      </div>
    </div>
  );
};

interface AIAnalysis {
  summary: string;
  confidence: number;
  key_findings: string[];
  reliability_assessment: string;
  recommendations: string[];
}

const EventInspector = ({ event, onClose }: EventInspectorProps) => {
  const { updateEventNode } = useOSINTGraphStore();
  const [aiAnalysis, setAIAnalysis] = useState<AIAnalysis | null>(null);
  const [loadingAnalysis, setLoadingAnalysis] = useState(false);
  const [activeTab, setActiveTab] = useState<'overview' | 'media' | 'analysis' | 'sources'>('overview');
  const [isEditing, setIsEditing] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [editForm, setEditForm] = useState({
    title: '',
    summary: '',
    confidence: 0.5,
    tags: [] as string[],
    links: [] as string[],
    images: [] as string[],
    videos: [] as string[],
    audio: [] as string[],
    files: [] as string[],
    location: null as { lat: number; lon: number; name?: string } | null,
    date: '',
    time: ''
  });

  // Initialize edit form when event changes (but not when we're actively editing)
  useEffect(() => {
    if (event && !isEditing) {
      // Parse timestamp into date and time
      const timestamp = event.timestamp ? new Date(event.timestamp) : new Date();
      const date = timestamp.toISOString().split('T')[0]; // YYYY-MM-DD
      const time = timestamp.toTimeString().split(' ')[0].slice(0, 5); // HH:MM
      
      setEditForm({
        title: event.title || '',
        summary: event.summary || '',
        confidence: event.confidence || 0.5,
        tags: [...(event.tags || [])],
        links: [...(event.links || [])],
        images: [...(event.images || [])],
        videos: [...(event.videos || [])],
        audio: [...(event.audio || [])],
        files: [...(event.files || [])],
        location: (event.location && typeof event.location === "object" && !Array.isArray(event.location) && "lat" in event.location)
          ? { ...(event.location as { lat: number; lon: number; name?: string }) }
          : null,
        date: date,
        time: time
      });
    }
  }, [event, isEditing]);

  console.log("EventInspector - event prop:", event);
  console.log("EventInspector - event exists:", !!event);
  
  if (!event) {
    console.log("EventInspector - No event provided, returning null");
    return null;
  }

  if (event.category !== "event") {
    return <GenericNodeInspector node={event} onClose={onClose} />;
  }

  // File upload handler
  const handleFileUpload = async (files: FileList) => {
    setUploading(true);
    console.log('Starting upload for', files.length, 'files');
    
    try {
      for (const file of Array.from(files)) {
        console.log('Uploading file:', file.name, 'Type:', file.type, 'Size:', file.size);
        
        const formData = new FormData();
        formData.append('file', file);

        console.log('Sending request to backend...');
        const response = await fetch('http://127.0.0.1:8000/upload/file', {
          method: 'POST',
          body: formData
        });

        console.log('Response status:', response.status);
        
        if (response.ok) {
          const result = await response.json();
          console.log('Upload successful:', result);
          const filename = result.filename;
          
          // Categorize file by type
          if (file.type.startsWith('image/')) {
            setEditForm(prev => ({
              ...prev,
              images: [...prev.images, filename]
            }));
            console.log('Added to images:', filename);
          } else if (file.type.startsWith('video/')) {
            setEditForm(prev => ({
              ...prev,
              videos: [...prev.videos, filename]
            }));
            console.log('Added to videos:', filename);
          } else if (file.type.startsWith('audio/')) {
            setEditForm(prev => ({
              ...prev,
              audio: [...prev.audio, filename]
            }));
            console.log('Added to audio:', filename);
          } else {
            setEditForm(prev => ({
              ...prev,
              files: [...prev.files, filename]
            }));
            console.log('Added to files:', filename);
          }
          
          console.log('File uploaded successfully:', filename);
        } else {
          const errorText = await response.text();
          console.error('Upload failed:', errorText);
          alert(`Upload failed: ${errorText}`);
        }
      }
      
      // Save all changes after all uploads complete
      console.log('Saving changes after upload...');
      setIsEditing(true); // Enter editing mode to show updated data
      setTimeout(() => {
        autoSave();
      }, 500);
      
    } catch (error) {
      console.error('Upload error:', error);
      alert('Upload failed. Please make sure the backend server is running on http://127.0.0.1:8000');
    } finally {
      setUploading(false);
      console.log('Upload process completed');
    }
  };

  // Drag and drop handlers
  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFileUpload(files);
    }
  };

  const handleSave = () => {
    // Combine date and time into timestamp
    const timestamp = editForm.date && editForm.time 
      ? new Date(`${editForm.date}T${editForm.time}:00`).toISOString()
      : new Date().toISOString();
      
    updateEventNode(event.nodeId, {
      title: editForm.title,
      summary: editForm.summary,
      confidence: editForm.confidence,
      tags: editForm.tags,
      links: editForm.links,
      images: editForm.images,
      videos: editForm.videos,
      audio: editForm.audio,
      files: editForm.files,
      location: editForm.location || undefined,
      timestamp: timestamp
    });
    setIsEditing(false);
  };

  const autoSave = () => {
    // Combine date and time into timestamp
    const timestamp = editForm.date && editForm.time 
      ? new Date(`${editForm.date}T${editForm.time}:00`).toISOString()
      : new Date().toISOString();
      
    updateEventNode(event.nodeId, {
      title: editForm.title,
      summary: editForm.summary,
      confidence: editForm.confidence,
      tags: editForm.tags,
      links: editForm.links,
      images: editForm.images,
      videos: editForm.videos,
      audio: editForm.audio,
      files: editForm.files,
      location: editForm.location || undefined,
      timestamp: timestamp
    });
    // Don't exit editing mode for auto-saves
  };

  const addTag = (tag: string) => {
    if (tag.trim() && !editForm.tags.includes(tag.trim())) {
      console.log('Adding tag:', tag.trim());
      setIsEditing(true); // Enter editing mode to show updated data
      setEditForm(prev => ({
        ...prev,
        tags: [...prev.tags, tag.trim()]
      }));
      
      // Auto-save after adding tag
      setTimeout(() => {
        autoSave();
      }, 100);
    }
  };

  const removeTag = (index: number) => {
    console.log('Removing tag at index:', index);
    setEditForm(prev => ({
      ...prev,
      tags: prev.tags.filter((_, i) => i !== index)
    }));
    
    // Auto-save after removing tag
    setTimeout(() => {
      autoSave();
    }, 100);
  };

  const addLink = (link: string) => {
    if (link.trim() && !editForm.links.includes(link.trim())) {
      console.log('Adding link:', link.trim());
      setIsEditing(true); // Enter editing mode to show updated data
      setEditForm(prev => ({
        ...prev,
        links: [...prev.links, link.trim()]
      }));
      
      // Auto-save after adding link
      setTimeout(() => {
        autoSave();
      }, 100);
    }
  };

  const removeLink = (index: number) => {
    console.log('Removing link at index:', index);
    setEditForm(prev => ({
      ...prev,
      links: prev.links.filter((_, i) => i !== index)
    }));
    
    // Auto-save after removing link
    setTimeout(() => {
      autoSave();
    }, 100);
  };

  const generateAIAnalysis = async () => {
    setLoadingAnalysis(true);
    try {
      const response = await fetch('/api/ai/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: event.title,
          summary: event.summary || '',
          text: event.summary || '',
          links: event.links,
          tags: event.tags,
          media_count: event.images.length + event.videos.length + event.audio.length
        })
      });
      const analysis = await response.json();
      setAIAnalysis(analysis);
    } catch (error) {
      console.error('Failed to generate AI analysis:', error);
    } finally {
      setLoadingAnalysis(false);
    }
  };

  const formatTimestamp = (timestamp?: string) => {
    if (!timestamp) return 'Unknown';
    return new Date(timestamp).toLocaleString();
  };

  const extractDomain = (url: string) => {
    try {
      return new URL(url).hostname;
    } catch {
      return url;
    }
  };

  const renderMedia = () => (
    <div className="space-y-4">
      {/* Upload Area */}
      <div 
        className={`border-2 border-dashed rounded-lg p-6 text-center transition-colors ${
          dragOver 
            ? 'border-primary bg-primary/10' 
            : 'border-slate-600 hover:border-slate-500'
        }`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        <div className="flex flex-col items-center gap-3">
          <div className="text-3xl">📎</div>
          <div className="text-slate-300 font-medium">
            Drop files here or click to upload
          </div>
          <div className="text-slate-500 text-sm">
            Images, videos, audio, documents
          </div>
          <input
            type="file"
            multiple
            accept="image/*,video/*,audio/*,.pdf,.doc,.docx,.txt"
            onChange={(e) => e.target.files && handleFileUpload(e.target.files)}
            className="hidden"
            id="file-upload"
          />
          <div className="flex gap-2">
            <label
              htmlFor="file-upload"
              className="bg-primary text-black px-4 py-2 rounded font-medium hover:bg-primary/90 cursor-pointer"
            >
              {uploading ? 'Uploading...' : 'Choose Files'}
            </label>
            <button
              onClick={async () => {
                try {
                  const response = await fetch('http://127.0.0.1:8000/upload/file', {
                    method: 'GET'
                  });
                  console.log('Backend test:', response.status);
                  alert(`Backend test: ${response.status}`);
                } catch (error) {
                  console.error('Backend test failed:', error);
                  alert('Backend connection failed');
                }
              }}
              className="bg-blue-600 text-white px-3 py-2 rounded text-sm hover:bg-blue-500"
            >
              Test Backend
            </button>
          </div>
        </div>
      </div>

      {/* Images Section */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h4 className="font-semibold text-slate-200">
            Images ({(isEditing ? editForm.images : event.images).length})
          </h4>
          <input
            type="file"
            multiple
            accept="image/*"
            onChange={(e) => e.target.files && handleFileUpload(e.target.files)}
            className="hidden"
            id="image-upload"
          />
          <label
            htmlFor="image-upload"
            className="text-xs text-primary hover:text-primary/80 cursor-pointer"
          >
            + Add Images
          </label>
        </div>
        
        {(isEditing ? editForm.images : event.images).length > 0 ? (
          <div className="grid grid-cols-2 gap-2">
            {(isEditing ? editForm.images : event.images).map((image, index) => (
              <div key={index} className="relative group">
                <img 
                  src={`http://127.0.0.1:8000/upload/file/${image}`}
                  alt={`Evidence ${index + 1}`}
                  className="w-full h-32 object-cover rounded border border-slate-700 cursor-pointer hover:opacity-90"
                  onClick={() => window.open(`http://127.0.0.1:8000/upload/file/${image}`, '_blank')}
                />
                {isEditing && (
                  <button
                    onClick={() => {
                      console.log('Removing image at index:', index);
                      setEditForm(prev => ({
                        ...prev,
                        images: prev.images.filter((_, i) => i !== index)
                      }));
                      
                      // Auto-save after removing image
                      setTimeout(() => {
                        autoSave();
                      }, 100);
                    }}
                    className="absolute top-1 right-1 bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-xs opacity-0 group-hover:opacity-100 transition-opacity"
                  >
                    ×
                  </button>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="text-slate-500 text-sm">No images uploaded</div>
        )}
      </div>

      {/* Videos Section */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h4 className="font-semibold text-slate-200">
            Videos ({(isEditing ? editForm.videos : event.videos).length})
          </h4>
          <input
            type="file"
            multiple
            accept="video/*"
            onChange={(e) => e.target.files && handleFileUpload(e.target.files)}
            className="hidden"
            id="video-upload"
          />
          <label
            htmlFor="video-upload"
            className="text-xs text-primary hover:text-primary/80 cursor-pointer"
          >
            + Add Videos
          </label>
        </div>
        
        {(isEditing ? editForm.videos : event.videos).length > 0 ? (
          <div className="space-y-2">
            {(isEditing ? editForm.videos : event.videos).map((video, index) => (
              <div key={index} className="relative group">
                {video.includes('youtube.com') || video.includes('youtu.be') ? (
                  <iframe
                    src={video.replace('watch?v=', 'embed/').replace('youtu.be/', 'youtube.com/embed/')}
                    className="w-full h-48 rounded border border-slate-700"
                    allowFullScreen
                  />
                ) : (
                  <video 
                    src={video.startsWith('http') ? video : `http://127.0.0.1:8000/upload/file/${video}`}
                    controls
                    className="w-full h-48 rounded border border-slate-700"
                  />
                )}
                {isEditing && (
                  <button
                    onClick={() => {
                      setEditForm(prev => ({
                        ...prev,
                        videos: prev.videos.filter((_, i) => i !== index)
                      }));
                    }}
                    className="absolute top-2 right-2 bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-xs"
                  >
                    ×
                  </button>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="text-slate-500 text-sm">No videos uploaded</div>
        )}
      </div>

      {/* Audio Section */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h4 className="font-semibold text-slate-200">
            Audio ({(isEditing ? editForm.audio : event.audio).length})
          </h4>
          <input
            type="file"
            multiple
            accept="audio/*"
            onChange={(e) => e.target.files && handleFileUpload(e.target.files)}
            className="hidden"
            id="audio-upload"
          />
          <label
            htmlFor="audio-upload"
            className="text-xs text-primary hover:text-primary/80 cursor-pointer"
          >
            + Add Audio
          </label>
        </div>
        
        {(isEditing ? editForm.audio : event.audio).length > 0 ? (
          <div className="space-y-2">
            {(isEditing ? editForm.audio : event.audio).map((audio, index) => (
              <div key={index} className="relative group flex items-center gap-3 bg-slate-800 p-3 rounded">
                <audio 
                  src={`http://127.0.0.1:8000/upload/file/${audio}`}
                  controls
                  className="flex-1"
                />
                {isEditing && (
                  <button
                    onClick={() => {
                      setEditForm(prev => ({
                        ...prev,
                        audio: prev.audio.filter((_, i) => i !== index)
                      }));
                    }}
                    className="bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-xs"
                  >
                    ×
                  </button>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="text-slate-500 text-sm">No audio files uploaded</div>
        )}
      </div>

      {/* Files Section */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h4 className="font-semibold text-slate-200">
            Documents ({(isEditing ? editForm.files : event.files).length})
          </h4>
          <input
            type="file"
            multiple
            accept=".pdf,.doc,.docx,.txt,.xlsx,.pptx"
            onChange={(e) => e.target.files && handleFileUpload(e.target.files)}
            className="hidden"
            id="file-upload-docs"
          />
          <label
            htmlFor="file-upload-docs"
            className="text-xs text-primary hover:text-primary/80 cursor-pointer"
          >
            + Add Documents
          </label>
        </div>
        
        {(isEditing ? editForm.files : event.files).length > 0 ? (
          <div className="space-y-2">
            {(isEditing ? editForm.files : event.files).map((file, index) => (
              <div key={index} className="flex items-center justify-between bg-slate-800 p-3 rounded group">
                <div className="flex items-center gap-3">
                  <span className="text-lg">📄</span>
                  <span className="text-slate-300 text-sm">{file}</span>
                </div>
                <div className="flex items-center gap-2">
                  <a 
                    href={`http://127.0.0.1:8000/upload/file/${file}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-primary hover:text-primary/80 text-sm"
                  >
                    Open ↗
                  </a>
                  {isEditing && (
                    <button
                      onClick={() => {
                        setEditForm(prev => ({
                          ...prev,
                          files: prev.files.filter((_, i) => i !== index)
                        }));
                      }}
                      className="bg-red-500 text-white rounded-full w-6 h-6 flex items-center justify-center text-xs"
                    >
                      ×
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-slate-500 text-sm">No documents uploaded</div>
        )}
      </div>
    </div>
  );

  const renderSources = () => (
    <div className="space-y-4">
      {/* Add Link Section */}
      <div className="bg-slate-800 p-4 rounded border border-slate-700">
        <h5 className="font-medium text-slate-200 mb-3">Add New Source</h5>
        <div className="flex gap-2">
          <input
            type="url"
            placeholder="https://example.com/source"
            className="flex-1 bg-slate-900 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none text-sm"
            onKeyPress={(e) => {
              if (e.key === 'Enter') {
                const target = e.target as HTMLInputElement;
                if (target.value.trim()) {
                  addLink(target.value.trim());
                  target.value = '';
                }
              }
            }}
          />
          <button
            onClick={() => {
              const input = document.querySelector('input[type="url"]') as HTMLInputElement;
              if (input && input.value.trim()) {
                addLink(input.value.trim());
                input.value = '';
              }
            }}
            className="bg-primary text-black px-4 py-2 rounded text-sm font-medium hover:bg-primary/90"
          >
            Add
          </button>
        </div>
      </div>

      {/* Links List */}
      <div>
        <h4 className="font-semibold text-slate-200 mb-3">
          Source Links ({(isEditing ? editForm.links : event.links).length})
        </h4>
        
        {(isEditing ? editForm.links : event.links).length > 0 ? (
          <div className="space-y-2">
            {(isEditing ? editForm.links : event.links).map((link, index) => (
              <div key={index} className="p-3 bg-slate-800 rounded border border-slate-700 group">
                <div className="flex justify-between items-start mb-2">
                  <span className="text-xs text-slate-400">{extractDomain(link)}</span>
                  <div className="flex items-center gap-2">
                    <a 
                      href={link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-primary hover:underline text-xs"
                    >
                      Open ↗
                    </a>
                    {isEditing && (
                      <button
                        onClick={() => removeLink(index)}
                        className="text-red-400 hover:text-red-300 text-xs opacity-0 group-hover:opacity-100 transition-opacity"
                      >
                        Remove
                      </button>
                    )}
                  </div>
                </div>
                <p className="text-sm text-slate-300 break-all">{link}</p>
                
                {/* Link Preview Card */}
                <div className="mt-2 p-2 bg-slate-900 rounded text-xs">
                  <div className="text-slate-400">
                    Status: <span className="text-green-400">✓ Accessible</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-slate-500 text-sm">No source links added</div>
        )}
      </div>

      {/* Bulk Actions */}
      {(isEditing ? editForm.links : event.links).length > 0 && (
        <div className="flex gap-2">
          <button
            onClick={() => {
              const links = (isEditing ? editForm.links : event.links);
              links.forEach(link => window.open(link, '_blank'));
            }}
            className="flex-1 bg-slate-700 text-white py-2 px-3 rounded text-sm hover:bg-slate-600"
          >
            🌐 Open All Links
          </button>
          <button
            onClick={() => {
              const links = (isEditing ? editForm.links : event.links);
              navigator.clipboard.writeText(links.join('\n'));
            }}
            className="flex-1 bg-slate-700 text-white py-2 px-3 rounded text-sm hover:bg-slate-600"
          >
            📋 Copy All
          </button>
        </div>
      )}
    </div>
  );

  const renderAnalysis = () => (
    <div className="space-y-4">
      {!aiAnalysis && (
        <button
          onClick={generateAIAnalysis}
          disabled={loadingAnalysis}
          className="w-full bg-primary text-black py-2 px-4 rounded font-medium hover:bg-primary/90 disabled:opacity-50"
        >
          {loadingAnalysis ? 'Analyzing...' : '🤖 Generate AI Analysis'}
        </button>
      )}

      {aiAnalysis && (
        <div className="space-y-4">
          <div className="p-3 bg-slate-800 rounded border border-slate-700">
            <h4 className="font-semibold text-slate-200 mb-2">Executive Summary</h4>
            <p className="text-slate-300 text-sm">{aiAnalysis.summary}</p>
          </div>

          <div className="p-3 bg-slate-800 rounded border border-slate-700">
            <h4 className="font-semibold text-slate-200 mb-2">Key Findings</h4>
            <ul className="list-disc list-inside space-y-1">
              {aiAnalysis.key_findings.map((finding, index) => (
                <li key={index} className="text-slate-300 text-sm">{finding}</li>
              ))}
            </ul>
          </div>

          <div className="p-3 bg-slate-800 rounded border border-slate-700">
            <h4 className="font-semibold text-slate-200 mb-2">Reliability Assessment</h4>
            <p className="text-slate-300 text-sm">{aiAnalysis.reliability_assessment}</p>
          </div>

          <div className="p-3 bg-slate-800 rounded border border-slate-700">
            <h4 className="font-semibold text-slate-200 mb-2">Recommendations</h4>
            <ul className="list-disc list-inside space-y-1">
              {aiAnalysis.recommendations.map((rec, index) => (
                <li key={index} className="text-slate-300 text-sm">{rec}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );

  return (
    <div className="fixed right-0 top-0 h-full w-96 bg-slate-950 border-l border-slate-700 text-white overflow-hidden flex flex-col z-50 panel crt-screen">
      {/* Header */}
      <div className="p-4 border-b border-slate-700 flex justify-between items-start">
        <div className="flex-1 pr-2">
          {isEditing ? (
            <div className="space-y-3">
              <input
                type="text"
                value={editForm.title}
                onChange={(e) => setEditForm(prev => ({ ...prev, title: e.target.value }))}
                className="w-full bg-slate-800 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none"
                placeholder="Event title"
              />
              <textarea
                value={editForm.summary}
                onChange={(e) => setEditForm(prev => ({ ...prev, summary: e.target.value }))}
                className="w-full bg-slate-800 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none"
                placeholder="Event summary"
                rows={3}
              />
              
              {/* Date and Time Controls */}
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm text-slate-300 mb-1">Date:</label>
                  <input
                    type="date"
                    value={editForm.date}
                    onChange={(e) => setEditForm(prev => ({ ...prev, date: e.target.value }))}
                    className="w-full bg-slate-800 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none"
                  />
                </div>
                <div>
                  <label className="block text-sm text-slate-300 mb-1">Time:</label>
                  <input
                    type="time"
                    value={editForm.time}
                    onChange={(e) => setEditForm(prev => ({ ...prev, time: e.target.value }))}
                    className="w-full bg-slate-800 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none"
                  />
                </div>
              </div>
              <div className="flex items-center gap-3">
                <label className="text-sm text-slate-300">Confidence:</label>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.1"
                  value={editForm.confidence}
                  onChange={(e) => setEditForm(prev => ({ ...prev, confidence: parseFloat(e.target.value) }))}
                  className="flex-1"
                />
                <span className="text-sm font-bold text-primary">
                  {Math.round(editForm.confidence * 100)}%
                </span>
              </div>
              <div className="flex gap-2">
                <button
                  onClick={handleSave}
                  className="px-3 py-1 bg-primary text-black rounded text-sm font-medium hover:bg-primary/90"
                >
                  💾 Save
                </button>
                <button
                  onClick={() => setIsEditing(false)}
                  className="px-3 py-1 bg-slate-700 text-white rounded text-sm hover:bg-slate-600"
                >
                  Cancel
                </button>
              </div>
            </div>
          ) : (
            <>
              <h2 className="text-lg font-bold text-primary mb-1 line-clamp-2">{event.title}</h2>
              <div className="flex items-center gap-2 text-xs text-slate-400">
                <span>{formatTimestamp(event.timestamp)}</span>
                {event.location && (
                  typeof event.location === "string" ? (
                    <span className="text-blue-400">📍 {event.location}</span>
                  ) : (
                    <span className="text-blue-400">
                      📍 {event.location.name ?? `${event.location.lat?.toFixed(2)}, ${event.location.lon?.toFixed(2)}`}
                    </span>
                  )
                )}
              </div>
              <div className="flex items-center justify-between mt-1">
                <span className={`text-xs font-bold ${
                  event.confidence >= 0.8 ? 'text-green-400' : 
                  event.confidence >= 0.6 ? 'text-yellow-400' : 'text-red-400'
                }`}>
                  {Math.round(event.confidence * 100)}% Confidence
                </span>
                <button
                  onClick={() => setIsEditing(true)}
                  className="text-slate-400 hover:text-primary text-sm"
                >
                  ✏️ Edit
                </button>
              </div>
            </>
          )}
        </div>
        <button 
          onClick={onClose}
          className="text-slate-400 hover:text-white text-xl leading-none"
        >
          ✕
        </button>
      </div>

      {/* Tabs */}
      <div className="flex border-b border-slate-700">
        {[
          { id: 'overview', label: 'Overview', icon: '📊' },
          { id: 'media', label: 'Media', icon: '📎' },
          { id: 'sources', label: 'Sources', icon: '🔗' },
          { id: 'analysis', label: 'Analysis', icon: '🤖' }
        ].map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
            className={`flex-1 px-2 py-2 text-xs font-medium border-b-2 transition-colors ${
              activeTab === tab.id 
                ? 'border-primary text-primary' 
                : 'border-transparent text-slate-400 hover:text-slate-200'
            }`}
          >
            {tab.icon} {tab.label}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto p-4">
        {activeTab === 'overview' && (
          <div className="space-y-4">
            {event.summary && (
              <div>
                <h4 className="font-semibold text-slate-200 mb-2">Summary</h4>
                <p className="text-slate-300 text-sm">{event.summary}</p>
              </div>
            )}
            
            {/* Tags Section */}
            <div>
              <div className="flex items-center justify-between mb-3">
                <h4 className="font-semibold text-slate-200">Tags</h4>
              </div>
              
              {/* Tag Input */}
              <div className="mb-3">
                <div className="flex gap-2">
                  <input
                    type="text"
                    placeholder="Add tag (press Enter)"
                    className="flex-1 bg-slate-800 text-white px-3 py-2 rounded border border-slate-600 focus:border-primary focus:outline-none text-sm"
                    onKeyPress={(e) => {
                      if (e.key === 'Enter') {
                        const target = e.target as HTMLInputElement;
                        if (target.value.trim()) {
                          addTag(target.value.trim());
                          target.value = '';
                        }
                      }
                    }}
                  />
                  <button
                    onClick={() => {
                      const input = document.querySelector('input[placeholder="Add tag (press Enter)"]') as HTMLInputElement;
                      if (input && input.value.trim()) {
                        addTag(input.value.trim());
                        input.value = '';
                      }
                    }}
                    className="bg-primary text-black px-3 py-2 rounded text-sm font-medium hover:bg-primary/90"
                  >
                    Add
                  </button>
                </div>
              </div>

              {/* Suggested Tags */}
              <div className="mb-3">
                <div className="text-xs text-slate-400 mb-2">Suggested:</div>
                <div className="flex flex-wrap gap-1">
                  {['evidence', 'person', 'location', 'document', 'urgent', 'verified', 'suspicious', 'investigation'].map((suggestedTag) => (
                    <button
                      key={suggestedTag}
                      onClick={() => addTag(suggestedTag)}
                      className="bg-slate-700 hover:bg-slate-600 text-slate-300 px-2 py-1 rounded text-xs transition-colors"
                      disabled={(isEditing ? editForm.tags : event.tags).includes(suggestedTag)}
                    >
                      {suggestedTag}
                    </button>
                  ))}
                </div>
              </div>

              {/* Current Tags */}
              <div className="flex flex-wrap gap-1">
                {(isEditing ? editForm.tags : event.tags).map((tag, index) => {
                  const isUrgent = tag.toLowerCase().includes('urgent');
                  const isVerified = tag.toLowerCase().includes('verified');
                  const isSuspicious = tag.toLowerCase().includes('suspicious');
                  
                  return (
                    <span 
                      key={index}
                      className={`px-2 py-1 rounded text-xs flex items-center gap-1 ${
                        isUrgent ? 'bg-red-500/20 text-red-400 border border-red-500/50' :
                        isVerified ? 'bg-green-500/20 text-green-400 border border-green-500/50' :
                        isSuspicious ? 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/50' :
                        'bg-slate-800 text-slate-300'
                      }`}
                    >
                      {isUrgent && '🚨'} 
                      {isVerified && '✅'} 
                      {isSuspicious && '⚠️'} 
                      {tag}
                      {isEditing && (
                        <button
                          onClick={() => removeTag(index)}
                          className="text-red-400 hover:text-red-300 ml-1"
                        >
                          ×
                        </button>
                      )}
                    </span>
                  );
                })}
                {(isEditing ? editForm.tags : event.tags).length === 0 && (
                  <span className="text-slate-500 text-xs">No tags added</span>
                )}
              </div>
            </div>

            {/* Quick Links Section */}
            <div>
              <div className="flex items-center justify-between mb-2">
                <h4 className="font-semibold text-slate-200">Quick Links</h4>
                <button
                  onClick={() => {
                    const newLink = prompt('Add new link:');
                    if (newLink) addLink(newLink);
                  }}
                  className="text-xs text-primary hover:text-primary/80"
                >
                  + Add Link
                </button>
              </div>
              <div className="space-y-2">
                {(isEditing ? editForm.links : event.links).slice(0, 3).map((link, index) => (
                  <div key={index} className="flex items-center justify-between bg-slate-800 px-3 py-2 rounded">
                    <a 
                      href={link}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-blue-400 hover:text-blue-300 text-xs truncate flex-1"
                    >
                      {extractDomain(link)}
                    </a>
                    <div className="flex items-center gap-2">
                      <a 
                        href={link}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-slate-400 hover:text-slate-300 text-xs"
                      >
                        ↗
                      </a>
                      {isEditing && (
                        <button
                          onClick={() => removeLink(index)}
                          className="text-red-400 hover:text-red-300 text-xs"
                        >
                          ×
                        </button>
                      )}
                    </div>
                  </div>
                ))}
                {(isEditing ? editForm.links : event.links).length === 0 && (
                  <span className="text-slate-500 text-xs">No links</span>
                )}
              </div>
            </div>

            {/* Media Summary */}
            <div>
              <h4 className="font-semibold text-slate-200 mb-2">Media Overview</h4>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div className="bg-slate-800 p-2 rounded text-center">
                  <div className="text-lg">📷</div>
                  <div className="text-slate-300">{event.images.length} Images</div>
                </div>
                <div className="bg-slate-800 p-2 rounded text-center">
                  <div className="text-lg">🎥</div>
                  <div className="text-slate-300">{event.videos.length} Videos</div>
                </div>
                <div className="bg-slate-800 p-2 rounded text-center">
                  <div className="text-lg">🎵</div>
                  <div className="text-slate-300">{event.audio.length} Audio</div>
                </div>
                <div className="bg-slate-800 p-2 rounded text-center">
                  <div className="text-lg">📄</div>
                  <div className="text-slate-300">{event.files.length} Files</div>
                </div>
              </div>
            </div>
          </div>
        )}

        {activeTab === 'media' && renderMedia()}
        {activeTab === 'sources' && renderSources()}
        {activeTab === 'analysis' && renderAnalysis()}
      </div>

      {/* Footer Actions */}
      <div className="p-4 border-t border-slate-700 space-y-2">
        <button
          onClick={() => {
            // Save any pending changes
            if (isEditing) {
              handleSave();
            }
          }}
          className="w-full bg-green-600 text-white py-2 px-4 rounded font-medium hover:bg-green-700 flex items-center justify-center gap-2"
        >
          💾 Save Changes
        </button>
        <button
          onClick={() => exportEventReport(event)}
          className="w-full bg-primary text-black py-2 px-4 rounded font-medium hover:bg-primary/90"
        >
          📄 Export PDF Report
        </button>
        <button
          onClick={() => generateMarkdownReport(event)}
          className="w-full bg-slate-700 text-white py-2 px-4 rounded font-medium hover:bg-slate-600"
        >
          📝 Export Markdown
        </button>
      </div>
    </div>
  );
};

export default EventInspector;