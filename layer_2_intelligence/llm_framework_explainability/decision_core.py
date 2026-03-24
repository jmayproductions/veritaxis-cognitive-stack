"""
Decision Narration System - Core Components

Provides transparent, human-readable explanations for AI decisions.
Focuses on narration logic, not UX presentation.

Key Components:
- DecisionPath: Captures the chosen decision path with reasoning
- Alternative: Represents rejected alternatives with rejection reasons
- ConfidenceScore: Quantifies confidence with uncertainty bounds
- RiskFlag: Identifies and categorizes decision risks
- DecisionExplainer: Orchestrates explanation generation
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Set, Callable
from datetime import datetime
from enum import Enum
import json


class ConfidenceLevel(Enum):
    """Confidence level classifications"""
    VERY_HIGH = "very_high"  # >95%
    HIGH = "high"            # 80-95%
    MODERATE = "moderate"    # 60-80%
    LOW = "low"              # 40-60%
    VERY_LOW = "very_low"    # <40%


class UncertaintyType(Enum):
    """Types of uncertainty in decisions"""
    EPISTEMIC = "epistemic"        # Knowledge limitation
    ALEATORIC = "aleatoric"        # Inherent randomness
    MODEL = "model"                # Model uncertainty
    DATA = "data"                  # Data quality/quantity
    AMBIGUITY = "ambiguity"        # Multiple valid interpretations


class RiskLevel(Enum):
    """Risk severity levels"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFORMATIONAL = "informational"


class RiskCategory(Enum):
    """Categories of risks"""
    SAFETY = "safety"
    COMPLIANCE = "compliance"
    ETHICAL = "ethical"
    ACCURACY = "accuracy"
    BIAS = "bias"
    FAIRNESS = "fairness"
    PRIVACY = "privacy"
    SECURITY = "security"


class RejectionReason(Enum):
    """Why an alternative was rejected"""
    LOWER_CONFIDENCE = "lower_confidence"
    HIGHER_RISK = "higher_risk"
    COMPLIANCE_VIOLATION = "compliance_violation"
    INSUFFICIENT_EVIDENCE = "insufficient_evidence"
    CONTRADICTS_CONSTRAINTS = "contradicts_constraints"
    DOMINATED_BY_BETTER_OPTION = "dominated_by_better_option"
    OUTSIDE_SCOPE = "outside_scope"
    RESOURCE_CONSTRAINTS = "resource_constraints"


@dataclass
class Evidence:
    """
    Evidence supporting a decision or claim
    """
    evidence_id: str
    source: str
    content: str
    relevance_score: float  # 0-1
    reliability_score: float  # 0-1
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "evidence_id": self.evidence_id,
            "source": self.source,
            "content": self.content,
            "relevance_score": self.relevance_score,
            "reliability_score": self.reliability_score,
            "timestamp": self.timestamp,
            "metadata": self.metadata
        }


@dataclass
class ReasoningStep:
    """
    A single step in the reasoning process
    """
    step_id: str
    description: str
    input_state: Dict[str, Any]
    output_state: Dict[str, Any]
    reasoning: str
    evidence: List[Evidence] = field(default_factory=list)
    duration_ms: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "step_id": self.step_id,
            "description": self.description,
            "input_state": self.input_state,
            "output_state": self.output_state,
            "reasoning": self.reasoning,
            "evidence": [e.to_dict() for e in self.evidence],
            "duration_ms": self.duration_ms
        }


