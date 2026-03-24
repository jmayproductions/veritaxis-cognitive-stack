"""
Universal Ingestor Package

Production-ready ingestion pipeline for documents, images, videos, and multimedia.
"""

__version__ = "0.1.0"
__author__ = "Universal Ingestor Team"
__description__ = "Modular, AI-powered ingestion pipeline"

from .config import UniversalIngestorConfig, load_config, save_config, apply_profile

__all__ = [
    "UniversalIngestorConfig",
    "load_config", 
    "save_config",
    "apply_profile"
]