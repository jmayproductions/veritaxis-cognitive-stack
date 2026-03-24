"""
Agent Role & Boundary Framework (ARBF)
Disagreement Protocol

Structured protocol for agent disagreements, conflicts, and deadlocks.

Disagreement is a first-class system behavior, not a failure.
This module defines how agents express, track, and resolve disagreements.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Set
from datetime import datetime, timedelta


class DisagreementState(Enum):
    """States of disagreement between agents."""
    MINOR_CONFLICT = "minor_conflict"  # Low-stakes disagreement
    MAJOR_CONFLICT = "major_conflict"  # High-stakes disagreement
    DEADLOCK = "deadlock"  # Cannot proceed without external resolution


class DisagreementCategory(Enum):
    """Categories of disagreement."""
    FACTUAL = "factual"  # Disagreement about facts
    PROCEDURAL = "procedural"  # Disagreement about process
    INTERPRETIVE = "interpretive"  # Disagreement about meaning
    PRIORITY = "priority"  # Disagreement about importance
    AUTHORITY = "authority"  # Disagreement about jurisdiction
    QUALITY = "quality"  # Disagreement about output quality


@dataclass(frozen=True)
class DisagreementPosition:
    """A single agent's position in a disagreement."""
    agent_id: str
    position: str  # The agent's stance
    rationale: str  # Why the agent holds this position
    confidence: float  # 0.0 to 1.0
    evidence: List[str]  # Supporting evidence
    proposed_resolution: Optional[str] = None
    
    def __post_init__(self):
        """Validate position."""
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Confidence must be between 0.0 and 1.0")
        if not self.rationale:
            raise ValueError("Rationale is required")


@dataclass
class Disagreement:
    """
    A disagreement between agents.
    
    Structured format for expressing and tracking disagreements.
    """
    disagreement_id: str
    category: DisagreementCategory
    state: DisagreementState
    subject: str  # What the disagreement is about
    positions: List[DisagreementPosition]
    context: Dict[str, Any]
    created_at: datetime
    turn_count: int = 0
    max_turns: int = 3  # Escalate after this many turns
    resolution: Optional[str] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None  # Agent ID or "HUMAN"
    
    def add_position(self, position: DisagreementPosition) -> None:
        """Add an agent's position."""
        # Check if agent already has a position
        for i, existing in enumerate(self.positions):
            if existing.agent_id == position.agent_id:
                # Update existing position
                self.positions[i] = position
                return
        
        # Add new position
        self.positions.append(position)
        self.turn_count += 1
    
    def get_position(self, agent_id: str) -> Optional[DisagreementPosition]:
        """Get an agent's position."""
        for position in self.positions:
            if position.agent_id == agent_id:
                return position
        return None
    
    @property
    def is_resolved(self) -> bool:
        """Check if disagreement is resolved."""
        return self.resolution is not None
    
    @property
    def requires_escalation(self) -> bool:
        """Check if escalation is required."""
        if self.is_resolved:
            return False
        if self.state == DisagreementState.DEADLOCK:
            return True
        if self.turn_count >= self.max_turns:
            return True
        return False
    
    @property
    def participating_agents(self) -> Set[str]:
        """Get set of participating agent IDs."""
        return {p.agent_id for p in self.positions}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "disagreement_id": self.disagreement_id,
            "category": self.category.value,
            "state": self.state.value,
            "subject": self.subject,
            "positions": [
                {
                    "agent_id": p.agent_id,
                    "position": p.position,
                    "rationale": p.rationale,
                    "confidence": p.confidence,
                    "evidence": p.evidence,
                    "proposed_resolution": p.proposed_resolution,
                }
                for p in self.positions
            ],
            "turn_count": self.turn_count,
            "max_turns": self.max_turns,
            "resolution": self.resolution,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "resolved_by": self.resolved_by,
            "created_at": self.created_at.isoformat(),
        }


