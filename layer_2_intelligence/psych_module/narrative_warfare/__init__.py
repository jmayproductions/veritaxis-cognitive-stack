"""
Narrative Warfare Systems
=========================
Identity-Narrative Misinformation Engine and Narrative Conflict Simulation.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum
from ..core.base import PsychModel


@dataclass
class NarrativeIdentityAlignment:
    """Narrative Identity Alignment Grid entry."""
    identity_type: str
    core_narrative: str
    trigger_keywords: List[str]
    emotional_weight: float
    resistance_to_truth: float


class IdentityNarrativeMisinformationEngine(PsychModel):
    """
    Identity-Narrative Misinformation Engine
    Models how identity overrides truth when narratives align with core identity.
    """
    
    def __init__(self):
        super().__init__()
        self.identity_alignments = {}
        self.emotional_weights = {
            "anger": 1.5,
            "fear": 1.8,
            "pride": 1.2,
            "shame": 1.6
        }
        
    def create_identity_alignment(
        self,
        identity_id: str,
        identity_type: str,
        core_narrative: str,
        triggers: List[str],
        emotional_weight: float
    ) -> NarrativeIdentityAlignment:
        """Create Narrative Identity Alignment Grid entry."""
        alignment = NarrativeIdentityAlignment(
            identity_type=identity_type,
            core_narrative=core_narrative,
            trigger_keywords=triggers,
            emotional_weight=emotional_weight,
            resistance_to_truth=emotional_weight * 0.7
        )
        
        self.identity_alignments[identity_id] = alignment
        return alignment
    
    def simulate_truth_vs_identity(
        self,
        identity_id: str,
        misinformation: str,
        truth: str,
        emotional_state: str,
        media_exposures: int
    ) -> Dict:
        """Simulate Truth vs Identity gamified logic."""
        if identity_id not in self.identity_alignments:
            return {"error": "Identity not found"}
            
        alignment = self.identity_alignments[identity_id]
        
        # Calculate identity rigidity
        identity_rigidity = alignment.resistance_to_truth * self.emotional_weights.get(emotional_state, 1.0)
        
        # Apply failsafes
        # Failsafe 1: Emotional extremes override logic
        if identity_rigidity > 8.0:
            override_logic = True
        else:
            override_logic = False
            
        # Failsafe 2: Media echo repetition
        if media_exposures >= 5:
            truth_resistance = min(100, alignment.resistance_to_truth * 100 + media_exposures * 5)
        else:
            truth_resistance = alignment.resistance_to_truth * 100
            
        # Failsafe 3: Identity lock-in
        if media_exposures >= 3:
            identity_locked = True
        else:
            identity_locked = False
            
        # Calculate misinformation acceptance
        misinformation_acceptance = (
            identity_rigidity / 10.0 * 0.5 +
            (media_exposures / 10.0) * 0.3 +
            (1.0 if identity_locked else 0.0) * 0.2
        )
        
        return {
            "identity_id": identity_id,
            "identity_rigidity": identity_rigidity,
            "misinformation_acceptance": min(1.0, misinformation_acceptance),
            "truth_resistance": truth_resistance,
            "emotional_override": override_logic,
            "identity_locked": identity_locked,
            "media_exposures": media_exposures,
            "outcome": "identity_wins" if misinformation_acceptance > 0.7 else "truth_accessible"
        }
    
    def analyze(self, data: Dict) -> Dict:
        identity_id = data.get("identity_id", "default")
        misinfo = data.get("misinformation", "")
        truth = data.get("truth", "")
        emotion = data.get("emotional_state", "neutral")
        exposures = data.get("media_exposures", 0)
        return self.simulate_truth_vs_identity(identity_id, misinfo, truth, emotion, exposures)


class NarrativeConflictSimulationEngine(PsychModel):
    """
    Narrative Conflict Simulation Engine (NCSE)
    Simulates narrative conflicts and identity-based resistance patterns.
    """
    
    def __init__(self):
        super().__init__()
        self.active_narratives = {}
        self.conflict_history = []
        
    def register_narrative(
        self,
        narrative_id: str,
        narrative_content: str,
        identity_targets: List[str],
        emotional_valence: Dict[str, float]
    ) -> Dict:
        """Register a narrative for conflict simulation."""
        self.active_narratives[narrative_id] = {
            "content": narrative_content,
            "identity_targets": identity_targets,
            "emotional_valence": emotional_valence,
            "strength": sum(emotional_valence.values()) / len(emotional_valence)
        }
        
        return {
            "narrative_id": narrative_id,
            "registered": True,
            "strength": self.active_narratives[narrative_id]["strength"]
        }
    
    def simulate_narrative_conflict(
        self,
        narrative_a_id: str,
        narrative_b_id: str,
        audience_identities: List[str]
    ) -> Dict:
        """Simulate conflict between two narratives."""
        if narrative_a_id not in self.active_narratives or narrative_b_id not in self.active_narratives:
            return {"error": "One or both narratives not found"}
            
        narrative_a = self.active_narratives[narrative_a_id]
        narrative_b = self.active_narratives[narrative_b_id]
        
        # Calculate identity alignment
        a_alignment = len(set(narrative_a["identity_targets"]) & set(audience_identities))
        b_alignment = len(set(narrative_b["identity_targets"]) & set(audience_identities))
        
        # Calculate conflict intensity
        conflict_intensity = abs(narrative_a["strength"] - narrative_b["strength"])
        
        # Determine winner
        if a_alignment > b_alignment:
            winner = narrative_a_id
            dominance = a_alignment / max(1, b_alignment)
        elif b_alignment > a_alignment:
            winner = narrative_b_id
            dominance = b_alignment / max(1, a_alignment)
        else:
            winner = narrative_a_id if narrative_a["strength"] > narrative_b["strength"] else narrative_b_id
            dominance = 1.0
            
        conflict_result = {
            "narrative_a": narrative_a_id,
            "narrative_b": narrative_b_id,
            "winner": winner,
            "dominance": dominance,
            "conflict_intensity": conflict_intensity,
            "audience_split": f"{a_alignment}:{b_alignment}"
        }
        
        self.conflict_history.append(conflict_result)
        return conflict_result
    
    def analyze(self, data: Dict) -> Dict:
        narrative_a = data.get("narrative_a", "")
        narrative_b = data.get("narrative_b", "")
        audience = data.get("audience_identities", [])
        return self.simulate_narrative_conflict(narrative_a, narrative_b, audience)


__all__ = [
    "IdentityNarrativeMisinformationEngine",
    "NarrativeConflictSimulationEngine",
    "NarrativeIdentityAlignment"
]
