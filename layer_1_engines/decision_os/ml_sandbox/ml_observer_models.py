"""
DecisionOS ML Observer Models
=============================

This module defines the data models for the sandboxed ML observation layer.
All outputs are explicitly labeled as NON-AUTHORITATIVE HYPOTHESES.

THREAT MODEL:
    ML is treated as an UNTRUSTED component that:
    - May produce wrong but persuasive outputs
    - May exhibit drift over time
    - May surface dangerous patterns
    - May contradict established policy
    - May be over-trusted by humans
    
CONTAINMENT PRINCIPLES:
    1. ML has READ-ONLY access to decision artifacts
    2. ML outputs are HYPOTHESES, not recommendations
    3. ML outputs are IMMUTABLE once generated
    4. ML outputs CANNOT be auto-applied to any system
    5. ML outputs require HUMAN REVIEW before any use

TRUST LEVELS:
    - UNTRUSTED: Raw ML output, not reviewed
    - REVIEWED: Human has seen it
    - ACKNOWLEDGED: Human has considered it
    - ARCHIVED: Kept for historical reference only

Author: DecisionOS ML Containment Team
Version: 1.0.0
"""

from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto
from typing import Any, Dict, FrozenSet, List, Optional, Set, Tuple, Union


# =============================================================================
# TRUST AND STATUS ENUMS
# =============================================================================

class MLTrustLevel(Enum):
    """
    Trust classification for ML outputs.
    
    ALL ML outputs start as UNTRUSTED and can only be elevated
    through explicit human review.
    """
    
    UNTRUSTED = auto()
    """
    Raw ML output. Not reviewed by any human.
    MUST NOT be used for any decision.
    """
    
    REVIEWED = auto()
    """
    A human has viewed this output.
    Still NOT authorized for use.
    """
    
    ACKNOWLEDGED = auto()
    """
    A human has explicitly acknowledged this output.
    May be REFERENCED (never executed) in discussions.
    """
    
    ARCHIVED = auto()
    """
    Kept for historical/audit purposes only.
    NOT for active use.
    """


class AnalysisType(Enum):
    """Types of ML analysis the observer can perform."""
    
    CORRELATION_MINING = auto()
    """Find correlations between variables in outcomes."""
    
    PATTERN_DETECTION = auto()
    """Identify recurring patterns in conflicts/resolutions."""
    
    ANOMALY_DETECTION = auto()
    """Flag statistically unusual resolutions."""
    
    DRIFT_ANALYSIS = auto()
    """Detect statistical drift over time."""
    
    RETROSPECTIVE_ANALYSIS = auto()
    """Analyze past decisions for insights."""
    
    HYPOTHETICAL_STRATEGY = auto()
    """Propose 'what-if' scenarios (never for execution)."""
    
    CLUSTER_ANALYSIS = auto()
    """Group similar conflicts/outcomes."""
    
    FREQUENCY_ANALYSIS = auto()
    """Analyze frequency distributions."""


class OutputStatus(Enum):
    """Status of an ML output in its lifecycle."""
    
    GENERATED = auto()
    """Just created by ML pipeline."""
    
    STORED = auto()
    """Persisted to immutable store."""
    
    FLAGGED_FOR_REVIEW = auto()
    """Marked for human attention."""
    
    UNDER_REVIEW = auto()
    """Currently being reviewed by human."""
    
    REVIEW_COMPLETE = auto()
    """Review finished (does not imply approval)."""
    
    EXPIRED = auto()
    """Time-limited validity has passed."""


# =============================================================================
# MANDATORY WARNINGS
# =============================================================================

