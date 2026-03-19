import React, { useState, useEffect } from 'react';
import { X } from 'lucide-react';

interface EditFenceModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSave: (fenceData: FenceData) => void;
  initialData: FenceData;
}

export interface FenceData {
  title: string;
  color: string;
  fontSize: number;
  fontWeight: 'normal' | 'bold' | '600' | '700';
  fontFamily: string;
  fontColor: string;
}

const FONT_FAMILIES = [
  'Inter, system-ui, sans-serif',
  'Arial, sans-serif',
  "'Courier New', monospace",
  'Georgia, serif',
  "'Times New Roman', serif",
  'Verdana, sans-serif',
  "'Trebuchet MS', sans-serif",
  'Impact, fantasy',
  "'Comic Sans MS', cursive",
  "'Brush Script MT', cursive",
];

const PRESET_COLORS = [
  { name: 'Blue', value: '#3b82f6' },
  { name: 'Green', value: '#10b981' },
  { name: 'Purple', value: '#8b5cf6' },
  { name: 'Red', value: '#ef4444' },
  { name: 'Orange', value: '#f59e0b' },
  { name: 'Pink', value: '#ec4899' },
  { name: 'Teal', value: '#14b8a6' },
  { name: 'Indigo', value: '#6366f1' },
  { name: 'Cyan', value: '#06b6d4' },
  { name: 'Amber', value: '#f59e0b' },
];

export default function EditFenceModal({ isOpen, onClose, onSave, initialData }: EditFenceModalProps) {
  const [title, setTitle] = useState(initialData.title);
  const [color, setColor] = useState(initialData.color);
  const [fontSize, setFontSize] = useState(initialData.fontSize);
  const [fontWeight, setFontWeight] = useState(initialData.fontWeight);
  const [fontFamily, setFontFamily] = useState(initialData.fontFamily);
  const [fontColor, setFontColor] = useState(initialData.fontColor);

  useEffect(() => {
    if (isOpen) {
      setTitle(initialData.title);
      setColor(initialData.color);
      setFontSize(initialData.fontSize);
      setFontWeight(initialData.fontWeight);
      setFontFamily(initialData.fontFamily);
      setFontColor(initialData.fontColor);
    }
  }, [isOpen, initialData]);

  const handleSave = () => {
    onSave({
      title,
      color,
      fontSize,
      fontWeight,
      fontFamily,
      fontColor,
    });
    onClose();
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-[9999] flex items-center justify-center bg-black bg-opacity-50">
      <div className="bg-slate-800 border border-slate-600 rounded-lg shadow-2xl w-full max-w-md p-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold text-white">Edit Fence</h2>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-white transition-colors"
          >
            <X size={20} />
          </button>
        </div>

        {/* Form */}
        <div className="space-y-4">
          {/* Title */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">
              Fence Title
            </label>
            <input
              type="text"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-md text-white placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-blue-500"
              placeholder="Enter fence title..."
            />
          </div>

          {/* Color Preset */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">
              Color
            </label>
            <div className="grid grid-cols-5 gap-2 mb-2">
              {PRESET_COLORS.map((preset) => (
                <button
                  key={preset.value}
                  onClick={() => setColor(preset.value)}
                  className={`w-full h-10 rounded-md border-2 transition-all ${
                    color === preset.value ? 'border-white scale-110' : 'border-transparent'
                  }`}
                  style={{ backgroundColor: preset.value }}
                  title={preset.name}
                />
              ))}
            </div>
            {/* Custom Color Picker */}
            <div className="flex items-center gap-2">
              <input
                type="color"
                value={color}
                onChange={(e) => setColor(e.target.value)}
                className="w-16 h-10 rounded-md cursor-pointer bg-slate-700 border border-slate-600"
              />
              <input
                type="text"
                value={color}
                onChange={(e) => setColor(e.target.value)}
                className="flex-1 px-3 py-2 bg-slate-700 border border-slate-600 rounded-md text-white text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="#3b82f6"
              />
            </div>
          </div>

          {/* Font Family */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">
              Font Family
            </label>
            <select
              value={fontFamily}
              onChange={(e) => setFontFamily(e.target.value)}
              className="w-full px-3 py-2 bg-slate-700 border border-slate-600 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {FONT_FAMILIES.map((font) => (
                <option key={font} value={font} style={{ fontFamily: font }}>
                  {font.split(',')[0]}
                </option>
              ))}
            </select>
          </div>

          {/* Font Size */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">
              Font Size: {fontSize}px
            </label>
            <input
              type="range"
              min="10"
              max="200"
              step="1"
              value={fontSize}
              onChange={(e) => setFontSize(Number(e.target.value))}
              className="w-full accent-blue-500"
            />
            <div className="flex justify-between text-xs text-slate-400 mt-1">
              <span>10px</span>
              <span>200px</span>
            </div>
          </div>

          {/* Font Weight */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">
              Font Weight
            </label>
            <div className="grid grid-cols-4 gap-2">
              {['normal', 'bold', '600', '700'].map((weight) => (
                <button
                  key={weight}
                  onClick={() => setFontWeight(weight as any)}
                  className={`px-3 py-2 rounded-md text-sm transition-all ${
                    fontWeight === weight
                      ? 'bg-blue-600 text-white'
                      : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
                  }`}
                  style={{ fontWeight: weight === 'normal' ? 'normal' : weight === 'bold' ? 'bold' : weight }}
                >
                  {weight === 'normal' ? 'Normal' : weight === 'bold' ? 'Bold' : weight}
                </button>
              ))}
            </div>
          </div>

          {/* Preview */}
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">
              Preview
            </label>
            <div
              className="w-full px-4 py-6 rounded-md border-2"
              style={{
                backgroundColor: `${color}15`,
                borderColor: color,
              }}
            >
              <div
                style={{
                  color: '#fff',
                  fontSize: `${fontSize}px`,
                  fontWeight: fontWeight,
                  fontFamily: fontFamily,
                }}
              >
                {title || 'Fence Title'}
              </div>
            </div>
          </div>
        </div>

        {/* Actions */}
        <div className="flex gap-3 mt-6">
          <button
            onClick={onClose}
            className="flex-1 px-4 py-2 bg-slate-700 text-white rounded-md hover:bg-slate-600 transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={handleSave}
            className="flex-1 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 transition-colors"
          >
            Save Changes
          </button>
        </div>
      </div>
    </div>
  );
}
