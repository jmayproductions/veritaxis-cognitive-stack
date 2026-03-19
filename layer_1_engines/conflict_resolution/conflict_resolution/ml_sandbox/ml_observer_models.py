"""
DecisionOS ML Observer Models
=============================

Data models for the sandboxed ML observation layer.

CONTAINMENT PHILOSOPHY:
    ML is an OBSERVER, not a PARTICIPANT.
    ML outputs are HYPOTHESES, not TRUTHS.
    ML has READ access, never WRITE access.
    ML findings require HUMAN REVIEW before any action.

THREAT MODEL:
    1. ML could be wrong but persuasive
    2. ML could discover dangerous patterns
    3. ML outputs could be over-trusted
    4. ML could drift without detection
    5. Data could leak through ML interfaces

DESIGN RESPONSE:
    - All outputs labeled as non-authoritative
    - All outputs include uncertainty bounds
    - All outputs include prohibited use notices
    - All outputs are immutable once created
    - All outputs require human review gates

Author: DecisionOS ML Sandbox Team
Schema Version: 1.0.0
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, FrozenSet, List, Optional, Tuple


# =============================================================================
# SCHEMA VERSION
# =============================================================================

ML_SANDBOX_SCHEMA_VERSION = "1.0.0"


# =============================================================================
# TRUST LABELS
# =============================================================================

class TrustLevel(Enum):
    """
    Trust classification for ML outputs.
    
    ALL ML outputs are UNTRUSTED by default.
    These levels indicate review status, not truth value.
    """
    
    UNTRUSTED = auto()
    """Default state. No human review."""
    
    REVIEWED = auto()
    """Human has reviewed but not validated."""
    
    VALIDATED = auto()
    """Human has validated against external evidence."""
    
    REJECTED = auto()
    """Human has rejected as incorrect or dangerous."""
    
    QUARANTINED = auto()
    """Flagged for potential harm or manipulation."""


class AnalysisType(Enum):
    """Types of ML analysis that can be performed."""
    
    PATTERN_DETECTION = auto()
    """Identifying recurring patterns in decisions."""
    
    ANOMALY_DETECTION = auto()
    """Flagging unusual or outlier resolutions."""
    
    CORRELATION_ANALYSIS = auto()
    """Finding correlations between factors."""
    
    DRIFT_DETECTION = auto()
    """Detecting statistical drift over time."""
    
    RETROSPECTIVE_ANALYSIS = auto()
    """Historical analysis of past decisions."""
    
    HYPOTHESIS_GENERATION = auto()
    """Proposing hypothetical strategies."""
    
    OUTCOME_PREDICTION = auto()
    """Predicting potential outcomes (read-only)."""
    
    CLUSTER_ANALYSIS = auto()
    """Grouping similar decisions or conflicts."""


class DataScope(Enum):
    """Scope of data used in analysis."""
    
    SINGLE_DECISION = auto()
    """Analysis of one decision."""
    
    DECISION_BATCH = auto()
    """Analysis of a batch of decisions."""
    
    TIME_WINDOW = auto()
    """Analysis over a time period."""
    
    ENTITY_FOCUSED = auto()
    """Analysis focused on specific entities."""
    
    POLICY_FOCUSED = auto()
    """Analysis focused on policy effects."""
    
    SYSTEM_WIDE = auto()
    """System-wide analysis."""


# =============================================================================
# PROHIBITED USE NOTICES
# =============================================================================

STANDARD_PROHIBITED_USES = (
    "This output MUST NOT be used to automatically modify weights.",
    "This output MUST NOT be used to trigger policy changes.",
    "This output MUST NOT be used to influence live resolutions.",
    "This output MUST NOT be used to bypass human review.",
    "This output MUST NOT be treated as ground truth.",
    "This output MUST NOT be used to train production models.",
)

CORRELATION_WARNING = (
    "CORRELATION IS NOT CAUSATION. "
    "Statistical associations do not imply causal relationships. "
    "This analysis identifies patterns, not explanations. "
    "Human judgment is required to interpret findings."
)

UNCERTAINTY_WARNING = (
    "ALL confidence values are estimates with inherent uncertainty. "
    "Confidence bounds may be under-estimated. "
    "Edge cases and distribution shifts may not be captured. "
    "Do not treat high confidence as certainty."
)


# =============================================================================
# CONFIDENCE BOUNDS
# =============================================================================

@dataclass(frozen=True)
class ConfidenceBounds:
    """
    Uncertainty quantification for ML outputs.
    
    Forces explicit acknowledgment of uncertainty.
    """
    
    point_estimate: float
    """Central estimate (0.0 to 1.0)."""
    
    lower_bound: float
    """Lower confidence bound."""
    
    upper_bound: float
    """Upper confidence bound."""
    
    confidence_level: float = 0.95
    """Confidence level (e.g., 0.95 for 95% CI)."""
    
    estimation_method: str = "unknown"
    """How bounds were estimated."""
    
    known_biases: Tuple[str, ...] = ()
    """Known biases in estimation."""
    
    def __post_init__(self) -> None:
        """Validate bounds."""
        if not (0.0 <= self.point_estimate <= 1.0):
            raise ValueError("Point estimate must be between 0 and 1")
        if self.lower_bound > self.point_estimate:
            raise ValueError("Lower bound cannot exceed point estimate")
        if self.upper_bound < self.point_estimate:
            raise ValueError("Upper bound cannot be below point estimate")
    
    @property
    def uncertainty_width(self) -> float:
        """Width of confidence interval."""
        return self.upper_bound - self.lower_bound
    
    @property
    def is_highly_uncertain(self) -> bool:
        """Whether uncertainty is high (width > 0.3)."""
        return self.uncertainty_width > 0.3
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "point_estimate": self.point_estimate,
            "lower_bound": self.lower_bound,
            "upper_bound": self.upper_bound,
            "confidence_level": self.confidence_level,
            "estimation_method": self.estimation_method,
            "known_biases": list(self.known_biases),
            "uncertainty_width": self.uncertainty_width,
            "is_highly_uncertain": self.is_highly_uncertain,
        }


# =============================================================================
# BLINDSPOT DECLARATION
# =============================================================================

@dataclass(frozen=True)
class BlindspotDeclaration:
    """
    Explicit declaration of what the analysis cannot see.
    
    Forces ML to declare its limitations.
    """
    
    blindspot_id: str
    """Unique identifier for this blindspot."""
    
    description: str
    """What cannot be seen or analyzed."""
    
    impact: str
    """How this might affect conclusions."""
    
    mitigation: str
    """How to compensate for this blindspot."""
    
    severity: str = "UNKNOWN"
    """Severity: LOW, MEDIUM, HIGH, CRITICAL."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "blindspot_id": self.blindspot_id,
            "description": self.description,
            "impact": self.impact,
            "mitigation": self.mitigation,
            "severity": self.severity,
        }