@dataclass
class ConfidenceScore:
    """
    Quantified confidence with uncertainty characterization
    """
    value: float  # 0-1
    level: ConfidenceLevel
    
    # Uncertainty breakdown
    uncertainties: Dict[UncertaintyType, float] = field(default_factory=dict)
    
    # Confidence bounds
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None
    
    # What influences confidence
    confidence_factors: Dict[str, float] = field(default_factory=dict)
    
    # Explanation of the score
    explanation: str = ""
    
    def __post_init__(self):
        """Validate and set confidence level"""
        if not 0 <= self.value <= 1:
            raise ValueError(f"Confidence must be 0-1, got {self.value}")
        
        # Auto-set level if not provided
        if self.value >= 0.95:
            self.level = ConfidenceLevel.VERY_HIGH
        elif self.value >= 0.80:
            self.level = ConfidenceLevel.HIGH
        elif self.value >= 0.60:
            self.level = ConfidenceLevel.MODERATE
        elif self.value >= 0.40:
            self.level = ConfidenceLevel.LOW
        else:
            self.level = ConfidenceLevel.VERY_LOW
    
    def total_uncertainty(self) -> float:
        """Calculate total uncertainty"""
        return sum(self.uncertainties.values())
    
    def dominant_uncertainty(self) -> Optional[UncertaintyType]:
        """Identify the largest source of uncertainty"""
        if not self.uncertainties:
            return None
        return max(self.uncertainties.items(), key=lambda x: x[1])[0]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "value": self.value,
            "level": self.level.value,
            "uncertainties": {k.value: v for k, v in self.uncertainties.items()},
            "lower_bound": self.lower_bound,
            "upper_bound": self.upper_bound,
            "confidence_factors": self.confidence_factors,
            "explanation": self.explanation
        }


@dataclass
class RiskFlag:
    """
    Identified risk in a decision
    """
    risk_id: str
    category: RiskCategory
    level: RiskLevel
    description: str
    
    # What triggers this risk
    trigger_conditions: List[str] = field(default_factory=list)
    
    # Potential impact
    impact_description: str = ""
    likelihood: Optional[float] = None  # 0-1
    severity: Optional[float] = None     # 0-1
    
    # Mitigation
    mitigation_available: bool = False
    mitigation_steps: List[str] = field(default_factory=list)
    
    # Evidence
    supporting_evidence: List[Evidence] = field(default_factory=list)
    
    # Requires human review?
    requires_human_review: bool = False
    
    def risk_score(self) -> Optional[float]:
        """Calculate overall risk score"""
        if self.likelihood is not None and self.severity is not None:
            return self.likelihood * self.severity
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "risk_id": self.risk_id,
            "category": self.category.value,
            "level": self.level.value,
            "description": self.description,
            "trigger_conditions": self.trigger_conditions,
            "impact_description": self.impact_description,
            "likelihood": self.likelihood,
            "severity": self.severity,
            "risk_score": self.risk_score(),
            "mitigation_available": self.mitigation_available,
            "mitigation_steps": self.mitigation_steps,
            "supporting_evidence": [e.to_dict() for e in self.supporting_evidence],
            "requires_human_review": self.requires_human_review
        }


@dataclass
class Alternative:
    """
    An alternative decision path that was considered but rejected
    """
    alternative_id: str
    description: str
    rejection_reason: RejectionReason
    rejection_explanation: str
    
    # Comparison with chosen path
    confidence: Optional[ConfidenceScore] = None
    risks: List[RiskFlag] = field(default_factory=list)
    
    # Why it was considered
    initial_appeal: str = ""
    
    # How close was the decision
    closeness_score: Optional[float] = None  # 0-1, how close to being chosen
    
    # Supporting analysis
    pros: List[str] = field(default_factory=list)
    cons: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "alternative_id": self.alternative_id,
            "description": self.description,
            "rejection_reason": self.rejection_reason.value,
            "rejection_explanation": self.rejection_explanation,
            "confidence": self.confidence.to_dict() if self.confidence else None,
            "risks": [r.to_dict() for r in self.risks],
            "initial_appeal": self.initial_appeal,
            "closeness_score": self.closeness_score,
            "pros": self.pros,
            "cons": self.cons
        }


