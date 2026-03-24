"""
Loader utilities for Vertical Intelligence Packs
"""

from typing import Optional, List, Dict, Any
from pathlib import Path
import logging

from .core import VerticalPack, PackRegistry

logger = logging.getLogger(__name__)

# Global registry instance
_global_registry: Optional[PackRegistry] = None


def get_registry(registry_path: Optional[Path] = None) -> PackRegistry:
    """Get or create global pack registry"""
    global _global_registry
    
    if _global_registry is None:
        _global_registry = PackRegistry(registry_path)
        logger.info("[OK] Pack registry initialized")
    
    return _global_registry


def load_pack(pack_id: str, registry_path: Optional[Path] = None) -> Optional[VerticalPack]:
    """
    Load a vertical intelligence pack by ID
    
    Args:
        pack_id: Unique pack identifier
        registry_path: Optional custom registry path
    
    Returns:
        VerticalPack instance or None if not found
    """
    try:
        registry = get_registry(registry_path)
        pack = registry.get(pack_id)
        
        if pack:
            logger.info(f"[OK] Loaded pack: {pack_id}")
        else:
            logger.warning(f"[WARN] Pack not found: {pack_id}")
        
        return pack
    except Exception as e:
        logger.error(f"[ERROR] Failed to load pack {pack_id}: {e}")
        return None


def list_available_packs(registry_path: Optional[Path] = None) -> List[str]:
    """
    List all available vertical intelligence packs
    
    Args:
        registry_path: Optional custom registry path
    
    Returns:
        List of pack IDs
    """
    try:
        registry = get_registry(registry_path)
        packs = registry.list_packs()
        logger.info(f"[INFO] Found {len(packs)} available packs")
        return packs
    except Exception as e:
        logger.error(f"[ERROR] Failed to list packs: {e}")
        return []


def search_packs(
    registry_path: Optional[Path] = None,
    **filters: Any
) -> List[VerticalPack]:
    """
    Search for packs matching criteria
    
    Args:
        registry_path: Optional custom registry path
        **filters: Search criteria (e.g., pricing_tier='enterprise')
    
    Returns:
        List of matching VerticalPack instances
    """
    try:
        registry = get_registry(registry_path)
        results = registry.search(**filters)
        logger.info(f"[INFO] Found {len(results)} matching packs")
        return results
    except Exception as e:
        logger.error(f"[ERROR] Failed to search packs: {e}")
        return []
