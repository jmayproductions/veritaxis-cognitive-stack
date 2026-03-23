"""
Recovery Strategies
===================

Automatic recovery from classified failures.
"""

from dataclasses import dataclass
from typing import Callable, Dict, Any, Optional
from enum import Enum

from .taxonomy import TaxonomyEntry


class RecoveryStrategy(Enum):
    """Recovery strategy types."""
    RETRY = "retry"
    RETRY_WITH_BACKOFF = "retry_with_backoff"
    FAILOVER = "failover"
    GRACEFUL_DEGRADATION = "graceful_degradation"
    ABSTAIN = "abstain"
    BLOCK = "block"
    ESCALATE = "escalate"


@dataclass
class RecoveryAction:
    """An action to recover from failure."""
    strategy: RecoveryStrategy
    params: Dict[str, Any]


class RecoveryEngine:
    """Executes recovery strategies.
    
    Example:
        ```python
        engine = RecoveryEngine()
        
        # Register recovery handler
        def retry_handler(failure, context):
            return {"success": True, "retries": 1}
        
        engine.register_handler(RecoveryStrategy.RETRY, retry_handler)
        
        # Execute recovery
        result = engine.recover(taxonomy_entry, context)
        ```
    """
    
    def __init__(self):
        self.handlers: Dict[RecoveryStrategy, Callable] = {}
    
    def register_handler(self, strategy: RecoveryStrategy, handler: Callable):
        """Register recovery handler."""
        self.handlers[strategy] = handler
    
    def recover(self, entry: TaxonomyEntry, context: Any = None) -> Optional[Dict[str, Any]]:
        """Execute recovery for failure."""
        if not entry.recovery_strategies:
            return None
        
        # Try first strategy
        strategy_name = entry.recovery_strategies[0]
        try:
            strategy = RecoveryStrategy(strategy_name)
        except ValueError:
            return None
        
        handler = self.handlers.get(strategy)
        if handler:
            return handler(entry, context)
        
        return None


__all__ = ['RecoveryStrategy', 'RecoveryAction', 'RecoveryEngine']
