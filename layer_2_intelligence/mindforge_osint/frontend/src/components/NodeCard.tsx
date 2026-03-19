import { memo, useMemo, useState } from "react";
import clsx from "clsx";
import { Handle, Position } from "reactflow";
import { GraphNodeData, NodeCategory, NodeAttribute } from "../types/nodes";

interface NodeCardProps {
  data: GraphNodeData;
  onInspect?: (nodeId: string) => void;
  onDossier?: (nodeId: string) => void;
  isSelected?: boolean;
  onSelect?: (nodeId: string) => void;
  onEdit?: (nodeId: string) => void;
}

const CATEGORY_STYLES: Record<NodeCategory, { label: string; icon: string; accent: string; bgColor: string; borderColor: string }> = {
  // Core entities
  event: { label: "Event", icon: "📅", accent: "bg-sky-500/20 text-sky-200 border-sky-500/40", bgColor: "bg-sky-900", borderColor: "border-sky-600" },
  person: { label: "Person", icon: "🧑", accent: "bg-amber-500/20 text-amber-200 border-amber-500/40", bgColor: "bg-amber-900", borderColor: "border-amber-600" },
  organization: { label: "Organization", icon: "🏢", accent: "bg-violet-500/20 text-violet-200 border-violet-500/40", bgColor: "bg-violet-900", borderColor: "border-violet-600" },
  location: { label: "Location", icon: "📍", accent: "bg-emerald-500/20 text-emerald-200 border-emerald-500/40", bgColor: "bg-emerald-900", borderColor: "border-emerald-600" },
  
  // Asset/Resource nodes
  financial_account: { label: "Financial Account", icon: "💳", accent: "bg-green-500/20 text-green-200 border-green-500/40", bgColor: "bg-green-900", borderColor: "border-green-600" },
  digital_infrastructure: { label: "Digital Infrastructure", icon: "🌐", accent: "bg-cyan-500/20 text-cyan-200 border-cyan-500/40", bgColor: "bg-cyan-900", borderColor: "border-cyan-600" },
  property: { label: "Property", icon: "🏠", accent: "bg-orange-500/20 text-orange-200 border-orange-500/40", bgColor: "bg-orange-900", borderColor: "border-orange-600" },
  document: { label: "Document", icon: "📄", accent: "bg-slate-500/20 text-slate-200 border-slate-500/40", bgColor: "bg-slate-800", borderColor: "border-slate-600" },
  
  // Legal/Administrative nodes
  evidence_item: { label: "Evidence", icon: "🔍", accent: "bg-teal-500/20 text-teal-200 border-teal-500/40", bgColor: "bg-teal-900", borderColor: "border-teal-600" },
  case_docket: { label: "Legal Case", icon: "⚖️", accent: "bg-red-500/20 text-red-200 border-red-500/40", bgColor: "bg-red-900", borderColor: "border-red-600" },
  
  // Information/Narrative nodes
  narrative_claim: { label: "Narrative/Claim", icon: "💭", accent: "bg-purple-500/20 text-purple-200 border-purple-500/40", bgColor: "bg-purple-900", borderColor: "border-purple-600" },
  media_outlet: { label: "Media Outlet", icon: "📺", accent: "bg-indigo-500/20 text-indigo-200 border-indigo-500/40", bgColor: "bg-indigo-900", borderColor: "border-indigo-600" },
  campaign_operation: { label: "Campaign/Operation", icon: "🎯", accent: "bg-yellow-500/20 text-yellow-200 border-yellow-500/40", bgColor: "bg-yellow-900", borderColor: "border-yellow-600" },
  
  // Identity/Evidence nodes
  alias_identity: { label: "Alias/Identity", icon: "🎭", accent: "bg-gray-500/20 text-gray-200 border-gray-500/40", bgColor: "bg-gray-900", borderColor: "border-gray-600" },
  pattern_signature: { label: "Pattern/Signature", icon: "🧬", accent: "bg-lime-500/20 text-lime-200 border-lime-500/40", bgColor: "bg-lime-900", borderColor: "border-lime-600" },
  relationship_cluster: { label: "Relationship Cluster", icon: "🔗", accent: "bg-fuchsia-500/20 text-fuchsia-200 border-fuchsia-500/40", bgColor: "bg-fuchsia-900", borderColor: "border-fuchsia-600" },
};

