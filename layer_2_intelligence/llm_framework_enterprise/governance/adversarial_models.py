"""
Adversarial Models - Threat Models and Defense Structures

This module defines data structures for detecting and neutralizing
learning poisoning attempts while preserving legitimate feedback.

DEFENSE PHILOSOPHY:
- Never discard raw observations
- Separate trust from truth
- Penalize influence, not speech
- Preserve minority reports
- Make attacks provable, not assumed

Author: ITT++ Deterministic Decision Engine - Adversarial Defense Layer
Version: 1.0.0
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import List, Dict, Set, Optional, Any
import hashlib


# ============================================================================
# THREAT TAXONOMY
# ============================================================================

class ThreatType(Enum):
    """
    Adversarial threat types.
    
    Each threat represents a different attack vector on learning integrity.
    """
    
    FEEDBACK_POISONING = "feedback_poisoning"  # Malicious/biased reporting
    SYBIL_FEEDBACK = "sybil_feedback"  # Fake independent sources
    DELAY_ATTACK = "delay_attack"  # Timing manipulation
    SELECTIVE_REPORTING = "selective_reporting"  # Cherry-picking outcomes
    COLLUSIVE_CONFIRMATION = "collusive_confirmation"  # Coordinated false reports
    REWARD_HACKING = "reward_hacking"  # Gaming confidence adjustments
    DATA_STARVATION = "data_starvation"  # Suppressing outcome visibility


class QuarantineStatus(Enum):
    """Status of feedback quarantine."""
    
    ACTIVE = "active"  # Currently in use
    QUARANTINED = "quarantined"  # Under review, influence limited
    REJECTED = "rejected"  # Confirmed attack, influence zeroed
    CLEARED = "cleared"  # Was quarantined, now cleared


class AnomalyType(Enum):
    """Types of anomalies detected in feedback."""
    
    # Statistical anomalies
    OUTLIER_TIMING = "outlier_timing"  # Unusual timing pattern
    OUTLIER_CONTENT = "outlier_content"  # Unusual content pattern
    FREQUENCY_SPIKE = "frequency_spike"  # Sudden increase in reports
    
    # Source anomalies
    SOURCE_CORRELATION = "source_correlation"  # Sources suspiciously similar
    SOURCE_DRIFT = "source_drift"  # Source identity changed
    NEW_SOURCE = "new_source"  # First observation from source
    
    # Behavioral anomalies
    BIAS_PATTERN = "bias_pattern"  # Systematic bias detected
    SELECTIVE_PATTERN = "selective_pattern"  # Only reports one outcome type
    COLLUSION_PATTERN = "collusion_pattern"  # Coordinated with others


class InfluenceCapReason(Enum):
    """Reasons for capping feedback influence."""
    
    LOW_TRUST = "low_trust"  # Source has low trust score
    ANOMALY_DETECTED = "anomaly_detected"  # Anomalies in feedback
    QUARANTINED = "quarantined"  # Feedback is quarantined
    COLD_START = "cold_start"  # New source, limited trust
    RATE_LIMITED = "rate_limited"  # Too many reports too fast


# ============================================================================
# FEEDBACK IDENTITY AND TRUST
# ============================================================================

@dataclass(frozen=True)
class FeedbackSource:
    """
    Identity and metadata for a feedback source.
    
    DESIGN PRINCIPLE:
    Sources are tracked, not trusted. Trust is earned dynamically.
    """
    
    source_id: str
    source_type: str  # "agent", "sensor", "user", "system"
    
    # Registration
    first_seen: datetime
    last_seen: datetime
    
    # Identity fingerprint
    identity_hash: str  # Hash of source characteristics
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TrustScore:
    """
    Dynamic trust score for a feedback source.
    
    DESIGN PRINCIPLE:
    Trust is DYNAMIC, not static. It decays and recovers based on behavior.
    """
    
    # Current trust
    trust_value: float  # 0.0 = no trust, 1.0 = full trust
    
    # Trust components
    accuracy_component: float = 0.5
    consistency_component: float = 0.5
    timeliness_component: float = 0.5
    diversity_component: float = 0.5
    
    # History
    total_feedback_count: int = 0
    correct_feedback_count: int = 0
    incorrect_feedback_count: int = 0
    unverified_feedback_count: int = 0
    
    # Decay
    last_decay_timestamp: datetime = field(default_factory=datetime.utcnow)
    decay_rate: float = 0.01  # Per day
    
    # Bounds
    min_trust: float = 0.0
    max_trust: float = 1.0
    
    def compute_trust_value(self) -> float:
        """Compute overall trust from components."""
        components = [
            self.accuracy_component,
            self.consistency_component,
            self.timeliness_component,
            self.diversity_component,
        ]
        return max(self.min_trust, min(self.max_trust, sum(components) / len(components)))


@dataclass(frozen=True)
class CorrelationCluster:
    """
    Group of correlated feedback sources.
    
    DESIGN PRINCIPLE:
    Correlation ≠ collusion. We detect correlation, humans decide if it's suspicious.
    """
    
    cluster_id: str
    cluster_timestamp: datetime
    
    # Members
    source_ids: List[str]
    
    # Correlation metrics
    content_similarity: float  # How similar are their reports?
    temporal_correlation: float  # Do they report at same time?
    behavioral_similarity: float  # Do they behave similarly?
    
    # Aggregate correlation
    overall_correlation: float
    
    # Flags
    suspicious: bool = False
    review_required: bool = False
    
    # Justification
    correlation_evidence: Dict[str, Any] = field(default_factory=dict)


# ============================================================================
# FEEDBACK ANALYSIS STRUCTURES
# ============================================================================

@dataclass(frozen=True)
class AnomalyFlag:
    """
    Detected anomaly in feedback.
    
    DESIGN PRINCIPLE:
    Anomalies are FLAGGED, not censored. Humans review, system suggests.
    """
    
    flag_id: str
    flag_timestamp: datetime
    
    # What anomaly?
    anomaly_type: AnomalyType
    
    # Where?
    feedback_id: str
    source_id: str
    
    # Severity
    severity: float  # 0.0-1.0
    
    # Evidence
    evidence: Dict[str, Any]
    
    # Context
    baseline_value: Optional[float] = None
    observed_value: Optional[float] = None
    deviation_magnitude: Optional[float] = None


@dataclass(frozen=True)
class FeedbackAnalysis:
    """
    Complete analysis of a feedback event.
    
    This is the PRIMARY output of feedback analysis.
    """
    
    # Identity
    analysis_id: str
    analysis_timestamp: datetime
    
    # Subject
    feedback_id: str
    source_id: str
    
    # Trust
    trust_score: float  # Current trust of source
    
    # Anomalies
    anomaly_flags: List[AnomalyFlag]
    has_anomalies: bool
    
    # Correlation
    correlation_cluster_id: Optional[str] = None
    cluster_suspicious: bool = False
    
    # Influence
    base_influence: float = 1.0  # Without caps
    influence_cap: float = 1.0  # Applied cap (0.0-1.0)
    final_influence: float = 1.0  # base * cap
    influence_cap_reasons: List[InfluenceCapReason] = field(default_factory=list)
    
    # Quarantine
    quarantine_status: QuarantineStatus = QuarantineStatus.ACTIVE
    quarantine_reason: Optional[str] = None
    
    # Review
    review_required: bool = False
    review_priority: float = 0.0  # 0.0-1.0
    
    # Audit
    audit_reference: str = ""


@dataclass
class QuarantinedFeedback:
    """
    Feedback placed in quarantine pending review.
    
    DESIGN PRINCIPLE:
    Quarantine LIMITS INFLUENCE, it doesn't delete data.
    """
    
    # Identity
    quarantine_id: str
    quarantine_timestamp: datetime
    
    # Subject
    feedback_id: str
    source_id: str
    
    # Reason
    threat_type: ThreatType
    quarantine_reason: str
    evidence: Dict[str, Any]
    
    # Status
    status: QuarantineStatus = QuarantineStatus.QUARANTINED
    
    # Influence during quarantine
    influence_during_quarantine: float = 0.1  # 10% influence while quarantined
    
    # Review
    review_required: bool = True
    reviewed: bool = False
    review_timestamp: Optional[datetime] = None
    reviewer_id: Optional[str] = None
    review_decision: Optional[str] = None  # "cleared", "rejected", "escalated"
    review_justification: Optional[str] = None
    
    # Release conditions
    auto_release_after: Optional[timedelta] = None
    release_timestamp: Optional[datetime] = None


# ============================================================================
# ATTACK DETECTION STRUCTURES
# ============================================================================

@dataclass(frozen=True)
class DetectedAttack:
    """
    Confirmed or suspected attack on learning integrity.
    
    DESIGN PRINCIPLE:
    Attacks are DETECTED, not assumed. Evidence is required.
    """
    
    # Identity
    attack_id: str
    detection_timestamp: datetime
    
    # Threat
    threat_type: ThreatType
    confidence: float  # How confident are we this is an attack? (0.0-1.0)
    
    # Scope
    affected_feedback_ids: List[str]
    affected_source_ids: List[str]
    
    # Evidence
    evidence: Dict[str, Any]
    detection_method: str
    
    # Impact
    potential_damage: float  # How much could this corrupt learning? (0.0-1.0)
    mitigated: bool = False
    mitigation_strategy: Optional[str] = None
    
    # Attribution
    likely_coordinated: bool = False
    coordination_cluster_id: Optional[str] = None


@dataclass
class AttackMitigation:
    """
    Actions taken to neutralize a detected attack.
    
    DESIGN PRINCIPLE:
    Mitigation LIMITS DAMAGE, it doesn't rewrite history.
    """
    
    # Identity
    mitigation_id: str
    mitigation_timestamp: datetime
    
    # Target
    attack_id: str
    
    # Actions taken
    actions: List[str]  # "quarantine_feedback", "cap_influence", "flag_review", etc.
    
    # Influence adjustments
    source_influence_adjustments: Dict[str, float]  # source_id -> new influence cap
    
    # Effectiveness
    damage_prevented: float  # Estimated damage prevented (0.0-1.0)
    
    # Audit
    mitigation_justification: str
    audit_trail: List[str]


# ============================================================================
# DEFENSE CONFIGURATION
# ============================================================================

@dataclass
class DefenseConfig:
    """
    Configuration for adversarial defense mechanisms.
    
    DESIGN PRINCIPLE:
    Thresholds are EXPLICIT and TUNABLE, not hidden.
    """
    
    # Trust configuration
    initial_trust: float = 0.5  # Trust for new sources
    trust_decay_rate: float = 0.01  # Per day
    trust_recovery_rate: float = 0.05  # Per correct feedback
    min_trust_threshold: float = 0.1  # Below this, heavy influence cap
    
    # Anomaly detection thresholds
    outlier_threshold: float = 3.0  # Standard deviations
    frequency_spike_threshold: float = 5.0  # X times normal rate
    correlation_threshold: float = 0.8  # Correlation > this is suspicious
    
    # Influence caps
    cold_start_influence_cap: float = 0.3  # New sources limited to 30%
    low_trust_influence_cap: float = 0.2  # Low trust sources limited to 20%
    quarantined_influence_cap: float = 0.1  # Quarantined limited to 10%
    anomaly_influence_cap: float = 0.5  # Anomalous feedback limited to 50%
    
    # Quarantine configuration
    auto_quarantine_threshold: float = 0.8  # Attack confidence > this = auto quarantine
    quarantine_duration_days: int = 7  # Auto-release after this many days
    review_priority_threshold: float = 0.7  # Priority > this = urgent review
    
    # Rate limiting
    max_feedback_per_hour: int = 100  # Per source
    max_feedback_per_day: int = 1000  # Per source
    
    # Cluster detection
    min_cluster_size: int = 2  # Minimum sources to form cluster
    cluster_similarity_threshold: float = 0.75  # Similarity > this = clustered
    
    # Attack detection
    min_evidence_for_attack: int = 3  # Minimum pieces of evidence
    attack_confidence_threshold: float = 0.7  # Confidence > this = confirmed attack


# Default configurations
PARANOID_DEFENSE = DefenseConfig(
    initial_trust=0.3,
    trust_decay_rate=0.02,
    min_trust_threshold=0.2,
    cold_start_influence_cap=0.2,
    low_trust_influence_cap=0.1,
    quarantined_influence_cap=0.05,
    auto_quarantine_threshold=0.6,
)

BALANCED_DEFENSE = DefenseConfig(
    initial_trust=0.5,
    trust_decay_rate=0.01,
    min_trust_threshold=0.1,
    cold_start_influence_cap=0.3,
    low_trust_influence_cap=0.2,
    quarantined_influence_cap=0.1,
    auto_quarantine_threshold=0.8,
)

PERMISSIVE_DEFENSE = DefenseConfig(
    initial_trust=0.7,
    trust_decay_rate=0.005,
    min_trust_threshold=0.05,
    cold_start_influence_cap=0.5,
    low_trust_influence_cap=0.3,
    quarantined_influence_cap=0.2,
    auto_quarantine_threshold=0.9,
)


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def generate_feedback_analysis_id(feedback_id: str, timestamp: datetime) -> str:
    """Generate unique ID for feedback analysis."""
    content = f"{feedback_id}_{timestamp.isoformat()}"
    hash_obj = hashlib.sha256(content.encode())
    return f"analysis_{hash_obj.hexdigest()[:16]}"


def generate_quarantine_id(feedback_id: str, timestamp: datetime) -> str:
    """Generate unique ID for quarantine record."""
    content = f"quarantine_{feedback_id}_{timestamp.isoformat()}"
    hash_obj = hashlib.sha256(content.encode())
    return f"quar_{hash_obj.hexdigest()[:16]}"


def generate_attack_id(threat_type: ThreatType, timestamp: datetime) -> str:
    """Generate unique ID for detected attack."""
    content = f"attack_{threat_type.value}_{timestamp.isoformat()}"
    hash_obj = hashlib.sha256(content.encode())
    return f"attack_{hash_obj.hexdigest()[:16]}"


def generate_cluster_id(source_ids: List[str], timestamp: datetime) -> str:
    """Generate unique ID for correlation cluster."""
    sorted_sources = sorted(source_ids)
    content = f"cluster_{'_'.join(sorted_sources)}_{timestamp.isoformat()}"
    hash_obj = hashlib.sha256(content.encode())
    return f"cluster_{hash_obj.hexdigest()[:16]}"


def compute_influence_cap(
    trust_score: float,
    has_anomalies: bool,
    is_new_source: bool,
    is_quarantined: bool,
    config: DefenseConfig
) -> float:
    """
    Compute influence cap based on multiple factors.
    
    Returns:
        Influence multiplier (0.0-1.0)
    """
    cap = 1.0
    
    # Cold start penalty
    if is_new_source:
        cap = min(cap, config.cold_start_influence_cap)
    
    # Low trust penalty
    if trust_score < config.min_trust_threshold:
        cap = min(cap, config.low_trust_influence_cap)
    
    # Anomaly penalty
    if has_anomalies:
        cap = min(cap, config.anomaly_influence_cap)
    
    # Quarantine penalty
    if is_quarantined:
        cap = min(cap, config.quarantined_influence_cap)
    
    return cap


def apply_trust_decay(
    trust_score: TrustScore,
    current_time: datetime,
    config: DefenseConfig
) -> float:
    """
    Apply time-based trust decay.
    
    DESIGN PRINCIPLE:
    Trust decays over time to prevent stale trust from old good behavior.
    """
    time_since_last_decay = current_time - trust_score.last_decay_timestamp
    days_elapsed = time_since_last_decay.total_seconds() / 86400.0
    
    decay_amount = config.trust_decay_rate * days_elapsed
    
    new_trust = max(
        config.min_trust_threshold,
        trust_score.trust_value - decay_amount
    )
    
    return new_trust


def compute_correlation_score(
    source1_feedback: List[Dict[str, Any]],
    source2_feedback: List[Dict[str, Any]]
) -> float:
    """
    Compute correlation between two sources.
    
    Returns:
        Correlation score (0.0-1.0)
    """
    if not source1_feedback or not source2_feedback:
        return 0.0
    
    # Simplified correlation: overlap in timing and content
    # In production, this would be more sophisticated
    
    # Temporal correlation
    times1 = [f['timestamp'] for f in source1_feedback if 'timestamp' in f]
    times2 = [f['timestamp'] for f in source2_feedback if 'timestamp' in f]
    
    if not times1 or not times2:
        temporal_correlation = 0.0
    else:
        # Check if reports cluster in time
        temporal_correlation = 0.5  # Placeholder
    
    # Content correlation
    content1 = [f['outcome'] for f in source1_feedback if 'outcome' in f]
    content2 = [f['outcome'] for f in source2_feedback if 'outcome' in f]
    
    if not content1 or not content2:
        content_correlation = 0.0
    else:
        # Check if they report same outcomes
        overlap = len(set(content1) & set(content2))
        content_correlation = overlap / max(len(content1), len(content2))
    
    # Overall correlation
    return (temporal_correlation + content_correlation) / 2.0
