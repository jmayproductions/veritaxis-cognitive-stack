"""
Stress Systems - Psychological pressure and cognitive disruption engines.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import random
from datetime import datetime, timedelta

from ..core.base import PsychModel


class StressVector(Enum):
    HANDLER_SILENCE = "handler_silence"
    ISOLATION = "isolation"
    PERCEIVED_RISK = "perceived_risk"
    SLEEP_DEPRIVATION = "sleep_deprivation"
    MORAL_COMPROMISE = "moral_compromise"
    TIME_PRESSURE = "time_pressure"
    INFORMATION_OVERLOAD = "information_overload"
    COGNITIVE_DISSONANCE = "cognitive_dissonance"


@dataclass
class StressProfile:
    """Individual stress state profile."""
    subject_id: str
    handler_silence_days: float = 0.0
    isolation_index: float = 0.0  # 0-1
    perceived_risk: float = 0.0  # 0-1
    sleep_quality: float = 1.0  # 1=good, 0=deprived
    moral_compromise_index: float = 0.0  # 0-1
    baseline_resilience: float = 0.5
    cumulative_stress: float = 0.0
    collapse_threshold: float = 0.85
    
    def total_load(self) -> float:
        """Calculate total stress load."""
        weights = {
            "handler_silence": 0.15,
            "isolation": 0.20,
            "risk": 0.25,
            "sleep": 0.20,
            "moral": 0.20
        }
        
        silence_stress = min(self.handler_silence_days / 14.0, 1.0)
        sleep_stress = 1.0 - self.sleep_quality
        
        load = (
            weights["handler_silence"] * silence_stress +
            weights["isolation"] * self.isolation_index +
            weights["risk"] * self.perceived_risk +
            weights["sleep"] * sleep_stress +
            weights["moral"] * self.moral_compromise_index
        )
        
        return min(load / self.baseline_resilience, 1.0)


class StressLoadSimulator(PsychModel):
    """
    Simulates cumulative psychological stress from multiple vectors.
    Models handler silence, isolation, risk perception, sleep deprivation,
    and moral compromise to predict loyalty collapse points.
    """
    
    def __init__(self):
        super().__init__()
        self.profiles: Dict[str, StressProfile] = {}
        self.stress_history: Dict[str, List[Tuple[datetime, float]]] = {}
        self.collapse_events: List[Dict] = []
        
        self.vector_weights = {
            StressVector.HANDLER_SILENCE: 0.15,
            StressVector.ISOLATION: 0.20,
            StressVector.PERCEIVED_RISK: 0.25,
            StressVector.SLEEP_DEPRIVATION: 0.20,
            StressVector.MORAL_COMPROMISE: 0.20,
        }
    
    def create_profile(self, subject_id: str, **kwargs) -> StressProfile:
        """Create or update stress profile."""
        profile = StressProfile(subject_id=subject_id, **kwargs)
        self.profiles[subject_id] = profile
        self.stress_history[subject_id] = []
        return profile
    
    def apply_stressor(
        self,
        subject_id: str,
        vector: StressVector,
        intensity: float,
        duration_hours: float = 1.0
    ) -> Dict:
        """Apply a stress vector to subject."""
        if subject_id not in self.profiles:
            self.create_profile(subject_id)
        
        profile = self.profiles[subject_id]
        
        # Apply based on vector type
        if vector == StressVector.HANDLER_SILENCE:
            profile.handler_silence_days += duration_hours / 24.0
        elif vector == StressVector.ISOLATION:
            profile.isolation_index = min(1.0, profile.isolation_index + intensity * 0.1)
        elif vector == StressVector.PERCEIVED_RISK:
            profile.perceived_risk = min(1.0, profile.perceived_risk + intensity * 0.15)
        elif vector == StressVector.SLEEP_DEPRIVATION:
            profile.sleep_quality = max(0.0, profile.sleep_quality - intensity * 0.1)
        elif vector == StressVector.MORAL_COMPROMISE:
            profile.moral_compromise_index = min(1.0, profile.moral_compromise_index + intensity * 0.1)
        
        # Update cumulative
        current_load = profile.total_load()
        profile.cumulative_stress = current_load
        
        # Record history
        self.stress_history[subject_id].append((datetime.now(), current_load))
        
        # Check collapse
        collapse_risk = self._calculate_collapse_risk(profile)
        
        return {
            "subject_id": subject_id,
            "vector": vector.value,
            "current_load": current_load,
            "collapse_risk": collapse_risk,
            "near_collapse": current_load >= profile.collapse_threshold * 0.9
        }
    
    def _calculate_collapse_risk(self, profile: StressProfile) -> float:
        """Calculate probability of psychological collapse."""
        load = profile.total_load()
        threshold = profile.collapse_threshold
        
        if load < threshold * 0.5:
            return load * 0.1
        elif load < threshold * 0.8:
            return 0.1 + (load - threshold * 0.5) * 0.5
        else:
            return 0.35 + (load - threshold * 0.8) * 2.5
    
    def simulate_scenario(
        self,
        subject_id: str,
        scenario: List[Dict],
        time_step_hours: float = 24.0
    ) -> List[Dict]:
        """Run multi-step stress scenario simulation."""
        results = []
        
        for step in scenario:
            vector = StressVector(step.get("vector", "isolation"))
            intensity = step.get("intensity", 0.5)
            duration = step.get("duration", time_step_hours)
            
            result = self.apply_stressor(subject_id, vector, intensity, duration)
            result["step"] = len(results)
            results.append(result)
            
            if result["collapse_risk"] > 0.9:
                self.collapse_events.append({
                    "subject_id": subject_id,
                    "step": len(results),
                    "final_load": result["current_load"]
                })
                break
        
        return results
    
    def analyze(self, data: Dict) -> Dict:
        """Analyze stress data."""
        subject_id = data.get("subject_id", "default")
        if subject_id in self.profiles:
            profile = self.profiles[subject_id]
            return {
                "current_load": profile.total_load(),
                "collapse_risk": self._calculate_collapse_risk(profile),
                "history_length": len(self.stress_history.get(subject_id, [])),
                "profile": {
                    "handler_silence_days": profile.handler_silence_days,
                    "isolation_index": profile.isolation_index,
                    "perceived_risk": profile.perceived_risk,
                    "sleep_quality": profile.sleep_quality,
                    "moral_compromise_index": profile.moral_compromise_index
                }
            }
        return {"error": "Profile not found"}


class SleepDisruptor(PsychModel):
    """
    Sleep Cycle Fracture Engine v2.0
    Models sleep deprivation effects on cognitive function and resistance.
    """
    
    def __init__(self):
        super().__init__()
        self.disruption_patterns = {
            "random_wake": {"cognitive_impact": 0.3, "recovery_time_h": 8},
            "shortened_cycles": {"cognitive_impact": 0.4, "recovery_time_h": 16},
            "rem_suppression": {"cognitive_impact": 0.6, "recovery_time_h": 48},
            "total_deprivation": {"cognitive_impact": 0.9, "recovery_time_h": 72},
            "irregular_schedule": {"cognitive_impact": 0.5, "recovery_time_h": 24}
        }
        self.subject_states: Dict[str, Dict] = {}
    
    def apply_disruption(
        self,
        subject_id: str,
        pattern: str,
        duration_hours: float,
        intensity: float = 1.0
    ) -> Dict:
        """Apply sleep disruption pattern."""
        if pattern not in self.disruption_patterns:
            pattern = "random_wake"
        
        config = self.disruption_patterns[pattern]
        
        if subject_id not in self.subject_states:
            self.subject_states[subject_id] = {
                "cumulative_deficit": 0.0,
                "cognitive_function": 1.0,
                "suggestibility": 0.0,
                "reality_anchoring": 1.0
            }
        
        state = self.subject_states[subject_id]
        
        # Calculate effects
        impact = config["cognitive_impact"] * intensity * (duration_hours / 24.0)
        
        state["cumulative_deficit"] += duration_hours * 0.5
        state["cognitive_function"] = max(0.1, state["cognitive_function"] - impact * 0.3)
        state["suggestibility"] = min(1.0, state["suggestibility"] + impact * 0.4)
        state["reality_anchoring"] = max(0.1, state["reality_anchoring"] - impact * 0.2)
        
        return {
            "subject_id": subject_id,
            "pattern": pattern,
            "duration_hours": duration_hours,
            "cognitive_function": state["cognitive_function"],
            "suggestibility": state["suggestibility"],
            "reality_anchoring": state["reality_anchoring"],
            "recovery_needed_hours": config["recovery_time_h"] * intensity,
            "critical_threshold_reached": state["cognitive_function"] < 0.3
        }
    
    def simulate_recovery(self, subject_id: str, sleep_hours: float) -> Dict:
        """Simulate recovery from sleep disruption."""
        if subject_id not in self.subject_states:
            return {"error": "No disruption state found"}
        
        state = self.subject_states[subject_id]
        recovery_rate = sleep_hours / 48.0  # Full recovery needs ~48h good sleep
        
        state["cumulative_deficit"] = max(0, state["cumulative_deficit"] - sleep_hours)
        state["cognitive_function"] = min(1.0, state["cognitive_function"] + recovery_rate * 0.5)
        state["suggestibility"] = max(0.0, state["suggestibility"] - recovery_rate * 0.3)
        state["reality_anchoring"] = min(1.0, state["reality_anchoring"] + recovery_rate * 0.4)
        
        return {
            "subject_id": subject_id,
            "sleep_hours": sleep_hours,
            "recovered_state": state.copy()
        }
    
    def analyze(self, data: Dict) -> Dict:
        subject_id = data.get("subject_id", "default")
        return self.subject_states.get(subject_id, {"error": "Not found"})


class CognitiveFogGenerator(PsychModel):
    """
    Cognitive Fog Loop Engine
    Generates disorientation through time randomization, non-sequitur tasks,
    communication delays, and reality anchoring disruption.
    """
    
    def __init__(self):
        super().__init__()
        self.fog_techniques = {
            "time_randomization": {
                "description": "Remove time cues, vary schedules unpredictably",
                "disorientation_factor": 0.4,
                "resistance_decay": 0.2
            },
            "non_sequitur_tasks": {
                "description": "Assign meaningless or contradictory tasks",
                "disorientation_factor": 0.3,
                "resistance_decay": 0.15
            },
            "comm_delays": {
                "description": "Random delays in communication responses",
                "disorientation_factor": 0.25,
                "resistance_decay": 0.1
            },
            "reality_gaslighting": {
                "description": "Deny obvious facts, reframe history",
                "disorientation_factor": 0.6,
                "resistance_decay": 0.35
            },
            "information_overload": {
                "description": "Flood with contradictory information",
                "disorientation_factor": 0.35,
                "resistance_decay": 0.2
            }
        }
        self.subject_fog_states: Dict[str, Dict] = {}
    
    def apply_technique(
        self,
        subject_id: str,
        technique: str,
        duration_hours: float,
        intensity: float = 1.0
    ) -> Dict:
        """Apply cognitive fog technique."""
        if technique not in self.fog_techniques:
            technique = "time_randomization"
        
        config = self.fog_techniques[technique]
        
        if subject_id not in self.subject_fog_states:
            self.subject_fog_states[subject_id] = {
                "disorientation_level": 0.0,
                "reality_confidence": 1.0,
                "critical_thinking": 1.0,
                "compliance_tendency": 0.0
            }
        
        state = self.subject_fog_states[subject_id]
        
        effect = config["disorientation_factor"] * intensity * (duration_hours / 24.0)
        decay = config["resistance_decay"] * intensity * (duration_hours / 24.0)
        
        state["disorientation_level"] = min(1.0, state["disorientation_level"] + effect)
        state["reality_confidence"] = max(0.1, state["reality_confidence"] - effect * 0.5)
        state["critical_thinking"] = max(0.1, state["critical_thinking"] - decay)
        state["compliance_tendency"] = min(1.0, state["compliance_tendency"] + decay * 0.8)
        
        return {
            "subject_id": subject_id,
            "technique": technique,
            "state": state.copy(),
            "manipulation_window_open": state["compliance_tendency"] > 0.6
        }
    
    def analyze(self, data: Dict) -> Dict:
        subject_id = data.get("subject_id", "default")
        return self.subject_fog_states.get(subject_id, {"error": "Not found"})


class LoyaltyCollapsePredictor(PsychModel):
    """
    Predicts when an asset's loyalty will collapse based on stress accumulation.
    """
    
    def __init__(self):
        super().__init__()
        self.collapse_factors = {
            "stress_accumulation": 0.30,
            "moral_fatigue": 0.25,
            "handler_trust_erosion": 0.20,
            "external_anchor_strength": -0.15,
            "mission_disillusionment": 0.10
        }
    
    def predict_collapse(
        self,
        stress_load: float,
        moral_compromise: float,
        handler_trust: float,
        external_anchors: float,
        mission_belief: float
    ) -> Dict:
        """Predict loyalty collapse probability."""
        factors = self.collapse_factors
        
        collapse_score = (
            factors["stress_accumulation"] * stress_load +
            factors["moral_fatigue"] * moral_compromise +
            factors["handler_trust_erosion"] * (1.0 - handler_trust) +
            factors["external_anchor_strength"] * external_anchors +
            factors["mission_disillusionment"] * (1.0 - mission_belief)
        )
        
        # Normalize
        collapse_prob = max(0.0, min(1.0, collapse_score))
        
        # Determine phase
        if collapse_prob < 0.3:
            phase = "stable"
            intervention = None
        elif collapse_prob < 0.5:
            phase = "wavering"
            intervention = "reinforce_handler_contact"
        elif collapse_prob < 0.7:
            phase = "critical"
            intervention = "reduce_operational_tempo"
        else:
            phase = "imminent_collapse"
            intervention = "emergency_extraction"
        
        return {
            "collapse_probability": collapse_prob,
            "phase": phase,
            "recommended_intervention": intervention,
            "time_to_collapse_estimate": max(1, int((1 - collapse_prob) * 30)),  # days
            "factor_breakdown": {
                "stress": stress_load * factors["stress_accumulation"],
                "moral": moral_compromise * factors["moral_fatigue"],
                "trust": (1 - handler_trust) * factors["handler_trust_erosion"],
                "anchors": external_anchors * factors["external_anchor_strength"],
                "mission": (1 - mission_belief) * factors["mission_disillusionment"]
            }
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.predict_collapse(
            data.get("stress_load", 0.5),
            data.get("moral_compromise", 0.3),
            data.get("handler_trust", 0.7),
            data.get("external_anchors", 0.5),
            data.get("mission_belief", 0.6)
        )


class HandlerBlackholeResponse(PsychModel):
    """
    Models asset response when handler contact is lost (blackhole event).
    """
    
    def __init__(self):
        super().__init__()
        self.response_phases = [
            {"day": 1, "phase": "confusion", "anxiety": 0.3, "protocol_adherence": 0.9},
            {"day": 3, "phase": "concern", "anxiety": 0.5, "protocol_adherence": 0.8},
            {"day": 7, "phase": "alarm", "anxiety": 0.7, "protocol_adherence": 0.6},
            {"day": 14, "phase": "panic", "anxiety": 0.85, "protocol_adherence": 0.4},
            {"day": 21, "phase": "desperation", "anxiety": 0.95, "protocol_adherence": 0.2},
            {"day": 30, "phase": "abandonment", "anxiety": 0.6, "protocol_adherence": 0.1}
        ]
    
    def simulate_blackhole(
        self,
        days_silent: int,
        asset_resilience: float = 0.5,
        has_dead_drop_protocol: bool = True
    ) -> Dict:
        """Simulate asset response to handler silence."""
        # Find current phase
        current_phase = self.response_phases[0]
        for phase in self.response_phases:
            if days_silent >= phase["day"]:
                current_phase = phase
        
        # Adjust for resilience
        anxiety = current_phase["anxiety"] * (1.0 - asset_resilience * 0.3)
        adherence = current_phase["protocol_adherence"] + (asset_resilience * 0.2)
        
        # Dead drop protocol effect
        if has_dead_drop_protocol and days_silent > 7:
            adherence = min(1.0, adherence + 0.2)
        
        # Calculate risks
        blown_cover_risk = anxiety * (1.0 - adherence) * 0.5
        self_extraction_risk = 0.0 if days_silent < 14 else (days_silent - 14) / 30.0
        defection_risk = 0.0 if days_silent < 21 else (days_silent - 21) / 20.0
        
        return {
            "days_silent": days_silent,
            "phase": current_phase["phase"],
            "anxiety_level": min(1.0, anxiety),
            "protocol_adherence": min(1.0, adherence),
            "blown_cover_risk": min(1.0, blown_cover_risk),
            "self_extraction_risk": min(1.0, self_extraction_risk),
            "defection_risk": min(1.0, defection_risk),
            "recommended_action": self._recommend_action(days_silent, anxiety)
        }
    
    def _recommend_action(self, days: int, anxiety: float) -> str:
        if days < 3:
            return "maintain_silence_per_protocol"
        elif days < 7:
            return "activate_backup_comm_channel"
        elif days < 14:
            return "emergency_signal_check"
        elif anxiety > 0.8:
            return "initiate_extraction"
        else:
            return "activate_dormant_protocol"
    
    def analyze(self, data: Dict) -> Dict:
        return self.simulate_blackhole(
            data.get("days_silent", 7),
            data.get("resilience", 0.5),
            data.get("has_dead_drop", True)
        )
