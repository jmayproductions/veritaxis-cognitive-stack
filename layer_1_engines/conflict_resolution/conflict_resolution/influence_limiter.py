"""
Influence Limiter - Mitigation Logic for Adversarial Feedback

This module implements mitigation strategies to limit damage from
detected attacks while preserving all raw data.

MITIGATION PHILOSOPHY:
- Limit influence, never delete data
- Make mitigation reversible
- Preserve minority reports
- Document all decisions

Author: ITT++ Deterministic Decision Engine - Adversarial Defense Layer
Version: 1.0.0
"""

from typing import List, Dict, Set, Optional
from datetime import datetime, timedelta
from collections import defaultdict

from .adversarial_models import (
    ThreatType,
    QuarantineStatus,
    InfluenceCapReason,
    FeedbackAnalysis,
    QuarantinedFeedback,
    DetectedAttack,
    AttackMitigation,
    DefenseConfig,
    BALANCED_DEFENSE,
    generate_quarantine_id,
)

from .feedback_analyzer import FeedbackAnalyzer


# ============================================================================
# QUARANTINE MANAGER
# ============================================================================

class QuarantineManager:
    """
    Manages feedback quarantine.
    
    DESIGN PRINCIPLE:
    Quarantine LIMITS INFLUENCE, it doesn't delete data.
    All feedback remains queryable.
    """
    
    def __init__(self, config: DefenseConfig = BALANCED_DEFENSE):
        self.config = config
        self.quarantined: Dict[str, QuarantinedFeedback] = {}
    
    def quarantine_feedback(
        self,
        feedback_id: str,
        source_id: str,
        threat_type: ThreatType,
        reason: str,
        evidence: Dict
    ) -> QuarantinedFeedback:
        """
        Place feedback in quarantine.
        
        Args:
            feedback_id: Feedback to quarantine
            source_id: Source of feedback
            threat_type: Type of threat detected
            reason: Why quarantining
            evidence: Supporting evidence
        
        Returns:
            QuarantinedFeedback record
        """
        quarantine_id = generate_quarantine_id(feedback_id, datetime.utcnow())
        
        quarantine = QuarantinedFeedback(
            quarantine_id=quarantine_id,
            quarantine_timestamp=datetime.utcnow(),
            feedback_id=feedback_id,
            source_id=source_id,
            threat_type=threat_type,
            quarantine_reason=reason,
            evidence=evidence,
            status=QuarantineStatus.QUARANTINED,
            influence_during_quarantine=self.config.quarantined_influence_cap,
            review_required=True,
            auto_release_after=timedelta(days=self.config.quarantine_duration_days),
        )
        
        self.quarantined[quarantine_id] = quarantine
        
        return quarantine
    
    def review_quarantine(
        self,
        quarantine_id: str,
        reviewer_id: str,
        decision: str,
        justification: str
    ):
        """
        Review quarantined feedback.
        
        Args:
            quarantine_id: Quarantine to review
            reviewer_id: Who is reviewing
            decision: "cleared", "rejected", or "escalated"
            justification: Why this decision
        """
        if quarantine_id not in self.quarantined:
            return
        
        quarantine = self.quarantined[quarantine_id]
        
        # Update status (mutable fields)
        quarantine.reviewed = True
        quarantine.review_timestamp = datetime.utcnow()
        quarantine.reviewer_id = reviewer_id
        quarantine.review_decision = decision
        quarantine.review_justification = justification
        
        if decision == "cleared":
            quarantine.status = QuarantineStatus.CLEARED
            quarantine.release_timestamp = datetime.utcnow()
        elif decision == "rejected":
            quarantine.status = QuarantineStatus.REJECTED
            quarantine.influence_during_quarantine = 0.0  # Zero influence
    
    def auto_release_expired(self) -> List[str]:
        """
        Auto-release quarantines past their expiry.
        
        Returns:
            List of released quarantine IDs
        """
        released = []
        now = datetime.utcnow()
        
        for qid, q in self.quarantined.items():
            if q.status == QuarantineStatus.QUARANTINED and q.auto_release_after:
                if now - q.quarantine_timestamp >= q.auto_release_after:
                    q.status = QuarantineStatus.CLEARED
                    q.release_timestamp = now
                    q.review_decision = "auto_released"
                    released.append(qid)
        
        return released
    
    def get_quarantine_status(self, feedback_id: str) -> Optional[QuarantineStatus]:
        """Get quarantine status for feedback."""
        for q in self.quarantined.values():
            if q.feedback_id == feedback_id:
                return q.status
        return None
    
    def get_influence_multiplier(self, feedback_id: str) -> float:
        """Get influence multiplier for feedback (accounting for quarantine)."""
        for q in self.quarantined.values():
            if q.feedback_id == feedback_id:
                if q.status == QuarantineStatus.QUARANTINED:
                    return q.influence_during_quarantine
                elif q.status == QuarantineStatus.REJECTED:
                    return 0.0
                elif q.status == QuarantineStatus.CLEARED:
                    return 1.0
        
        return 1.0  # Not quarantined