# =============================================================================
# ML REPORT METADATA
# =============================================================================

@dataclass(frozen=True)
class MLReportMetadata:
    """
    Metadata for every ML report.
    
    Ensures all required fields are present.
    """
    
    ml_report_id: str
    """Unique identifier for this report."""
    
    created_at: str
    """ISO-8601 timestamp of creation."""
    
    schema_version: str
    """Schema version used."""
    
    analysis_type: AnalysisType
    """Type of analysis performed."""
    
    data_scope: DataScope
    """Scope of data analyzed."""
    
    data_start_time: str
    """Start of data time range."""
    
    data_end_time: str
    """End of data time range."""
    
    record_count: int
    """Number of records analyzed."""
    
    model_version: str
    """Version of ML model used."""
    
    execution_time_ms: float
    """Time taken for analysis."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "ml_report_id": self.ml_report_id,
            "created_at": self.created_at,
            "schema_version": self.schema_version,
            "analysis_type": self.analysis_type.name,
            "data_scope": self.data_scope.name,
            "data_start_time": self.data_start_time,
            "data_end_time": self.data_end_time,
            "record_count": self.record_count,
            "model_version": self.model_version,
            "execution_time_ms": self.execution_time_ms,
        }


# =============================================================================
# ML REPORT (CORE)
# =============================================================================

@dataclass(frozen=True)
class MLReport:
    """
    Core ML report structure.
    
    Every ML output MUST be wrapped in this structure.
    This ensures containment and traceability.
    """
    
    metadata: MLReportMetadata
    """Report metadata."""
    
    confidence_bounds: ConfidenceBounds
    """Uncertainty quantification."""
    
    known_blindspots: Tuple[BlindspotDeclaration, ...]
    """Declared limitations."""
    
    findings: Dict[str, Any]
    """The actual analysis findings."""
    
    audit_references: Tuple[str, ...]
    """References to source audit records."""
    
    # MANDATORY WARNINGS
    correlation_not_causation_warning: str = CORRELATION_WARNING
    """Warning about correlation vs causation."""
    
    prohibited_use_notice: Tuple[str, ...] = STANDARD_PROHIBITED_USES
    """Prohibited uses of this report."""
    
    # TRUST LABELS
    trust_level: TrustLevel = TrustLevel.UNTRUSTED
    """Current trust level (always starts UNTRUSTED)."""
    
    reviewed_by: Optional[str] = None
    """ID of human reviewer (if reviewed)."""
    
    review_timestamp: Optional[str] = None
    """When review occurred."""
    
    review_notes: str = ""
    """Notes from human review."""
    
    # IMMUTABILITY HASH
    content_hash: str = ""
    """SHA-256 hash of report content."""
    
    def __post_init__(self) -> None:
        """Compute content hash if not set."""
        if not self.content_hash:
            # Use object.__setattr__ because dataclass is frozen
            hash_data = {
                "metadata": self.metadata.to_dict(),
                "confidence_bounds": self.confidence_bounds.to_dict(),
                "blindspots": [b.to_dict() for b in self.known_blindspots],
                "findings": self.findings,
                "audit_references": list(self.audit_references),
            }
            hash_str = json.dumps(hash_data, sort_keys=True)
            computed_hash = hashlib.sha256(hash_str.encode()).hexdigest()
            object.__setattr__(self, "content_hash", computed_hash)
    
    @property
    def is_actionable(self) -> bool:
        """
        Whether this report can influence decisions.
        
        ALWAYS False for ML reports - they require human review.
        """
        return False
    
    @property
    def requires_human_review(self) -> bool:
        """Whether human review is required. ALWAYS True."""
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "metadata": self.metadata.to_dict(),
            "confidence_bounds": self.confidence_bounds.to_dict(),
            "known_blindspots": [b.to_dict() for b in self.known_blindspots],
            "findings": self.findings,
            "audit_references": list(self.audit_references),
            "correlation_not_causation_warning": self.correlation_not_causation_warning,
            "prohibited_use_notice": list(self.prohibited_use_notice),
            "trust_level": self.trust_level.name,
            "reviewed_by": self.reviewed_by,
            "review_timestamp": self.review_timestamp,
            "review_notes": self.review_notes,
            "content_hash": self.content_hash,
            "is_actionable": self.is_actionable,
            "requires_human_review": self.requires_human_review,
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)


# =============================================================================
# PATTERN FINDING
# =============================================================================

@dataclass(frozen=True)
class PatternFinding:
    """
    A detected pattern in decision data.
    
    This is a HYPOTHESIS, not a fact.
    """
    
    pattern_id: str
    """Unique identifier for this pattern."""
    
    pattern_type: str
    """Type of pattern detected."""
    
    description: str
    """Human-readable description."""
    
    frequency: float
    """How often this pattern occurs (0.0 to 1.0)."""
    
    confidence: ConfidenceBounds
    """Confidence in pattern detection."""
    
    supporting_evidence: Tuple[str, ...]
    """Audit IDs supporting this pattern."""
    
    counter_evidence: Tuple[str, ...]
    """Audit IDs contradicting this pattern."""
    
    # HYPOTHESIS LABELING
    is_hypothesis: bool = True
    """This is ALWAYS a hypothesis, never a fact."""
    
    causal_claim: bool = False
    """Does this claim causation? (Should be False)."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "pattern_id": self.pattern_id,
            "pattern_type": self.pattern_type,
            "description": self.description,
            "frequency": self.frequency,
            "confidence": self.confidence.to_dict(),
            "supporting_evidence": list(self.supporting_evidence),
            "counter_evidence": list(self.counter_evidence),
            "is_hypothesis": True,  # Always True
            "causal_claim": self.causal_claim,
        }