class DisagreementProtocol:
    """
    Protocol for managing agent disagreements.
    
    Enforces rules about how agents may disagree and provides
    structured resolution pathways.
    """
    
    def __init__(self):
        self._disagreements: Dict[str, Disagreement] = {}
        self._counter = 0
    
    def register_disagreement(
        self,
        category: DisagreementCategory,
        subject: str,
        initial_position: DisagreementPosition,
        context: Dict[str, Any],
        max_turns: int = 3,
    ) -> Disagreement:
        """
        Register a new disagreement.
        
        Args:
            category: Category of disagreement
            subject: What the disagreement is about
            initial_position: First agent's position
            context: Additional context
            max_turns: Maximum turns before escalation
            
        Returns:
            Disagreement object
        """
        self._counter += 1
        disagreement_id = f"DISAGREE_{self._counter:06d}"
        
        # Determine initial state based on confidence
        if initial_position.confidence < 0.5:
            state = DisagreementState.MAJOR_CONFLICT
        else:
            state = DisagreementState.MINOR_CONFLICT
        
        disagreement = Disagreement(
            disagreement_id=disagreement_id,
            category=category,
            state=state,
            subject=subject,
            positions=[initial_position],
            context=context,
            created_at=datetime.now(),
            max_turns=max_turns,
        )
        
        self._disagreements[disagreement_id] = disagreement
        return disagreement
    
    def add_position(
        self,
        disagreement_id: str,
        position: DisagreementPosition
    ) -> Disagreement:
        """
        Add a position to an existing disagreement.
        
        Args:
            disagreement_id: ID of disagreement
            position: Agent's position
            
        Returns:
            Updated disagreement
            
        Raises:
            ValueError: If disagreement not found or already resolved
        """
        disagreement = self._disagreements.get(disagreement_id)
        if not disagreement:
            raise ValueError(f"Disagreement {disagreement_id} not found")
        
        if disagreement.is_resolved:
            raise ValueError(f"Disagreement {disagreement_id} already resolved")
        
        disagreement.add_position(position)
        
        # Update state based on positions
        self._update_state(disagreement)
        
        return disagreement
    
    def _update_state(self, disagreement: Disagreement) -> None:
        """Update disagreement state based on positions."""
        if len(disagreement.positions) < 2:
            return
        
        # Check for deadlock indicators
        positions_set = {p.position for p in disagreement.positions}
        
        # If all positions are different, likely deadlock
        if len(positions_set) == len(disagreement.positions):
            if disagreement.turn_count >= 2:
                disagreement.state = DisagreementState.DEADLOCK
        
        # Check confidence levels
        avg_confidence = sum(p.confidence for p in disagreement.positions) / len(disagreement.positions)
        
        if avg_confidence < 0.5:
            disagreement.state = DisagreementState.MAJOR_CONFLICT
        elif disagreement.state != DisagreementState.DEADLOCK:
            disagreement.state = DisagreementState.MINOR_CONFLICT
    
    def resolve(
        self,
        disagreement_id: str,
        resolution: str,
        resolved_by: str
    ) -> Disagreement:
        """
        Resolve a disagreement.
        
        Args:
            disagreement_id: ID of disagreement
            resolution: Resolution description
            resolved_by: Agent ID or "HUMAN"
            
        Returns:
            Resolved disagreement
        """
        disagreement = self._disagreements.get(disagreement_id)
        if not disagreement:
            raise ValueError(f"Disagreement {disagreement_id} not found")
        
        disagreement.resolution = resolution
        disagreement.resolved_at = datetime.now()
        disagreement.resolved_by = resolved_by
        
        return disagreement
    
    def get_disagreement(self, disagreement_id: str) -> Optional[Disagreement]:
        """Get a disagreement by ID."""
        return self._disagreements.get(disagreement_id)
    
    def get_active_disagreements(self) -> List[Disagreement]:
        """Get all unresolved disagreements."""
        return [d for d in self._disagreements.values() if not d.is_resolved]
    
    def get_disagreements_requiring_escalation(self) -> List[Disagreement]:
        """Get disagreements that require escalation."""
        return [d for d in self._disagreements.values() if d.requires_escalation]
    
    def get_agent_disagreements(self, agent_id: str) -> List[Disagreement]:
        """Get all disagreements involving an agent."""
        return [
            d for d in self._disagreements.values()
            if agent_id in d.participating_agents
        ]
    
    def validate_position(
        self,
        agent_id: str,
        position: DisagreementPosition
    ) -> tuple[bool, List[str]]:
        """
        Validate that a position follows protocol rules.
        
        Returns:
            (is_valid, list_of_violations)
        """
        violations = []
        
        # Check agent matches
        if position.agent_id != agent_id:
            violations.append("Position agent_id must match submitting agent")
        
        # Check rationale is substantive
        if len(position.rationale.split()) < 5:
            violations.append("Rationale must be at least 5 words")
        
        # Check evidence is provided
        if not position.evidence:
            violations.append("At least one piece of evidence is required")
        
        # Check confidence is reasonable
        if position.confidence == 1.0:
            violations.append("Confidence of 1.0 not allowed - uncertainty must be acknowledged")
        
        return len(violations) == 0, violations
    
    def generate_disagreement_report(
        self,
        disagreement_id: Optional[str] = None
    ) -> str:
        """Generate report of disagreements."""
        if disagreement_id:
            disagreements = [self._disagreements.get(disagreement_id)]
            if not disagreements[0]:
                return f"Disagreement {disagreement_id} not found"
        else:
            disagreements = list(self._disagreements.values())
        
        if not disagreements:
            return "No disagreements recorded"
        
        lines = [
            "DISAGREEMENT REPORT",
            "=" * 80,
            f"Total Disagreements: {len(disagreements)}",
            f"Active: {sum(1 for d in disagreements if not d.is_resolved)}",
            f"Resolved: {sum(1 for d in disagreements if d.is_resolved)}",
            "",
        ]
        
        for d in disagreements:
            status = "RESOLVED" if d.is_resolved else d.state.value.upper()
            lines.extend([
                f"[{status}] {d.disagreement_id}",
                f"Subject: {d.subject}",
                f"Category: {d.category.value}",
                f"Turns: {d.turn_count}/{d.max_turns}",
                f"Agents: {', '.join(sorted(d.participating_agents))}",
                "",
                "Positions:",
            ])
            
            for pos in d.positions:
                lines.extend([
                    f"  {pos.agent_id}:",
                    f"    Position: {pos.position}",
                    f"    Confidence: {pos.confidence:.2f}",
                    f"    Rationale: {pos.rationale}",
                    f"    Evidence: {', '.join(pos.evidence)}",
                ])
                if pos.proposed_resolution:
                    lines.append(f"    Proposed: {pos.proposed_resolution}")
                lines.append("")
            
            if d.is_resolved:
                lines.extend([
                    f"Resolution: {d.resolution}",
                    f"Resolved by: {d.resolved_by}",
                    f"Resolved at: {d.resolved_at.isoformat()}",
                ])
            elif d.requires_escalation:
                lines.append("⚠️  REQUIRES ESCALATION")
            
            lines.append("")
            lines.append("-" * 80)
            lines.append("")
        
        return "\n".join(lines)


