"""
RuntimeContext - System Nervous System
=======================================

Every execution gets one. Nothing executes without context.
"""

from dataclasses import dataclass, field
from typing import Dict, Set, Any, Optional
from enum import Enum
import uuid
import time
import sys
from pathlib import Path

# Import exceptions directly without going through core/__init__.py
_core_path = Path(__file__).parent.parent / "core"
if str(_core_path) not in sys.path:
    sys.path.insert(0, str(_core_path))

from exceptions import RangeViolationError


class ExecutionMode(Enum):
    """Execution mode determines system behavior profile."""
    INVESTIGATIVE = "investigative"
    CONSERVATIVE = "conservative"
    ADVERSARIAL = "adversarial"
    CREATIVE = "creative"
    DEFENSIVE = "defensive"


@dataclass
class RuntimeContext:
    """
    The nervous system of every execution.
    
    Contains all constraints, budgets, signals, and state
    for a single execution pass through the system.
    """
    
    # Identity
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    
    # Mode
    mode: ExecutionMode = ExecutionMode.CONSERVATIVE
    
    # Budgets (hard limits)
    time_budget_ms: int = 30000  # 30 seconds default
    cost_budget_usd: float = 1.0  # $1 default
    
    # Thresholds
    confidence_floor: float = 0.7
    risk_tolerance: float = 0.3
    
    # Current consumption
    current_time_ms: int = 0
    current_cost_usd: float = 0.0
    
    # Runtime signals
    signals: Dict[str, Any] = field(default_factory=dict)
    flags: Set[str] = field(default_factory=set)
    
    # Execution tracking
    start_time_ns: int = field(default_factory=time.time_ns)
    nodes_executed: list = field(default_factory=list)
    current_node: Optional[str] = None
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate all budget and threshold parameters (Phase 1 Hardening)."""
        # CRITICAL RT-001: time_budget_ms must be positive
        if self.time_budget_ms <= 0:
            raise RangeViolationError(
                message=f"time_budget_ms must be > 0, got {self.time_budget_ms}",
                error_code="INVALID_TIME_BUDGET",
                module="runtime",
                context={"parameter": "time_budget_ms", "value": self.time_budget_ms}
            )
        
        # CRITICAL RT-002: cost_budget_usd must be non-negative
        if self.cost_budget_usd < 0.0:
            raise RangeViolationError(
                message=f"cost_budget_usd must be >= 0.0, got {self.cost_budget_usd}",
                error_code="INVALID_COST_BUDGET",
                module="runtime",
                context={"parameter": "cost_budget_usd", "value": self.cost_budget_usd}
            )
    
    def elapsed_ms(self) -> int:
        """Get elapsed time in milliseconds."""
        return (time.time_ns() - self.start_time_ns) // 1_000_000
    
    def remaining_time_ms(self) -> int:
        """Get remaining time budget."""
        return max(0, self.time_budget_ms - self.elapsed_ms())
    
    def remaining_cost_usd(self) -> float:
        """Get remaining cost budget."""
        return max(0.0, self.cost_budget_usd - self.current_cost_usd)
    
    def is_time_exhausted(self) -> bool:
        """Check if time budget is exhausted."""
        return self.elapsed_ms() >= self.time_budget_ms
    
    def is_cost_exhausted(self) -> bool:
        """Check if cost budget is exhausted."""
        return self.current_cost_usd >= self.cost_budget_usd
    
    def add_cost(self, cost: float) -> None:
        """Add cost to current consumption."""
        self.current_cost_usd += cost
    
    def set_signal(self, key: str, value: Any) -> None:
        """Set a runtime signal."""
        self.signals[key] = value
    
    def get_signal(self, key: str, default: Any = None) -> Any:
        """Get a runtime signal."""
        return self.signals.get(key, default)
    
    def add_flag(self, flag: str) -> None:
        """Add a runtime flag."""
        self.flags.add(flag)
    
    def has_flag(self, flag: str) -> bool:
        """Check if flag is set."""
        return flag in self.flags
    
    def remove_flag(self, flag: str) -> None:
        """Remove a runtime flag."""
        self.flags.discard(flag)
    
    def record_node(self, node_id: str) -> None:
        """Record that a node was executed."""
        self.nodes_executed.append(node_id)
        self.current_node = node_id
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize context to dictionary."""
        return {
            "request_id": self.request_id,
            "mode": self.mode.value,
            "time_budget_ms": self.time_budget_ms,
            "cost_budget_usd": self.cost_budget_usd,
            "confidence_floor": self.confidence_floor,
            "risk_tolerance": self.risk_tolerance,
            "elapsed_ms": self.elapsed_ms(),
            "current_cost_usd": self.current_cost_usd,
            "signals": self.signals,
            "flags": list(self.flags),
            "nodes_executed": self.nodes_executed,
        }


def create_context(
    mode: str = "conservative",
    time_budget_ms: int = 30000,
    cost_budget_usd: float = 1.0,
    confidence_floor: float = 0.7,
    risk_tolerance: float = 0.3,
    **kwargs
) -> RuntimeContext:
    """Factory function to create a RuntimeContext."""
    mode_enum = ExecutionMode(mode) if isinstance(mode, str) else mode
    return RuntimeContext(
        mode=mode_enum,
        time_budget_ms=time_budget_ms,
        cost_budget_usd=cost_budget_usd,
        confidence_floor=confidence_floor,
        risk_tolerance=risk_tolerance,
        metadata=kwargs
    )
