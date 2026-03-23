"""
Feedback Analyzer - Detection Algorithms for Adversarial Feedback

This module implements algorithms to detect learning poisoning attempts
while preserving legitimate feedback and minority reports.

DETECTION PHILOSOPHY:
- Detect patterns, not intent
- Flag for review, don't auto-censor
- Preserve all raw data
- Make detection provable with evidence

Author: ITT++ Deterministic Decision Engine - Adversarial Defense Layer
Version: 1.0.0
"""

from typing import List, Dict, Set, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import math

from .adversarial_models import (
    ThreatType,
    QuarantineStatus,
    AnomalyType,
    InfluenceCapReason,
    FeedbackSource,
    TrustScore,
    CorrelationCluster,
    AnomalyFlag,
    FeedbackAnalysis,
    QuarantinedFeedback,
    DetectedAttack,
    DefenseConfig,
    BALANCED_DEFENSE,
    generate_feedback_analysis_id,
    generate_quarantine_id,
    generate_attack_id,
    generate_cluster_id,
    compute_influence_cap,
    apply_trust_decay,
    compute_correlation_score,
)

from .learning_models import (
    ObservedOutcome,
    OutcomeType,
)


# ============================================================================
# SOURCE TRACKING
# ============================================================================

class SourceTracker:
    """
    Tracks feedback sources and their trust scores.
    
    DESIGN PRINCIPLE:
    All sources start neutral. Trust is earned through consistent accuracy.
    """
    
    def __init__(self, config: DefenseConfig = BALANCED_DEFENSE):
        self.config = config
        self.sources: Dict[str, FeedbackSource] = {}
        self.trust_scores: Dict[str, TrustScore] = {}
        self.source_history: Dict[str, List[Dict]] = defaultdict(list)
    
    def register_source(
        self,
        source_id: str,
        source_type: str,
        identity_hash: str,
        metadata: Optional[Dict] = None
    ) -> FeedbackSource:
        """Register a new feedback source."""
        if source_id in self.sources:
            # Update last_seen
            return self.sources[source_id]
        
        now = datetime.utcnow()
        
        source = FeedbackSource(
            source_id=source_id,
            source_type=source_type,
            first_seen=now,
            last_seen=now,
            identity_hash=identity_hash,
            metadata=metadata or {},
        )
        
        self.sources[source_id] = source
        
        # Initialize trust
        self.trust_scores[source_id] = TrustScore(
            trust_value=self.config.initial_trust,
            accuracy_component=self.config.initial_trust,
            consistency_component=self.config.initial_trust,
            timeliness_component=self.config.initial_trust,
            diversity_component=self.config.initial_trust,
        )
        
        return source
    
    def get_trust_score(self, source_id: str) -> Optional[TrustScore]:
        """Get current trust score for source."""
        if source_id not in self.trust_scores:
            return None
        
        # Apply decay
        trust = self.trust_scores[source_id]
        decayed_value = apply_trust_decay(trust, datetime.utcnow(), self.config)
        
        # Update trust value
        trust.trust_value = decayed_value
        trust.last_decay_timestamp = datetime.utcnow()
        
        return trust
    
    def update_trust(
        self,
        source_id: str,
        feedback_correct: bool,
        feedback_timely: bool = True
    ):
        """Update trust based on feedback accuracy."""
        if source_id not in self.trust_scores:
            return
        
        trust = self.trust_scores[source_id]
        
        # Update counts
        trust.total_feedback_count += 1
        if feedback_correct:
            trust.correct_feedback_count += 1
            # Increase trust
            trust.accuracy_component = min(
                1.0,
                trust.accuracy_component + self.config.trust_recovery_rate
            )
        else:
            trust.incorrect_feedback_count += 1
            # Decrease trust
            trust.accuracy_component = max(
                0.0,
                trust.accuracy_component - self.config.trust_recovery_rate * 2
            )
        
        # Update timeliness
        if feedback_timely:
            trust.timeliness_component = min(
                1.0,
                trust.timeliness_component + 0.02
            )
        else:
            trust.timeliness_component = max(
                0.0,
                trust.timeliness_component - 0.05
            )
        
        # Recompute overall trust
        trust.trust_value = trust.compute_trust_value()
    
    def record_feedback(self, source_id: str, feedback_data: Dict):
        """Record feedback for historical analysis."""
        self.source_history[source_id].append({
            'timestamp': datetime.utcnow(),
            'data': feedback_data,
        })
    
    def get_source_history(
        self,
        source_id: str,
        time_window: Optional[timedelta] = None
    ) -> List[Dict]:
        """Get historical feedback from source."""
        history = self.source_history.get(source_id, [])
        
        if time_window:
            cutoff = datetime.utcnow() - time_window
            history = [h for h in history if h['timestamp'] >= cutoff]
        
        return history


