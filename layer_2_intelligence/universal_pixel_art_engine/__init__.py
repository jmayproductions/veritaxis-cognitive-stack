"""
Universal Procedural Animation System (UPAS)

A comprehensive framework for sprite dataset ingestion, curation, captioning,
normalization, LoRA training, and procedural integration for retro gaming pixel art.

Supports: NES, SNES, Genesis, PSX, and other retro gaming systems.
"""

__version__ = "1.0.0"
__author__ = "UPAS Development Team"
__description__ = "Universal Procedural Animation System for Retro Gaming Sprites"

from universal_pixel_art_system.core.config import UPASConfig
from universal_pixel_art_system.core.logger import setup_logger
from universal_pixel_art_system.dataset.processor import DatasetProcessor
from universal_pixel_art_system.training.trainer import LoRATrainer

__all__ = [
    "UPASConfig",
    "setup_logger", 
    "DatasetProcessor",
    "LoRATrainer",
]