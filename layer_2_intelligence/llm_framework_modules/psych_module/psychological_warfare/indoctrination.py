"""
Indoctrination Systems - Belief modification and identity destabilization engines.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
from datetime import datetime

from ..core.base import PsychModel


class InductionPhase(Enum):
    DESTABILIZATION = "destabilization"
    REPLACEMENT = "replacement"
    SOLIDIFICATION = "solidification"
    MAINTENANCE = "maintenance"


@dataclass
class BeliefState:
    """Represents current belief system state."""
    core_beliefs: Dict[str, float] = field(default_factory=dict)  # belief_id -> strength (0-1)
    identity_coherence: float = 1.0
    reality_anchoring: float = 1.0
    external_validation_need: float = 0.3
    group_dependency: float = 0.0
    critical_thinking: float = 1.0


class MKLiteInductionChain(PsychModel):
    """
    MKLite Induction Chain v1.3
    Three-stage indoctrination simulation:
    1. Destabilization - Break existing belief structures
    2. Replacement - Insert new belief framework
    3. Solidification - Reinforce and lock new beliefs
    
    For counter-intelligence training and cult deprogramming research.
    """
    
    def __init__(self):
        super().__init__()
        self.subjects: Dict[str, Dict] = {}
        
        self.phase_configs = {
            InductionPhase.DESTABILIZATION: {
                "techniques": [
                    "identity_questioning",
                    "social_isolation",
                    "sleep_disruption",
                    "information_control",
                    "emotional_flooding"
                ],
                "duration_days": 14,
                "success_threshold": 0.6
            },
            InductionPhase.REPLACEMENT: {
                "techniques": [
                    "new_identity_seeding",
                    "group_bonding",
                    "ritual_participation",
                    "confession_sessions",
                    "love_bombing"
                ],
                "duration_days": 21,
                "success_threshold": 0.7
            },
            InductionPhase.SOLIDIFICATION: {
                "techniques": [
                    "commitment_escalation",
                    "bridge_burning",
                    "public_declaration",
                    "mission_assignment",
                    "hierarchy_integration"
                ],
                "duration_days": 30,
                "success_threshold": 0.8
            }
        }
    
    def initialize_subject(
        self,
        subject_id: str,
        initial_beliefs: Dict[str, float],
        vulnerability_factors: Dict[str, float]
    ) -> Dict:
        """Initialize subject for induction tracking."""
        self.subjects[subject_id] = {
            "beliefs": BeliefState(core_beliefs=initial_beliefs),
            "vulnerability": vulnerability_factors,
            "current_phase": None,
            "phase_progress": {},
            "total_exposure_days": 0,
            "resistance_events": []
        }
        return {"subject_id": subject_id, "initialized": True}
    
    def apply_phase(
        self,
        subject_id: str,
        phase: InductionPhase,
        technique: str,
        intensity: float = 0.5,
        duration_hours: float = 8.0
    ) -> Dict:
        """Apply induction technique within phase."""
        if subject_id not in self.subjects:
            return {"error": "Subject not initialized"}
        
        subject = self.subjects[subject_id]
        beliefs = subject["beliefs"]
        config = self.phase_configs[phase]
        
        if technique not in config["techniques"]:
            return {"error": f"Invalid technique for {phase.value}"}
        
        # Calculate effect based on phase
        base_effect = intensity * (duration_hours / 24.0)
        vulnerability_mod = sum(subject["vulnerability"].values()) / len(subject["vulnerability"])
        effect = base_effect * (1.0 + vulnerability_mod * 0.5)
        
        # Apply phase-specific effects
        if phase == InductionPhase.DESTABILIZATION:
            beliefs.identity_coherence = max(0.1, beliefs.identity_coherence - effect * 0.15)
            beliefs.reality_anchoring = max(0.1, beliefs.reality_anchoring - effect * 0.1)
            beliefs.critical_thinking = max(0.1, beliefs.critical_thinking - effect * 0.12)
            
        elif phase == InductionPhase.REPLACEMENT:
            beliefs.group_dependency = min(1.0, beliefs.group_dependency + effect * 0.2)
            beliefs.external_validation_need = min(1.0, beliefs.external_validation_need + effect * 0.15)
            # Weaken old beliefs
            for belief_id in beliefs.core_beliefs:
                beliefs.core_beliefs[belief_id] *= (1.0 - effect * 0.1)
                
        elif phase == InductionPhase.SOLIDIFICATION:
            beliefs.group_dependency = min(1.0, beliefs.group_dependency + effect * 0.1)
            # Strengthen new pattern
            beliefs.external_validation_need = min(0.9, beliefs.external_validation_need)
        
        # Update tracking
        subject["current_phase"] = phase.value
        subject["total_exposure_days"] += duration_hours / 24.0
        
        if phase.value not in subject["phase_progress"]:
            subject["phase_progress"][phase.value] = 0.0
        subject["phase_progress"][phase.value] = min(1.0, subject["phase_progress"][phase.value] + effect)
        
        # Check for resistance
        resistance = self._check_resistance(beliefs, intensity)
        if resistance["occurred"]:
            subject["resistance_events"].append(resistance)
        
        return {
            "subject_id": subject_id,
            "phase": phase.value,
            "technique": technique,
            "effect_magnitude": effect,
            "phase_progress": subject["phase_progress"][phase.value],
            "identity_coherence": beliefs.identity_coherence,
            "resistance": resistance,
            "phase_complete": subject["phase_progress"][phase.value] >= config["success_threshold"]
        }
    
    def _check_resistance(self, beliefs: BeliefState, intensity: float) -> Dict:
        """Check if subject resists technique."""
        resistance_chance = beliefs.critical_thinking * beliefs.identity_coherence * 0.5
        resistance_chance -= intensity * 0.3
        
        import random
        occurred = random.random() < resistance_chance
        
        return {
            "occurred": occurred,
            "strength": resistance_chance if occurred else 0.0,
            "type": "cognitive_resistance" if occurred else None
        }
    
    def get_induction_status(self, subject_id: str) -> Dict:
        """Get full induction status."""
        if subject_id not in self.subjects:
            return {"error": "Subject not found"}
        
        subject = self.subjects[subject_id]
        beliefs = subject["beliefs"]
        
        # Calculate overall induction score
        induction_score = (
            (1.0 - beliefs.identity_coherence) * 0.3 +
            (1.0 - beliefs.critical_thinking) * 0.3 +
            beliefs.group_dependency * 0.2 +
            beliefs.external_validation_need * 0.2
        )
        
        return {
            "subject_id": subject_id,
            "induction_score": induction_score,
            "current_phase": subject["current_phase"],
            "phase_progress": subject["phase_progress"],
            "total_exposure_days": subject["total_exposure_days"],
            "resistance_count": len(subject["resistance_events"]),
            "belief_state": {
                "identity_coherence": beliefs.identity_coherence,
                "reality_anchoring": beliefs.reality_anchoring,
                "critical_thinking": beliefs.critical_thinking,
                "group_dependency": beliefs.group_dependency
            }
        }
    
    def analyze(self, data: Dict) -> Dict:
        subject_id = data.get("subject_id")
        if subject_id:
            return self.get_induction_status(subject_id)
        return {"error": "Subject ID required"}


class FalseMemoryInstaller(PsychModel):
    """
    False Memory Installer v1.2
    Models memory injection through dream state suggestion,
    narrative repetition, and emotional anchoring.
    """
    
    def __init__(self):
        super().__init__()
        self.memory_bank: Dict[str, List[Dict]] = {}
        
        self.techniques = {
            "dream_state_suggestion": {
                "implantation_rate": 0.4,
                "persistence": 0.6,
                "detection_resistance": 0.7
            },
            "narrative_repetition": {
                "implantation_rate": 0.3,
                "persistence": 0.8,
                "detection_resistance": 0.5
            },
            "emotional_anchoring": {
                "implantation_rate": 0.5,
                "persistence": 0.7,
                "detection_resistance": 0.6
            },
            "source_confusion": {
                "implantation_rate": 0.35,
                "persistence": 0.65,
                "detection_resistance": 0.75
            },
            "imagination_inflation": {
                "implantation_rate": 0.45,
                "persistence": 0.55,
                "detection_resistance": 0.6
            }
        }
    
    def attempt_implant(
        self,
        subject_id: str,
        memory_content: str,
        technique: str,
        suggestibility: float = 0.5,
        repetitions: int = 1
    ) -> Dict:
        """Attempt to implant false memory."""
        if technique not in self.techniques:
            technique = "narrative_repetition"
        
        config = self.techniques[technique]
        
        # Calculate success probability
        base_rate = config["implantation_rate"]
        success_prob = base_rate * (1.0 + suggestibility * 0.5) * (1.0 + repetitions * 0.1)
        success_prob = min(0.9, success_prob)  # Cap at 90%
        
        import random
        success = random.random() < success_prob
        
        if subject_id not in self.memory_bank:
            self.memory_bank[subject_id] = []
        
        memory_record = {
            "content": memory_content,
            "technique": technique,
            "implanted": success,
            "strength": success_prob if success else 0.0,
            "persistence": config["persistence"],
            "detection_resistance": config["detection_resistance"],
            "timestamp": datetime.now().isoformat()
        }
        
        if success:
            self.memory_bank[subject_id].append(memory_record)
        
        return {
            "subject_id": subject_id,
            "implanted": success,
            "probability_was": success_prob,
            "technique": technique,
            "memory_strength": memory_record["strength"],
            "detection_resistance": config["detection_resistance"]
        }
    
    def check_persistence(self, subject_id: str, days_elapsed: int) -> List[Dict]:
        """Check which implanted memories persist."""
        if subject_id not in self.memory_bank:
            return []
        
        results = []
        for memory in self.memory_bank[subject_id]:
            decay = (1.0 - memory["persistence"]) * (days_elapsed / 30.0)
            current_strength = max(0.0, memory["strength"] - decay)
            
            results.append({
                "content": memory["content"][:50] + "...",
                "original_strength": memory["strength"],
                "current_strength": current_strength,
                "still_active": current_strength > 0.2
            })
        
        return results
    
    def analyze(self, data: Dict) -> Dict:
        subject_id = data.get("subject_id", "default")
        days = data.get("days_elapsed", 0)
        return {
            "subject_id": subject_id,
            "implanted_memories": len(self.memory_bank.get(subject_id, [])),
            "persistence_check": self.check_persistence(subject_id, days)
        }


class BeliefReplacementEngine(PsychModel):
    """
    Systematically replaces belief structures using cognitive bridging.
    """
    
    def __init__(self):
        super().__init__()
        self.replacement_strategies = {
            "bridge_belief": "Find common ground between old and new belief",
            "authority_transfer": "Transfer trust from old authority to new",
            "incremental_shift": "Small sequential changes over time",
            "crisis_reframe": "Use crisis to justify belief change",
            "social_proof": "Demonstrate new belief is group norm"
        }
    
    def plan_replacement(
        self,
        old_belief: str,
        new_belief: str,
        subject_openness: float,
        available_time_days: int
    ) -> Dict:
        """Generate belief replacement strategy."""
        if subject_openness > 0.7:
            strategy = "incremental_shift"
            steps = 3
        elif subject_openness > 0.4:
            strategy = "bridge_belief"
            steps = 5
        else:
            strategy = "crisis_reframe"
            steps = 7
        
        estimated_success = min(0.85, subject_openness * 0.5 + (available_time_days / 60.0) * 0.3)
        
        return {
            "strategy": strategy,
            "description": self.replacement_strategies[strategy],
            "steps_required": steps,
            "estimated_success_rate": estimated_success,
            "time_per_step_days": available_time_days / steps,
            "old_belief": old_belief,
            "new_belief": new_belief
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.plan_replacement(
            data.get("old_belief", ""),
            data.get("new_belief", ""),
            data.get("openness", 0.5),
            data.get("time_days", 30)
        )


class IdentityDestabilizer(PsychModel):
    """
    Techniques to destabilize core identity for manipulation.
    """
    
    def __init__(self):
        super().__init__()
        self.destabilization_vectors = {
            "role_confusion": {"impact": 0.3, "recovery_days": 14},
            "value_contradiction": {"impact": 0.4, "recovery_days": 21},
            "relationship_severing": {"impact": 0.5, "recovery_days": 30},
            "achievement_invalidation": {"impact": 0.35, "recovery_days": 21},
            "future_foreclosure": {"impact": 0.45, "recovery_days": 28}
        }
    
    def apply_destabilization(
        self,
        identity_strength: float,
        vector: str,
        intensity: float
    ) -> Dict:
        """Apply identity destabilization technique."""
        if vector not in self.destabilization_vectors:
            vector = "role_confusion"
        
        config = self.destabilization_vectors[vector]
        
        impact = config["impact"] * intensity
        new_strength = max(0.1, identity_strength - impact)
        vulnerability_created = impact / identity_strength
        
        return {
            "vector": vector,
            "original_identity_strength": identity_strength,
            "new_identity_strength": new_strength,
            "vulnerability_created": min(1.0, vulnerability_created),
            "recovery_time_days": config["recovery_days"],
            "manipulation_window": vulnerability_created > 0.3
        }
    
    def analyze(self, data: Dict) -> Dict:
        return self.apply_destabilization(
            data.get("identity_strength", 0.8),
            data.get("vector", "role_confusion"),
            data.get("intensity", 0.5)
        )


class ComplianceDegradationCurve(PsychModel):
    """
    Models the compliance degradation curve for assets under pressure.
    
    Formula: compliance_risk = f(trust_index, emotional_dependency, 
                                  career_fulfillment, moral_rigidity)
    """
    
    def __init__(self):
        super().__init__()
        self.weights = {
            "trust_index": 0.25,
            "emotional_dependency": 0.30,
            "career_fulfillment": 0.20,
            "moral_rigidity": 0.25
        }
    
    def calculate_compliance_risk(
        self,
        trust_index: float,
        emotional_dependency: float,
        career_fulfillment: float,
        moral_rigidity: float,
        time_under_pressure_days: int = 0
    ) -> Dict:
        """Calculate compliance degradation risk."""
        w = self.weights
        
        # Higher trust = lower risk
        # Higher emotional dependency = higher risk
        # Higher career fulfillment = lower risk  
        # Higher moral rigidity = initially protective, then higher risk
        
        base_risk = (
            w["trust_index"] * (1.0 - trust_index) +
            w["emotional_dependency"] * emotional_dependency +
            w["career_fulfillment"] * (1.0 - career_fulfillment) +
            w["moral_rigidity"] * self._moral_rigidity_curve(moral_rigidity, time_under_pressure_days)
        )
        
        # Time multiplier
        time_factor = 1.0 + (time_under_pressure_days / 90.0) * 0.5
        
        final_risk = min(1.0, base_risk * time_factor)
        
        # Determine phase
        if final_risk < 0.3:
            phase = "stable_compliance"
        elif final_risk < 0.5:
            phase = "early_degradation"
        elif final_risk < 0.7:
            phase = "active_degradation"
        else:
            phase = "compliance_failure_imminent"
        
        return {
            "compliance_risk": final_risk,
            "phase": phase,
            "contributing_factors": {
                "trust_deficit": (1.0 - trust_index) * w["trust_index"],
                "emotional_vulnerability": emotional_dependency * w["emotional_dependency"],
                "career_dissatisfaction": (1.0 - career_fulfillment) * w["career_fulfillment"],
                "moral_stress": self._moral_rigidity_curve(moral_rigidity, time_under_pressure_days) * w["moral_rigidity"]
            },
            "time_to_failure_estimate_days": int((1.0 - final_risk) * 90) if final_risk < 1.0 else 0
        }
    
    def _moral_rigidity_curve(self, rigidity: float, days: int) -> float:
        """Moral rigidity is protective early but breaks suddenly."""
        if days < 30:
            return (1.0 - rigidity) * 0.5  # Protective
        elif days < 60:
            return 0.5  # Neutral
        else:
            return rigidity * 1.2  # Becomes liability
    
    def analyze(self, data: Dict) -> Dict:
        return self.calculate_compliance_risk(
            data.get("trust_index", 0.7),
            data.get("emotional_dependency", 0.3),
            data.get("career_fulfillment", 0.6),
            data.get("moral_rigidity", 0.5),
            data.get("pressure_days", 0)
        )