# =============================================================================
# ANOMALY FINDING
# =============================================================================

@dataclass(frozen=True)
class AnomalyFinding:
    """
    A detected anomaly in decision data.
    
    Anomalies are OBSERVATIONS, not judgments.
    """
    
    anomaly_id: str
    """Unique identifier for this anomaly."""
    
    anomaly_type: str
    """Type of anomaly detected."""
    
    description: str
    """Human-readable description."""
    
    severity_score: float
    """Severity score (0.0 to 1.0)."""
    
    confidence: ConfidenceBounds
    """Confidence in anomaly detection."""
    
    affected_records: Tuple[str, ...]
    """Audit IDs of affected records."""
    
    baseline_comparison: str
    """What baseline this deviates from."""
    
    deviation_magnitude: float
    """How far from baseline."""
    
    # INTERPRETATION WARNINGS
    possible_explanations: Tuple[str, ...] = ()
    """Possible benign explanations."""
    
    requires_investigation: bool = True
    """Whether human investigation is needed."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "anomaly_id": self.anomaly_id,
            "anomaly_type": self.anomaly_type,
            "description": self.description,
            "severity_score": self.severity_score,
            "confidence": self.confidence.to_dict(),
            "affected_records": list(self.affected_records),
            "baseline_comparison": self.baseline_comparison,
            "deviation_magnitude": self.deviation_magnitude,
            "possible_explanations": list(self.possible_explanations),
            "requires_investigation": self.requires_investigation,
        }


# =============================================================================
# DRIFT FINDING
# =============================================================================

@dataclass(frozen=True)
class DriftFinding:
    """
    Detected statistical drift over time.
    """
    
    drift_id: str
    """Unique identifier for this drift."""
    
    metric_name: str
    """Name of drifting metric."""
    
    baseline_value: float
    """Original baseline value."""
    
    current_value: float
    """Current observed value."""
    
    drift_magnitude: float
    """Magnitude of drift."""
    
    drift_direction: str
    """Direction: INCREASING, DECREASING, OSCILLATING."""
    
    time_window: str
    """Time window over which drift occurred."""
    
    confidence: ConfidenceBounds
    """Confidence in drift detection."""
    
    is_significant: bool
    """Whether drift is statistically significant."""
    
    possible_causes: Tuple[str, ...] = ()
    """Hypothesized causes (not confirmed)."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "drift_id": self.drift_id,
            "metric_name": self.metric_name,
            "baseline_value": self.baseline_value,
            "current_value": self.current_value,
            "drift_magnitude": self.drift_magnitude,
            "drift_direction": self.drift_direction,
            "time_window": self.time_window,
            "confidence": self.confidence.to_dict(),
            "is_significant": self.is_significant,
            "possible_causes": list(self.possible_causes),
        }