# ============================================================================
# ANOMALY DETECTION
# ============================================================================

class AnomalyDetector:
    """
    Detects anomalies in feedback patterns.
    
    DESIGN PRINCIPLE:
    Anomalies ≠ attacks. We flag unusual patterns for review.
    """
    
    def __init__(self, config: DefenseConfig = BALANCED_DEFENSE):
        self.config = config
        self.baseline_stats: Dict[str, Dict] = {}
    
    def detect_timing_anomalies(
        self,
        feedback_timestamp: datetime,
        source_id: str,
        source_history: List[Dict]
    ) -> List[AnomalyFlag]:
        """Detect unusual timing patterns."""
        flags = []
        
        if not source_history:
            # New source
            flag = AnomalyFlag(
                flag_id=f"timing_new_{source_id}_{feedback_timestamp.isoformat()}",
                flag_timestamp=datetime.utcnow(),
                anomaly_type=AnomalyType.NEW_SOURCE,
                feedback_id="",
                source_id=source_id,
                severity=0.3,
                evidence={'reason': 'First feedback from source'},
            )
            flags.append(flag)
            return flags
        
        # Check frequency
        recent_feedback = [
            h for h in source_history
            if (feedback_timestamp - h['timestamp']).total_seconds() < 3600  # Last hour
        ]
        
        if len(recent_feedback) > self.config.max_feedback_per_hour:
            flag = AnomalyFlag(
                flag_id=f"timing_spike_{source_id}_{feedback_timestamp.isoformat()}",
                flag_timestamp=datetime.utcnow(),
                anomaly_type=AnomalyType.FREQUENCY_SPIKE,
                feedback_id="",
                source_id=source_id,
                severity=0.7,
                evidence={
                    'reason': 'Excessive feedback rate',
                    'count': len(recent_feedback),
                    'threshold': self.config.max_feedback_per_hour,
                },
                baseline_value=float(self.config.max_feedback_per_hour),
                observed_value=float(len(recent_feedback)),
                deviation_magnitude=float(len(recent_feedback) - self.config.max_feedback_per_hour),
            )
            flags.append(flag)
        
        return flags
    
    def detect_content_anomalies(
        self,
        outcome: ObservedOutcome,
        source_id: str,
        source_history: List[Dict]
    ) -> List[AnomalyFlag]:
        """Detect unusual content patterns."""
        flags = []
        
        if not source_history:
            return flags
        
        # Check for bias (only reports one outcome type)
        outcome_types = [
            h['data'].get('outcome_type')
            for h in source_history
            if 'outcome_type' in h['data']
        ]
        
        if len(outcome_types) >= 10:
            # Count outcome types
            outcome_counts = defaultdict(int)
            for ot in outcome_types:
                outcome_counts[ot] += 1
            
            # Check if > 90% are same type
            max_count = max(outcome_counts.values())
            if max_count / len(outcome_types) > 0.9:
                flag = AnomalyFlag(
                    flag_id=f"content_bias_{source_id}_{datetime.utcnow().isoformat()}",
                    flag_timestamp=datetime.utcnow(),
                    anomaly_type=AnomalyType.BIAS_PATTERN,
                    feedback_id=outcome.observation_id,
                    source_id=source_id,
                    severity=0.6,
                    evidence={
                        'reason': 'Selective reporting bias detected',
                        'dominant_outcome': max(outcome_counts, key=outcome_counts.get),
                        'bias_percentage': max_count / len(outcome_types),
                    },
                )
                flags.append(flag)
        
        return flags
    
    def detect_all_anomalies(
        self,
        outcome: ObservedOutcome,
        source_tracker: SourceTracker
    ) -> List[AnomalyFlag]:
        """Detect all types of anomalies."""
        flags = []
        
        source_history = source_tracker.get_source_history(
            outcome.observer_id,
            time_window=timedelta(days=30)
        )
        
        # Timing anomalies
        flags.extend(self.detect_timing_anomalies(
            outcome.observation_timestamp,
            outcome.observer_id,
            source_history
        ))
        
        # Content anomalies
        flags.extend(self.detect_content_anomalies(
            outcome,
            outcome.observer_id,
            source_history
        ))
        
        return flags


