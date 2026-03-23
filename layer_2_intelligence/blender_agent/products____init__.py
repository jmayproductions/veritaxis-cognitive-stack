"""
BLENDER AGENT PRODUCTS
======================

Product entry points for the Blender Agent system.

Products:
- pixelsynth: Pixel art sprite generation
- gameready: Game engine asset export
- mlforge: ML training dataset generation
- geoworks: GIS terrain generation
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .pixelsynth import PixelSynthPipeline
    from .gameready import GameReadyExporter
    from .mlforge import MLDatasetPipeline
    from .geoworks import TerrainGenerator

__all__ = [
    "PixelSynthPipeline",
    "GameReadyExporter", 
    "MLDatasetPipeline",
    "TerrainGenerator",
]

__version__ = "1.0.0"