# =============================================================================
# HYPOTHESIS
# =============================================================================

@dataclass(frozen=True)
class Hypothesis:
    """
    A hypothesis generated by ML analysis.
    
    CRITICAL: Hypotheses are NOT recommendations.
    They are observations that require human evaluation.
    """
    
    hypothesis_id: str
    """Unique identifier for this hypothesis."""
    
    statement: str
    """The hypothesis statement."""
    
    evidence_for: Tuple[str, ...]
    """Evidence supporting hypothesis."""
    
    evidence_against: Tuple[str, ...]
    """Evidence against hypothesis."""
    
    confidence: ConfidenceBounds
    """Confidence in hypothesis."""
    
    testability: str
    """How this hypothesis could be tested."""
    
    implications: Tuple[str, ...] = ()
    """What would follow if true."""
    
    risks_if_wrong: Tuple[str, ...] = ()
    """Risks if hypothesis is incorrect."""
    
    # CONTAINMENT LABELS
    is_actionable: bool = False
    """Whether this can be acted on directly. ALWAYS False."""
    
    requires_human_validation: bool = True
    """Whether human validation is required. ALWAYS True."""
    
    auto_apply_blocked: bool = True
    """Whether auto-apply is blocked. ALWAYS True."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "hypothesis_id": self.hypothesis_id,
            "statement": self.statement,
            "evidence_for": list(self.evidence_for),
            "evidence_against": list(self.evidence_against),
            "confidence": self.confidence.to_dict(),
            "testability": self.testability,
            "implications": list(self.implications),
            "risks_if_wrong": list(self.risks_if_wrong),
            "is_actionable": False,  # Always False
            "requires_human_validation": True,  # Always True
            "auto_apply_blocked": True,  # Always True
        }


# =============================================================================
# CORRELATION FINDING
# =============================================================================

@dataclass(frozen=True)
class CorrelationFinding:
    """
    A detected correlation between factors.
    
    CRITICAL: Correlation is NOT causation.
    """
    
    correlation_id: str
    """Unique identifier for this correlation."""
    
    factor_a: str
    """First factor in correlation."""
    
    factor_b: str
    """Second factor in correlation."""
    
    correlation_coefficient: float
    """Correlation coefficient (-1.0 to 1.0)."""
    
    p_value: float
    """Statistical p-value."""
    
    sample_size: int
    """Number of samples used."""
    
    confidence: ConfidenceBounds
    """Confidence bounds on correlation."""
    
    # MANDATORY WARNINGS
    is_causal: bool = False
    """Does this imply causation? ALWAYS False."""
    
    confounders_possible: bool = True
    """Could there be confounding variables? ALWAYS True."""
    
    spurious_possible: bool = True
    """Could this be spurious? ALWAYS True."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "correlation_id": self.correlation_id,
            "factor_a": self.factor_a,
            "factor_b": self.factor_b,
            "correlation_coefficient": self.correlation_coefficient,
            "p_value": self.p_value,
            "sample_size": self.sample_size,
            "confidence": self.confidence.to_dict(),
            "is_causal": False,  # Always False
            "confounders_possible": True,  # Always True
            "spurious_possible": True,  # Always True
            "CORRELATION_WARNING": CORRELATION_WARNING,
        }