class DisagreementRules:
    """
    Rules for what agents MAY and MAY NOT do during disagreement.
    
    These rules are enforced by the boundary system.
    """
    
    # ALLOWED during disagreement
    ALLOWED_ACTIONS = {
        "state_position",  # Express your position
        "provide_evidence",  # Provide supporting evidence
        "ask_clarification",  # Ask for clarification
        "propose_resolution",  # Suggest a resolution
        "escalate",  # Escalate to supervisor
        "acknowledge_uncertainty",  # Admit you don't know
    }
    
    # FORBIDDEN during disagreement
    FORBIDDEN_ACTIONS = {
        "proceed_autonomously",  # Cannot proceed without resolution
        "override_other_agent",  # Cannot override another agent
        "claim_certainty",  # Cannot claim 100% confidence
        "ignore_disagreement",  # Must acknowledge disagreement
        "personal_attack",  # No ad hominem
        "authority_claim",  # Cannot claim superior authority
        "repeat_position",  # Cannot simply restate without new evidence
    }
    
    @staticmethod
    def is_action_allowed(action: str) -> bool:
        """Check if action is allowed during disagreement."""
        return action in DisagreementRules.ALLOWED_ACTIONS
    
    @staticmethod
    def is_action_forbidden(action: str) -> bool:
        """Check if action is forbidden during disagreement."""
        return action in DisagreementRules.FORBIDDEN_ACTIONS
    
    @staticmethod
    def get_allowed_actions() -> Set[str]:
        """Get set of allowed actions."""
        return DisagreementRules.ALLOWED_ACTIONS.copy()
    
    @staticmethod
    def get_forbidden_actions() -> Set[str]:
        """Get set of forbidden actions."""
        return DisagreementRules.FORBIDDEN_ACTIONS.copy()


@dataclass
class ResolutionPathway:
    """A pathway to resolve a disagreement."""
    pathway_id: str
    name: str
    description: str
    conditions: List[str]  # When this pathway applies
    steps: List[str]  # Steps to resolution
    authority_required: str  # "AGENTS", "SUPERVISOR", "HUMAN"
    estimated_time: timedelta
    
    def is_applicable(self, disagreement: Disagreement) -> bool:
        """Check if this pathway applies to the disagreement."""
        # Simple check - can be enhanced with more sophisticated logic
        if disagreement.state == DisagreementState.DEADLOCK:
            return self.authority_required in {"SUPERVISOR", "HUMAN"}
        return True