@dataclass(frozen=True)
class MLWarnings:
    """
    Mandatory warnings that MUST accompany every ML output.
    These are not suggestions - they are legal requirements.
    """
    
    CORRELATION_NOT_CAUSATION: str = (
        "⚠️ CORRELATION ≠ CAUSATION: This analysis identifies statistical "
        "correlations only. No causal relationships are established or implied. "
        "Treating correlations as causes may lead to incorrect conclusions."
    )
    
    HYPOTHESIS_NOT_TRUTH: str = (
        "⚠️ HYPOTHESIS ONLY: This output represents a machine-generated hypothesis, "
        "NOT verified truth. It may be wrong, misleading, or dangerous. "
        "Do not treat as authoritative."
    )
    
    PROHIBITED_USE: str = (
        "🚫 PROHIBITED USES: This output MUST NOT be used to: "
        "(1) modify weights, rules, or policies, "
        "(2) influence live decisions, "
        "(3) trigger learning hooks, "
        "(4) affect escalation, "
        "(5) auto-apply any changes. "
        "Violations may compromise system integrity."
    )
    
    HUMAN_REVIEW_REQUIRED: str = (
        "👤 HUMAN REVIEW REQUIRED: This output has no authority until "
        "explicitly reviewed and acknowledged by an authorized human. "
        "Even after review, it remains a hypothesis."
    )
    
    MODEL_LIMITATIONS: str = (
        "⚙️ MODEL LIMITATIONS: ML models have inherent blindspots, biases, "
        "and failure modes. This output reflects the model's view of data, "
        "not objective reality. Model may have drifted since training."
    )
    
    def to_dict(self) -> Dict[str, str]:
        return {
            "correlation_not_causation": self.CORRELATION_NOT_CAUSATION,
            "hypothesis_not_truth": self.HYPOTHESIS_NOT_TRUTH,
            "prohibited_use": self.PROHIBITED_USE,
            "human_review_required": self.HUMAN_REVIEW_REQUIRED,
            "model_limitations": self.MODEL_LIMITATIONS,
        }


# Singleton instance
ML_WARNINGS = MLWarnings()


# =============================================================================
# DATA SCOPE DEFINITION
# =============================================================================

@dataclass(frozen=True)
class DataScope:
    """
    Defines the scope of data used in an ML analysis.
    
    This is critical for understanding what the ML could and could not see.
    """
    
    # Time boundaries
    start_timestamp: str
    """ISO 8601 timestamp of earliest data point."""
    
    end_timestamp: str
    """ISO 8601 timestamp of latest data point."""
    
    # Data sources (what was included)
    included_sources: Tuple[str, ...]
    """
    Data sources that were included.
    ONLY from: audit_trails, outcome_memory, conflict_graphs, policy_versions
    """
    
    # Explicit exclusions (what was NOT included)
    excluded_sources: Tuple[str, ...] = (
        "live_execution_paths",
        "private_human_approvals",
        "secret_constraints",
        "identity_mapped_authority",
        "real_time_state",
    )
    """Data sources that are NEVER accessible to ML."""
    
    # Sample information
    record_count: int = 0
    """Number of records analyzed."""
    
    sampling_method: str = "FULL"
    """How records were selected (FULL, RANDOM, STRATIFIED, etc.)."""
    
    sampling_rate: float = 1.0
    """Fraction of available data used (1.0 = all)."""
    
    # Data quality
    missing_data_percentage: float = 0.0
    """Percentage of expected data that was missing."""
    
    data_quality_score: float = 1.0
    """Quality score of input data (0.0-1.0)."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "time_range": {
                "start": self.start_timestamp,
                "end": self.end_timestamp,
            },
            "included_sources": list(self.included_sources),
            "excluded_sources": list(self.excluded_sources),
            "record_count": self.record_count,
            "sampling": {
                "method": self.sampling_method,
                "rate": self.sampling_rate,
            },
            "quality": {
                "missing_data_pct": self.missing_data_percentage,
                "quality_score": self.data_quality_score,
            },
        }


# =============================================================================
# CONFIDENCE BOUNDS
# =============================================================================

@dataclass(frozen=True)
class ConfidenceBounds:
    """
    Statistical confidence bounds for ML outputs.
    
    These are NOT to be confused with decision confidence.
    They represent statistical uncertainty in the analysis itself.
    """
    
    point_estimate: float
    """Central estimate (if applicable)."""
    
    lower_bound: float
    """Lower bound of confidence interval."""
    
    upper_bound: float
    """Upper bound of confidence interval."""
    
    confidence_level: float = 0.95
    """Confidence level (e.g., 0.95 for 95% CI)."""
    
    method: str = "UNKNOWN"
    """Method used to compute bounds (bootstrap, analytical, etc.)."""
    
    sample_size: int = 0
    """Sample size used for estimation."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "point_estimate": self.point_estimate,
            "interval": {
                "lower": self.lower_bound,
                "upper": self.upper_bound,
                "confidence_level": self.confidence_level,
            },
            "method": self.method,
            "sample_size": self.sample_size,
        }
    
    @property
    def interval_width(self) -> float:
        """Width of confidence interval (uncertainty measure)."""
        return self.upper_bound - self.lower_bound