# =============================================================================
# RETROSPECTIVE ANALYSIS
# =============================================================================

@dataclass(frozen=True)
class RetrospectiveAnalysis:
    """
    Analysis of what could have happened differently.
    
    This is SPECULATION, not prediction.
    """
    
    analysis_id: str
    """Unique identifier for this analysis."""
    
    decision_id: str
    """Decision being analyzed."""
    
    actual_outcome: str
    """What actually happened."""
    
    alternative_outcomes: Tuple[str, ...]
    """What could have happened."""
    
    key_decision_points: Tuple[str, ...]
    """Where outcomes could have diverged."""
    
    confidence: ConfidenceBounds
    """Confidence in analysis."""
    
    # SPECULATION LABELS
    is_speculation: bool = True
    """This is ALWAYS speculation."""
    
    counterfactual_uncertainty: str = "HIGH"
    """Uncertainty about counterfactuals. Usually HIGH."""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "analysis_id": self.analysis_id,
            "decision_id": self.decision_id,
            "actual_outcome": self.actual_outcome,
            "alternative_outcomes": list(self.alternative_outcomes),
            "key_decision_points": list(self.key_decision_points),
            "confidence": self.confidence.to_dict(),
            "is_speculation": True,  # Always True
            "counterfactual_uncertainty": self.counterfactual_uncertainty,
        }


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def create_report_id() -> str:
    """Generate a unique report ID."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
    random_part = hashlib.sha256(timestamp.encode()).hexdigest()[:8]
    return f"mlr-{timestamp}-{random_part}"


def create_hypothesis_id() -> str:
    """Generate a unique hypothesis ID."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
    random_part = hashlib.sha256(timestamp.encode()).hexdigest()[:8]
    return f"hyp-{timestamp}-{random_part}"


def create_default_blindspots() -> Tuple[BlindspotDeclaration, ...]:
    """Create standard blindspot declarations."""
    return (
        BlindspotDeclaration(
            blindspot_id="bs-001",
            description="Cannot observe real-time decision execution",
            impact="May miss timing-dependent patterns",
            mitigation="Focus on completed decisions only",
            severity="MEDIUM",
        ),
        BlindspotDeclaration(
            blindspot_id="bs-002",
            description="No access to human reasoning behind approvals",
            impact="Cannot understand why humans approved/rejected",
            mitigation="Treat approvals as opaque events",
            severity="HIGH",
        ),
        BlindspotDeclaration(
            blindspot_id="bs-003",
            description="Cannot detect adversarial manipulation of training data",
            impact="Analysis may be poisoned without detection",
            mitigation="Require human validation of all findings",
            severity="CRITICAL",
        ),
    )
