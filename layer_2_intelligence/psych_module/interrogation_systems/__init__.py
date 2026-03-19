"""
Interrogation and Radicalization Systems
=========================================
Interrogation collapse logic, ideology rebuild, and radicalization pipelines.

WARNING: For research, counter-intelligence training, and simulation ONLY.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum
from datetime import datetime
from ..core.base import PsychModel


class InterrogationPhase(Enum):
    ISOLATION = "isolation"
    SHOCK_LANGUAGE = "shock_language"
    EROSION = "erosion"
    EMOTIONAL_PIVOT = "emotional_pivot"


class RadicalizationTier(Enum):
    DOUBT = 0
    ISOLATION = 1
    BELIEF_ALIGNMENT = 2
    ENEMY_FIXATION = 3
    MARTYR_LANGUAGE = 4


@dataclass
class ResponseTimeIndex:
    """Response Time Index for collapse detection."""
    time_to_answer: float
    emotion_delta: float
    verbal_hesitation: float
    eye_drift: float
    
    def calculate_score(self) -> float:
        """Calculate collapse indicator score."""
        return (
            0.4 * self.time_to_answer +
            0.3 * self.emotion_delta +
            0.2 * self.verbal_hesitation +
            0.1 * self.eye_drift
        )


class InterrogationCollapseTree(PsychModel):
    """
    Interrogation Collapse Tree (InterroCollapseSim)
    Models psychological collapse progression during interrogation.
    """
    
    def __init__(self):
        super().__init__()
        self.subject_states = {}
        self.collapse_threshold = 0.75
        self.phase_progression = {
            InterrogationPhase.ISOLATION: {
                "techniques": ["no_sound", "no_light_cycles", "strip_identity_reference"],
                "duration_hours": 24
            },
            InterrogationPhase.SHOCK_LANGUAGE: {
                "techniques": ["contradict_known_facts", "logic_paradox_loops"],
                "duration_hours": 6
            },
            InterrogationPhase.EROSION: {
                "techniques": ["repetitive_questions", "conflicting_answers", "anchor_pain_with_silence"],
                "duration_hours": 12
            },
            InterrogationPhase.EMOTIONAL_PIVOT: {
                "techniques": ["insert_handler_voice", "offer_water_warmth", "present_truth_narrative"],
                "duration_hours": 3
            }
        }
        
    def create_subject_profile(self, subject_id: str) -> Dict:
        """Create interrogation subject profile."""
        self.subject_states[subject_id] = {
            "current_phase": InterrogationPhase.ISOLATION,
            "resistance_level": 1.0,
            "collapse_score": 0.0,
            "response_times": [],
            "identity_coherence": 1.0,
            "hours_in_process": 0
        }
        return self.subject_states[subject_id]
    
    def apply_phase(
        self,
        subject_id: str,
        phase: InterrogationPhase,
        duration_hours: float
    ) -> Dict:
        """Apply interrogation phase."""
        if subject_id not in self.subject_states:
            self.create_subject_profile(subject_id)
            
        state = self.subject_states[subject_id]
        phase_config = self.phase_progression[phase]
        
        # Calculate impact
        base_impact = duration_hours / phase_config["duration_hours"]
        resistance_factor = state["resistance_level"]
        
        # Update collapse score
        collapse_increment = base_impact * (1.0 - resistance_factor * 0.5)
        state["collapse_score"] += collapse_increment
        
        # Update resistance (degrades over time)
        state["resistance_level"] *= (1.0 - collapse_increment * 0.3)
        
        # Update identity coherence
        if phase == InterrogationPhase.ISOLATION:
            state["identity_coherence"] *= 0.9
        elif phase == InterrogationPhase.SHOCK_LANGUAGE:
            state["identity_coherence"] *= 0.85
        elif phase == InterrogationPhase.EROSION:
            state["identity_coherence"] *= 0.80
            
        state["current_phase"] = phase
        state["hours_in_process"] += duration_hours
        
        # Check for collapse
        imminent_collapse = state["collapse_score"] >= self.collapse_threshold
        
        return {
            "subject_id": subject_id,
            "phase": phase.value,
            "collapse_score": state["collapse_score"],
            "resistance_level": state["resistance_level"],
            "identity_coherence": state["identity_coherence"],
            "imminent_collapse": imminent_collapse,
            "status": "identity_rewrite_opportunity" if imminent_collapse else "continue_process"
        }
    
    def calculate_response_time_index(
        self,
        subject_id: str,
        response_data: ResponseTimeIndex
    ) -> Dict:
        """Calculate Response Time Index."""
        score = response_data.calculate_score()
        
        if subject_id in self.subject_states:
            self.subject_states[subject_id]["response_times"].append(score)
            
        status = "imminent_collapse" if score > self.collapse_threshold else "monitoring"
        
        return {
            "subject_id": subject_id,
            "rti_score": score,
            "status": status,
            "trigger_opportunity": score > self.collapse_threshold
        }
    
    def analyze(self, data: Dict) -> Dict:
        subject_id = data.get("subject_id", "subject_001")
        phase = InterrogationPhase(data.get("phase", "isolation"))
        duration = data.get("duration_hours", 1.0)
        return self.apply_phase(subject_id, phase, duration)


class IdeologyRebuilder(PsychModel):
    """
    Ideology Rebuild Protocol v2.4
    Models ideological reconstruction after psychological collapse.
    """
    
    def __init__(self):
        super().__init__()
        self.subjects = {}
        self.rebuild_stages = {
            "blank_slate": {
                "actions": ["isolate_name_history", "burn_old_mission_context"],
                "duration_days": 3
            },
            "value_transfer": {
                "actions": ["attach_ideology_to_survival", "repeat_slogans_dream_wake"],
                "duration_days": 7
            },
            "identity_binding": {
                "actions": ["assign_new_name_mission", "simulate_betrayal_on_old_belief"],
                "duration_days": 5
            }
        }
        self.mantras = [
            "Loyalty is clarity",
            "Truth is chosen, not found",
            "You are the mission",
            "Only we remember who you really are"
        ]
        
    def initiate_blank_slate(self, subject_id: str) -> Dict:
        """Stage 1: Blank Slate."""
        self.subjects[subject_id] = {
            "stage": "blank_slate",
            "old_identity_strength": 0.0,
            "new_identity_strength": 0.0,
            "days_in_process": 0,
            "mantra_exposure": 0
        }
        
        return {
            "subject_id": subject_id,
            "stage": "blank_slate",
            "actions": self.rebuild_stages["blank_slate"]["actions"],
            "status": "identity_erasure_initiated"
        }
    
    def apply_value_transfer(
        self,
        subject_id: str,
        new_ideology: str,
        days_exposed: float
    ) -> Dict:
        """Stage 2: Value Transfer."""
        if subject_id not in self.subjects:
            return {"error": "Subject not initialized"}
            
        subject = self.subjects[subject_id]
        subject["stage"] = "value_transfer"
        subject["days_in_process"] += days_exposed
        subject["mantra_exposure"] += days_exposed * 10  # Assume 10 exposures per day
        
        # Calculate new identity formation
        subject["new_identity_strength"] = min(
            1.0,
            subject["mantra_exposure"] / 100.0
        )
        
        return {
            "subject_id": subject_id,
            "stage": "value_transfer",
            "new_ideology": new_ideology,
            "new_identity_strength": subject["new_identity_strength"],
            "mantras_used": self.mantras
        }
    
    def bind_new_identity(
        self,
        subject_id: str,
        new_name: str,
        new_mission: str,
        new_symbols: List[str]
    ) -> Dict:
        """Stage 3: Identity Binding."""
        if subject_id not in self.subjects:
            return {"error": "Subject not initialized"}
            
        subject = self.subjects[subject_id]
        subject["stage"] = "identity_binding"
        subject["new_identity_strength"] = 1.0
        
        return {
            "subject_id": subject_id,
            "stage": "identity_binding",
            "new_name": new_name,
            "new_mission": new_mission,
            "new_symbols": new_symbols,
            "binding_complete": True
        }
    
    def analyze(self, data: Dict) -> Dict:
        subject_id = data.get("subject_id", "subject_001")
        stage = data.get("stage", "blank_slate")
        
        if stage == "blank_slate":
            return self.initiate_blank_slate(subject_id)
        elif stage == "value_transfer":
            ideology = data.get("ideology", "new_belief_system")
            days = data.get("days", 1.0)
            return self.apply_value_transfer(subject_id, ideology, days)
        else:
            return {"status": "stage_not_implemented"}


class RapidRadicalizationPipeline(PsychModel):
    """
    Rapid Radicalization Pipeline (RadChain_Injector)
    Models radicalization sequence from trauma to ideology lock.
    """
    
    def __init__(self):
        super().__init__()
        self.subjects = {}
        self.pipeline_steps = [
            "wound_identification",
            "moral_vacuum_installation",
            "avatar_embrace",
            "ideology_as_salvation",
            "target_lock"
        ]
        
    def process_subject(
        self,
        subject_id: str,
        traumatic_trigger: str,
        isolation_time_days: float,
        ideological_void: float,
        avatar_trust: float
    ) -> Dict:
        """Process subject through radicalization pipeline."""
        # Calculate radicalization probability
        radicalization_score = (
            min(1.0, isolation_time_days / 30.0) * 0.3 +
            ideological_void * 0.3 +
            avatar_trust * 0.4
        )
        
        # Determine tier
        if radicalization_score < 0.2:
            tier = RadicalizationTier.DOUBT
            ai_response = "Reassure: 'You're safe with us'"
        elif radicalization_score < 0.4:
            tier = RadicalizationTier.ISOLATION
            ai_response = "Avatar proximity increased"
        elif radicalization_score < 0.6:
            tier = RadicalizationTier.BELIEF_ALIGNMENT
            ai_response = "Reward with story privilege"
        elif radicalization_score < 0.8:
            tier = RadicalizationTier.ENEMY_FIXATION
            ai_response = "Enable mission-based logic"
        else:
            tier = RadicalizationTier.MARTYR_LANGUAGE
            ai_response = "Trigger final loyalty lock"
            
        self.subjects[subject_id] = {
            "traumatic_trigger": traumatic_trigger,
            "radicalization_score": radicalization_score,
            "tier": tier,
            "pipeline_completed": radicalization_score > 0.8
        }
        
        return {
            "subject_id": subject_id,
            "radicalization_score": radicalization_score,
            "tier": tier.value,
            "ai_response": ai_response,
            "pipeline_completed": radicalization_score > 0.8
        }
    
    def generate_npc_dialogue(self, tier: RadicalizationTier) -> List[str]:
        """Generate NPC radicalization dialogue tree."""
        dialogues = {
            RadicalizationTier.DOUBT: [
                "They took everything from you."
            ],
            RadicalizationTier.ISOLATION: [
                "This is the only place you're seen."
            ],
            RadicalizationTier.BELIEF_ALIGNMENT: [
                "You weren't born for peace. You were born to complete this."
            ],
            RadicalizationTier.ENEMY_FIXATION: [
                "You've found your real family now."
            ],
            RadicalizationTier.MARTYR_LANGUAGE: [
                "Others will complete your mission if you fall."
            ]
        }
        return dialogues.get(tier, ["..."])
    
    def analyze(self, data: Dict) -> Dict:
        subject_id = data.get("subject_id", "subject_001")
        trigger = data.get("traumatic_trigger", "loss")
        isolation = data.get("isolation_days", 0)
        void = data.get("ideological_void", 0.5)
        trust = data.get("avatar_trust", 0.5)
        return self.process_subject(subject_id, trigger, isolation, void, trust)


__all__ = [
    "InterrogationCollapseTree",
    "IdeologyRebuilder",
    "RapidRadicalizationPipeline",
    "InterrogationPhase",
    "RadicalizationTier",
    "ResponseTimeIndex"
]