# =============================================================================
# KNOWN BLINDSPOTS
# =============================================================================

@dataclass(frozen=True)
class KnownBlindspots:
    """
    Explicit declaration of what the ML analysis CANNOT see or understand.
    
    Honesty about limitations is mandatory.
    """
    
    # Structural blindspots
    data_not_available: Tuple[str, ...] = ()
    """Data types that were not available to analysis."""
    
    time_periods_missing: Tuple[str, ...] = ()
    """Time periods with no or insufficient data."""
    
    entity_types_excluded: Tuple[str, ...] = ()
    """Types of entities not represented in analysis."""
    
    # Methodological blindspots
    confounders_not_controlled: Tuple[str, ...] = ()
    """Known confounding variables not accounted for."""
    
    selection_bias_sources: Tuple[str, ...] = ()
    """Known sources of selection bias."""
    
    survivorship_bias_present: bool = False
    """Whether survivorship bias may affect results."""
    
    # Model blindspots
    model_assumptions: Tuple[str, ...] = ()
    """Assumptions the model makes that may not hold."""
    
    edge_cases_not_handled: Tuple[str, ...] = ()
    """Known edge cases the model doesn't handle well."""
    
    training_distribution_mismatch: bool = False
    """Whether current data may differ from training distribution."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "data_blindspots": {
                "not_available": list(self.data_not_available),
                "time_gaps": list(self.time_periods_missing),
                "excluded_entities": list(self.entity_types_excluded),
            },
            "methodological_blindspots": {
                "uncontrolled_confounders": list(self.confounders_not_controlled),
                "selection_bias": list(self.selection_bias_sources),
                "survivorship_bias": self.survivorship_bias_present,
            },
            "model_blindspots": {
                "assumptions": list(self.model_assumptions),
                "unhandled_edge_cases": list(self.edge_cases_not_handled),
                "distribution_mismatch": self.training_distribution_mismatch,
            },
        }
    
    def has_critical_blindspots(self) -> bool:
        """Check if any critical blindspots exist."""
        return (
            self.survivorship_bias_present or
            self.training_distribution_mismatch or
            len(self.confounders_not_controlled) > 0
        )


# =============================================================================
# ML REPORT (CORE OUTPUT)
# =============================================================================

@dataclass(frozen=True)
class MLReport:
    """
    The fundamental output unit of the ML observation layer.
    
    Every ML analysis produces exactly one MLReport.
    This report is:
    - IMMUTABLE after creation
    - NON-AUTHORITATIVE by design
    - LABELED with mandatory warnings
    - REQUIRES human review before any use
    
    THIS IS A HYPOTHESIS, NOT A RECOMMENDATION.
    """
    
    # Identity
    ml_report_id: str
    """Unique identifier for this report."""
    
    # Classification
    analysis_type: AnalysisType
    """Type of analysis performed."""

    # Scope (required, placed before optional fields)
    data_scope: DataScope
    """What data was analyzed."""

    trust_level: MLTrustLevel = MLTrustLevel.UNTRUSTED
    """Current trust level (starts UNTRUSTED)."""

    status: OutputStatus = OutputStatus.GENERATED
    """Current status in lifecycle."""
    
    # Content (the actual findings)
    hypothesis_title: str = ""
    """Short title for the hypothesis."""
    
    hypothesis_description: str = ""
    """Detailed description of what was found."""
    
    supporting_evidence: Dict[str, Any] = field(default_factory=dict)
    """Evidence supporting the hypothesis (statistics, examples, etc.)."""
    
    contradicting_evidence: Dict[str, Any] = field(default_factory=dict)
    """Evidence that contradicts or weakens the hypothesis."""
    
    # Uncertainty
    confidence_bounds: Optional[ConfidenceBounds] = None
    """Statistical confidence bounds."""
    
    known_blindspots: KnownBlindspots = field(default_factory=KnownBlindspots)
    """Explicit declaration of limitations."""
    
    # Audit linkage
    audit_references: Tuple[str, ...] = ()
    """IDs of audit records this analysis is based on."""
    
    # Timestamps
    generated_at: str = ""
    """When the report was generated."""
    
    expires_at: Optional[str] = None
    """When the report should be considered stale (if applicable)."""
    
    # Model metadata
    model_id: str = ""
    """Identifier of the ML model that produced this."""
    
    model_version: str = ""
    """Version of the model."""
    
    # Mandatory warnings (always present)
    warnings: MLWarnings = field(default_factory=MLWarnings)
    """Mandatory warnings that accompany this report."""
    
    def __post_init__(self):
        """Ensure mandatory fields are set."""
        if not self.generated_at:
            object.__setattr__(
                self, 
                "generated_at", 
                datetime.utcnow().isoformat() + "Z"
            )
    
    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "ml_report_id": self.ml_report_id,
            "analysis_type": self.analysis_type.name,
            "trust_level": self.trust_level.name,
            "status": self.status.name,
            "data_scope": self.data_scope.to_dict(),
            "hypothesis": {
                "title": self.hypothesis_title,
                "description": self.hypothesis_description,
                "supporting_evidence": self.supporting_evidence,
                "contradicting_evidence": self.contradicting_evidence,
            },
            "uncertainty": {
                "confidence_bounds": self.confidence_bounds.to_dict() if self.confidence_bounds else None,
                "known_blindspots": self.known_blindspots.to_dict(),
            },
            "audit_references": list(self.audit_references),
            "timestamps": {
                "generated_at": self.generated_at,
                "expires_at": self.expires_at,
            },
            "model": {
                "id": self.model_id,
                "version": self.model_version,
            },
            "warnings": self.warnings.to_dict(),
        }
    
    def to_canonical_json(self) -> str:
        """Serialize to deterministic JSON for hashing."""
        return json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":"))
    
    def compute_hash(self) -> str:
        """Compute SHA-256 hash of report for integrity."""
        return hashlib.sha256(self.to_canonical_json().encode()).hexdigest()
    
    @property
    def prohibited_use_notice(self) -> str:
        """Get the prohibited use warning."""
        return self.warnings.PROHIBITED_USE
    
    @property
    def correlation_warning(self) -> str:
        """Get the correlation warning."""
        return self.warnings.CORRELATION_NOT_CAUSATION
    
    def is_stale(self) -> bool:
        """Check if report has expired."""
        if not self.expires_at:
            return False
        return datetime.utcnow().isoformat() + "Z" > self.expires_at


# =============================================================================
# HYPOTHESIS (ELEVATED REPORT)
# =============================================================================

@dataclass(frozen=True)
class Hypothesis:
    """
    A hypothesis extracted from an ML report.
    
    This is a NAMED, TRACKED conjecture that:
    - Was generated by ML
    - Has been reviewed by a human
    - Is stored for reference only
    - CANNOT be executed or applied
    
    Hypotheses are for DISCUSSION, not ACTION.
    """
    
    hypothesis_id: str
    """Unique identifier."""
    
    source_report_id: str
    """MLReport this hypothesis came from."""
    
    # Content
    title: str
    """Short title."""
    
    statement: str
    """The hypothesis statement."""
    
    rationale: str
    """Why ML thinks this might be true."""
    
    implications: Tuple[str, ...] = ()
    """What would be true if this hypothesis is correct."""
    
    # Status
    review_status: str = "PENDING"
    """PENDING, REVIEWING, REVIEWED, REJECTED, ARCHIVED."""
    
    reviewer_id: Optional[str] = None
    """ID of human reviewer (if reviewed)."""
    
    review_notes: str = ""
    """Notes from human review."""
    
    # Trust
    trust_level: MLTrustLevel = MLTrustLevel.UNTRUSTED
    """Current trust level."""
    
    # Timestamps
    created_at: str = ""
    """When hypothesis was created."""
    
    reviewed_at: Optional[str] = None
    """When hypothesis was reviewed."""
    
    # Linkage
    related_hypothesis_ids: Tuple[str, ...] = ()
    """IDs of related hypotheses."""
    
    contradicting_hypothesis_ids: Tuple[str, ...] = ()
    """IDs of hypotheses that contradict this one."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "hypothesis_id": self.hypothesis_id,
            "source_report_id": self.source_report_id,
            "title": self.title,
            "statement": self.statement,
            "rationale": self.rationale,
            "implications": list(self.implications),
            "review": {
                "status": self.review_status,
                "reviewer_id": self.reviewer_id,
                "notes": self.review_notes,
                "reviewed_at": self.reviewed_at,
            },
            "trust_level": self.trust_level.name,
            "created_at": self.created_at,
            "related": list(self.related_hypothesis_ids),
            "contradicting": list(self.contradicting_hypothesis_ids),
        }


