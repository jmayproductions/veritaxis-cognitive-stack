"""
Core Scoring Framework
======================

Foundational classes for Deniability Suspicion Score (DSS), Legitimacy Score (LS),
and component metrics. All scores normalized 0-100 with confidence bands.

Formula: LS = 0.45*E_norm + 0.25*N_norm + 0.15*S_norm + 0.15*(100 - DSS)

Where:
- E_norm: Evidence Strength (0-100)
- N_norm: Narrative Cohesion (0-100)
- S_norm: Public Sentiment Veracity (0-100)
- DSS: Deniability Suspicion Score (0-100)

Thresholds:
- LS >= 60: Likely Legitimate
- LS < 60: Likely Cover-up / High Deniability
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from uuid import uuid4
import hashlib
import json


class ScoreCategory(Enum):
    """Score interpretation categories"""
    LOW = "low"
    CAUTION = "caution"
    SUSPICIOUS = "suspicious"
    HIGH = "high"
    CRITICAL = "critical"


class ReviewAction(Enum):
    """Required human review actions"""
    NONE = "none"
    JUNIOR_ANALYST = "junior_analyst_review"
    SENIOR_ANALYST = "senior_analyst_review"
    DUAL_ANALYST = "dual_analyst_confirmation"
    LEGAL_REVIEW = "legal_review_required"
    ESCALATE_URGENT = "escalate_urgent"


@dataclass
class ConfidenceBand:
    """Confidence band for probabilistic scores"""
    score: float
    lower_bound: float
    upper_bound: float
    confidence_level: float = 0.95  # Default 95% confidence
    
    def width(self) -> float:
        """Get confidence band width"""
        return self.upper_bound - self.lower_bound
    
    def is_reliable(self, threshold: float = 0.15) -> bool:
        """Check if confidence band is narrow enough"""
        return self.width() <= threshold * 100


@dataclass
class ScoreThresholds:
    """Configurable score thresholds"""
    low: Tuple[float, float] = (0, 24.99)
    caution: Tuple[float, float] = (25, 49.99)
    suspicious: Tuple[float, float] = (50, 74.99)
    high: Tuple[float, float] = (75, 89.99)
    critical: Tuple[float, float] = (90, 100)
    
    def categorize(self, score: float) -> ScoreCategory:
        """Categorize score into threshold band"""
        if self.low[0] <= score <= self.low[1]:
            return ScoreCategory.LOW
        elif self.caution[0] <= score <= self.caution[1]:
            return ScoreCategory.CAUTION
        elif self.suspicious[0] <= score <= self.suspicious[1]:
            return ScoreCategory.SUSPICIOUS
        elif self.high[0] <= score <= self.high[1]:
            return ScoreCategory.HIGH
        else:
            return ScoreCategory.CRITICAL


@dataclass
class EvidenceStrength:
    """
    Evidence Strength (E): 0-100
    
    Quantifies quality, provenance, and chain-of-custody integrity
    of physical and digital evidence.
    
    Subcomponents:
    - physical_forensics_quality: 35% (ballistics, residue, etc.)
    - digital_forensics_integrity: 30% (file hashes, metadata)
    - chain_of_custody_provenance: 20% (handling logs, certification)
    - corroborative_witness_evidence: 15% (CCTV, eyewitnesses)
    """
    
    # Subcomponent scores (0-100)
    physical_forensics_quality: float = 0.0
    digital_forensics_integrity: float = 0.0
    chain_of_custody_provenance: float = 0.0
    corroborative_witness_evidence: float = 0.0
    
    # Metadata
    missing_components: List[str] = field(default_factory=list)
    evidence_sources: List[str] = field(default_factory=list)
    
    # Weights
    WEIGHTS = {
        "physical_forensics_quality": 0.35,
        "digital_forensics_integrity": 0.30,
        "chain_of_custody_provenance": 0.20,
        "corroborative_witness_evidence": 0.15
    }
    
    def calculate_normalized(self) -> float:
        """
        Calculate Evidence Strength normalized score (E_norm)
        
        If components missing, rescale weights among present components
        """
        components = {
            "physical_forensics_quality": self.physical_forensics_quality,
            "digital_forensics_integrity": self.digital_forensics_integrity,
            "chain_of_custody_provenance": self.chain_of_custody_provenance,
            "corroborative_witness_evidence": self.corroborative_witness_evidence
        }
        
        # Filter out missing components (score == 0 and marked as missing)
        present_components = {
            k: v for k, v in components.items() 
            if k not in self.missing_components
        }
        
        if not present_components:
            return 0.0
        
        # Rescale weights
        total_weight = sum(self.WEIGHTS[k] for k in present_components.keys())
        if total_weight == 0:
            return 0.0
        
        # Weighted sum
        e_raw = sum(
            components[k] * (self.WEIGHTS[k] / total_weight)
            for k in present_components.keys()
        )
        
        # Clamp and round
        return max(0.0, min(100.0, round(e_raw, 2)))
    
    def get_confidence(self) -> float:
        """
        Evidence confidence based on component presence
        
        Returns 0.0-1.0 where 1.0 = all high-priority components present
        """
        high_priority = ["physical_forensics_quality", "digital_forensics_integrity", "chain_of_custody_provenance"]
        present_high_priority = [
            c for c in high_priority 
            if c not in self.missing_components
        ]
        return len(present_high_priority) / len(high_priority)


@dataclass
class NarrativeCohesion:
    """
    Narrative Cohesion (N): 0-100
    
    Measures internal consistency and cross-source alignment of official
    and emergent narratives over time.
    
    Subcomponents:
    - temporal_consistency: 40% (timelines aligned across sources)
    - cross_source_agreement: 35% (factual overlap across independent sources)
    - rhetorical_consistency: 15% (stable framing, no post-hoc edits)
    - edit_and_retraction_penalty: 10% (penalty for retractions/pivots)
    """
    
    # Subcomponent scores (0-100)
    temporal_consistency: float = 0.0
    cross_source_agreement: float = 0.0
    rhetorical_consistency: float = 0.0
    edit_and_retraction_penalty: float = 100.0  # 100 = no retractions, 0 = many
    
    # Metadata
    missing_components: List[str] = field(default_factory=list)
    narrative_sources: List[str] = field(default_factory=list)
    retractions_count: int = 0
    cohesion_recovery_time_hours: Optional[float] = None
    
    # Weights
    WEIGHTS = {
        "temporal_consistency": 0.40,
        "cross_source_agreement": 0.35,
        "rhetorical_consistency": 0.15,
        "edit_and_retraction_penalty": 0.10
    }
    
    def calculate_normalized(self) -> float:
        """Calculate Narrative Cohesion normalized score (N_norm)"""
        components = {
            "temporal_consistency": self.temporal_consistency,
            "cross_source_agreement": self.cross_source_agreement,
            "rhetorical_consistency": self.rhetorical_consistency,
            "edit_and_retraction_penalty": self.edit_and_retraction_penalty
        }
        
        present_components = {
            k: v for k, v in components.items() 
            if k not in self.missing_components
        }
        
        if not present_components:
            return 0.0
        
        # Rescale weights
        total_weight = sum(self.WEIGHTS[k] for k in present_components.keys())
        if total_weight == 0:
            return 0.0
        
        n_raw = sum(
            components[k] * (self.WEIGHTS[k] / total_weight)
            for k in present_components.keys()
        )
        
        return max(0.0, min(100.0, round(n_raw, 2)))


@dataclass
class PublicSentimentVeracity:
    """
    Public Sentiment Veracity (S): 0-100
    
    Estimates how public discourse aligns with verifiable evidence versus
    engineered narratives (bots, astroturfing, state media amplification).
    
    Subcomponents:
    - signal_authenticity: 45% (% of real vs bot accounts)
    - alignment_with_evidence: 30% (semantic alignment with verified facts)
    - amplification_bias: 15% (centralized vs organic discussion)
    - sentiment_valence_irrelevance: 10% (emotional claims without factual support)
    """
    
    # Subcomponent scores (0-100)
    signal_authenticity: float = 0.0
    alignment_with_evidence: float = 0.0
    amplification_bias: float = 0.0  # 100 = organic, 0 = centralized
    sentiment_valence_irrelevance: float = 100.0  # 100 = no unjustified outrage
    
    # Metadata
    missing_components: List[str] = field(default_factory=list)
    bot_ratio: float = 0.0
    data_sources: List[str] = field(default_factory=list)
    
    # Weights
    WEIGHTS = {
        "signal_authenticity": 0.45,
        "alignment_with_evidence": 0.30,
        "amplification_bias": 0.15,
        "sentiment_valence_irrelevance": 0.10
    }
    
    def calculate_normalized(self) -> float:
        """Calculate Public Sentiment Veracity normalized score (S_norm)"""
        components = {
            "signal_authenticity": self.signal_authenticity,
            "alignment_with_evidence": self.alignment_with_evidence,
            "amplification_bias": self.amplification_bias,
            "sentiment_valence_irrelevance": self.sentiment_valence_irrelevance
        }
        
        present_components = {
            k: v for k, v in components.items() 
            if k not in self.missing_components
        }
        
        if not present_components:
            return 0.0
        
        total_weight = sum(self.WEIGHTS[k] for k in present_components.keys())
        if total_weight == 0:
            return 0.0
        
        s_raw = sum(
            components[k] * (self.WEIGHTS[k] / total_weight)
            for k in present_components.keys()
        )
        
        return max(0.0, min(100.0, round(s_raw, 2)))


@dataclass
class DeniabilitySuspicionScore:
    """
    Deniability Suspicion Score (DSS): 0-100
    
    Core metric measuring evidence of plausible deniability tactics.
    
    Base components (Assassination domain):
    - evidence_gap_score: 0-40 (missing/redacted chain links)
    - narrative_anomaly_score: 0-20 (timing/rhetoric mismatches)
    - tradecraft_inconsistency_score: 0-20 (ops footprint vs claimed narrative)
    - benefit_alignment_score: 0-20 (measurable advantage indicators)
    
    Thresholds:
    - 0-24: Low suspicion
    - 25-49: Caution
    - 50-74: Suspicious
    - 75-100: Highly suspicious
    """
    
    # Component scores
    evidence_gap_score: float = 0.0  # 0-40
    narrative_anomaly_score: float = 0.0  # 0-20
    tradecraft_inconsistency_score: float = 0.0  # 0-20
    benefit_alignment_score: float = 0.0  # 0-20
    
    # Domain flag
    domain: str = "assassination"
    
    # Metadata
    detection_rules_triggered: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def calculate(self) -> float:
        """Calculate total DSS"""
        dss = (
            self.evidence_gap_score + 
            self.narrative_anomaly_score + 
            self.tradecraft_inconsistency_score + 
            self.benefit_alignment_score
        )
        return max(0.0, min(100.0, round(dss, 2)))
    
    def categorize(self) -> ScoreCategory:
        """Categorize DSS into threshold bands"""
        thresholds = ScoreThresholds(
            low=(0, 24),
            caution=(25, 49),
            suspicious=(50, 74),
            high=(75, 100),
            critical=(90, 100)  # Optional critical band
        )
        return thresholds.categorize(self.calculate())
    
    def to_dict(self) -> Dict[str, Any]:
        """Export to dictionary"""
        return {
            "domain": self.domain,
            "dss_total": self.calculate(),
            "category": self.categorize().value,
            "components": {
                "evidence_gap": self.evidence_gap_score,
                "narrative_anomaly": self.narrative_anomaly_score,
                "tradecraft_inconsistency": self.tradecraft_inconsistency_score,
                "benefit_alignment": self.benefit_alignment_score
            },
            "rules_triggered": self.detection_rules_triggered,
            "timestamp": self.timestamp.isoformat()
        }


@dataclass
class LegitimacyScore:
    """
    Legitimacy Score (LS): 0-100
    
    Single composite score estimating likelihood that publicly available
    evidence + narratives reflect legitimate (non-coverup) account.
    
    Formula: LS = 0.45*E_norm + 0.25*N_norm + 0.15*S_norm + 0.15*(100 - DSS)
    
    Thresholds:
    - LS >= 60: Likely Legitimate
    - LS < 60: Likely Cover-up / High Deniability
    """
    
    # Component objects
    evidence_strength: EvidenceStrength
    narrative_cohesion: NarrativeCohesion
    public_sentiment: PublicSentimentVeracity
    deniability_score: DeniabilitySuspicionScore
    
    # Weights (default formula from spec)
    weight_evidence: float = 0.45
    weight_narrative: float = 0.25
    weight_sentiment: float = 0.15
    weight_deniability: float = 0.15
    
    # Metadata
    case_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)
    
    def calculate(self) -> float:
        """
        Calculate Legitimacy Score
        
        Returns: LS (0-100)
        """
        e_norm = self.evidence_strength.calculate_normalized()
        n_norm = self.narrative_cohesion.calculate_normalized()
        s_norm = self.public_sentiment.calculate_normalized()
        dss = self.deniability_score.calculate()
        
        ls_raw = (
            self.weight_evidence * e_norm +
            self.weight_narrative * n_norm +
            self.weight_sentiment * s_norm +
            self.weight_deniability * (100 - dss)
        )
        
        return max(0.0, min(100.0, round(ls_raw, 2)))
    
    def get_confidence_band(self) -> ConfidenceBand:
        """
        Calculate confidence band based on missing signals
        
        Confidence degrades with missing high-priority components
        """
        evidence_confidence = self.evidence_strength.get_confidence()
        
        # Count missing signals across all components
        total_missing = len(
            self.evidence_strength.missing_components +
            self.narrative_cohesion.missing_components +
            self.public_sentiment.missing_components
        )
        
        missing_signal_penalty = min(total_missing * 5, 30)  # Max 30% penalty
        
        confidence_level = min(evidence_confidence, 1.0 - (missing_signal_penalty / 100))
        
        # Calculate bounds (±15% default, wider if low confidence)
        ls = self.calculate()
        band_width = 15 * (1 + (1 - confidence_level))  # Wider band if less confident
        
        return ConfidenceBand(
            score=ls,
            lower_bound=max(0, ls - band_width),
            upper_bound=min(100, ls + band_width),
            confidence_level=confidence_level
        )
    
    def interpret(self) -> str:
        """Interpret LS threshold"""
        ls = self.calculate()
        if ls >= 60:
            return "Likely Legitimate"
        else:
            return "Likely Cover-up / High Deniability"
    
    def get_review_action(self) -> ReviewAction:
        """Determine required human review action"""
        ls = self.calculate()
        dss = self.deniability_score.calculate()
        
        if ls < 40 or dss > 75:
            return ReviewAction.ESCALATE_URGENT
        elif 40 <= ls < 60 or dss > 50:
            return ReviewAction.DUAL_ANALYST
        elif 60 <= ls < 70:
            return ReviewAction.SENIOR_ANALYST
        else:
            return ReviewAction.JUNIOR_ANALYST
    
    def generate_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive legitimacy analysis report
        
        Includes LS, component breakdown, confidence band, interpretation,
        and required review action.
        """
        ls = self.calculate()
        confidence = self.get_confidence_band()
        
        return {
            "case_id": self.case_id,
            "timestamp": self.timestamp.isoformat(),
            "legitimacy_score": ls,
            "interpretation": self.interpret(),
            "confidence_band": {
                "lower": confidence.lower_bound,
                "upper": confidence.upper_bound,
                "width": confidence.width(),
                "confidence_level": confidence.confidence_level,
                "reliable": confidence.is_reliable()
            },
            "components": {
                "evidence_strength": {
                    "score": self.evidence_strength.calculate_normalized(),
                    "weight": self.weight_evidence,
                    "contribution": self.weight_evidence * self.evidence_strength.calculate_normalized()
                },
                "narrative_cohesion": {
                    "score": self.narrative_cohesion.calculate_normalized(),
                    "weight": self.weight_narrative,
                    "contribution": self.weight_narrative * self.narrative_cohesion.calculate_normalized()
                },
                "public_sentiment": {
                    "score": self.public_sentiment.calculate_normalized(),
                    "weight": self.weight_sentiment,
                    "contribution": self.weight_sentiment * self.public_sentiment.calculate_normalized()
                },
                "deniability_suspicion": {
                    "score": self.deniability_score.calculate(),
                    "inverted_score": 100 - self.deniability_score.calculate(),
                    "weight": self.weight_deniability,
                    "contribution": self.weight_deniability * (100 - self.deniability_score.calculate())
                }
            },
            "deniability_details": self.deniability_score.to_dict(),
            "review_action": self.get_review_action().value,
            "provenance_hash": self._generate_provenance_hash()
        }
    
    def _generate_provenance_hash(self) -> str:
        """Generate SHA-512 hash for audit trail"""
        report = self.generate_report()
        report_json = json.dumps(report, sort_keys=True)
        return hashlib.sha512(report_json.encode()).hexdigest()


@dataclass
class HumanReviewGate:
    """
    Human review gate enforcement
    
    Ensures high-suspicion cases require analyst confirmation before
    public dissemination.
    """
    
    case_id: str
    legitimacy_score: float
    deniability_score: float
    required_action: ReviewAction
    
    # Review tracking
    reviewed: bool = False
    reviewer_id: Optional[str] = None
    review_timestamp: Optional[datetime] = None
    review_notes: str = ""
    approved_for_publication: bool = False
    
    def can_publish(self) -> bool:
        """Check if case cleared for publication"""
        if self.legitimacy_score >= 80:
            return True  # High LS can proceed with routine review
        
        if self.required_action in [ReviewAction.DUAL_ANALYST, ReviewAction.ESCALATE_URGENT]:
            return self.reviewed and self.approved_for_publication
        
        return True
    
    def record_review(
        self,
        reviewer_id: str,
        approved: bool,
        notes: str = ""
    ):
        """Record human review decision"""
        self.reviewed = True
        self.reviewer_id = reviewer_id
        self.review_timestamp = datetime.now()
        self.approved_for_publication = approved
        self.review_notes = notes
