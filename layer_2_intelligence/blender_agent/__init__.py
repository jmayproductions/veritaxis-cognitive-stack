"""
MaySkull Blender Agent System
=============================

A fully modular Blender automation framework for LLM-controlled 3D graphics pipelines.

Designed for:
- Headless Blender execution (3.6+ / 4.x)
- Deterministic, reproducible outputs
- ML dataset generation (sprites, animations, camera arrays)
- Integration with MaySkull LLM orchestration layer

Core Components:
- BlenderAgent: Main orchestration controller
- ModuleRegistry: Pluggable capability system
- CommandProtocol: Structured LLM → Blender communication
- ValidationEngine: Self-audit and recovery

PixelSynth ML Pipeline Components:
- PixelSynthPipeline: Master procedural sprite generation
- StyleEngine: Pixel art / faux 3D / photorealistic styles
- MLDataExporter: ControlNet / AnimateDiff / LoRA export
- Motion Adapters: dance_factory, combat_styles, physics integration

Author: MaySkull Systems
Version: 1.0.0
Date: January 2026
"""

from blender_agent.core.agent import BlenderAgent
from blender_agent.core.registry import ModuleRegistry
from blender_agent.core.protocol import CommandProtocol
from blender_agent.core.validation import ValidationEngine
from blender_agent.core.executor import HeadlessExecutor

__version__ = "1.0.0"

# =============================================================================
# PIXELSYNTH ML PIPELINE - Lazy Imports
# =============================================================================

def get_pixelsynth_pipeline():
    """Get PixelSynthPipeline class for procedural sprite generation"""
    from .pixelsynth_pipeline import PixelSynthPipeline
    return PixelSynthPipeline

def get_style_engine():
    """Get StyleEngine class for pixel art / faux 3D styles"""
    from .style_engine import StyleEngine
    return StyleEngine

def get_ml_exporter():
    """Get MLDataExporter class for ControlNet/AnimateDiff/LoRA export"""
    from .ml_data_exporter import MLDataExporter
    return MLDataExporter

def get_dance_adapter():
    """Get DanceFactoryAdapter for dance_factory.py integration"""
    from .motion_adapters.dance_factory_adapter import DanceFactoryAdapter
    return DanceFactoryAdapter

def get_combat_adapter():
    """Get CombatStylesAdapter for fighting/wrestling styles"""
    from .motion_adapters.combat_adapter import CombatStylesAdapter
    return CombatStylesAdapter

def get_physics_adapter():
    """Get PhysicsMotionAdapter for soft-body physics"""
    from .motion_adapters.physics_adapter import PhysicsMotionAdapter
    return PhysicsMotionAdapter

# =============================================================================
# QUICK START FUNCTIONS
# =============================================================================

def run_pixelsynth(config: dict) -> dict:
    """
    Quick start: Run PixelSynth pipeline from config dictionary.
    
    Args:
        config: Pipeline configuration dictionary
        
    Returns:
        Pipeline execution result
    """
    Pipeline = get_pixelsynth_pipeline()
    pipeline = Pipeline()
    return pipeline.run_pipeline_from_dict(config)

# =============================================================================
# PRESET CONFIGURATIONS
# =============================================================================

PRESET_NES = {
    "style": {"output_type": "pixel_art", "platform": "nes", "palette_size": 4, "resolution": [16, 16]}
}

PRESET_SNES = {
    "style": {"output_type": "pixel_art", "platform": "snes", "palette_size": 16, "resolution": [32, 32]}
}

PRESET_MODERN_PIXEL = {
    "style": {"output_type": "pixel_art", "platform": "modern", "palette_size": 32, "resolution": [64, 64], "dithering": "bayer"}
}

PRESET_HD2D = {
    "style": {"output_type": "faux_3d", "platform": "2.5d", "palette_size": 64, "resolution": [128, 128]}
}

EXPORT_ALL_ML = {
    "export": {"formats": ["sprite_sheet", "controlnet", "animatediff", "motion_lora"], "include_ground_truth": True}
}

__all__ = [
    # Core components
    'BlenderAgent',
    'ModuleRegistry', 
    'CommandProtocol',
    'ValidationEngine',
    'HeadlessExecutor',
    
    # PixelSynth lazy imports
    'get_pixelsynth_pipeline',
    'get_style_engine',
    'get_ml_exporter',
    'get_dance_adapter',
    'get_combat_adapter',
    'get_physics_adapter',
    
    # Quick start
    'run_pixelsynth',
    
    # Presets
    'PRESET_NES',
    'PRESET_SNES',
    'PRESET_MODERN_PIXEL',
    'PRESET_HD2D',
    'EXPORT_ALL_ML'
]