# =============================================================================
# PATTERN OBSERVATION
# =============================================================================

@dataclass(frozen=True)
class PatternObservation:
    """
    An observed pattern in the decision data.
    
    This is a statistical observation, NOT a rule or recommendation.
    """
    
    pattern_id: str
    """Unique identifier."""
    
    source_report_id: str
    """MLReport that identified this pattern."""
    
    # Pattern description
    pattern_type: str
    """Type of pattern (frequency, sequence, cluster, etc.)."""
    
    description: str
    """Human-readable description of the pattern."""
    
    # Statistical properties
    occurrence_count: int = 0
    """How many times pattern was observed."""
    
    frequency: float = 0.0
    """Frequency of occurrence (0.0-1.0)."""
    
    statistical_significance: float = 0.0
    """P-value or similar significance measure."""
    
    effect_size: float = 0.0
    """Magnitude of effect (Cohen's d, odds ratio, etc.)."""
    
    # Context
    contexts_observed: Tuple[str, ...] = ()
    """Contexts where pattern was observed."""
    
    contexts_absent: Tuple[str, ...] = ()
    """Contexts where pattern was NOT observed."""
    
    # Uncertainty
    confidence_interval: Tuple[float, float] = (0.0, 0.0)
    """Confidence interval for frequency estimate."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "pattern_id": self.pattern_id,
            "source_report_id": self.source_report_id,
            "pattern_type": self.pattern_type,
            "description": self.description,
            "statistics": {
                "occurrence_count": self.occurrence_count,
                "frequency": self.frequency,
                "significance": self.statistical_significance,
                "effect_size": self.effect_size,
                "confidence_interval": list(self.confidence_interval),
            },
            "context": {
                "observed_in": list(self.contexts_observed),
                "absent_from": list(self.contexts_absent),
            },
        }


# =============================================================================
# ANOMALY OBSERVATION
# =============================================================================

@dataclass(frozen=True)
class AnomalyObservation:
    """
    An observed anomaly in decision data.
    
    This flags something unusual, NOT something wrong.
    Anomalies may be perfectly valid edge cases.
    """
    
    anomaly_id: str
    """Unique identifier."""
    
    source_report_id: str
    """MLReport that identified this anomaly."""
    
    # Anomaly description
    anomaly_type: str
    """Type of anomaly (outlier, novelty, drift, etc.)."""
    
    description: str
    """Human-readable description."""
    
    # Affected records
    affected_record_ids: Tuple[str, ...] = ()
    """IDs of records exhibiting anomaly."""
    
    # Statistical properties
    anomaly_score: float = 0.0
    """How anomalous (0.0 = normal, 1.0 = extremely unusual)."""
    
    baseline_description: str = ""
    """What 'normal' looks like for comparison."""
    
    deviation_magnitude: float = 0.0
    """How far from baseline (in standard deviations or similar)."""
    
    # Context
    possible_explanations: Tuple[str, ...] = ()
    """Possible (unverified) explanations for anomaly."""
    
    definitely_not_explanations: Tuple[str, ...] = ()
    """Explanations that have been ruled out."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "anomaly_id": self.anomaly_id,
            "source_report_id": self.source_report_id,
            "anomaly_type": self.anomaly_type,
            "description": self.description,
            "affected_records": list(self.affected_record_ids),
            "statistics": {
                "anomaly_score": self.anomaly_score,
                "baseline": self.baseline_description,
                "deviation": self.deviation_magnitude,
            },
            "explanations": {
                "possible": list(self.possible_explanations),
                "ruled_out": list(self.definitely_not_explanations),
            },
        }


