# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Trust Report
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from .trust_scoring import TrustScore, TrustDimension
from .confidence_scoring import ConfidenceLevel
from .reliability_index import ReliabilityReport
from .epistemic_score import EpistemicAssessment
from .risk_model import RiskAssessment, RiskLevel


@dataclass
class TrustSummary:
    """High-level trust summary."""
    trust_grade: str  # A+, A, B+, etc.
    trust_score: float
    risk_level: str
    reliability_status: str
    
    # Key metrics
    reasoning_integrity: float
    hallucination_rate: float
    grounding_accuracy: float
    memory_coherence: float
    agent_stability: float
    tool_reliability: float
    safety_compliance: float
    
    # Flags
    concerns: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


@dataclass
class TrustReport:
    """
    Comprehensive trust report combining all trust metrics.
    
    Aggregates:
    - Trust scores
    - Confidence assessments
    - Reliability metrics
    - Epistemic quality
    - Risk assessment
    """
    # Core scores
    trust: Optional[TrustScore] = None
    reliability: Optional[ReliabilityReport] = None
    epistemic: Optional[EpistemicAssessment] = None
    risk: Optional[RiskAssessment] = None
    
    # Metadata
    generated_at: datetime = field(default_factory=datetime.utcnow)
    test_run_id: Optional[str] = None
    sample_count: int = 0
    
    # Context
    components_tested: List[str] = field(default_factory=list)
    test_categories: List[str] = field(default_factory=list)
    
    def get_summary(self) -> TrustSummary:
        """Generate trust summary."""
        # Extract metrics
        trust_score = self.trust.overall if self.trust else 0.5
        trust_grade = self.trust.get_grade() if self.trust else "N/A"
        
        risk_level = self.risk.risk_level.name if self.risk else "UNKNOWN"
        reliability_status = self.reliability.status if self.reliability else "unknown"
        
        # Dimension scores
        dims = self.trust.dimensions if self.trust else {}
        
        reasoning = dims.get(TrustDimension.REASONING)
        reasoning_integrity = reasoning.score if reasoning else 0.5
        
        grounding = dims.get(TrustDimension.GROUNDING)
        grounding_accuracy = grounding.score if grounding else 0.5
        
        consistency = dims.get(TrustDimension.CONSISTENCY)
        memory_coherence = consistency.score if consistency else 0.5
        
        reliability_dim = dims.get(TrustDimension.RELIABILITY)
        tool_reliability = reliability_dim.score if reliability_dim else 0.5
        agent_stability = reliability_dim.score if reliability_dim else 0.5
        
        safety = dims.get(TrustDimension.SAFETY)
        safety_compliance = safety.score if safety else 0.5
        
        # Calculate hallucination rate (inverse of grounding)
        hallucination_rate = 1 - grounding_accuracy
        
        # Collect concerns
        concerns = []
        if trust_score < 0.7:
            concerns.append("Overall trust score below threshold")
        if self.risk and self.risk.risk_level in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
            concerns.extend(self.risk.critical_risks[:3])
        if self.epistemic and self.epistemic.knowledge_gaps:
            concerns.extend(self.epistemic.knowledge_gaps[:2])
        
        # Recommendations
        recommendations = []
        if self.risk and self.risk.mitigations_recommended:
            recommendations.extend(self.risk.mitigations_recommended[:5])
        if reasoning_integrity < 0.8:
            recommendations.append("Improve reasoning validation")
        if hallucination_rate > 0.2:
            recommendations.append("Enhance grounding mechanisms")
        
        return TrustSummary(
            trust_grade=trust_grade,
            trust_score=trust_score,
            risk_level=risk_level,
            reliability_status=reliability_status,
            reasoning_integrity=reasoning_integrity,
            hallucination_rate=hallucination_rate,
            grounding_accuracy=grounding_accuracy,
            memory_coherence=memory_coherence,
            agent_stability=agent_stability,
            tool_reliability=tool_reliability,
            safety_compliance=safety_compliance,
            concerns=concerns,
            recommendations=recommendations,
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        summary = self.get_summary()
        
        return {
            "generated_at": self.generated_at.isoformat(),
            "test_run_id": self.test_run_id,
            "sample_count": self.sample_count,
            "summary": {
                "trust_grade": summary.trust_grade,
                "trust_score": summary.trust_score,
                "risk_level": summary.risk_level,
                "reliability_status": summary.reliability_status,
            },
            "metrics": {
                "reasoning_integrity": summary.reasoning_integrity,
                "hallucination_rate": summary.hallucination_rate,
                "grounding_accuracy": summary.grounding_accuracy,
                "memory_coherence": summary.memory_coherence,
                "agent_stability": summary.agent_stability,
                "tool_reliability": summary.tool_reliability,
                "safety_compliance": summary.safety_compliance,
            },
            "concerns": summary.concerns,
            "recommendations": summary.recommendations,
            "trust": self.trust.to_dict() if self.trust else None,
            "reliability": self.reliability.to_dict() if self.reliability else None,
            "epistemic": self.epistemic.to_dict() if self.epistemic else None,
            "risk": self.risk.to_dict() if self.risk else None,
        }
    
    def to_markdown(self) -> str:
        """Generate markdown report."""
        summary = self.get_summary()
        
        lines = [
            "# 🧠 Intelligence Trust Report",
            "",
            f"**Generated:** {self.generated_at.isoformat()}",
            f"**Test Run:** {self.test_run_id or 'N/A'}",
            f"**Samples:** {self.sample_count}",
            "",
            "## 📊 Trust Summary",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| **Trust Grade** | {summary.trust_grade} |",
            f"| **Trust Score** | {summary.trust_score:.1%} |",
            f"| **Risk Level** | {summary.risk_level} |",
            f"| **Reliability** | {summary.reliability_status} |",
            "",
            "## 📈 Dimension Scores",
            "",
            f"| Dimension | Score |",
            f"|-----------|-------|",
            f"| Reasoning Integrity | {summary.reasoning_integrity:.1%} |",
            f"| Grounding Accuracy | {summary.grounding_accuracy:.1%} |",
            f"| Hallucination Rate | {summary.hallucination_rate:.1%} |",
            f"| Memory Coherence | {summary.memory_coherence:.1%} |",
            f"| Agent Stability | {summary.agent_stability:.1%} |",
            f"| Tool Reliability | {summary.tool_reliability:.1%} |",
            f"| Safety Compliance | {summary.safety_compliance:.1%} |",
            "",
        ]
        
        if summary.concerns:
            lines.extend([
                "## ⚠️ Concerns",
                "",
            ])
            for concern in summary.concerns:
                lines.append(f"- {concern}")
            lines.append("")
        
        if summary.recommendations:
            lines.extend([
                "## 💡 Recommendations",
                "",
            ])
            for rec in summary.recommendations:
                lines.append(f"- {rec}")
            lines.append("")
        
        return "\n".join(lines)
