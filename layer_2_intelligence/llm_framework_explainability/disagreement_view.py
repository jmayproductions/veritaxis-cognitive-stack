"""
DisagreementView - When Agents Didn't Agree
============================================

Never hide disagreement. Never average silently.
Always explain resolution.
Disagreement builds trust when surfaced correctly.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class DisagreementAxis(Enum):
    """What agents disagreed about."""
    FACTUAL = "factual"           # Different facts
    INTERPRETATION = "interpretation"  # Same facts, different meaning
    CONFIDENCE = "confidence"     # Same conclusion, different certainty
    RELEVANCE = "relevance"       # What matters
    METHODOLOGY = "methodology"   # How to approach
    TEMPORAL = "temporal"         # When something is true


class ResolutionMethod(Enum):
    """How disagreement was resolved."""
    MAJORITY = "majority"                # Most agents agreed
    WEIGHTED_AVERAGE = "weighted_average"  # Averaged by weight
    EXPERT_PRIORITY = "expert_priority"  # Domain expert prevailed
    RECENCY_PRIORITY = "recency_priority"  # Most recent data prevailed
    CONSERVATIVE = "conservative"        # Most cautious view taken
    ESCALATED = "escalated"              # Human resolved
    UNRESOLVED = "unresolved"            # Still disagreeing


@dataclass
class AgentPosition:
    """An agent's position in a disagreement."""
    agent_id: str
    agent_type: str  # "model", "retriever", "validator", etc.
    position: str    # What they believe
    confidence: float
    reasoning: str = ""
    evidence_cited: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent": self.agent_id,
            "type": self.agent_type,
            "position": self.position,
            "confidence": round(self.confidence, 2),
            "reasoning": self.reasoning[:100] if self.reasoning else "",
        }


@dataclass
class Disagreement:
    """A specific disagreement between agents."""
    disagreement_id: str
    axis: DisagreementAxis
    description: str
    
    # Conflicting positions
    positions: List[AgentPosition] = field(default_factory=list)
    
    # Severity
    severity: float = 0.0  # 0 = minor, 1 = fundamental
    
    # How it was resolved
    resolution_method: ResolutionMethod = ResolutionMethod.UNRESOLVED
    resolution_explanation: str = ""
    winning_position: Optional[str] = None
    
    def __post_init__(self):
        """EXP-006: Validate agreement consensus detection"""
        # Severity must be in [0.0, 1.0]
        if not 0.0 <= self.severity <= 1.0:
            from sys import path
            from pathlib import Path
            _core_path = Path(__file__).parent.parent / "core"
            if str(_core_path) not in path:
                path.insert(0, str(_core_path))
            from exceptions import RangeViolationError
            raise RangeViolationError(
                message=f"Disagreement severity {self.severity} out of range [0.0, 1.0]",
                error_code="SEVERITY_OUT_OF_RANGE",
            )
    
    def detect_consensus(self) -> bool:
        """EXP-006: Detect if agents reached consensus"""
        if len(self.positions) < 2:
            return True  # Single agent trivially agrees with itself
        
        # Check if all positions agree (same position, similar confidence)
        first_position = self.positions[0].position.lower()
        return all(p.position.lower() == first_position for p in self.positions)
    
    def get_consensus_strength(self) -> float:
        """EXP-006: Calculate strength of consensus (0-1)"""
        if not self.positions:
            return 0.0
        
        # Consensus strength = average confidence when all agree
        if self.detect_consensus():
            return sum(p.confidence for p in self.positions) / len(self.positions)
        
        # Partial consensus: how close are we?
        avg_confidence = sum(p.confidence for p in self.positions) / len(self.positions)
        # Lower if positions differ
        variance = sum((p.confidence - avg_confidence) ** 2 for p in self.positions) / len(self.positions)
        return max(0.0, avg_confidence - variance ** 0.5 * 0.2)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.disagreement_id,
            "axis": self.axis.value,
            "description": self.description,
            "positions": [p.to_dict() for p in self.positions],
            "severity": round(self.severity, 2),
            "resolution": self.resolution_method.value,
            "winning_position": self.winning_position,
        }
    
    def to_narrative(self) -> str:
        """Generate narrative explanation."""
        lines = []
        
        lines.append(f"**Disagreement:** {self.description}")
        lines.append(f"**Type:** {self.axis.value}")
        
        for pos in self.positions:
            lines.append(f"  • {pos.agent_id}: {pos.position} ({pos.confidence:.0%} confidence)")
        
        lines.append(f"**Resolution:** {self.resolution_method.value}")
        if self.resolution_explanation:
            lines.append(f"**Explanation:** {self.resolution_explanation}")
        
        return "\n".join(lines)