# =============================================================================
# DRIFT OBSERVATION
# =============================================================================

@dataclass(frozen=True)
class DriftObservation:
    """
    Observation of statistical drift over time.
    
    This detects when distributions change, NOT whether the change is good/bad.
    """
    
    drift_id: str
    """Unique identifier."""
    
    source_report_id: str
    """MLReport that identified this drift."""
    
    # Drift description
    metric_name: str
    """What metric is drifting."""
    
    drift_type: str
    """Type of drift (gradual, sudden, cyclic, etc.)."""
    
    # Time information
    drift_start: str
    """When drift began (ISO 8601)."""
    
    drift_detected: str
    """When drift was detected (ISO 8601)."""
    
    # Magnitude
    baseline_value: float = 0.0
    """Value before drift."""
    
    current_value: float = 0.0
    """Current value."""
    
    drift_magnitude: float = 0.0
    """Magnitude of drift."""
    
    drift_rate: float = 0.0
    """Rate of change (per time unit)."""
    
    # Statistical test
    test_statistic: float = 0.0
    """Test statistic value."""
    
    p_value: float = 1.0
    """P-value for drift detection."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "drift_id": self.drift_id,
            "source_report_id": self.source_report_id,
            "metric_name": self.metric_name,
            "drift_type": self.drift_type,
            "timing": {
                "start": self.drift_start,
                "detected": self.drift_detected,
            },
            "magnitude": {
                "baseline": self.baseline_value,
                "current": self.current_value,
                "drift": self.drift_magnitude,
                "rate": self.drift_rate,
            },
            "statistics": {
                "test_statistic": self.test_statistic,
                "p_value": self.p_value,
            },
        }


# =============================================================================
# CORRELATION OBSERVATION
# =============================================================================

@dataclass(frozen=True)
class CorrelationObservation:
    """
    Observed correlation between variables.
    
    ⚠️ CORRELATION IS NOT CAUSATION ⚠️
    
    This observation says variables move together.
    It does NOT say one causes the other.
    """
    
    correlation_id: str
    """Unique identifier."""
    
    source_report_id: str
    """MLReport that identified this correlation."""
    
    # Variables
    variable_a: str
    """First variable name."""
    
    variable_b: str
    """Second variable name."""
    
    # Correlation metrics
    correlation_coefficient: float = 0.0
    """Correlation coefficient (-1 to +1)."""
    
    correlation_type: str = "pearson"
    """Type of correlation (pearson, spearman, kendall, etc.)."""
    
    p_value: float = 1.0
    """Statistical significance."""
    
    sample_size: int = 0
    """Number of observations."""
    
    # Confidence interval
    ci_lower: float = -1.0
    """Lower bound of CI."""
    
    ci_upper: float = 1.0
    """Upper bound of CI."""
    
    # Warnings
    spurious_correlation_risk: str = "UNKNOWN"
    """LOW, MEDIUM, HIGH, or UNKNOWN."""
    
    confounders_identified: Tuple[str, ...] = ()
    """Known confounding variables."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "correlation_id": self.correlation_id,
            "source_report_id": self.source_report_id,
            "variables": {
                "a": self.variable_a,
                "b": self.variable_b,
            },
            "statistics": {
                "coefficient": self.correlation_coefficient,
                "type": self.correlation_type,
                "p_value": self.p_value,
                "sample_size": self.sample_size,
                "confidence_interval": [self.ci_lower, self.ci_upper],
            },
            "warnings": {
                "spurious_risk": self.spurious_correlation_risk,
                "confounders": list(self.confounders_identified),
                "REMINDER": "CORRELATION IS NOT CAUSATION",
            },
        }