# ============================================================================
# INFLUENCE LIMITER
# ============================================================================

class InfluenceLimiter:
    """
    Limits influence of suspicious feedback.
    
    DESIGN PRINCIPLE:
    Limit damage, preserve data. All limitations are reversible.
    """
    
    def __init__(self, config: DefenseConfig = BALANCED_DEFENSE):
        self.config = config
        self.source_influence_caps: Dict[str, float] = {}
        self.feedback_influence_caps: Dict[str, float] = {}
    
    def set_source_influence_cap(
        self,
        source_id: str,
        cap: float,
        reason: str
    ):
        """
        Set influence cap for a source.
        
        Args:
            source_id: Source to cap
            cap: Influence multiplier (0.0-1.0)
            reason: Why capping
        """
        self.source_influence_caps[source_id] = max(0.0, min(1.0, cap))
    
    def set_feedback_influence_cap(
        self,
        feedback_id: str,
        cap: float,
        reason: str
    ):
        """
        Set influence cap for specific feedback.
        
        Args:
            feedback_id: Feedback to cap
            cap: Influence multiplier (0.0-1.0)
            reason: Why capping
        """
        self.feedback_influence_caps[feedback_id] = max(0.0, min(1.0, cap))
    
    def get_effective_influence(
        self,
        feedback_id: str,
        source_id: str,
        base_influence: float = 1.0
    ) -> float:
        """
        Get effective influence after all caps applied.
        
        Args:
            feedback_id: Feedback ID
            source_id: Source ID
            base_influence: Base influence value
        
        Returns:
            Effective influence (minimum of all caps applied)
        """
        influence = base_influence
        
        # Apply source cap
        if source_id in self.source_influence_caps:
            influence = min(influence, self.source_influence_caps[source_id])
        
        # Apply feedback cap
        if feedback_id in self.feedback_influence_caps:
            influence = min(influence, self.feedback_influence_caps[feedback_id])
        
        return influence
    
    def limit_cluster_influence(
        self,
        cluster_source_ids: List[str],
        cap: float,
        reason: str
    ):
        """
        Limit influence for all sources in a correlation cluster.
        
        Args:
            cluster_source_ids: Sources in cluster
            cap: Influence cap to apply
            reason: Why limiting
        """
        for source_id in cluster_source_ids:
            self.set_source_influence_cap(source_id, cap, reason)


# ============================================================================
# ATTACK MITIGATOR
# ============================================================================

