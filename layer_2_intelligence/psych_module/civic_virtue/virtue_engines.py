"""Civic virtue engines and dashboards."""

from typing import Dict, List
from ..core.base import PsychModel

class VirtueKPIDashboard(PsychModel):
    """Virtue KPI Dashboard Builder - at-a-glance dials for civic health."""
    
    def __init__(self):
        super().__init__()
        
    def generate_dashboard(self, inputs: Dict) -> Dict:
        trust_avg = inputs.get("trust_score_avg", 0.5)
        morale = inputs.get("public_morale_index", 0.5)
        elite_alignment = inputs.get("elite_virtue_alignment", 0.5)
        
        # Color-coded gauges
        def gauge_color(value):
            if value >= 0.7: return "green"
            elif value >= 0.4: return "yellow"
            return "red"
        
        red_count = sum(1 for v in [trust_avg, morale, elite_alignment] if v < 0.4)
        
        return {
            "gauges": {
                "trust": {"value": trust_avg, "color": gauge_color(trust_avg)},
                "morale": {"value": morale, "color": gauge_color(morale)},
                "elite_alignment": {"value": elite_alignment, "color": gauge_color(elite_alignment)}
            },
            "systemic_risk_alert": red_count >= 2,
            "overall_health": "critical" if red_count >= 2 else "stable"
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.generate_dashboard(data)


class CivicRitualVirtueGrid(PsychModel):
    """Ritualized Virtue Loop - festival and ceremony optimization."""
    
    def __init__(self):
        super().__init__()
        
    def optimize_ritual(self, inputs: Dict) -> Dict:
        engagement = inputs.get("participant_engagement_index", 0.5)
        theme_clarity = inputs.get("virtue_theme_clarity", 0.5)
        emotional_peak = inputs.get("emotional_peak_alignment", 0.5)
        
        # Maximize retention formula
        if emotional_peak >= 0.7 and theme_clarity >= 0.7:
            retention = min(0.95, (emotional_peak + theme_clarity) * 0.5)
        else:
            retention = (emotional_peak + theme_clarity) * 0.4
            
        return {
            "virtue_retention_score": retention,
            "ritual_effectiveness": "high" if retention > 0.7 else "medium" if retention > 0.5 else "low",
            "recommendations": ["inject_custom_triggers"] if engagement < 0.5 else ["maintain_current"]
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.optimize_ritual(data)


class VirtueMediator(PsychModel):
    """Conflict-Mediation Virtue Module."""
    
    def __init__(self):
        super().__init__()
        
    def mediate(self, inputs: Dict) -> Dict:
        power_asymmetry = inputs.get("power_asymmetry_index", 0.3)
        grievance_delta = inputs.get("historical_grievance_delta", 0.3)
        
        plan = {"steps": []}
        
        # Power asymmetry adjustment
        if power_asymmetry > 0.5:
            plan["justice_weight_increase"] = 0.1
            plan["mercy_weight_increase"] = 0.1
            
        # Grievance handling  
        if grievance_delta > 0.7:
            plan["steps"].append("truth_telling_rite_required")
            
        plan["steps"].append("begin_negotiation")
        
        return {
            "mediation_plan": plan,
            "estimated_success": 1.0 - power_asymmetry * 0.5 - grievance_delta * 0.3
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.mediate(data)


class DelibVirtueFacilitator(PsychModel):
    """Civic deliberation virtue facilitator."""
    
    def __init__(self):
        super().__init__()
        
    def facilitate(self, inputs: Dict) -> Dict:
        volatility = inputs.get("sentiment_volatility", 0.3)
        balance = inputs.get("representation_balance_score", 0.7)
        fact_rate = inputs.get("fact_check_hit_rate", 0.8)
        
        actions = []
        
        if volatility > 0.6:
            actions.append("invoke_cooldown_round")
        if balance < 0.5:
            actions.append("priority_to_underrepresented")
        if fact_rate < 0.8:
            actions.append("schedule_clarification_break")
            
        return {
            "next_facilitation_actions": actions,
            "session_health": "stable" if len(actions) == 0 else "needs_intervention"
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.facilitate(data)


class VirtueHeatMap(PsychModel):
    """Civic virtue early warning heatmap."""
    
    def __init__(self):
        super().__init__()
        
    def generate_heatmap(self, inputs: Dict) -> Dict:
        trust = inputs.get("trust_survey_score", 0.7)
        crime_delta = inputs.get("crime_rate_delta", 0.2)
        toxicity = inputs.get("social_media_toxicity_index", 0.3)
        evictions = inputs.get("rental_eviction_notices", 0.2)
        
        # Composite risk calculation
        composite_risk = (
            0.3 * crime_delta +
            0.25 * toxicity +  
            0.2 * evictions +
            0.1 * (1 - trust)
        )
        
        zone_status = "red" if composite_risk > 0.65 else "yellow" if composite_risk > 0.4 else "green"
        
        return {
            "composite_risk": composite_risk,
            "zone_status": zone_status,
            "auto_notify_liaisons": composite_risk > 0.65,
            "outreach_priority": "high" if composite_risk > 0.65 else "medium"
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.generate_heatmap(data)