@dataclass
class DisagreementReport:
    """Complete disagreement analysis."""
    # All disagreements
    disagreements: List[Disagreement] = field(default_factory=list)
    
    # Summary counts
    total_disagreements: int = 0
    resolved_count: int = 0
    unresolved_count: int = 0
    
    # Most significant
    most_significant: Optional[Disagreement] = None
    
    # Overall agreement score
    agreement_score: float = 0.0  # 0 = total disagreement, 1 = full agreement
    
    # Resolution quality
    resolution_quality: str = ""  # "clean", "contested", "forced"
    
    # Summary
    summary: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_disagreements": self.total_disagreements,
            "resolved": self.resolved_count,
            "unresolved": self.unresolved_count,
            "agreement_score": round(self.agreement_score, 2),
            "resolution_quality": self.resolution_quality,
            "most_significant": self.most_significant.to_dict() if self.most_significant else None,
        }
    
    def to_executive_view(self) -> str:
        """Generate executive-level disagreement view."""
        lines = []
        
        if self.total_disagreements == 0:
            return "**Agreement:** All components agreed on this assessment."
        
        lines.append(f"**Disagreements:** {self.total_disagreements} point(s) of disagreement")
        lines.append(f"**Agreement Score:** {self.agreement_score:.0%}")
        lines.append(f"**Resolution Quality:** {self.resolution_quality}")
        
        if self.most_significant:
            lines.append("")
            lines.append("**Key Disagreement:**")
            lines.append(f"{self.most_significant.description}")
            lines.append(f"Resolved by: {self.most_significant.resolution_method.value}")
        
        return "\n".join(lines)


