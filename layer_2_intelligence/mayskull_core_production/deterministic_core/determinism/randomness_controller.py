# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DETERMINISTIC_CORE - Randomness Controller
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import random
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import uuid


@dataclass
class SeedState:
    """State of random number generator."""
    seed: int
    state: Any
    created_at: datetime
    calls_made: int = 0


class RandomnessController:
    """
    Controls all sources of randomness for determinism.
    
    Provides:
    - Seed management
    - State capture/restore
    - Reproducible random sequences
    """
    
    def __init__(self, seed: Optional[int] = None):
        self._initial_seed = seed or int(datetime.now().timestamp() * 1000)
        self._rng = random.Random(self._initial_seed)
        self._states: Dict[str, SeedState] = {}
        self._call_count = 0
        self._frozen = False
    
    @property
    def seed(self) -> int:
        return self._initial_seed
    
    def set_seed(self, seed: int) -> None:
        """Set the random seed."""
        if self._frozen:
            raise RuntimeError("Randomness is frozen")
        self._initial_seed = seed
        self._rng.seed(seed)
        self._call_count = 0
    
    def get_state(self) -> SeedState:
        """Get current RNG state."""
        return SeedState(
            seed=self._initial_seed,
            state=self._rng.getstate(),
            created_at=datetime.now(),
            calls_made=self._call_count,
        )
    
    def restore_state(self, state: SeedState) -> None:
        """Restore RNG state."""
        if self._frozen:
            raise RuntimeError("Randomness is frozen")
        self._initial_seed = state.seed
        self._rng.setstate(state.state)
        self._call_count = state.calls_made
    
    def checkpoint(self, name: str) -> SeedState:
        """Create a named checkpoint."""
        state = self.get_state()
        self._states[name] = state
        return state
    
    def restore_checkpoint(self, name: str) -> bool:
        """Restore from a named checkpoint."""
        if name in self._states:
            self.restore_state(self._states[name])
            return True
        return False
    
    def random(self) -> float:
        """Get a random float [0.0, 1.0)."""
        self._call_count += 1
        return self._rng.random()
    
    def randint(self, a: int, b: int) -> int:
        """Get a random integer in [a, b]."""
        self._call_count += 1
        return self._rng.randint(a, b)
    
    def choice(self, seq: List[Any]) -> Any:
        """Choose a random element."""
        self._call_count += 1
        return self._rng.choice(seq)
    
    def shuffle(self, seq: List[Any]) -> None:
        """Shuffle a sequence in place."""
        self._call_count += 1
        self._rng.shuffle(seq)
    
    def sample(self, population: List[Any], k: int) -> List[Any]:
        """Return k unique random elements."""
        self._call_count += 1
        return self._rng.sample(population, k)
    
    def uniform(self, a: float, b: float) -> float:
        """Get a random float in [a, b]."""
        self._call_count += 1
        return self._rng.uniform(a, b)
    
    def gauss(self, mu: float, sigma: float) -> float:
        """Gaussian distribution."""
        self._call_count += 1
        return self._rng.gauss(mu, sigma)
    
    def freeze(self) -> None:
        """Freeze randomness (no state changes allowed)."""
        self._frozen = True
    
    def unfreeze(self) -> None:
        """Unfreeze randomness."""
        self._frozen = False
    
    @property
    def is_frozen(self) -> bool:
        return self._frozen
    
    @property
    def call_count(self) -> int:
        return self._call_count
    
    def reset(self) -> None:
        """Reset to initial state."""
        self._rng.seed(self._initial_seed)
        self._call_count = 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics."""
        return {
            "seed": self._initial_seed,
            "call_count": self._call_count,
            "checkpoints": len(self._states),
            "frozen": self._frozen,
        }
