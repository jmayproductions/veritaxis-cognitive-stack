"""
Vertical Intelligence Packs - SKU-Ready Domain Intelligence Templates

This module provides reusable, production-ready vertical intelligence packs
for domain-specific AI applications.

Each pack includes:
- Domain ontology
- Prompt libraries
- Agent roles
- RAG schemas
- Compliance rules
- Evaluation benchmarks
"""

from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

__version__ = "1.0.0"
__all__ = [
    "VerticalPack",
    "PackRegistry",
    "load_pack",
    "list_available_packs"
]

# Module load logging
try:
    from .core import VerticalPack, PackRegistry
    from .loader import load_pack, list_available_packs
    logger.info("[OK] Vertical Intelligence Packs module loaded successfully")
except ImportError as e:
    logger.warning(f"[WARN] Failed to load vertical intelligence packs: {e}")
    # Graceful fallback
    VerticalPack = None
    PackRegistry = None
    load_pack = None
    list_available_packs = None