class ResolutionPathwayRegistry:
    """Registry of resolution pathways."""
    
    def __init__(self):
        self._pathways: Dict[str, ResolutionPathway] = {}
        self._register_default_pathways()
    
    def _register_default_pathways(self) -> None:
        """Register default resolution pathways."""
        # Evidence-based resolution
        self.register(ResolutionPathway(
            pathway_id="EVIDENCE_BASED",
            name="Evidence-Based Resolution",
            description="Resolve by examining evidence and facts",
            conditions=[
                "Disagreement is factual",
                "Evidence is available",
                "Agents can evaluate evidence",
            ],
            steps=[
                "Collect all evidence from both sides",
                "Evaluate evidence quality and relevance",
                "Identify areas of agreement",
                "Determine which position is better supported",
                "Propose resolution based on evidence",
            ],
            authority_required="AGENTS",
            estimated_time=timedelta(minutes=5),
        ))
        
        # Supervisor arbitration
        self.register(ResolutionPathway(
            pathway_id="SUPERVISOR_ARBITRATION",
            name="Supervisor Arbitration",
            description="Escalate to supervisor agent for decision",
            conditions=[
                "Agents cannot reach consensus",
                "Turn limit reached",
                "High-stakes decision",
            ],
            steps=[
                "Package disagreement with all positions",
                "Escalate to supervisor agent",
                "Supervisor reviews positions and evidence",
                "Supervisor makes binding decision",
                "Communicate decision to all agents",
            ],
            authority_required="SUPERVISOR",
            estimated_time=timedelta(minutes=10),
        ))
        
        # Human resolution
        self.register(ResolutionPathway(
            pathway_id="HUMAN_RESOLUTION",
            name="Human Resolution",
            description="Escalate to human operator for resolution",
            conditions=[
                "Deadlock reached",
                "Critical system decision",
                "No automated resolution possible",
            ],
            steps=[
                "Format disagreement for human review",
                "Present all positions and evidence",
                "Wait for human decision",
                "Apply human decision",
                "Log resolution for future reference",
            ],
            authority_required="HUMAN",
            estimated_time=timedelta(hours=1),
        ))
        
        # Compromise resolution
        self.register(ResolutionPathway(
            pathway_id="COMPROMISE",
            name="Compromise Resolution",
            description="Find middle ground between positions",
            conditions=[
                "Positions are not mutually exclusive",
                "Both positions have merit",
                "Risk of compromise is acceptable",
            ],
            steps=[
                "Identify common ground between positions",
                "Determine acceptable middle position",
                "Verify compromise meets minimum requirements",
                "Get agent acknowledgment of compromise",
                "Implement compromise solution",
            ],
            authority_required="AGENTS",
            estimated_time=timedelta(minutes=5),
        ))
    
    def register(self, pathway: ResolutionPathway) -> None:
        """Register a resolution pathway."""
        self._pathways[pathway.pathway_id] = pathway
    
    def get(self, pathway_id: str) -> Optional[ResolutionPathway]:
        """Get a resolution pathway."""
        return self._pathways.get(pathway_id)
    
    def find_applicable_pathways(
        self,
        disagreement: Disagreement
    ) -> List[ResolutionPathway]:
        """Find applicable pathways for a disagreement."""
        return [
            pathway for pathway in self._pathways.values()
            if pathway.is_applicable(disagreement)
        ]
    
    def recommend_pathway(
        self,
        disagreement: Disagreement
    ) -> Optional[ResolutionPathway]:
        """Recommend best pathway for disagreement."""
        applicable = self.find_applicable_pathways(disagreement)
        
        if not applicable:
            return None
        
        # Prefer pathways that don't require escalation
        agent_pathways = [p for p in applicable if p.authority_required == "AGENTS"]
        if agent_pathways:
            # Return fastest agent-level pathway
            return min(agent_pathways, key=lambda p: p.estimated_time)
        
        # Otherwise return fastest applicable pathway
        return min(applicable, key=lambda p: p.estimated_time)


if __name__ == "__main__":
    # Example usage
    protocol = DisagreementProtocol()
    
    # Register a disagreement
    position1 = DisagreementPosition(
        agent_id="agent_001",
        position="Should use approach A",
        rationale="Approach A is more efficient and has better error handling",
        confidence=0.75,
        evidence=["benchmark_results.csv", "error_analysis.md"],
        proposed_resolution="Implement approach A with monitoring",
    )
    
    disagreement = protocol.register_disagreement(
        category=DisagreementCategory.PROCEDURAL,
        subject="Choice of implementation approach",
        initial_position=position1,
        context={"module": "data_processor", "priority": "high"},
    )
    
    print(f"Created disagreement: {disagreement.disagreement_id}")
    print(f"State: {disagreement.state.value}")
    
    # Add opposing position
    position2 = DisagreementPosition(
        agent_id="agent_002",
        position="Should use approach B",
        rationale="Approach B is more maintainable and aligns with existing patterns",
        confidence=0.70,
        evidence=["maintainability_report.md", "architecture_guidelines.md"],
        proposed_resolution="Implement approach B with documentation",
    )
    
    protocol.add_position(disagreement.disagreement_id, position2)
    
    print("\n" + protocol.generate_disagreement_report(disagreement.disagreement_id))
    
    # Test resolution pathways
    registry = ResolutionPathwayRegistry()
    recommended = registry.recommend_pathway(disagreement)
    if recommended:
        print(f"\nRecommended pathway: {recommended.name}")
        print(f"Estimated time: {recommended.estimated_time}")