# ============================================================================
# CORRELATION ANALYSIS
# ============================================================================

class CorrelationAnalyzer:
    """
    Analyzes correlation between feedback sources.
    
    DESIGN PRINCIPLE:
    Correlation ≠ collusion. Legitimate events can cause correlated reports.
    We detect correlation and let humans judge.
    """
    
    def __init__(self, config: DefenseConfig = BALANCED_DEFENSE):
        self.config = config
        self.known_clusters: Dict[str, CorrelationCluster] = {}
    
    def detect_correlation(
        self,
        source_id: str,
        source_tracker: SourceTracker,
        time_window: timedelta = timedelta(hours=24)
    ) -> Optional[CorrelationCluster]:
        """
        Detect if source is correlated with others.
        
        Returns:
            CorrelationCluster if correlation detected, None otherwise
        """
        source_history = source_tracker.get_source_history(source_id, time_window)
        
        if not source_history:
            return None
        
        # Check correlation with other sources
        correlated_sources = []
        correlation_scores = {}
        
        for other_source_id in source_tracker.sources:
            if other_source_id == source_id:
                continue
            
            other_history = source_tracker.get_source_history(other_source_id, time_window)
            
            if not other_history:
                continue
            
            # Compute correlation
            correlation = compute_correlation_score(source_history, other_history)
            
            if correlation >= self.config.cluster_similarity_threshold:
                correlated_sources.append(other_source_id)
                correlation_scores[other_source_id] = correlation
        
        if len(correlated_sources) >= self.config.min_cluster_size - 1:
            # Found a cluster
            all_sources = [source_id] + correlated_sources
            cluster_id = generate_cluster_id(all_sources, datetime.utcnow())
            
            # Compute aggregate metrics
            avg_correlation = sum(correlation_scores.values()) / len(correlation_scores)
            
            cluster = CorrelationCluster(
                cluster_id=cluster_id,
                cluster_timestamp=datetime.utcnow(),
                source_ids=all_sources,
                content_similarity=avg_correlation,
                temporal_correlation=avg_correlation,  # Simplified
                behavioral_similarity=avg_correlation,  # Simplified
                overall_correlation=avg_correlation,
                suspicious=(avg_correlation >= self.config.correlation_threshold),
                review_required=(avg_correlation >= self.config.correlation_threshold),
                correlation_evidence=correlation_scores,
            )
            
            self.known_clusters[cluster_id] = cluster
            return cluster
        
        return None


# ============================================================================
# THREAT DETECTION
# ============================================================================

