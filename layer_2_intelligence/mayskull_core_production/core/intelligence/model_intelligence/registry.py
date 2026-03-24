# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Model Registry
# ═══════════════════════════════════════════════════════════════════════════════
# Central registry for model intelligence profiles.
# Thread-safe storage, retrieval, and lifecycle management.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import logging
import threading
from datetime import datetime
from typing import Dict, List, Optional, Set, Callable
from pathlib import Path
import json

from .schemas import (
    ModelProfile,
    ModelDimensions,
    ModelTaxonomy,
    CognitiveClass,
    OperationalClass,
    EconomicClass,
    TrustClass,
    TaskType,
)
from .taxonomy import TaxonomyClassifier

logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
# MODEL REGISTRY
# ═══════════════════════════════════════════════════════════════════════════════

class ModelRegistry:
    """
    Thread-safe registry for model intelligence profiles.
    
    Provides:
    - Profile registration and retrieval
    - Query interface for finding models
    - Lifecycle management (versioning, updates)
    - Persistence to disk
    - Event hooks for profile changes
    """
    
    def __init__(self, persistence_path: Optional[Path] = None):
        """
        Initialize model registry.
        
        Args:
            persistence_path: Optional path for saving/loading profiles
        """
        self._profiles: Dict[str, ModelProfile] = {}
        self._lock = threading.RLock()
        self._persistence_path = persistence_path
        self._taxonomy_classifier = TaxonomyClassifier()
        
        # Event hooks
        self._on_register_hooks: List[Callable[[ModelProfile], None]] = []
        self._on_update_hooks: List[Callable[[str, ModelProfile], None]] = []
        self._on_remove_hooks: List[Callable[[str], None]] = []
        
        # Load persisted profiles if path provided
        if persistence_path and persistence_path.exists():
            self._load_from_disk()
    
    def register(self, profile: ModelProfile) -> None:
        """
        Register a model profile.
        
        Args:
            profile: Complete model profile to register
            
        Raises:
            ValueError: If model_id already registered
        """
        with self._lock:
            if profile.model_id in self._profiles:
                raise ValueError(
                    f"Model {profile.model_id} already registered. "
                    f"Use update() to modify existing profiles."
                )
            
            self._profiles[profile.model_id] = profile
            logger.info(f"Registered model profile: {profile.model_id}")
            
            # Trigger event hooks
            for hook in self._on_register_hooks:
                try:
                    hook(profile)
                except Exception as e:
                    logger.error(f"Error in register hook: {e}")
            
            # Persist if configured
            if self._persistence_path:
                self._save_to_disk()
    
    def update(self, model_id: str, profile: ModelProfile) -> None:
        """
        Update an existing model profile.
        
        Args:
            model_id: Model ID to update
            profile: New profile (must have matching model_id)
            
        Raises:
            ValueError: If model not found or ID mismatch
        """
        with self._lock:
            if model_id not in self._profiles:
                raise ValueError(f"Model {model_id} not found in registry")
            
            if profile.model_id != model_id:
                raise ValueError(
                    f"Profile model_id {profile.model_id} doesn't match {model_id}"
                )
            
            self._profiles[model_id] = profile
            logger.info(f"Updated model profile: {model_id}")
            
            # Trigger event hooks
            for hook in self._on_update_hooks:
                try:
                    hook(model_id, profile)
                except Exception as e:
                    logger.error(f"Error in update hook: {e}")
            
            # Persist if configured
            if self._persistence_path:
                self._save_to_disk()
    
    def remove(self, model_id: str) -> None:
        """
        Remove a model from the registry.
        
        Args:
            model_id: Model ID to remove
        """
        with self._lock:
            if model_id in self._profiles:
                del self._profiles[model_id]
                logger.info(f"Removed model profile: {model_id}")
                
                # Trigger event hooks
                for hook in self._on_remove_hooks:
                    try:
                        hook(model_id)
                    except Exception as e:
                        logger.error(f"Error in remove hook: {e}")
                
                # Persist if configured
                if self._persistence_path:
                    self._save_to_disk()
    
    def get(self, model_id: str) -> Optional[ModelProfile]:
        """
        Retrieve a model profile by ID.
        
        Args:
            model_id: Model ID to retrieve
            
        Returns:
            ModelProfile if found, None otherwise
        """
        with self._lock:
            return self._profiles.get(model_id)
    
    def get_all(self) -> Dict[str, ModelProfile]:
        """
        Retrieve all registered model profiles.
        
        Returns:
            Dictionary of model_id -> ModelProfile
        """
        with self._lock:
            return dict(self._profiles)
    
    def list_model_ids(self) -> List[str]:
        """
        List all registered model IDs.
        
        Returns:
            List of model IDs
        """
        with self._lock:
            return list(self._profiles.keys())
    
    def count(self) -> int:
        """
        Count registered models.
        
        Returns:
            Number of registered models
        """
        with self._lock:
            return len(self._profiles)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # QUERY INTERFACE
    # ═══════════════════════════════════════════════════════════════════════════
    
    def find_by_provider(self, provider: str) -> List[ModelProfile]:
        """Find all models from a specific provider."""
        with self._lock:
            return [
                profile for profile in self._profiles.values()
                if profile.provider == provider
            ]
    
    def find_by_family(self, family: str) -> List[ModelProfile]:
        """Find all models in a model family."""
        with self._lock:
            return [
                profile for profile in self._profiles.values()
                if profile.model_family == family
            ]
    
    def find_by_cognitive_class(self, cognitive_class: CognitiveClass) -> List[ModelProfile]:
        """Find all models with a specific cognitive class."""
        with self._lock:
            return [
                profile for profile in self._profiles.values()
                if profile.taxonomy.cognitive_class == cognitive_class
            ]
    
    def find_by_min_reasoning(self, min_score: float) -> List[ModelProfile]:
        """Find all models with reasoning score >= threshold."""
        with self._lock:
            return [
                profile for profile in self._profiles.values()
                if profile.dimensions.reasoning_depth >= min_score
            ]
    
    def find_by_max_latency(self, max_latency_ms: float) -> List[ModelProfile]:
        """Find all models with P95 latency <= threshold."""
        with self._lock:
            return [
                profile for profile in self._profiles.values()
                if profile.dimensions.latency_p95_ms <= max_latency_ms
            ]
    
    def find_by_task_type(self, task_type: TaskType, min_affinity: float = 0.7) -> List[ModelProfile]:
        """Find all models with high affinity for a task type."""
        with self._lock:
            results = []
            for profile in self._profiles.values():
                if task_type in profile.task_affinities:
                    affinity = profile.task_affinities[task_type]
                    if affinity.affinity_score >= min_affinity:
                        results.append(profile)
            return results
    
    def find_by_capabilities(self, required_capabilities: Set[str]) -> List[ModelProfile]:
        """Find all models with required capabilities."""
        with self._lock:
            results = []
            for profile in self._profiles.values():
                model_caps = set()
                if profile.capabilities.can_stream:
                    model_caps.add("streaming")
                if profile.capabilities.can_use_tools:
                    model_caps.add("tools")
                if profile.capabilities.can_process_vision:
                    model_caps.add("vision")
                if profile.capabilities.can_process_audio:
                    model_caps.add("audio")
                
                if required_capabilities.issubset(model_caps):
                    results.append(profile)
            
            return results
    
    def find_best_for_task(
        self,
        task_type: TaskType,
        max_latency_ms: Optional[float] = None,
        max_cost_per_1k: Optional[float] = None,
        min_reasoning: Optional[float] = None
    ) -> Optional[ModelProfile]:
        """
        Find the best model for a task with constraints.
        
        Args:
            task_type: Type of task
            max_latency_ms: Maximum P95 latency
            max_cost_per_1k: Maximum cost per 1k tokens
            min_reasoning: Minimum reasoning score
            
        Returns:
            Best model profile or None if no matches
        """
        with self._lock:
            candidates = []
            
            for profile in self._profiles.values():
                # Check constraints
                if max_latency_ms and profile.dimensions.latency_p95_ms > max_latency_ms:
                    continue
                
                if max_cost_per_1k:
                    avg_cost = (
                        profile.dimensions.cost_per_input_token * 1000 +
                        profile.dimensions.cost_per_output_token * 1000
                    ) / 2
                    if float(avg_cost) > max_cost_per_1k:
                        continue
                
                if min_reasoning and profile.dimensions.reasoning_depth < min_reasoning:
                    continue
                
                # Get task affinity
                if task_type in profile.task_affinities:
                    affinity = profile.task_affinities[task_type].affinity_score
                else:
                    affinity = 0.5  # Default neutral affinity
                
                candidates.append((profile, affinity))
            
            if not candidates:
                return None
            
            # Return model with highest affinity
            best = max(candidates, key=lambda x: x[1])
            return best[0]
    
    # ═══════════════════════════════════════════════════════════════════════════
    # EVENT HOOKS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def on_register(self, callback: Callable[[ModelProfile], None]) -> None:
        """Register a callback for model registration events."""
        self._on_register_hooks.append(callback)
    
    def on_update(self, callback: Callable[[str, ModelProfile], None]) -> None:
        """Register a callback for model update events."""
        self._on_update_hooks.append(callback)
    
    def on_remove(self, callback: Callable[[str], None]) -> None:
        """Register a callback for model removal events."""
        self._on_remove_hooks.append(callback)
    
    # ═══════════════════════════════════════════════════════════════════════════
    # PERSISTENCE
    # ═══════════════════════════════════════════════════════════════════════════
    
    def _save_to_disk(self) -> None:
        """Save all profiles to disk (simplified - production would use proper serialization)."""
        if not self._persistence_path:
            return
        
        try:
            # Note: This is a simplified version. Production implementation
            # would use proper serialization (e.g., Pydantic, dataclasses-json)
            # and handle complex types like Decimal, datetime, Enum properly.
            data = {
                model_id: {
                    'model_id': profile.model_id,
                    'provider': profile.provider,
                    'model_name': profile.model_name,
                    'model_family': profile.model_family,
                    'version': profile.version,
                    # Additional serialization would go here
                }
                for model_id, profile in self._profiles.items()
            }
            
            with open(self._persistence_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.debug(f"Saved {len(data)} profiles to {self._persistence_path}")
        except Exception as e:
            logger.error(f"Failed to save profiles to disk: {e}")
    
    def _load_from_disk(self) -> None:
        """Load profiles from disk (simplified)."""
        if not self._persistence_path or not self._persistence_path.exists():
            return
        
        try:
            with open(self._persistence_path, 'r') as f:
                data = json.load(f)
            
            # Note: Simplified version. Production would deserialize fully.
            logger.info(f"Loaded {len(data)} profile stubs from {self._persistence_path}")
        except Exception as e:
            logger.error(f"Failed to load profiles from disk: {e}")
    
    # ═══════════════════════════════════════════════════════════════════════════
    # STATISTICS
    # ═══════════════════════════════════════════════════════════════════════════
    
    def get_statistics(self) -> Dict[str, any]:
        """
        Get registry statistics.
        
        Returns:
            Dictionary of statistics
        """
        with self._lock:
            if not self._profiles:
                return {
                    'total_models': 0,
                    'by_provider': {},
                    'by_cognitive_class': {},
                    'by_economic_class': {},
                }
            
            by_provider = {}
            by_cognitive_class = {}
            by_economic_class = {}
            
            for profile in self._profiles.values():
                # Count by provider
                by_provider[profile.provider] = by_provider.get(profile.provider, 0) + 1
                
                # Count by cognitive class
                cog_class = profile.taxonomy.cognitive_class.value
                by_cognitive_class[cog_class] = by_cognitive_class.get(cog_class, 0) + 1
                
                # Count by economic class
                econ_class = profile.taxonomy.economic_class.value
                by_economic_class[econ_class] = by_economic_class.get(econ_class, 0) + 1
            
            return {
                'total_models': len(self._profiles),
                'by_provider': by_provider,
                'by_cognitive_class': by_cognitive_class,
                'by_economic_class': by_economic_class,
            }


__all__ = [
    "ModelRegistry",
]
