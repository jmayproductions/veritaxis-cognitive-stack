# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Seed Manager
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid
import hashlib


@dataclass
class SeedRecord:
    """Record of a seed assignment."""
    record_id: str
    component: str
    seed: int
    created_at: datetime
    parent_seed: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class SeedManager:
    """
    Manages seeds across components for reproducibility.
    
    Provides:
    - Component-specific seeds
    - Seed derivation
    - Seed history
    - Reproducibility tracking
    """
    
    def __init__(self, master_seed: Optional[int] = None):
        self._master_seed = master_seed or int(datetime.now().timestamp() * 1000)
        self._component_seeds: Dict[str, int] = {}
        self._records: List[SeedRecord] = []
        self._seed_counter = 0
    
    @property
    def master_seed(self) -> int:
        return self._master_seed
    
    def set_master_seed(self, seed: int) -> None:
        """Set the master seed."""
        self._master_seed = seed
        self._component_seeds.clear()
        self._seed_counter = 0
    
    def get_seed(self, component: str) -> int:
        """Get or create a seed for a component."""
        if component not in self._component_seeds:
            self._component_seeds[component] = self._derive_seed(component)
            
            record = SeedRecord(
                record_id=str(uuid.uuid4()),
                component=component,
                seed=self._component_seeds[component],
                created_at=datetime.now(),
                parent_seed=self._master_seed,
            )
            self._records.append(record)
        
        return self._component_seeds[component]
    
    def _derive_seed(self, component: str) -> int:
        """Derive a seed from master seed and component name."""
        data = f"{self._master_seed}:{component}:{self._seed_counter}"
        self._seed_counter += 1
        
        hash_bytes = hashlib.sha256(data.encode()).digest()
        return int.from_bytes(hash_bytes[:8], 'big')
    
    def create_child_seed(self, parent_component: str, child_name: str) -> int:
        """Create a child seed derived from a parent."""
        parent_seed = self.get_seed(parent_component)
        child_component = f"{parent_component}:{child_name}"
        
        data = f"{parent_seed}:{child_name}:{self._seed_counter}"
        self._seed_counter += 1
        
        hash_bytes = hashlib.sha256(data.encode()).digest()
        child_seed = int.from_bytes(hash_bytes[:8], 'big')
        
        self._component_seeds[child_component] = child_seed
        
        record = SeedRecord(
            record_id=str(uuid.uuid4()),
            component=child_component,
            seed=child_seed,
            created_at=datetime.now(),
            parent_seed=parent_seed,
        )
        self._records.append(record)
        
        return child_seed
    
    def set_component_seed(self, component: str, seed: int) -> None:
        """Manually set a component seed."""
        self._component_seeds[component] = seed
        
        record = SeedRecord(
            record_id=str(uuid.uuid4()),
            component=component,
            seed=seed,
            created_at=datetime.now(),
            metadata={"manual": True},
        )
        self._records.append(record)
    
    def get_all_seeds(self) -> Dict[str, int]:
        """Get all component seeds."""
        return self._component_seeds.copy()
    
    def get_seed_for_execution(self, execution_id: str) -> int:
        """Get a deterministic seed for an execution."""
        return self.get_seed(f"execution:{execution_id}")
    
    def get_records(self, component: Optional[str] = None) -> List[SeedRecord]:
        """Get seed records."""
        if component:
            return [r for r in self._records if r.component == component]
        return self._records.copy()
    
    def export_seeds(self) -> Dict[str, Any]:
        """Export all seed information."""
        return {
            "master_seed": self._master_seed,
            "component_seeds": self._component_seeds.copy(),
            "seed_counter": self._seed_counter,
        }
    
    def import_seeds(self, data: Dict[str, Any]) -> None:
        """Import seed information."""
        self._master_seed = data["master_seed"]
        self._component_seeds = data.get("component_seeds", {}).copy()
        self._seed_counter = data.get("seed_counter", 0)
    
    def reset(self) -> None:
        """Reset to initial state."""
        self._component_seeds.clear()
        self._records.clear()
        self._seed_counter = 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics."""
        return {
            "master_seed": self._master_seed,
            "component_count": len(self._component_seeds),
            "record_count": len(self._records),
            "seed_counter": self._seed_counter,
        }
