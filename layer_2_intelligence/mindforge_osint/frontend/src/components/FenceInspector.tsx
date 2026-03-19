import React, { useState, useEffect } from 'react';
import { Fence, FenceCategory, FenceStyle, FENCE_CATEGORY_STYLES } from '../types/fences';
import { useOSINTGraphStore } from '../hooks/useGraphStore';

interface FenceInspectorProps {
  fence: Fence;
  onClose: () => void;
}

const FenceInspector: React.FC<FenceInspectorProps> = ({ fence, onClose }) => {
  const { updateFence, deleteFence } = useOSINTGraphStore();
  
  const [formState, setFormState] = useState({
    title: fence.title,
    description: fence.description || '',
    category: fence.category,
    tags: fence.metadata.tags.join(', '),
    confidence: fence.metadata.confidence || 50,
    source: fence.metadata.source || '',
    strokeColor: fence.style.strokeColor,
    fillColor: fence.style.fillColor,
    strokeWidth: fence.style.strokeWidth,
    opacity: fence.style.opacity,
    fillOpacity: fence.style.fillOpacity,
    blendMode: fence.style.blendMode || 'multiply',
    animation: fence.style.animation || 'none'
  });

  // Live update effect - applies changes immediately as user edits
  useEffect(() => {
    const updatedFence: Fence = {
      ...fence,
      title: formState.title,
      description: formState.description,
      category: formState.category,
      style: {
        ...fence.style,
        strokeColor: formState.strokeColor,
        fillColor: formState.fillColor,
        strokeWidth: formState.strokeWidth,
        opacity: formState.opacity,
        fillOpacity: formState.fillOpacity,
        blendMode: formState.blendMode as FenceStyle['blendMode'],
        animation: formState.animation as FenceStyle['animation']
      },
      metadata: {
        ...fence.metadata,
        tags: formState.tags.split(',').map(tag => tag.trim()).filter(Boolean),
        confidence: formState.confidence,
        source: formState.source,
        lastModified: new Date().toISOString()
      }
    };

    updateFence(fence.id, updatedFence);
  }, [formState]); // Update live whenever formState changes

  const blendModeOptions = [
    'normal', 'multiply', 'screen', 'overlay', 
    'darken', 'lighten', 'color-dodge', 'color-burn'
  ];

  const handleCategoryChange = (category: FenceCategory) => {
    const categoryStyle = FENCE_CATEGORY_STYLES[category];
    setFormState(prev => ({
      ...prev,
      category,
      strokeColor: categoryStyle.strokeColor,
      fillColor: categoryStyle.fillColor,
      strokeWidth: categoryStyle.strokeWidth,
      opacity: categoryStyle.opacity,
      fillOpacity: categoryStyle.fillOpacity,
      blendMode: categoryStyle.blendMode || 'multiply',
      animation: categoryStyle.animation || 'none'
    }));
  };

  const handleDelete = () => {
    if (confirm(`Delete fence "${fence.title}"?`)) {
      deleteFence(fence.id);
      onClose();
    }
  };

  return (
    <div className="fixed right-4 top-4 w-80 bg-slate-800 text-slate-100 rounded-lg shadow-lg border border-slate-600 z-50 max-h-[90vh] overflow-y-auto">
      <div className="p-4 border-b border-slate-600">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold text-slate-100">Fence Properties</h3>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-300"
          >
            ×
          </button>
        </div>
      </div>

      <div className="p-4 space-y-4">
        {/* Basic Info */}
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-1">
            Title
          </label>
          <input
            type="text"
            value={formState.title}
            onChange={(e) => setFormState(prev => ({ ...prev, title: e.target.value }))}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 text-slate-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-300 mb-1">
            Description
          </label>
          <textarea
            value={formState.description}
            onChange={(e) => setFormState(prev => ({ ...prev, description: e.target.value }))}
            rows={3}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 text-slate-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>

        {/* Category */}
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-1">
            Category
          </label>
          <select
            value={formState.category}
            onChange={(e) => handleCategoryChange(e.target.value as FenceCategory)}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 text-slate-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="allegiance">Allegiance</option>
            <option value="organization">Organization</option>
            <option value="family">Family</option>
            <option value="criminal">Criminal</option>
            <option value="geographic">Geographic</option>
            <option value="temporal">Temporal</option>
            <option value="evidence">Evidence</option>
            <option value="hypothesis">Hypothesis</option>
            <option value="confirmed">Confirmed</option>
            <option value="custom">Custom</option>
          </select>
        </div>

        {/* Colors */}
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-1">
              Stroke Color
            </label>
            <div className="flex items-center space-x-2">
              <input
                type="color"
                value={formState.strokeColor}
                onChange={(e) => setFormState(prev => ({ ...prev, strokeColor: e.target.value }))}
                className="w-8 h-8 border border-slate-600 rounded cursor-pointer"
              />
              <input
                type="text"
                value={formState.strokeColor}
                onChange={(e) => setFormState(prev => ({ ...prev, strokeColor: e.target.value }))}
                className="flex-1 px-2 py-1 text-xs bg-slate-700 border border-slate-600 text-slate-100 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-300 mb-1">
              Fill Color
            </label>
            <div className="flex items-center space-x-2">
              <input
                type="color"
                value={formState.fillColor}
                onChange={(e) => setFormState(prev => ({ ...prev, fillColor: e.target.value }))}
                className="w-8 h-8 border border-slate-600 rounded cursor-pointer"
              />
              <input
                type="text"
                value={formState.fillColor}
                onChange={(e) => setFormState(prev => ({ ...prev, fillColor: e.target.value }))}
                className="flex-1 px-2 py-1 text-xs bg-slate-700 border border-slate-600 text-slate-100 rounded focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
          </div>
        </div>

        {/* Style Properties */}
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-1">
              Stroke Width
            </label>
            <input
              type="number"
              min="1"
              max="10"
              value={formState.strokeWidth}
              onChange={(e) => setFormState(prev => ({ ...prev, strokeWidth: parseInt(e.target.value) }))}
              className="w-full px-3 py-2 bg-slate-700 border border-slate-600 text-slate-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-300 mb-1">
              Opacity
            </label>
            <input
              type="range"
              min="0"
              max="1"
              step="0.1"
              value={formState.opacity}
              onChange={(e) => setFormState(prev => ({ ...prev, opacity: parseFloat(e.target.value) }))}
              className="w-full accent-blue-500"
            />
            <span className="text-xs text-slate-400">{Math.round(formState.opacity * 100)}%</span>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-1">
              Fill Opacity
            </label>
            <input
              type="range"
              min="0"
              max="1"
              step="0.05"
              value={formState.fillOpacity}
              onChange={(e) => setFormState(prev => ({ ...prev, fillOpacity: parseFloat(e.target.value) }))}
              className="w-full accent-blue-500"
            />
            <span className="text-xs text-slate-400">{Math.round(formState.fillOpacity * 100)}%</span>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-300 mb-1">
              Blend Mode
            </label>
            <select
              value={formState.blendMode}
              onChange={(e) => setFormState(prev => ({ ...prev, blendMode: (e.target.value as FenceStyle['blendMode']) || 'multiply' }))}
              className="w-full px-3 py-2 bg-slate-700 border border-slate-600 text-slate-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {blendModeOptions.map(mode => (
                <option key={mode} value={mode}>{mode}</option>
              ))}
            </select>
          </div>
        </div>

        {/* Animation */}
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-1">
            Animation
          </label>
          <select
            value={formState.animation}
            onChange={(e) => setFormState(prev => ({ ...prev, animation: (e.target.value as FenceStyle['animation']) || 'none' }))}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 text-slate-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="none">None</option>
            <option value="pulse">Pulse</option>
            <option value="glow">Glow</option>
          </select>
        </div>

        {/* Metadata */}
        <div>
          <label className="block text-sm font-medium text-slate-300 mb-1">
            Tags (comma-separated)
          </label>
          <input
            type="text"
            value={formState.tags}
            onChange={(e) => setFormState(prev => ({ ...prev, tags: e.target.value }))}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 text-slate-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="tag1, tag2, tag3"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-300 mb-1">
            Confidence: {formState.confidence}%
          </label>
          <input
            type="range"
            min="0"
            max="100"
            value={formState.confidence}
            onChange={(e) => setFormState(prev => ({ ...prev, confidence: parseInt(e.target.value) }))}
            className="w-full accent-blue-500"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-300 mb-1">
            Source
          </label>
          <input
            type="text"
            value={formState.source}
            onChange={(e) => setFormState(prev => ({ ...prev, source: e.target.value }))}
            className="w-full px-3 py-2 bg-slate-700 border border-slate-600 text-slate-100 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="Evidence source or reasoning"
          />
        </div>

        {/* Info */}
        <div className="text-sm text-slate-400 space-y-1">
          <div>Contains {fence.containedNodeIds.length} nodes</div>
          <div>Created: {new Date(fence.metadata.createdAt).toLocaleDateString()}</div>
          <div>Modified: {new Date(fence.metadata.lastModified).toLocaleDateString()}</div>
        </div>
      </div>

      {/* Actions */}
      <div className="p-4 border-t border-slate-600 flex justify-between">
        <button
          onClick={handleDelete}
          className="px-4 py-2 text-red-400 hover:text-red-300 font-medium"
        >
          Delete Fence
        </button>
        <button
          onClick={onClose}
          className="px-4 py-2 bg-slate-700 text-slate-100 rounded-md hover:bg-slate-600"
        >
          Close
        </button>
      </div>
    </div>
  );
};

export default FenceInspector;