class DisagreementAnalyzer:
    """
    Analyzes and surfaces agent disagreements.
    
    Rules:
    - Never hide disagreement
    - Never average silently
    - Always explain resolution
    """
    
    def __init__(self):
        self._disagreement_counter = 0
    
    def analyze(
        self,
        agent_outputs: List[Dict[str, Any]] = None,
        execution_trace: Any = None,
    ) -> DisagreementReport:
        """Analyze disagreements from agent outputs or trace."""
        disagreements = []
        
        if agent_outputs:
            disagreements = self._find_disagreements(agent_outputs)
        elif execution_trace:
            disagreements = self._from_trace(execution_trace)
        
        # Count resolutions
        resolved = sum(1 for d in disagreements if d.resolution_method != ResolutionMethod.UNRESOLVED)
        unresolved = len(disagreements) - resolved
        
        # Find most significant
        most_significant = None
        if disagreements:
            most_significant = max(disagreements, key=lambda d: d.severity)
        
        # Compute agreement score
        if disagreements:
            avg_severity = sum(d.severity for d in disagreements) / len(disagreements)
            agreement_score = 1.0 - avg_severity
        else:
            agreement_score = 1.0
        
        # Determine resolution quality
        resolution_quality = self._assess_resolution_quality(disagreements)
        
        # Build summary
        summary = self._build_summary(disagreements, agreement_score, resolution_quality)
        
        return DisagreementReport(
            disagreements=disagreements,
            total_disagreements=len(disagreements),
            resolved_count=resolved,
            unresolved_count=unresolved,
            most_significant=most_significant,
            agreement_score=agreement_score,
            resolution_quality=resolution_quality,
            summary=summary,
        )
    
    def record_disagreement(
        self,
        axis: DisagreementAxis,
        description: str,
        positions: List[Dict[str, Any]],
        resolution_method: ResolutionMethod = ResolutionMethod.UNRESOLVED,
        resolution_explanation: str = "",
        winning_position: Optional[str] = None,
    ) -> Disagreement:
        """Manually record a disagreement."""
        self._disagreement_counter += 1
        
        position_list = [
            AgentPosition(
                agent_id=p.get("agent_id", f"agent_{i}"),
                agent_type=p.get("agent_type", "unknown"),
                position=p.get("position", ""),
                confidence=p.get("confidence", 0.5),
                reasoning=p.get("reasoning", ""),
            )
            for i, p in enumerate(positions)
        ]
        
        # Calculate severity based on confidence spread
        confidences = [p.confidence for p in position_list]
        severity = max(confidences) - min(confidences) if confidences else 0.5
        
        return Disagreement(
            disagreement_id=f"DIS_{self._disagreement_counter:06d}",
            axis=axis,
            description=description,
            positions=position_list,
            severity=severity,
            resolution_method=resolution_method,
            resolution_explanation=resolution_explanation,
            winning_position=winning_position,
        )
    
    def _find_disagreements(self, agent_outputs: List[Dict[str, Any]]) -> List[Disagreement]:
        """Find disagreements in agent outputs."""
        disagreements = []
        
        # Group by conclusion
        conclusions: Dict[str, List[Dict]] = {}
        for output in agent_outputs:
            conclusion = output.get("conclusion", "")
            if conclusion not in conclusions:
                conclusions[conclusion] = []
            conclusions[conclusion].append(output)
        
        # If multiple conclusions, there's disagreement
        if len(conclusions) > 1:
            self._disagreement_counter += 1
            
            positions = []
            for conclusion, outputs in conclusions.items():
                for out in outputs:
                    positions.append(AgentPosition(
                        agent_id=out.get("agent_id", "unknown"),
                        agent_type=out.get("agent_type", "unknown"),
                        position=conclusion,
                        confidence=out.get("confidence", 0.5),
                    ))
            
            disagreements.append(Disagreement(
                disagreement_id=f"DIS_{self._disagreement_counter:06d}",
                axis=DisagreementAxis.FACTUAL,
                description="Agents reached different conclusions",
                positions=positions,
                severity=0.7,
                resolution_method=ResolutionMethod.MAJORITY,
            ))
        
        # Check for confidence disagreements (same conclusion, different confidence)
        for conclusion, outputs in conclusions.items():
            if len(outputs) > 1:
                confidences = [o.get("confidence", 0.5) for o in outputs]
                spread = max(confidences) - min(confidences)
                
                if spread > 0.3:
                    self._disagreement_counter += 1
                    
                    positions = [
                        AgentPosition(
                            agent_id=o.get("agent_id", "unknown"),
                            agent_type=o.get("agent_type", "unknown"),
                            position=f"{o.get('confidence', 0.5):.0%} confidence",
                            confidence=o.get("confidence", 0.5),
                        )
                        for o in outputs
                    ]
                    
                    disagreements.append(Disagreement(
                        disagreement_id=f"DIS_{self._disagreement_counter:06d}",
                        axis=DisagreementAxis.CONFIDENCE,
                        description="Agents agree on conclusion but differ on confidence",
                        positions=positions,
                        severity=spread,
                        resolution_method=ResolutionMethod.WEIGHTED_AVERAGE,
                    ))
        
        return disagreements
    
    def _from_trace(self, trace: Any) -> List[Disagreement]:
        """Extract disagreements from execution trace."""
        # Basic implementation - would integrate with runtime trace
        return []
    
    def _assess_resolution_quality(self, disagreements: List[Disagreement]) -> str:
        """Assess quality of disagreement resolutions."""
        if not disagreements:
            return "clean"
        
        forced = sum(1 for d in disagreements if d.resolution_method in (
            ResolutionMethod.CONSERVATIVE, ResolutionMethod.ESCALATED
        ))
        unresolved = sum(1 for d in disagreements if d.resolution_method == ResolutionMethod.UNRESOLVED)
        
        if unresolved > 0:
            return "contested"
        elif forced > len(disagreements) / 2:
            return "forced"
        return "clean"
    
    def _build_summary(
        self,
        disagreements: List[Disagreement],
        agreement_score: float,
        resolution_quality: str
    ) -> str:
        """Build summary text."""
        if not disagreements:
            return "Full agreement among all components."
        
        parts = [f"{len(disagreements)} point(s) of disagreement."]
        parts.append(f"Agreement score: {agreement_score:.0%}.")
        parts.append(f"Resolution quality: {resolution_quality}.")
        
        return " ".join(parts)


def create_disagreement_analyzer() -> DisagreementAnalyzer:
    """Factory function."""
    return DisagreementAnalyzer()