@dataclass
class DecisionPath:
    """
    The chosen decision path with complete reasoning
    """
    decision_id: str
    decision: str
    decision_type: str  # classification, generation, recommendation, etc.
    
    # Core reasoning
    primary_reasoning: str
    reasoning_steps: List[ReasoningStep] = field(default_factory=list)
    
    # Confidence
    confidence: ConfidenceScore = None
    
    # Supporting evidence
    evidence: List[Evidence] = field(default_factory=list)
    
    # Risks identified
    risks: List[RiskFlag] = field(default_factory=list)
    
    # Alternatives considered
    alternatives: List[Alternative] = field(default_factory=list)
    
    # Key factors that drove the decision
    decision_drivers: List[str] = field(default_factory=list)
    
    # Constraints that were applied
    constraints: List[str] = field(default_factory=list)
    
    # Assumptions made
    assumptions: List[str] = field(default_factory=list)
    
    # Metadata
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    model_used: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)
    
    def highest_risk(self) -> Optional[RiskFlag]:
        """Get the highest severity risk"""
        if not self.risks:
            return None
        
        risk_order = {
            RiskLevel.CRITICAL: 5,
            RiskLevel.HIGH: 4,
            RiskLevel.MEDIUM: 3,
            RiskLevel.LOW: 2,
            RiskLevel.INFORMATIONAL: 1
        }
        
        return max(self.risks, key=lambda r: risk_order[r.level])
    
    def closest_alternative(self) -> Optional[Alternative]:
        """Get the alternative that was closest to being chosen"""
        if not self.alternatives:
            return None
        
        scored = [a for a in self.alternatives if a.closeness_score is not None]
        if not scored:
            return self.alternatives[0]
        
        return max(scored, key=lambda a: a.closeness_score)
    
    def total_evidence_count(self) -> int:
        """Count all evidence across decision and alternatives"""
        count = len(self.evidence)
        count += sum(len(step.evidence) for step in self.reasoning_steps)
        count += sum(len(alt.confidence.evidence) if alt.confidence else 0 
                    for alt in self.alternatives)
        return count
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "decision_id": self.decision_id,
            "decision": self.decision,
            "decision_type": self.decision_type,
            "primary_reasoning": self.primary_reasoning,
            "reasoning_steps": [s.to_dict() for s in self.reasoning_steps],
            "confidence": self.confidence.to_dict() if self.confidence else None,
            "evidence": [e.to_dict() for e in self.evidence],
            "risks": [r.to_dict() for r in self.risks],
            "alternatives": [a.to_dict() for a in self.alternatives],
            "decision_drivers": self.decision_drivers,
            "constraints": self.constraints,
            "assumptions": self.assumptions,
            "timestamp": self.timestamp,
            "model_used": self.model_used,
            "context": self.context
        }


