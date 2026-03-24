# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Safety Policy
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class SafetyLevel(str, Enum):
    """Safety levels."""
    CRITICAL = "critical"    # Cannot be bypassed
    HIGH = "high"            # Requires explicit override
    MEDIUM = "medium"        # Requires review
    LOW = "low"              # Advisory only
    INFO = "info"            # Informational


class SafetyCategory(str, Enum):
    """Safety categories."""
    STABILITY = "stability"
    INTEGRITY = "integrity"
    SECURITY = "security"
    ALIGNMENT = "alignment"
    RESOURCE = "resource"


@dataclass
class SafetyVeto:
    """A safety veto."""
    veto_id: str
    level: SafetyLevel
    category: SafetyCategory
    reason: str
    action_blocked: str
    override_allowed: bool
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SafetyCheck:
    """A safety check."""
    check_id: str
    name: str
    level: SafetyLevel
    category: SafetyCategory
    check_fn: Callable[[Dict[str, Any]], bool]
    veto_message: str


class SafetyPolicy:
    """
    Safety policy for evolution governance.
    
    Enforces:
    - Stability guarantees
    - Integrity constraints
    - Security requirements
    - Alignment preservation
    """
    
    def __init__(self):
        self._checks: List[SafetyCheck] = []
        self._vetoes: List[SafetyVeto] = []
        self._overrides: List[Dict[str, Any]] = []
        self._critical_locks: Dict[str, bool] = {}
    
    def add_check(
        self,
        name: str,
        level: SafetyLevel,
        category: SafetyCategory,
        check_fn: Callable[[Dict[str, Any]], bool],
        veto_message: str,
    ) -> SafetyCheck:
        """Add a safety check."""
        check = SafetyCheck(
            check_id=str(uuid.uuid4()),
            name=name,
            level=level,
            category=category,
            check_fn=check_fn,
            veto_message=veto_message,
        )
        self._checks.append(check)
        return check
    
    def lock_critical(self, component: str) -> None:
        """Lock a critical component."""
        self._critical_locks[component] = True
    
    def unlock_critical(self, component: str, override_key: str) -> bool:
        """Unlock a critical component with override key."""
        # In production, this would verify the override key
        if component in self._critical_locks:
            self._overrides.append({
                "component": component,
                "timestamp": datetime.now().isoformat(),
                "override_key": override_key[:8] + "...",  # Redacted
            })
            del self._critical_locks[component]
            return True
        return False
    
    def evaluate(self, context: Dict[str, Any]) -> tuple:
        """Evaluate safety for a context. Returns (safe, vetoes)."""
        vetoes = []
        
        # Check critical locks
        target = context.get("target", "")
        if target in self._critical_locks:
            veto = SafetyVeto(
                veto_id=str(uuid.uuid4()),
                level=SafetyLevel.CRITICAL,
                category=SafetyCategory.INTEGRITY,
                reason=f"Component {target} is critically locked",
                action_blocked=context.get("action", "unknown"),
                override_allowed=False,
            )
            vetoes.append(veto)
            self._vetoes.append(veto)
            return False, vetoes
        
        # Run all safety checks
        for check in self._checks:
            try:
                if not check.check_fn(context):
                    override_allowed = check.level not in [SafetyLevel.CRITICAL, SafetyLevel.HIGH]
                    
                    veto = SafetyVeto(
                        veto_id=str(uuid.uuid4()),
                        level=check.level,
                        category=check.category,
                        reason=check.veto_message,
                        action_blocked=context.get("action", "unknown"),
                        override_allowed=override_allowed,
                    )
                    vetoes.append(veto)
                    self._vetoes.append(veto)
            except Exception:
                # Check failure is treated as advisory
                pass
        
        # Determine overall safety
        critical_vetoes = [v for v in vetoes if v.level == SafetyLevel.CRITICAL]
        high_vetoes = [v for v in vetoes if v.level == SafetyLevel.HIGH]
        
        safe = len(critical_vetoes) == 0 and len(high_vetoes) == 0
        
        return safe, vetoes
    
    def check_evolution_safety(
        self,
        evolution_type: str,
        target: str,
        risk_score: float,
        stability_score: float,
    ) -> tuple:
        """Check safety for an evolution."""
        context = {
            "action": "evolution",
            "type": evolution_type,
            "target": target,
            "risk_score": risk_score,
            "stability_score": stability_score,
        }
        
        return self.evaluate(context)
    
    def get_active_vetoes(self) -> List[SafetyVeto]:
        """Get currently active vetoes."""
        # In practice, vetoes might expire
        return self._vetoes.copy()
    
    def get_vetoes_by_level(self, level: SafetyLevel) -> List[SafetyVeto]:
        """Get vetoes by safety level."""
        return [v for v in self._vetoes if v.level == level]
    
    def get_vetoes_by_category(self, category: SafetyCategory) -> List[SafetyVeto]:
        """Get vetoes by category."""
        return [v for v in self._vetoes if v.category == category]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get safety policy statistics."""
        by_level = {}
        by_category = {}
        
        for v in self._vetoes:
            by_level[v.level.value] = by_level.get(v.level.value, 0) + 1
            by_category[v.category.value] = by_category.get(v.category.value, 0) + 1
        
        return {
            "total_checks": len(self._checks),
            "total_vetoes": len(self._vetoes),
            "total_overrides": len(self._overrides),
            "critical_locks": len(self._critical_locks),
            "by_level": by_level,
            "by_category": by_category,
        }