class ThreatDetector:
    """
    Detects specific threat patterns.
    
    DESIGN PRINCIPLE:
    Detect threats based on evidence, not assumptions.
    """
    
    def __init__(self, config: DefenseConfig = BALANCED_DEFENSE):
        self.config = config
    
    def detect_feedback_poisoning(
        self,
        source_id: str,
        source_tracker: SourceTracker
    ) -> Optional[DetectedAttack]:
        """Detect systematic feedback poisoning."""
        trust = source_tracker.get_trust_score(source_id)
        
        if not trust:
            return None
        
        # Check if trust is very low and feedback count is high
        if (trust.trust_value < 0.2 and
            trust.total_feedback_count > 20 and
            trust.incorrect_feedback_count > trust.correct_feedback_count * 3):
            
            attack = DetectedAttack(
                attack_id=generate_attack_id(ThreatType.FEEDBACK_POISONING, datetime.utcnow()),
                detection_timestamp=datetime.utcnow(),
                threat_type=ThreatType.FEEDBACK_POISONING,
                confidence=0.8,
                affected_feedback_ids=[],
                affected_source_ids=[source_id],
                evidence={
                    'trust_score': trust.trust_value,
                    'correct_count': trust.correct_feedback_count,
                    'incorrect_count': trust.incorrect_feedback_count,
                    'accuracy_rate': trust.correct_feedback_count / trust.total_feedback_count,
                },
                detection_method='trust_score_analysis',
                potential_damage=0.7,
            )
            return attack
        
        return None
    
    def detect_sybil_attack(
        self,
        cluster: CorrelationCluster
    ) -> Optional[DetectedAttack]:
        """Detect Sybil attack (fake independent sources)."""
        if not cluster.suspicious:
            return None
        
        # Very high correlation suggests Sybil attack
        if cluster.overall_correlation > 0.9:
            attack = DetectedAttack(
                attack_id=generate_attack_id(ThreatType.SYBIL_FEEDBACK, datetime.utcnow()),
                detection_timestamp=datetime.utcnow(),
                threat_type=ThreatType.SYBIL_FEEDBACK,
                confidence=cluster.overall_correlation,
                affected_feedback_ids=[],
                affected_source_ids=cluster.source_ids,
                evidence={
                    'cluster_id': cluster.cluster_id,
                    'correlation': cluster.overall_correlation,
                    'source_count': len(cluster.source_ids),
                },
                detection_method='correlation_analysis',
                potential_damage=0.8,
                likely_coordinated=True,
                coordination_cluster_id=cluster.cluster_id,
            )
            return attack
        
        return None
    
    def detect_selective_reporting(
        self,
        source_id: str,
        source_tracker: SourceTracker
    ) -> Optional[DetectedAttack]:
        """Detect selective reporting (cherry-picking outcomes)."""
        history = source_tracker.get_source_history(source_id, timedelta(days=30))
        
        if len(history) < 20:
            return None
        
        # Check outcome distribution
        outcome_types = [h['data'].get('outcome_type') for h in history if 'outcome_type' in h['data']]
        
        if not outcome_types:
            return None
        
        outcome_counts = defaultdict(int)
        for ot in outcome_types:
            outcome_counts[ot] += 1
        
        # If > 95% are same type, suspicious
        max_count = max(outcome_counts.values())
        if max_count / len(outcome_types) > 0.95:
            attack = DetectedAttack(
                attack_id=generate_attack_id(ThreatType.SELECTIVE_REPORTING, datetime.utcnow()),
                detection_timestamp=datetime.utcnow(),
                threat_type=ThreatType.SELECTIVE_REPORTING,
                confidence=max_count / len(outcome_types),
                affected_feedback_ids=[],
                affected_source_ids=[source_id],
                evidence={
                    'dominant_outcome': max(outcome_counts, key=outcome_counts.get),
                    'bias_percentage': max_count / len(outcome_types),
                    'total_reports': len(outcome_types),
                },
                detection_method='outcome_distribution_analysis',
                potential_damage=0.6,
            )
            return attack
        
        return None


# ============================================================================
# FEEDBACK ANALYZER ENGINE
# ============================================================================