// React Flow passes props differently, so we need to handle both cases
const NodeCard = ({ data, onInspect, onDossier, isSelected, onSelect, onEdit, ...props }: any) => {
  // React Flow wraps data in a 'data' property
  const nodeData = (data || props.data) as GraphNodeData | undefined;
  const [isExpanded, setIsExpanded] = useState(false);
  
  console.log("NodeCard rendering with data:", nodeData);
  
  if (!nodeData) {
    console.error("NodeCard: No data provided");
    return (
      <div className="bg-red-500/20 border border-red-500/50 text-red-400 p-2 rounded text-xs">
        No Data
      </div>
    );
  }

  // Get the correct node ID - could be in nodeData.nodeId or we need to use React Flow's node id
  const nodeId = nodeData.nodeId || props.id;
  console.log("NodeCard nodeId:", nodeId, "from nodeData.nodeId:", nodeData.nodeId, "from props.id:", props.id);

  const confidenceColor = useMemo(() => {
    if (nodeData.confidence >= 0.8) return "text-green-400";
    if (nodeData.confidence >= 0.6) return "text-yellow-400";
    return "text-red-400";
  }, [nodeData.confidence]);

  const confidenceBgColor = useMemo(() => {
    if (nodeData.confidence >= 0.8) return "border-green-400/50 bg-green-400/10";
    if (nodeData.confidence >= 0.6) return "border-yellow-400/50 bg-yellow-400/10";
    return "border-red-400/50 bg-red-400/10";
  }, [nodeData.confidence]);

  const mediaCount = useMemo(() => {
    return (nodeData.images?.length || 0) + (nodeData.videos?.length || 0) + 
           (nodeData.audio?.length || 0) + (nodeData.files?.length || 0);
  }, [nodeData.images, nodeData.videos, nodeData.audio, nodeData.files]);

  const hasMedia = mediaCount > 0;
  
  // Get the first image or video for preview
  const previewImage = nodeData.images?.[0];
  const previewVideo = nodeData.videos?.[0];
  const hasPreview = previewImage || previewVideo;

  const primaryImage = useMemo(() => {
    return nodeData.images?.[0] ? `http://127.0.0.1:8000/upload/file/${nodeData.images[0]}` : null;
  }, [nodeData.images]);

  const primaryLink = useMemo(() => {
    return nodeData.links?.[0] || null;
  }, [nodeData.links]);

  const formatTimestamp = (timestamp?: string) => {
    if (!timestamp) return null;
    return new Date(timestamp).toLocaleDateString();
  };

  const categoryStyle = CATEGORY_STYLES[nodeData.category as NodeCategory] ?? CATEGORY_STYLES.event;

  const locationLabel = useMemo(() => {
    if (!nodeData.location) return null;
    if (typeof nodeData.location === "string") return nodeData.location;
    if (nodeData.location.name) return nodeData.location.name;
    const { lat, lon } = nodeData.location;
    return `${lat.toFixed(2)}, ${lon.toFixed(2)}`;
  }, [nodeData.location]);

  const visibleAttributes = useMemo<NodeAttribute[]>(() => {
    const attributes = nodeData.attributes ?? [];
    return attributes.filter((attr: NodeAttribute) => Boolean(attr.value)).slice(0, 3);
  }, [nodeData.attributes]);

  // Get media type icon
  const getMediaIcon = () => {
    if (nodeData.images?.length > 0) return "🖼️";
    if (nodeData.videos?.length > 0) return "🎥";
    if (nodeData.audio?.length > 0) return "🎵";
    if (nodeData.files?.length > 0) return "📄";
    return null;
  };

  const renderCategoryBadge = () => (
    <div
      className={clsx(
        "absolute top-2 right-2 px-2 py-1 rounded-md text-xs font-semibold border",
        categoryStyle.accent
      )}
    >
      <span className="mr-1">{categoryStyle.icon}</span>
      {categoryStyle.label}
    </div>
  );

  return (
    <div 
      className={clsx(
        "w-64 max-w-sm rounded-xl border-2 text-left shadow-xl cursor-pointer hover:shadow-2xl transition-all duration-200 relative",
        // Only apply Tailwind classes if no custom colors set
        !nodeData.nodeBackgroundColor && categoryStyle.bgColor,
        !nodeData.nodeGlowColor && !nodeData.factionColor && categoryStyle.borderColor,
        isSelected && "ring-2 ring-primary/60 shadow-primary/20"
      )}
      style={{
        // Custom background color overrides category default (with !important to override Tailwind)
        backgroundColor: nodeData.nodeBackgroundColor || undefined,
        
        // Custom glow color or faction color (person nodes) override category border
        borderColor: nodeData.nodeGlowColor 
          ? nodeData.nodeGlowColor 
          : (nodeData.category === 'person' && nodeData.factionColor 
            ? nodeData.factionColor 
            : undefined),
        borderWidth: (nodeData.nodeGlowColor || (nodeData.category === 'person' && nodeData.factionColor)) 
          ? '3px' 
          : undefined,
        boxShadow: nodeData.nodeGlowColor 
          ? `0 0 20px ${nodeData.nodeGlowColor}40` 
          : (nodeData.category === 'person' && nodeData.factionColor 
            ? `0 0 20px ${nodeData.factionColor}40` 
            : undefined)
      }}
    >
      {/* Render TARGET handles first (bottom layer) */}
      <Handle 
        type="target" 
        position={Position.Left} 
        id="left-target" 
        isConnectable={true}
      />
      <Handle 
        type="target" 
        position={Position.Top} 
        id="top-target" 
        isConnectable={true}
      />
      <Handle 
        type="target" 
        position={Position.Bottom} 
        id="bottom-target" 
        isConnectable={true}
      />
      <Handle 
        type="target" 
        position={Position.Right} 
        id="right-target" 
        isConnectable={true}
      />

      {/* Render SOURCE handles second (top layer) */}
      <Handle 
        type="source" 
        position={Position.Left} 
        id="left-source" 
        isConnectable={true}
      />
      <Handle 
        type="source" 
        position={Position.Right} 
        id="right-source" 
        isConnectable={true}
      />
      <Handle 
        type="source" 
        position={Position.Top} 
        id="top-source" 
        isConnectable={true}
      />
      <Handle 
        type="source" 
        position={Position.Bottom} 
        id="bottom-source" 
        isConnectable={true}
      />
      
      {/* Header with media preview */}
      <div className="relative">
        {nodeData.category === 'person' && nodeData.portrait ? (
          <div 
            className="w-full overflow-hidden rounded-t-xl bg-slate-800 flex items-center justify-center"
            style={{ height: `${nodeData.portraitSize || 128}px` }}
          >
            <img 
              src={nodeData.portrait}
              alt="Portrait"
              className="h-full w-auto object-cover"
            />
            <div className="absolute top-2 left-2 bg-black/70 rounded-md px-2 py-1 text-xs text-amber-300">
              Portrait {nodeData.portraitSize ? `(${nodeData.portraitSize}px)` : ''}
            </div>
            {nodeData.factionColor && (
              <div 
                className="absolute bottom-0 left-0 right-0 h-1"
                style={{ backgroundColor: nodeData.factionColor }}
              />
            )}
          </div>
        ) : nodeData.category === 'event' && nodeData.eventThumbnail ? (
          <div className="aspect-video w-full overflow-hidden rounded-t-xl bg-slate-800">
            <img 
              src={nodeData.eventThumbnail}
              alt="Event thumbnail"
              className="h-full w-full object-cover"
            />
            <div className="absolute top-2 left-2 bg-black/70 rounded-md px-2 py-1 text-xs text-sky-300">
              📅 Event Image
            </div>
          </div>
        ) : primaryImage ? (
          <div className="h-32 w-full overflow-hidden rounded-t-xl bg-slate-800">
            <img 
              src={primaryImage}
              alt="Preview"
              className="h-full w-full object-cover"
            />
            <div className="absolute top-2 right-2 bg-black/70 rounded-md px-2 py-1 text-xs text-white">
              {nodeData.images.length > 1 && `+${nodeData.images.length - 1} more`}
            </div>
          </div>
        ) : previewVideo ? (
          <div className="h-32 w-full overflow-hidden rounded-t-xl bg-slate-800 relative flex items-center justify-center">
            <div className="text-4xl">🎥</div>
            <div className="absolute bottom-2 right-2 bg-black/70 rounded-md px-2 py-1 text-xs text-white">
              {nodeData.videos.length} video{nodeData.videos.length > 1 ? 's' : ''}
            </div>
          </div>
        ) : hasMedia ? (
          <div className="h-20 w-full overflow-hidden rounded-t-xl bg-gradient-to-br from-slate-800 to-slate-700 relative flex items-center justify-center">
            <div className="text-2xl">{getMediaIcon()}</div>
            <div className="absolute bottom-2 right-2 bg-black/70 rounded-md px-2 py-1 text-xs text-white">
              {mediaCount} item{mediaCount > 1 ? 's' : ''}
            </div>
          </div>
        ) : (
          <div className="h-16 w-full bg-gradient-to-br from-slate-800 to-slate-700 rounded-t-xl flex items-center justify-center">
            <div className="text-slate-400 text-xl">
              {categoryStyle.icon}
            </div>
          </div>
        )}
        {renderCategoryBadge()}
        {/* Confidence indicator */}
        <div className={clsx(
          "absolute top-2 left-2 px-2 py-1 rounded-md text-xs font-semibold bg-black/70",
          confidenceColor
        )}>
          {Math.round(nodeData.confidence * 100)}%
        </div>
      </div>

      {/* Content */}
      <div className="p-4 space-y-3">
        {/* Title */}
        <h3 className="text-lg font-semibold text-slate-100 leading-tight line-clamp-2">
          {nodeData.title}
        </h3>

        {/* Summary */}
        {nodeData.summary && (
          <p className="text-sm text-slate-300 line-clamp-2">
            {nodeData.summary}
          </p>
        )}

        {/* Attributes */}
        {visibleAttributes.length > 0 && (
          <div className="space-y-1">
            {visibleAttributes.map((attr, index) => (
              <div key={index} className="flex items-center text-xs text-slate-300">
                {attr.icon && <span className="mr-1">{attr.icon}</span>}
                <span className="font-semibold text-slate-200 mr-1">{attr.label}:</span>
                <span className="truncate">{attr.value}</span>
              </div>
            ))}
          </div>
        )}

        {/* Tags */}
        {nodeData.tags?.length > 0 && (
          <div className="flex flex-wrap gap-1">
            {nodeData.tags.slice(0, 3).map((tag: string, index: number) => (
              <span 
                key={index}
                className="px-2 py-1 bg-primary/20 text-primary text-xs rounded-md border border-primary/30"
              >
                {tag}
              </span>
            ))}
            {nodeData.tags.length > 3 && (
              <span className="text-xs text-slate-400">+{nodeData.tags.length - 3}</span>
            )}
          </div>
        )}

        {/* Media indicators */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3 text-xs text-slate-400">
            {nodeData.images?.length > 0 && (
              <span className="flex items-center gap-1">
                🖼️ {nodeData.images.length}
              </span>
            )}
            {nodeData.videos?.length > 0 && (
              <span className="flex items-center gap-1">
                🎥 {nodeData.videos.length}
              </span>
            )}
            {nodeData.links?.length > 0 && (
              <span className="flex items-center gap-1">
                🔗 {nodeData.links.length}
              </span>
            )}
          </div>
          
          {/* Location indicator */}
          {nodeData.location && (
            <span className="text-xs text-slate-400" title={locationLabel ?? undefined}>📍</span>
          )}
        </div>

        {/* Timestamp */}
        {nodeData.timestamp && (
          <div className="text-xs text-slate-500 border-t border-slate-700 pt-2">
            {formatTimestamp(nodeData.timestamp)}
          </div>
        )}

        {/* Location label (for string locations) */}
        {locationLabel && !nodeData.timestamp && (
          <div className="text-xs text-slate-500 border-t border-slate-700 pt-2">
            {locationLabel}
          </div>
        )}
      </div>
    </div>
  );
};

export default memo(NodeCard);