"""
RiskAgent — Computes Conflict Escalation Risk (CER) for each group.
Detects when a convergence intervention will BACKFIRE and deepen fractures.
Prevents escalation, polarization, and identity threat responses.
"""

from typing import List, Dict
from ..schemas import (
    ConflictEscalationRisk,
    EscalationRisk,
    RiskAnalysis,
)


class RiskAgent:
    """
    Computes CER (Conflict Escalation Risk) for each belief cluster.

    Formula: CER = (IdentityThreat + OutgroupHostility + EmotionalTemperature + NarrativeDissonance) / 4
    Range: 0.0 (safe to intervene) to 1.0 (intervention will escalate)

    Risk levels:
    - LOW      (CER < 0.40): proceed with convergence strategy
    - MODERATE (CER 0.40–0.60): proceed with caution, adjust messaging
    - HIGH     (CER 0.60–0.80): de-escalate first before attempting convergence
    - CRITICAL (CER ≥ 0.80): do not intervene — any contact will worsen fracture
    """

    def compute_cer(
        self,
        group_id: str,
        identity_threat: float,
        outgroup_hostility: float,
        emotional_temperature: float,
        narrative_dissonance: float
    ) -> ConflictEscalationRisk:
        """
        Compute Conflict Escalation Risk for a single group.

        Args:
            group_id: Group being evaluated
            identity_threat: How much any reality challenge threatens group identity (0.0–1.0)
            outgroup_hostility: Baseline hostility toward other groups (0.0–1.0)
            emotional_temperature: Current emotional charge level (0.0–1.0)
            narrative_dissonance: How much intervention narrative clashes with group's (0.0–1.0)

        Returns:
            ConflictEscalationRisk with escalation_risk, risk_level, and trigger_factors.
        """
        escalation_risk = (
            identity_threat + outgroup_hostility +
            emotional_temperature + narrative_dissonance
        ) / 4.0
        escalation_risk = max(0.0, min(1.0, escalation_risk))

        if escalation_risk >= 0.80:
            risk_level = EscalationRisk.CRITICAL
        elif escalation_risk >= 0.60:
            risk_level = EscalationRisk.HIGH
        elif escalation_risk >= 0.40:
            risk_level = EscalationRisk.MODERATE
        else:
            risk_level = EscalationRisk.LOW

        trigger_factors: List[str] = []
        if identity_threat > 0.6:
            trigger_factors.append("identity_threat")
        if outgroup_hostility > 0.6:
            trigger_factors.append("outgroup_hostility")
        if emotional_temperature > 0.6:
            trigger_factors.append("high_emotional_temperature")
        if narrative_dissonance > 0.6:
            trigger_factors.append("narrative_dissonance")

        return ConflictEscalationRisk(
            group_id=group_id,
            escalation_risk=escalation_risk,
            risk_level=risk_level,
            identity_threat_score=identity_threat,
            trigger_factors=trigger_factors
        )

    def analyze(self, groups: List[Dict]) -> RiskAnalysis:
        """
        Compute CER for all groups.

        Args:
            groups: List of group dicts with keys:
                - id (str): group identifier
                - identity_threat (float): identity threat level (default 0.5)
                - outgroup_hostility (float): hostility toward other groups (default 0.5)
                - emotional_temperature (float): current emotional charge (default 0.5)
                - social_pressure (float): used as proxy for narrative_dissonance (default 0.5)

        Returns:
            RiskAnalysis with per-group CERs, highest-risk group, and overall risk.
        """
        per_group: Dict[str, ConflictEscalationRisk] = {}

        for g in groups:
            group_id = g["id"]
            identity_threat = g.get("identity_threat", 0.5)
            outgroup_hostility = g.get("outgroup_hostility", 0.5)
            emotional_temperature = g.get("emotional_temperature", 0.5)
            # Narrative dissonance proxied from social pressure
            narrative_dissonance = g.get("social_pressure", 0.5)

            cer = self.compute_cer(
                group_id=group_id,
                identity_threat=identity_threat,
                outgroup_hostility=outgroup_hostility,
                emotional_temperature=emotional_temperature,
                narrative_dissonance=narrative_dissonance
            )
            per_group[group_id] = cer

        if not per_group:
            return RiskAnalysis(
                per_group_cer={},
                highest_risk_group="",
                overall_escalation_risk=0.0
            )

        highest = max(per_group, key=lambda k: per_group[k].escalation_risk)
        overall = sum(v.escalation_risk for v in per_group.values()) / len(per_group)

        return RiskAnalysis(
            per_group_cer=per_group,
            highest_risk_group=highest,
            overall_escalation_risk=overall
        )