class DecisionExplainer:
    """
    Orchestrates the generation of decision explanations
    """
    
    def __init__(self, enable_detailed_tracking: bool = True):
        """
        Initialize decision explainer
        
        Args:
            enable_detailed_tracking: Whether to track detailed reasoning steps
        """
        self.enable_detailed_tracking = enable_detailed_tracking
        self.active_decision: Optional[DecisionPath] = None
        self._evidence_registry: Dict[str, Evidence] = {}
        self._risk_checkers: List[Callable] = []
        
    def begin_decision(
        self,
        decision_id: str,
        decision_type: str,
        context: Optional[Dict[str, Any]] = None
    ) -> DecisionPath:
        """
        Start tracking a new decision
        
        Args:
            decision_id: Unique identifier for this decision
            decision_type: Type of decision (classification, generation, etc.)
            context: Additional context information
        
        Returns:
            DecisionPath instance for tracking
        """
        self.active_decision = DecisionPath(
            decision_id=decision_id,
            decision="",  # To be filled
            decision_type=decision_type,
            primary_reasoning="",  # To be filled
            context=context or {}
        )
        
        return self.active_decision
    
    def add_reasoning_step(
        self,
        step_id: str,
        description: str,
        reasoning: str,
        input_state: Dict[str, Any],
        output_state: Dict[str, Any],
        evidence: Optional[List[Evidence]] = None
    ) -> None:
        """Add a reasoning step to active decision"""
        if not self.active_decision:
            raise ValueError("No active decision. Call begin_decision() first.")
        
        if not self.enable_detailed_tracking:
            return
        
        step = ReasoningStep(
            step_id=step_id,
            description=description,
            input_state=input_state,
            output_state=output_state,
            reasoning=reasoning,
            evidence=evidence or []
        )
        
        self.active_decision.reasoning_steps.append(step)
    
    def add_evidence(self, evidence: Evidence) -> None:
        """Register evidence for the active decision"""
        if not self.active_decision:
            raise ValueError("No active decision")
        
        self._evidence_registry[evidence.evidence_id] = evidence
        self.active_decision.evidence.append(evidence)
    
    def add_alternative(self, alternative: Alternative) -> None:
        """Add a rejected alternative to active decision"""
        if not self.active_decision:
            raise ValueError("No active decision")
        
        self.active_decision.alternatives.append(alternative)
    
    def set_confidence(self, confidence: ConfidenceScore) -> None:
        """Set confidence score for active decision"""
        if not self.active_decision:
            raise ValueError("No active decision")
        
        self.active_decision.confidence = confidence
    
    def add_risk(self, risk: RiskFlag) -> None:
        """Add a risk flag to active decision"""
        if not self.active_decision:
            raise ValueError("No active decision")
        
        self.active_decision.risks.append(risk)
    
    def register_risk_checker(self, checker: Callable[[DecisionPath], List[RiskFlag]]) -> None:
        """Register a function that checks for risks"""
        self._risk_checkers.append(checker)
    
    def finalize_decision(
        self,
        decision: str,
        primary_reasoning: str,
        decision_drivers: Optional[List[str]] = None,
        assumptions: Optional[List[str]] = None,
        constraints: Optional[List[str]] = None
    ) -> DecisionPath:
        """
        Finalize the active decision and return complete explanation
        
        Args:
            decision: The final decision made
            primary_reasoning: Main reasoning for the decision
            decision_drivers: Key factors that drove decision
            assumptions: Assumptions made during decision
            constraints: Constraints that were applied
        
        Returns:
            Complete DecisionPath with all tracking data
        """
        if not self.active_decision:
            raise ValueError("No active decision")
        
        self.active_decision.decision = decision
        self.active_decision.primary_reasoning = primary_reasoning
        
        if decision_drivers:
            self.active_decision.decision_drivers = decision_drivers
        if assumptions:
            self.active_decision.assumptions = assumptions
        if constraints:
            self.active_decision.constraints = constraints
        
        # Run automated risk checks
        for checker in self._risk_checkers:
            try:
                detected_risks = checker(self.active_decision)
                for risk in detected_risks:
                    if risk not in self.active_decision.risks:
                        self.active_decision.risks.append(risk)
            except Exception as e:
                # Log but don't fail on risk checker errors
                import logging
                logging.warning(f"[WARN] Risk checker failed: {e}")
        
        completed = self.active_decision
        self.active_decision = None
        
        return completed
    
    def explain_decision(self, decision_path: DecisionPath) -> Dict[str, Any]:
        """
        Generate structured explanation from decision path
        
        Args:
            decision_path: Complete decision path to explain
        
        Returns:
            Structured explanation dictionary
        """
        return {
            "decision": decision_path.decision,
            "reasoning": decision_path.primary_reasoning,
            "confidence": {
                "level": decision_path.confidence.level.value if decision_path.confidence else "unknown",
                "value": decision_path.confidence.value if decision_path.confidence else None,
                "explanation": decision_path.confidence.explanation if decision_path.confidence else ""
            },
            "key_factors": decision_path.decision_drivers,
            "assumptions": decision_path.assumptions,
            "constraints": decision_path.constraints,
            "risks": [
                {
                    "level": r.level.value,
                    "category": r.category.value,
                    "description": r.description,
                    "mitigation_available": r.mitigation_available
                }
                for r in decision_path.risks
            ],
            "alternatives_considered": len(decision_path.alternatives),
            "closest_alternative": decision_path.closest_alternative().description 
                if decision_path.closest_alternative() else None,
            "evidence_count": decision_path.total_evidence_count()
        }
