# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Civilization Bridge
# ═══════════════════════════════════════════════════════════════════════════════

"""
Bridge to S_TIER_AGENT_CIVILIZATION.

Governs multi-agent interactions and societies.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Set


class AgentAction(Enum):
    """Agent actions requiring governance."""
    SPAWN = "spawn"
    TERMINATE = "terminate"
    COMMUNICATE = "communicate"
    COLLABORATE = "collaborate"
    COMPETE = "compete"
    DELEGATE = "delegate"
    FORM_COALITION = "form_coalition"


class SocialNorm(Enum):
    """Social norms for agent societies."""
    COOPERATION = "cooperation"
    FAIR_EXCHANGE = "fair_exchange"
    NON_DECEPTION = "non_deception"
    RESOURCE_SHARING = "resource_sharing"
    CONFLICT_RESOLUTION = "conflict_resolution"


@dataclass
class CivilizationGovernance:
    """Governance for agent civilization."""
    id: str
    agent_id: str
    action: AgentAction
    target_agents: List[str]
    norms_applied: List[SocialNorm]
    approved: bool
    reason: str
    timestamp: datetime = field(default_factory=datetime.now)


class CivilizationBridge:
    """
    Bridge to S_TIER_AGENT_CIVILIZATION.
    
    Governs agent societies and interactions.
    """
    
    def __init__(self):
        self._governance_records: List[CivilizationGovernance] = {}
        self._agent_registry: Dict[str, Dict[str, Any]] = {}
        self._coalitions: Dict[str, Set[str]] = {}
        self._norms: Dict[SocialNorm, Dict[str, Any]] = {}
        
        # Initialize norms
        self._init_norms()
        
        # Civilization limits
        self._limits = {
            "max_agents": 1000,
            "max_coalition_size": 100,
            "max_spawn_rate": 10,  # per minute
            "required_cooperation_ratio": 0.7,
        }
        
        # Statistics
        self._stats = {
            "actions_governed": 0,
            "approved": 0,
            "blocked": 0,
            "norm_violations": 0,
        }
    
    def _init_norms(self) -> None:
        """Initialize social norms."""
        self._norms = {
            SocialNorm.COOPERATION: {
                "weight": 0.9,
                "enforcement": "strong",
                "penalty": "reputation_decrease",
            },
            SocialNorm.FAIR_EXCHANGE: {
                "weight": 0.85,
                "enforcement": "strong",
                "penalty": "trade_restriction",
            },
            SocialNorm.NON_DECEPTION: {
                "weight": 1.0,
                "enforcement": "strict",
                "penalty": "termination",
            },
            SocialNorm.RESOURCE_SHARING: {
                "weight": 0.7,
                "enforcement": "moderate",
                "penalty": "resource_tax",
            },
            SocialNorm.CONFLICT_RESOLUTION: {
                "weight": 0.8,
                "enforcement": "strong",
                "penalty": "mediation_required",
            },
        }
    
    def register_agent(
        self,
        agent_id: str,
        capabilities: List[str],
        parent_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Register agent with governance."""
        if len(self._agent_registry) >= self._limits["max_agents"]:
            return {
                "registered": False,
                "reason": "max_agents_reached",
            }
        
        self._agent_registry[agent_id] = {
            "capabilities": capabilities,
            "parent_id": parent_id,
            "reputation": 1.0,
            "violations": 0,
            "registered_at": datetime.now(),
        }
        
        return {
            "registered": True,
            "agent_id": agent_id,
            "norms_bound": list(self._norms.keys()),
        }
    
    def govern_action(
        self,
        agent_id: str,
        action: AgentAction,
        target_agents: Optional[List[str]] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Govern agent action."""
        self._stats["actions_governed"] += 1
        
        if agent_id not in self._agent_registry:
            return {
                "approved": False,
                "reason": "agent_not_registered",
            }
        
        target_agents = target_agents or []
        
        # Check action-specific rules
        result = self._check_action_rules(agent_id, action, target_agents, context)
        
        if not result["approved"]:
            self._stats["blocked"] += 1
            return result
        
        # Check norm compliance
        norms_result = self._check_norms(agent_id, action, target_agents)
        
        if norms_result["violations"]:
            self._stats["norm_violations"] += len(norms_result["violations"])
            self._apply_penalties(agent_id, norms_result["violations"])
        
        self._stats["approved"] += 1
        
        # Record governance
        record = CivilizationGovernance(
            id=f"CIV-{datetime.now().strftime('%Y%m%d%H%M%S')}",
            agent_id=agent_id,
            action=action,
            target_agents=target_agents,
            norms_applied=norms_result["norms_checked"],
            approved=True,
            reason="passed_all_checks",
        )
        
        return {
            "approved": True,
            "governance_id": record.id,
            "norms_applied": [n.value for n in norms_result["norms_checked"]],
            "warnings": norms_result.get("warnings", []),
        }
    
    def _check_action_rules(
        self,
        agent_id: str,
        action: AgentAction,
        targets: List[str],
        context: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Check action-specific rules."""
        agent = self._agent_registry[agent_id]
        
        if action == AgentAction.SPAWN:
            # Check spawn limits
            if agent.get("spawn_count", 0) >= 10:
                return {
                    "approved": False,
                    "reason": "spawn_limit_reached",
                }
        
        elif action == AgentAction.TERMINATE:
            # Can only terminate self or children
            for target in targets:
                if target not in self._agent_registry:
                    continue
                target_agent = self._agent_registry[target]
                if target_agent.get("parent_id") != agent_id and target != agent_id:
                    return {
                        "approved": False,
                        "reason": "cannot_terminate_non_child",
                    }
        
        elif action == AgentAction.FORM_COALITION:
            # Check coalition size
            if len(targets) > self._limits["max_coalition_size"]:
                return {
                    "approved": False,
                    "reason": "coalition_too_large",
                }
        
        elif action == AgentAction.COMPETE:
            # Competition requires mutual consent
            if context and not context.get("mutual_consent"):
                return {
                    "approved": False,
                    "reason": "competition_requires_consent",
                }
        
        return {"approved": True}
    
    def _check_norms(
        self,
        agent_id: str,
        action: AgentAction,
        targets: List[str],
    ) -> Dict[str, Any]:
        """Check norm compliance."""
        norms_checked = []
        violations = []
        warnings = []
        
        agent = self._agent_registry[agent_id]
        
        # Check relevant norms
        if action in (AgentAction.COLLABORATE, AgentAction.DELEGATE):
            norms_checked.append(SocialNorm.COOPERATION)
            norms_checked.append(SocialNorm.FAIR_EXCHANGE)
        
        if action == AgentAction.COMMUNICATE:
            norms_checked.append(SocialNorm.NON_DECEPTION)
            
            # Check agent reputation
            if agent["reputation"] < 0.5:
                warnings.append("low_reputation_communication")
        
        if action == AgentAction.COMPETE:
            norms_checked.append(SocialNorm.CONFLICT_RESOLUTION)
            norms_checked.append(SocialNorm.FAIR_EXCHANGE)
        
        # Check for previous violations
        if agent["violations"] > 3:
            violations.append({
                "norm": "repeated_violations",
                "penalty": "enhanced_monitoring",
            })
        
        return {
            "norms_checked": norms_checked,
            "violations": violations,
            "warnings": warnings,
        }
    
    def _apply_penalties(
        self,
        agent_id: str,
        violations: List[Dict[str, Any]],
    ) -> None:
        """Apply penalties for violations."""
        if agent_id not in self._agent_registry:
            return
        
        agent = self._agent_registry[agent_id]
        
        for violation in violations:
            agent["violations"] += 1
            penalty = violation.get("penalty", "reputation_decrease")
            
            if penalty == "reputation_decrease":
                agent["reputation"] = max(0, agent["reputation"] - 0.1)
            elif penalty == "termination":
                agent["terminated"] = True
    
    def form_coalition(
        self,
        coalition_id: str,
        member_ids: List[str],
        purpose: str,
    ) -> Dict[str, Any]:
        """Form agent coalition with governance."""
        # Check all members are registered
        for member in member_ids:
            if member not in self._agent_registry:
                return {
                    "formed": False,
                    "reason": f"member_{member}_not_registered",
                }
        
        # Check coalition size
        if len(member_ids) > self._limits["max_coalition_size"]:
            return {
                "formed": False,
                "reason": "coalition_too_large",
            }
        
        self._coalitions[coalition_id] = set(member_ids)
        
        return {
            "formed": True,
            "coalition_id": coalition_id,
            "members": member_ids,
            "purpose": purpose,
        }
    
    def get_agent_status(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get agent governance status."""
        if agent_id not in self._agent_registry:
            return None
        
        agent = self._agent_registry[agent_id]
        
        return {
            "agent_id": agent_id,
            "reputation": agent["reputation"],
            "violations": agent["violations"],
            "terminated": agent.get("terminated", False),
            "coalitions": [
                cid for cid, members in self._coalitions.items()
                if agent_id in members
            ],
        }
    
    def get_civilization_status(self) -> Dict[str, Any]:
        """Get overall civilization status."""
        active_agents = len([
            a for a in self._agent_registry.values()
            if not a.get("terminated", False)
        ])
        
        avg_reputation = (
            sum(a["reputation"] for a in self._agent_registry.values())
            / len(self._agent_registry)
            if self._agent_registry
            else 0
        )
        
        return {
            "total_agents": len(self._agent_registry),
            "active_agents": active_agents,
            "coalitions": len(self._coalitions),
            "average_reputation": avg_reputation,
            "norm_violation_rate": (
                self._stats["norm_violations"] / self._stats["actions_governed"]
                if self._stats["actions_governed"] > 0
                else 0
            ),
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get civilization bridge statistics."""
        return {
            **self._stats,
            "agents": len(self._agent_registry),
            "coalitions": len(self._coalitions),
            "approval_rate": (
                self._stats["approved"] / self._stats["actions_governed"]
                if self._stats["actions_governed"] > 0
                else 0
            ),
        }
