# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Hybrid Governance Model
# ═══════════════════════════════════════════════════════════════════════════════

"""
Hybrid governance model.

Combines multiple governance approaches.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class GovernanceType(Enum):
    """Types of governance models."""
    CORPORATE = "corporate"
    PUBLIC_SECTOR = "public_sector"
    RESEARCH = "research"
    MILITARY = "military"
    OPEN_SYSTEM = "open_system"


@dataclass
class GovernanceBlend:
    """Governance blend configuration."""
    id: str
    name: str
    primary: GovernanceType
    secondary: List[GovernanceType]
    weights: Dict[str, float]
    domain_mappings: Dict[str, GovernanceType]


@dataclass
class DomainMapping:
    """Mapping of domain to governance type."""
    domain: str
    governance_type: GovernanceType
    priority: int
    conditions: List[str]


class HybridGovernance:
    """
    Hybrid governance model.
    
    Combines multiple governance approaches dynamically.
    """
    
    def __init__(self):
        self._blend: Optional[GovernanceBlend] = None
        self._domain_mappings: Dict[str, DomainMapping] = {}
        self._active_models: Dict[GovernanceType, Any] = {}
        self._decisions: List[Dict[str, Any]] = []
        
        # Initialize defaults
        self._init_defaults()
        
        # Statistics
        self._stats = {
            "decisions": 0,
            "by_model": {},
        }
    
    def _init_defaults(self) -> None:
        """Initialize default hybrid configuration."""
        # Default blend
        self._blend = GovernanceBlend(
            id="default_hybrid",
            name="Corporate-Research Hybrid",
            primary=GovernanceType.CORPORATE,
            secondary=[GovernanceType.RESEARCH, GovernanceType.OPEN_SYSTEM],
            weights={
                "corporate": 0.5,
                "research": 0.3,
                "open_system": 0.2,
            },
            domain_mappings={
                "ai_research": "research",
                "product": "corporate",
                "community": "open_system",
            },
        )
        
        # Default domain mappings
        default_mappings = [
            DomainMapping(
                domain="product_ai",
                governance_type=GovernanceType.CORPORATE,
                priority=1,
                conditions=["commercial", "customer_facing"],
            ),
            DomainMapping(
                domain="research_ai",
                governance_type=GovernanceType.RESEARCH,
                priority=1,
                conditions=["experimental", "academic"],
            ),
            DomainMapping(
                domain="open_source",
                governance_type=GovernanceType.OPEN_SYSTEM,
                priority=2,
                conditions=["public", "community"],
            ),
            DomainMapping(
                domain="government_contract",
                governance_type=GovernanceType.PUBLIC_SECTOR,
                priority=1,
                conditions=["government", "public_sector"],
            ),
            DomainMapping(
                domain="defense_ai",
                governance_type=GovernanceType.MILITARY,
                priority=0,  # Highest priority
                conditions=["defense", "military", "classified"],
            ),
        ]
        
        for mapping in default_mappings:
            self._domain_mappings[mapping.domain] = mapping
    
    def set_blend(self, blend: GovernanceBlend) -> None:
        """Set governance blend."""
        self._blend = blend
    
    def register_model(
        self,
        governance_type: GovernanceType,
        model: Any,
    ) -> None:
        """Register governance model."""
        self._active_models[governance_type] = model
    
    def add_domain_mapping(self, mapping: DomainMapping) -> None:
        """Add domain mapping."""
        self._domain_mappings[mapping.domain] = mapping
    
    def determine_governance(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Determine appropriate governance for action."""
        domain = context.get("domain")
        conditions = context.get("conditions", [])
        
        # Check domain mappings
        if domain and domain in self._domain_mappings:
            mapping = self._domain_mappings[domain]
            return {
                "governance_type": mapping.governance_type.value,
                "source": "domain_mapping",
                "domain": domain,
                "priority": mapping.priority,
            }
        
        # Check conditions against all mappings
        for mapping in sorted(self._domain_mappings.values(), key=lambda m: m.priority):
            if any(c in conditions for c in mapping.conditions):
                return {
                    "governance_type": mapping.governance_type.value,
                    "source": "condition_match",
                    "matched_conditions": [c for c in conditions if c in mapping.conditions],
                    "priority": mapping.priority,
                }
        
        # Fall back to primary
        if self._blend:
            return {
                "governance_type": self._blend.primary.value,
                "source": "primary_default",
                "blend": self._blend.name,
            }
        
        return {
            "governance_type": GovernanceType.CORPORATE.value,
            "source": "system_default",
        }
    
    def route_decision(
        self,
        decision_type: str,
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Route decision to appropriate governance model."""
        governance = self.determine_governance(decision_type, context)
        governance_type = GovernanceType(governance["governance_type"])
        
        self._stats["decisions"] += 1
        
        type_key = governance_type.value
        self._stats["by_model"][type_key] = self._stats["by_model"].get(type_key, 0) + 1
        
        result = {
            "decision_id": f"HYB-{self._stats['decisions']:06d}",
            "decision_type": decision_type,
            "routed_to": governance_type.value,
            "routing_reason": governance["source"],
            "timestamp": datetime.now().isoformat(),
        }
        
        # Check if model is registered
        if governance_type in self._active_models:
            result["model_available"] = True
        else:
            result["model_available"] = False
            result["warning"] = f"No model registered for {governance_type.value}"
        
        self._decisions.append(result)
        
        return result
    
    def apply_blended_decision(
        self,
        decision_type: str,
        proposal: Dict[str, Any],
        context: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Apply blended decision using multiple models."""
        if not self._blend:
            return {"error": "No blend configured"}
        
        results = {}
        weighted_approval = 0.0
        total_weight = 0.0
        
        # Get decision from each active model
        all_types = [self._blend.primary] + self._blend.secondary
        
        for gov_type in all_types:
            weight = self._blend.weights.get(gov_type.value, 0.1)
            total_weight += weight
            
            if gov_type in self._active_models:
                # Model is available - would call its decision method
                # For now, simulate
                results[gov_type.value] = {
                    "available": True,
                    "weight": weight,
                }
                # Assume approval for simulation
                weighted_approval += weight
            else:
                results[gov_type.value] = {
                    "available": False,
                    "weight": weight,
                }
        
        approval_score = weighted_approval / total_weight if total_weight else 0
        
        decision = {
            "decision_id": f"BLD-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "decision_type": decision_type,
            "blend": self._blend.name,
            "model_results": results,
            "approval_score": approval_score,
            "approved": approval_score >= 0.5,
            "timestamp": datetime.now().isoformat(),
        }
        
        self._decisions.append(decision)
        
        return decision
    
    def get_active_models(self) -> List[str]:
        """Get list of active models."""
        return [gt.value for gt in self._active_models.keys()]
    
    def get_blend_config(self) -> Optional[Dict[str, Any]]:
        """Get current blend configuration."""
        if not self._blend:
            return None
        
        return {
            "id": self._blend.id,
            "name": self._blend.name,
            "primary": self._blend.primary.value,
            "secondary": [s.value for s in self._blend.secondary],
            "weights": self._blend.weights,
        }
    
    def get_domain_mappings(self) -> Dict[str, Dict[str, Any]]:
        """Get all domain mappings."""
        return {
            domain: {
                "governance_type": mapping.governance_type.value,
                "priority": mapping.priority,
                "conditions": mapping.conditions,
            }
            for domain, mapping in self._domain_mappings.items()
        }
    
    def get_decisions(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent decisions."""
        return self._decisions[-limit:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get hybrid governance statistics."""
        return {
            **self._stats,
            "active_models": len(self._active_models),
            "domain_mappings": len(self._domain_mappings),
            "blend_configured": self._blend is not None,
        }
