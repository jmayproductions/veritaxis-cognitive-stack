"""
Defection Analysis - Turncoat prediction and double agent detection.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum

from ..core.base import PsychModel


class DefectionIndicator(Enum):
    FINANCIAL_STRESS = "financial_stress"
    IDEOLOGICAL_DRIFT = "ideological_drift"
    HANDLER_CONFLICT = "handler_conflict"
    FAMILY_PRESSURE = "family_pressure"
    EXPOSURE_FEAR = "exposure_fear"
    MORAL_FATIGUE = "moral_fatigue"
    BETTER_OFFER = "better_offer"
    REVENGE_MOTIVE = "revenge_motive"


@dataclass
class DefectionProfile:
    """Profile for defection risk assessment."""
    asset_id: str
    tenure_months: int
    handler_trust: float
    financial_stability: float
    ideological_alignment: float
    family_exposure: float
    operational_stress: float
    perceived_value: float
    exit_options: float


class DefectionRiskAnalyzer(PsychModel):
    """
    DefectionRisk Analyzer v1.3
    Predicts probability of asset defection based on MICE+ factors
    and behavioral indicators.
    """
    
    def __init__(self):
        super().__init__()
        self.indicator_weights = {
            DefectionIndicator.FINANCIAL_STRESS: 0.18,
            DefectionIndicator.IDEOLOGICAL_DRIFT: 0.15,
            DefectionIndicator.HANDLER_CONFLICT: 0.14,
            DefectionIndicator.FAMILY_PRESSURE: 0.12,
            DefectionIndicator.EXPOSURE_FEAR: 0.13,
            DefectionIndicator.MORAL_FATIGUE: 0.10,
            DefectionIndicator.BETTER_OFFER: 0.10,
            DefectionIndicator.REVENGE_MOTIVE: 0.08
        }
        
        self.asset_profiles: Dict[str, DefectionProfile] = {}
        self.risk_history: Dict[str, List[Dict]] = {}
    
    def create_profile(self, profile: DefectionProfile) -> Dict:
        """Register asset profile for tracking."""
        self.asset_profiles[profile.asset_id] = profile
        self.risk_history[profile.asset_id] = []
        return {"asset_id": profile.asset_id, "registered": True}
    
    def assess_risk(
        self,
        asset_id: str,
        current_indicators: Dict[str, float]
    ) -> Dict:
        """Assess current defection risk."""
        if asset_id not in self.asset_profiles:
            return {"error": "Asset not registered"}
        
        profile = self.asset_profiles[asset_id]
        
        # Calculate weighted risk score
        risk_score = 0.0
        indicator_breakdown = {}
        
        for indicator, weight in self.indicator_weights.items():
            indicator_name = indicator.value
            value = current_indicators.get(indicator_name, 0.0)
            contribution = value * weight
            risk_score += contribution
            indicator_breakdown[indicator_name] = {
                "value": value,
                "weight": weight,
                "contribution": contribution
            }
        
        # Adjust for profile factors
        tenure_modifier = max(0.7, 1.0 - profile.tenure_months / 120.0)  # Longer tenure = lower base risk
        trust_modifier = 1.0 - profile.handler_trust * 0.3
        
        adjusted_risk = min(1.0, risk_score * tenure_modifier * trust_modifier)
        
        # Determine risk level
        if adjusted_risk < 0.2:
            risk_level = "minimal"
            action = "standard_monitoring"
        elif adjusted_risk < 0.4:
            risk_level = "low"
            action = "increased_contact_frequency"
        elif adjusted_risk < 0.6:
            risk_level = "moderate"
            action = "handler_review_meeting"
        elif adjusted_risk < 0.8:
            risk_level = "high"
            action = "consider_operational_pause"
        else:
            risk_level = "critical"
            action = "immediate_damage_assessment"
        
        result = {
            "asset_id": asset_id,
            "defection_probability": adjusted_risk,
            "risk_level": risk_level,
            "recommended_action": action,
            "indicator_breakdown": indicator_breakdown,
            "modifiers": {
                "tenure": tenure_modifier,
                "handler_trust": trust_modifier
            }
        }
        
        self.risk_history[asset_id].append(result)
        return result
    
    def trend_analysis(self, asset_id: str) -> Dict:
        """Analyze risk trend over time."""
        if asset_id not in self.risk_history:
            return {"error": "No history"}
        
        history = self.risk_history[asset_id]
        if len(history) < 2:
            return {"trend": "insufficient_data"}
        
        recent = [h["defection_probability"] for h in history[-5:]]
        trend = recent[-1] - recent[0]
        
        return {
            "asset_id": asset_id,
            "data_points": len(history),
            "current_risk": recent[-1],
            "trend_direction": "increasing" if trend > 0.05 else "decreasing" if trend < -0.05 else "stable",
            "trend_magnitude": abs(trend)
        }
    
    def analyze(self, data: Dict) -> Dict:
        asset_id = data.get("asset_id")
        indicators = data.get("indicators", {})
        if asset_id and indicators:
            return self.assess_risk(asset_id, indicators)
        return {"error": "Requires asset_id and indicators"}


class TurncoatGroomingEngine(PsychModel):
    """
    Engine for identifying and grooming potential defectors from adversary organizations.
    """
    
    def __init__(self):
        super().__init__()
        self.grooming_phases = {
            "identification": {
                "activities": ["access_mapping", "vulnerability_scan", "motivation_analysis"],
                "duration_weeks": 4
            },
            "approach": {
                "activities": ["casual_contact", "rapport_building", "trust_testing"],
                "duration_weeks": 8
            },
            "development": {
                "activities": ["ideology_probing", "grievance_amplification", "benefit_presentation"],
                "duration_weeks": 12
            },
            "recruitment": {
                "activities": ["formal_pitch", "commitment_securing", "tradecraft_training"],
                "duration_weeks": 4
            }
        }
        
        self.vulnerability_indicators = [
            "financial_distress",
            "career_stagnation",
            "ideological_disillusionment",
            "personal_grievance",
            "ego_need",
            "adventure_seeking"
        ]
    
    def assess_target(
        self,
        access_level: float,
        vulnerability_scores: Dict[str, float],
        security_awareness: float,
        handler_skill: float
    ) -> Dict:
        """Assess target suitability for recruitment."""
        # Calculate vulnerability index
        vuln_sum = sum(vulnerability_scores.values())
        vuln_count = len([v for v in vulnerability_scores.values() if v > 0.3])
        vulnerability_index = min(1.0, vuln_sum / len(self.vulnerability_indicators))
        
        # Calculate recruitment probability
        recruitment_prob = (
            access_level * 0.3 +
            vulnerability_index * 0.35 +
            (1.0 - security_awareness) * 0.15 +
            handler_skill * 0.20
        )
        
        # Identify best approach vector
        best_vector = max(vulnerability_scores, key=vulnerability_scores.get)
        
        return {
            "suitability_score": recruitment_prob,
            "vulnerability_index": vulnerability_index,
            "vulnerability_count": vuln_count,
            "primary_approach_vector": best_vector,
            "estimated_timeline_weeks": sum(p["duration_weeks"] for p in self.grooming_phases.values()),
            "risk_level": "high" if security_awareness > 0.7 else "moderate" if security_awareness > 0.4 else "low",
            "recommendation": "proceed" if recruitment_prob > 0.5 else "develop_further" if recruitment_prob > 0.3 else "not_recommended"
        }
    
    def generate_approach_plan(
        self,
        primary_vector: str,
        target_access: str,
        timeline_constraint_weeks: int
    ) -> Dict:
        """Generate phased approach plan."""
        phases = []
        total_weeks = 0
        
        for phase_name, config in self.grooming_phases.items():
            # Compress if constrained
            duration = config["duration_weeks"]
            if timeline_constraint_weeks < 28:
                duration = max(2, int(duration * 0.6))
            
            phases.append({
                "phase": phase_name,
                "duration_weeks": duration,
                "start_week": total_weeks,
                "activities": config["activities"],
                "vector_focus": primary_vector if phase_name in ["development", "recruitment"] else "general"
            })
            total_weeks += duration
        
        return {
            "phases": phases,
            "total_duration_weeks": total_weeks,
            "primary_vector": primary_vector,
            "target_access": target_access
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.assess_target(
            data.get("access_level", 0.5),
            data.get("vulnerabilities", {}),
            data.get("security_awareness", 0.5),
            data.get("handler_skill", 0.6)
        )


class DoubleAgentDetector(PsychModel):
    """
    Detects signs of double agent activity or hostile control.
    """
    
    def __init__(self):
        super().__init__()
        self.warning_signs = {
            "intelligence_quality_decline": {"weight": 0.15, "threshold": 0.4},
            "reporting_pattern_change": {"weight": 0.12, "threshold": 0.3},
            "unexplained_wealth": {"weight": 0.10, "threshold": 0.5},
            "behavior_inconsistency": {"weight": 0.13, "threshold": 0.4},
            "access_exceeds_need": {"weight": 0.10, "threshold": 0.3},
            "handler_avoidance": {"weight": 0.12, "threshold": 0.4},
            "cover_story_erosion": {"weight": 0.10, "threshold": 0.5},
            "counterintel_awareness": {"weight": 0.08, "threshold": 0.3},
            "tasking_deflection": {"weight": 0.10, "threshold": 0.4}
        }
    
    def evaluate(self, asset_id: str, observations: Dict[str, float]) -> Dict:
        """Evaluate observations for double agent indicators."""
        triggered_signs = []
        total_weight = 0.0
        concern_score = 0.0
        
        for sign, config in self.warning_signs.items():
            observed_value = observations.get(sign, 0.0)
            
            if observed_value >= config["threshold"]:
                triggered_signs.append({
                    "sign": sign,
                    "value": observed_value,
                    "threshold": config["threshold"],
                    "severity": "high" if observed_value > config["threshold"] + 0.3 else "moderate"
                })
                concern_score += observed_value * config["weight"]
            
            total_weight += config["weight"]
        
        normalized_concern = concern_score / total_weight if total_weight > 0 else 0
        
        # Determine assessment
        if normalized_concern < 0.2:
            assessment = "low_concern"
            action = "continue_operations"
        elif normalized_concern < 0.4:
            assessment = "elevated_concern"
            action = "enhanced_monitoring"
        elif normalized_concern < 0.6:
            assessment = "significant_concern"
            action = "operational_review"
        else:
            assessment = "critical_concern"
            action = "suspend_and_investigate"
        
        return {
            "asset_id": asset_id,
            "concern_score": normalized_concern,
            "assessment": assessment,
            "recommended_action": action,
            "triggered_indicators": len(triggered_signs),
            "indicator_details": triggered_signs,
            "bona_fides_test_recommended": normalized_concern > 0.3
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.evaluate(
            data.get("asset_id", "unknown"),
            data.get("observations", {})
        )


class LoyaltyErosionTracker(PsychModel):
    """
    Tracks gradual erosion of asset loyalty over time.
    """
    
    def __init__(self):
        super().__init__()
        self.erosion_factors = {
            "unmet_promises": 0.20,
            "mission_failures": 0.15,
            "handler_changes": 0.12,
            "personal_costs": 0.18,
            "ideology_shift": 0.15,
            "external_pressures": 0.10,
            "recognition_deficit": 0.10
        }
        self.loyalty_logs: Dict[str, List[Dict]] = {}
    
    def log_erosion_event(
        self,
        asset_id: str,
        factor: str,
        severity: float,
        description: str = ""
    ) -> Dict:
        """Log an event that may erode loyalty."""
        if asset_id not in self.loyalty_logs:
            self.loyalty_logs[asset_id] = []
        
        weight = self.erosion_factors.get(factor, 0.1)
        impact = severity * weight
        
        event = {
            "factor": factor,
            "severity": severity,
            "impact": impact,
            "description": description,
            "cumulative_erosion": sum(e["impact"] for e in self.loyalty_logs[asset_id]) + impact
        }
        
        self.loyalty_logs[asset_id].append(event)
        
        return {
            "asset_id": asset_id,
            "event_logged": True,
            "event_impact": impact,
            "cumulative_erosion": event["cumulative_erosion"],
            "loyalty_remaining": max(0, 1.0 - event["cumulative_erosion"])
        }
    
    def get_loyalty_status(self, asset_id: str) -> Dict:
        """Get current loyalty status."""
        if asset_id not in self.loyalty_logs:
            return {"asset_id": asset_id, "loyalty": 1.0, "events": 0}
        
        events = self.loyalty_logs[asset_id]
        total_erosion = sum(e["impact"] for e in events)
        loyalty = max(0, 1.0 - total_erosion)
        
        # Identify primary erosion source
        factor_totals = {}
        for e in events:
            factor_totals[e["factor"]] = factor_totals.get(e["factor"], 0) + e["impact"]
        
        primary_factor = max(factor_totals, key=factor_totals.get) if factor_totals else None
        
        return {
            "asset_id": asset_id,
            "current_loyalty": loyalty,
            "total_erosion": total_erosion,
            "event_count": len(events),
            "primary_erosion_factor": primary_factor,
            "status": "stable" if loyalty > 0.7 else "at_risk" if loyalty > 0.4 else "critical"
        }
    
    def analyze(self, data: Dict) -> Dict:
        asset_id = data.get("asset_id")
        if asset_id:
            return self.get_loyalty_status(asset_id)
        return {"error": "Asset ID required"}