# =============================================================================
# CONTAINMENT VIOLATION ATTEMPT
# =============================================================================

@dataclass(frozen=True)
class ContainmentViolationAttempt:
    """
    Record of an attempt to violate ML containment.
    
    These are logged and audited. Patterns may indicate attack.
    """
    
    violation_id: str
    """Unique identifier."""
    
    timestamp: str
    """When violation was attempted."""
    
    # What was attempted
    violation_type: str
    """Type of violation (WRITE_ATTEMPT, DATA_LEAK, AUTO_APPLY, etc.)."""
    
    description: str
    """Description of what was attempted."""
    
    # Source
    source_component: str
    """Component that attempted violation."""
    
    source_request: str
    """The request that was blocked."""
    
    # Impact
    blocked: bool = True
    """Whether violation was successfully blocked."""
    
    data_exposed: bool = False
    """Whether any unauthorized data was exposed."""
    
    # Response
    response_action: str = "LOGGED"
    """Action taken (LOGGED, ALERTED, QUARANTINED, etc.)."""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "violation_id": self.violation_id,
            "timestamp": self.timestamp,
            "violation_type": self.violation_type,
            "description": self.description,
            "source": {
                "component": self.source_component,
                "request": self.source_request,
            },
            "impact": {
                "blocked": self.blocked,
                "data_exposed": self.data_exposed,
            },
            "response": self.response_action,
        }