class FeedbackAnalyzer:
    """
    Main engine for analyzing feedback and detecting threats.
    
    DESIGN PRINCIPLE:
    Analyze, flag, suggest - never censor.
    """
    
    def __init__(self, config: DefenseConfig = BALANCED_DEFENSE):
        self.config = config
        self.source_tracker = SourceTracker(config)
        self.anomaly_detector = AnomalyDetector(config)
        self.correlation_analyzer = CorrelationAnalyzer(config)
        self.threat_detector = ThreatDetector(config)
        
        self.analyses: List[FeedbackAnalysis] = []
        self.detected_attacks: List[DetectedAttack] = []
    
    def analyze_feedback(
        self,
        outcome: ObservedOutcome
    ) -> FeedbackAnalysis:
        """
        Analyze a feedback event for threats.
        
        This is the PRIMARY entry point for feedback analysis.
        
        Returns:
            FeedbackAnalysis with trust, anomalies, and influence caps
        """
        source_id = outcome.observer_id
        
        # Register source if new
        if source_id not in self.source_tracker.sources:
            self.source_tracker.register_source(
                source_id=source_id,
                source_type="unknown",
                identity_hash=source_id,  # Simplified
            )
        
        # Record feedback
        self.source_tracker.record_feedback(source_id, {
            'outcome_type': outcome.outcome_type.value,
            'timestamp': outcome.observation_timestamp,
        })
        
        # Get trust score
        trust = self.source_tracker.get_trust_score(source_id)
        trust_value = trust.trust_value if trust else self.config.initial_trust
        
        # Detect anomalies
        anomaly_flags = self.anomaly_detector.detect_all_anomalies(
            outcome,
            self.source_tracker
        )
        
        # Detect correlation
        cluster = self.correlation_analyzer.detect_correlation(
            source_id,
            self.source_tracker
        )
        
        # Compute influence cap
        is_new = trust.total_feedback_count < 5 if trust else True
        influence_cap = compute_influence_cap(
            trust_score=trust_value,
            has_anomalies=len(anomaly_flags) > 0,
            is_new_source=is_new,
            is_quarantined=False,
            config=self.config
        )
        
        # Determine cap reasons
        cap_reasons = []
        if is_new:
            cap_reasons.append(InfluenceCapReason.COLD_START)
        if trust_value < self.config.min_trust_threshold:
            cap_reasons.append(InfluenceCapReason.LOW_TRUST)
        if len(anomaly_flags) > 0:
            cap_reasons.append(InfluenceCapReason.ANOMALY_DETECTED)
        
        # Determine if review required
        review_required = (
            len(anomaly_flags) > 2 or
            (cluster and cluster.suspicious) or
            trust_value < 0.1
        )
        
        review_priority = 0.0
        if review_required:
            # Higher priority for more severe issues
            review_priority = min(1.0, len(anomaly_flags) * 0.3 + (1.0 - trust_value))
        
        # Create analysis
        analysis = FeedbackAnalysis(
            analysis_id=generate_feedback_analysis_id(outcome.observation_id, datetime.utcnow()),
            analysis_timestamp=datetime.utcnow(),
            feedback_id=outcome.observation_id,
            source_id=source_id,
            trust_score=trust_value,
            anomaly_flags=anomaly_flags,
            has_anomalies=len(anomaly_flags) > 0,
            correlation_cluster_id=cluster.cluster_id if cluster else None,
            cluster_suspicious=cluster.suspicious if cluster else False,
            base_influence=1.0,
            influence_cap=influence_cap,
            final_influence=influence_cap,
            influence_cap_reasons=cap_reasons,
            quarantine_status=QuarantineStatus.ACTIVE,
            review_required=review_required,
            review_priority=review_priority,
            audit_reference=outcome.observation_id,
        )
        
        self.analyses.append(analysis)
        
        # Detect threats
        self._detect_threats(source_id, cluster)
        
        return analysis
    
    def _detect_threats(
        self,
        source_id: str,
        cluster: Optional[CorrelationCluster]
    ):
        """Detect threats and record them."""
        # Check for feedback poisoning
        attack = self.threat_detector.detect_feedback_poisoning(
            source_id,
            self.source_tracker
        )
        if attack:
            self.detected_attacks.append(attack)
        
        # Check for Sybil attack
        if cluster:
            attack = self.threat_detector.detect_sybil_attack(cluster)
            if attack:
                self.detected_attacks.append(attack)
        
        # Check for selective reporting
        attack = self.threat_detector.detect_selective_reporting(
            source_id,
            self.source_tracker
        )
        if attack:
            self.detected_attacks.append(attack)
    
    def get_detected_attacks(self) -> List[DetectedAttack]:
        """Get all detected attacks."""
        return self.detected_attacks
    
    def get_high_priority_reviews(self) -> List[FeedbackAnalysis]:
        """Get feedback requiring urgent review."""
        return [
            a for a in self.analyses
            if a.review_required and a.review_priority >= self.config.review_priority_threshold
        ]


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def analyze_outcome(
    outcome: ObservedOutcome,
    analyzer: Optional[FeedbackAnalyzer] = None,
    config: DefenseConfig = BALANCED_DEFENSE
) -> FeedbackAnalysis:
    """Convenience function to analyze a single outcome."""
    if analyzer is None:
        analyzer = FeedbackAnalyzer(config)
    
    return analyzer.analyze_feedback(outcome)