class AttackMitigator:
    """
    Coordinates mitigation strategies for detected attacks.
    
    DESIGN PRINCIPLE:
    Mitigate damage, preserve evidence. All actions are auditable.
    """
    
    def __init__(self, config: DefenseConfig = BALANCED_DEFENSE):
        self.config = config
        self.quarantine_manager = QuarantineManager(config)
        self.influence_limiter = InfluenceLimiter(config)
        self.mitigations: List[AttackMitigation] = []
    
    def mitigate_attack(
        self,
        attack: DetectedAttack
    ) -> AttackMitigation:
        """
        Mitigate a detected attack.
        
        Args:
            attack: Detected attack to mitigate
        
        Returns:
            AttackMitigation record
        """
        actions = []
        source_adjustments = {}
        
        # Strategy depends on threat type
        if attack.threat_type == ThreatType.FEEDBACK_POISONING:
            # Cap influence of poisoning source
            for source_id in attack.affected_source_ids:
                self.influence_limiter.set_source_influence_cap(
                    source_id,
                    self.config.low_trust_influence_cap,
                    "Feedback poisoning detected"
                )
                source_adjustments[source_id] = self.config.low_trust_influence_cap
                actions.append(f"cap_influence:{source_id}")
        
        elif attack.threat_type == ThreatType.SYBIL_FEEDBACK:
            # Cap influence of all sources in cluster
            for source_id in attack.affected_source_ids:
                self.influence_limiter.set_source_influence_cap(
                    source_id,
                    self.config.quarantined_influence_cap,
                    "Sybil attack detected"
                )
                source_adjustments[source_id] = self.config.quarantined_influence_cap
                actions.append(f"cap_influence:{source_id}")
            
            # Quarantine recent feedback
            for feedback_id in attack.affected_feedback_ids[-10:]:  # Last 10
                self.quarantine_manager.quarantine_feedback(
                    feedback_id=feedback_id,
                    source_id="cluster",
                    threat_type=attack.threat_type,
                    reason="Part of suspected Sybil attack",
                    evidence=attack.evidence,
                )
                actions.append(f"quarantine:{feedback_id}")
        
        elif attack.threat_type == ThreatType.SELECTIVE_REPORTING:
            # Moderate influence cap (not as severe as poisoning)
            for source_id in attack.affected_source_ids:
                self.influence_limiter.set_source_influence_cap(
                    source_id,
                    self.config.anomaly_influence_cap,
                    "Selective reporting detected"
                )
                source_adjustments[source_id] = self.config.anomaly_influence_cap
                actions.append(f"cap_influence:{source_id}")
        
        elif attack.threat_type == ThreatType.COLLUSIVE_CONFIRMATION:
            # Cap all sources in collusive group
            for source_id in attack.affected_source_ids:
                self.influence_limiter.set_source_influence_cap(
                    source_id,
                    self.config.quarantined_influence_cap,
                    "Collusive confirmation detected"
                )
                source_adjustments[source_id] = self.config.quarantined_influence_cap
                actions.append(f"cap_influence:{source_id}")
        
        elif attack.threat_type == ThreatType.REWARD_HACKING:
            # Quarantine feedback
            for feedback_id in attack.affected_feedback_ids:
                self.quarantine_manager.quarantine_feedback(
                    feedback_id=feedback_id,
                    source_id=attack.affected_source_ids[0] if attack.affected_source_ids else "unknown",
                    threat_type=attack.threat_type,
                    reason="Reward hacking detected",
                    evidence=attack.evidence,
                )
                actions.append(f"quarantine:{feedback_id}")
        
        elif attack.threat_type == ThreatType.DATA_STARVATION:
            # No direct mitigation (this is about missing data)
            actions.append("flag_for_investigation")
        
        # Compute damage prevented
        damage_prevented = attack.potential_damage * 0.8  # Assume 80% mitigation
        
        # Create mitigation record
        mitigation = AttackMitigation(
            mitigation_id=f"mitigation_{attack.attack_id}",
            mitigation_timestamp=datetime.utcnow(),
            attack_id=attack.attack_id,
            actions=actions,
            source_influence_adjustments=source_adjustments,
            damage_prevented=damage_prevented,
            mitigation_justification=f"Mitigating {attack.threat_type.value} with confidence {attack.confidence:.2f}",
            audit_trail=[f"Detected at {attack.detection_timestamp.isoformat()}"],
        )
        
        self.mitigations.append(mitigation)
        
        # Mark attack as mitigated
        attack.mitigated = True
        attack.mitigation_strategy = ", ".join(actions)
        
        return mitigation
    
    def get_feedback_final_influence(
        self,
        feedback_id: str,
        source_id: str,
        analysis: FeedbackAnalysis
    ) -> float:
        """
        Get final influence for feedback after all mitigations.
        
        Args:
            feedback_id: Feedback ID
            source_id: Source ID
            analysis: Feedback analysis with initial influence
        
        Returns:
            Final influence value (0.0-1.0)
        """
        # Start with analysis influence
        influence = analysis.final_influence
        
        # Apply quarantine
        quarantine_mult = self.quarantine_manager.get_influence_multiplier(feedback_id)
        influence = min(influence, quarantine_mult)
        
        # Apply influence limiter
        influence = self.influence_limiter.get_effective_influence(
            feedback_id,
            source_id,
            influence
        )
        
        return influence


