# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AGENT_CIVILIZATION - Fallback Delegation
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class FallbackReason(str, Enum):
    """Reasons for fallback."""
    UNAVAILABLE = "unavailable"
    OVERLOADED = "overloaded"
    REJECTED = "rejected"
    TIMEOUT = "timeout"
    FAILURE = "failure"
    INSUFFICIENT_CAPABILITY = "insufficient_capability"


class FallbackStatus(str, Enum):
    """Status of fallback attempt."""
    PENDING = "pending"
    SUCCESS = "success"
    EXHAUSTED = "exhausted"
    ABORTED = "aborted"


@dataclass
class FallbackChain:
    """A chain of fallback targets."""
    chain_id: str
    name: str
    targets: List[str]
    conditions: Dict[str, Any] = field(default_factory=dict)
    max_attempts: int = 3
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FallbackResult:
    """Result of fallback delegation."""
    result_id: str
    chain_id: str
    original_target: str
    final_target: Optional[str]
    attempts: List[Dict[str, Any]]
    status: FallbackStatus
    reason: Optional[FallbackReason]
    started_at: datetime
    completed_at: datetime


class FallbackDelegation:
    """
    Handles fallback delegation when primary fails.
    
    Provides:
    - Fallback chains
    - Retry logic
    - Status tracking
    """
    
    def __init__(self, default_max_attempts: int = 3):
        self._chains: Dict[str, FallbackChain] = {}
        self._by_primary: Dict[str, str] = {}  # primary -> chain_id
        self._availability: Dict[str, bool] = {}
        self._load: Dict[str, float] = {}
        self._checkers: Dict[str, Callable] = {}
        self._results: List[FallbackResult] = []
        self._default_max_attempts = default_max_attempts
    
    def create_chain(
        self,
        name: str,
        targets: List[str],
        max_attempts: Optional[int] = None,
    ) -> FallbackChain:
        """Create a fallback chain."""
        chain = FallbackChain(
            chain_id=str(uuid.uuid4()),
            name=name,
            targets=targets,
            max_attempts=max_attempts or self._default_max_attempts,
        )
        
        self._chains[chain.chain_id] = chain
        
        if targets:
            self._by_primary[targets[0]] = chain.chain_id
        
        return chain
    
    def set_availability(self, agent_id: str, available: bool) -> None:
        """Set agent availability."""
        self._availability[agent_id] = available
    
    def set_load(self, agent_id: str, load: float) -> None:
        """Set agent load."""
        self._load[agent_id] = load
    
    def register_checker(
        self,
        name: str,
        checker: Callable[[str], bool],
    ) -> None:
        """Register availability checker."""
        self._checkers[name] = checker
    
    def is_available(self, agent_id: str) -> bool:
        """Check if agent is available."""
        if agent_id in self._availability:
            return self._availability[agent_id]
        
        # Run checkers
        for checker in self._checkers.values():
            try:
                if not checker(agent_id):
                    return False
            except Exception:
                pass
        
        return True
    
    def is_overloaded(
        self,
        agent_id: str,
        threshold: float = 0.9,
    ) -> bool:
        """Check if agent is overloaded."""
        return self._load.get(agent_id, 0) > threshold
    
    def delegate_with_fallback(
        self,
        primary_target: str,
        task: Dict[str, Any],
        executor: Callable[[str, Dict[str, Any]], bool],
    ) -> FallbackResult:
        """Delegate with automatic fallback."""
        started = datetime.now()
        attempts = []
        
        # Get chain
        chain_id = self._by_primary.get(primary_target)
        if chain_id:
            chain = self._chains.get(chain_id)
            targets = chain.targets if chain else [primary_target]
            max_attempts = chain.max_attempts if chain else self._default_max_attempts
        else:
            targets = [primary_target]
            max_attempts = self._default_max_attempts
            chain_id = "default"
        
        final_target = None
        status = FallbackStatus.EXHAUSTED
        reason = None
        
        for i, target in enumerate(targets):
            if i >= max_attempts:
                break
            
            attempt = {
                "target": target,
                "attempt_number": i + 1,
                "timestamp": datetime.now().isoformat(),
            }
            
            # Check availability
            if not self.is_available(target):
                attempt["result"] = "unavailable"
                attempt["reason"] = FallbackReason.UNAVAILABLE.value
                attempts.append(attempt)
                reason = FallbackReason.UNAVAILABLE
                continue
            
            # Check load
            if self.is_overloaded(target):
                attempt["result"] = "overloaded"
                attempt["reason"] = FallbackReason.OVERLOADED.value
                attempts.append(attempt)
                reason = FallbackReason.OVERLOADED
                continue
            
            # Try execution
            try:
                success = executor(target, task)
                if success:
                    attempt["result"] = "success"
                    attempts.append(attempt)
                    final_target = target
                    status = FallbackStatus.SUCCESS
                    reason = None
                    break
                else:
                    attempt["result"] = "rejected"
                    attempt["reason"] = FallbackReason.REJECTED.value
                    attempts.append(attempt)
                    reason = FallbackReason.REJECTED
            except Exception as e:
                attempt["result"] = "failure"
                attempt["reason"] = FallbackReason.FAILURE.value
                attempt["error"] = str(e)
                attempts.append(attempt)
                reason = FallbackReason.FAILURE
        
        result = FallbackResult(
            result_id=str(uuid.uuid4()),
            chain_id=chain_id,
            original_target=primary_target,
            final_target=final_target,
            attempts=attempts,
            status=status,
            reason=reason,
            started_at=started,
            completed_at=datetime.now(),
        )
        
        self._results.append(result)
        
        return result
    
    def get_chain_for_target(self, target: str) -> Optional[FallbackChain]:
        """Get fallback chain for a target."""
        chain_id = self._by_primary.get(target)
        return self._chains.get(chain_id) if chain_id else None
    
    def get_next_fallback(
        self,
        chain_id: str,
        current_target: str,
    ) -> Optional[str]:
        """Get next fallback target."""
        chain = self._chains.get(chain_id)
        if not chain:
            return None
        
        if current_target in chain.targets:
            idx = chain.targets.index(current_target)
            if idx + 1 < len(chain.targets):
                return chain.targets[idx + 1]
        
        return None
    
    def get_stats(self) -> Dict[str, Any]:
        """Get fallback statistics."""
        success = sum(1 for r in self._results if r.status == FallbackStatus.SUCCESS)
        exhausted = sum(1 for r in self._results if r.status == FallbackStatus.EXHAUSTED)
        
        return {
            "chains": len(self._chains),
            "total_attempts": len(self._results),
            "successful": success,
            "exhausted": exhausted,
            "success_rate": success / len(self._results) if self._results else 0,
        }