# ============================================================================
# DEFENSE ORCHESTRATOR
# ============================================================================

class DefenseOrchestrator:
    """
    Main orchestrator for adversarial defense.
    
    DESIGN PRINCIPLE:
    Coordinate all defense mechanisms without losing any data.
    """
    
    def __init__(
        self,
        config: DefenseConfig = BALANCED_DEFENSE,
        analyzer: Optional[FeedbackAnalyzer] = None
    ):
        self.config = config
        self.analyzer = analyzer or FeedbackAnalyzer(config)
        self.mitigator = AttackMitigator(config)
    
    def process_feedback(
        self,
        outcome
    ) -> Dict[str, any]:
        """
        Process feedback through full defense pipeline.
        
        Args:
            outcome: ObservedOutcome to process
        
        Returns:
            Dictionary with analysis, influence, and mitigation info
        """
        # Analyze feedback
        analysis = self.analyzer.analyze_feedback(outcome)
        
        # Check for attacks
        attacks = self.analyzer.get_detected_attacks()
        
        # Mitigate attacks
        mitigations = []
        for attack in attacks:
            if not attack.mitigated and attack.confidence >= self.config.auto_quarantine_threshold:
                mitigation = self.mitigator.mitigate_attack(attack)
                mitigations.append(mitigation)
        
        # Get final influence
        final_influence = self.mitigator.get_feedback_final_influence(
            outcome.observation_id,
            outcome.observer_id,
            analysis
        )
        
        return {
            'analysis': analysis,
            'final_influence': final_influence,
            'attacks_detected': len(attacks),
            'mitigations_applied': len(mitigations),
            'review_required': analysis.review_required,
            'quarantined': self.mitigator.quarantine_manager.get_quarantine_status(outcome.observation_id) == QuarantineStatus.QUARANTINED,
        }
    
    def get_pending_reviews(self) -> List[FeedbackAnalysis]:
        """Get all feedback requiring human review."""
        return self.analyzer.get_high_priority_reviews()
    
    def review_quarantine(
        self,
        quarantine_id: str,
        reviewer_id: str,
        decision: str,
        justification: str
    ):
        """
        Review and decide on quarantined feedback.
        
        Args:
            quarantine_id: Quarantine to review
            reviewer_id: Who is reviewing
            decision: "cleared", "rejected", or "escalated"
            justification: Why this decision
        """
        self.mitigator.quarantine_manager.review_quarantine(
            quarantine_id,
            reviewer_id,
            decision,
            justification
        )
    
    def get_statistics(self) -> Dict[str, any]:
        """Get defense statistics."""
        total_analyses = len(self.analyzer.analyses)
        total_attacks = len(self.analyzer.detected_attacks)
        total_mitigations = len(self.mitigator.mitigations)
        total_quarantined = len(self.mitigator.quarantine_manager.quarantined)
        
        analyses_with_anomalies = sum(1 for a in self.analyzer.analyses if a.has_anomalies)
        high_priority_reviews = len(self.analyzer.get_high_priority_reviews())
        
        return {
            'total_feedback_analyzed': total_analyses,
            'feedback_with_anomalies': analyses_with_anomalies,
            'attacks_detected': total_attacks,
            'mitigations_applied': total_mitigations,
            'feedback_quarantined': total_quarantined,
            'pending_high_priority_reviews': high_priority_reviews,
        }


# ============================================================================
# CONVENIENCE FUNCTIONS
# ============================================================================

def create_defense_orchestrator(
    config: DefenseConfig = BALANCED_DEFENSE
) -> DefenseOrchestrator:
    """Create defense orchestrator with default configuration."""
    return DefenseOrchestrator(config=config)


def process_outcome_with_defense(
    outcome,
    orchestrator: Optional[DefenseOrchestrator] = None,
    config: DefenseConfig = BALANCED_DEFENSE
) -> Dict[str, any]:
    """
    Convenience function to process outcome through defense pipeline.
    
    Args:
        outcome: ObservedOutcome to process
        orchestrator: Optional existing orchestrator
        config: Defense configuration
    
    Returns:
        Processing results with analysis and mitigation info
    """
    if orchestrator is None:
        orchestrator = DefenseOrchestrator(config)
    
    return orchestrator.process_feedback(outcome)
