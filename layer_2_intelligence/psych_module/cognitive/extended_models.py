"""
Additional Cognitive Models
============================
Mirror Neuron System, Disinhibition Model, Projection Model,
Actor-Partner Interdependence Model.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from ..core.base import PsychModel


class MirrorNeuronSystem(PsychModel):
    """
    Mirror Neuron System
    Simulates observed actions and emotional states internally.
    Supports empathic imitation and observational learning.
    """
    
    def __init__(self):
        super().__init__()
        self.observed = []
        
    def observe_action(self, action: str) -> str:
        """Observe and internally simulate an action."""
        self.observed.append(action)
        return f"Simulated: {action}"
    
    def empathic_feedback(self) -> List[str]:
        """Generate empathic feedback for all observed actions."""
        return [f"Emotional mirror of {a}" for a in self.observed]
    
    def analyze(self, data: Dict) -> Dict:
        action = data.get("action", "")
        if action:
            simulation = self.observe_action(action)
            return {
                "simulated": simulation,
                "empathic_feedback": self.empathic_feedback()
            }
        return {
            "observed_count": len(self.observed),
            "observed_actions": self.observed
        }


class DisinhibitionModel(PsychModel):
    """
    Disinhibition Model
    Tracks trigger accumulation leading to behavioral release.
    Models when internal restraints are lowered.
    """
    
    def __init__(self, threshold: int = 3):
        super().__init__()
        self.triggers = 0
        self.threshold = threshold
        self.trigger_log = []
        
    def add_trigger(self, factor: str) -> Dict:
        """Add a disinhibition trigger."""
        self.triggers += 1
        self.trigger_log.append({
            "factor": factor,
            "count": self.triggers,
            "released": self.check_release()
        })
        
        return {
            "trigger_added": factor,
            "total_triggers": self.triggers,
            "threshold": self.threshold,
            "behavioral_release": self.check_release()
        }
        
    def check_release(self) -> bool:
        """Check if behavioral release threshold is met."""
        return self.triggers >= self.threshold
    
    def reset_triggers(self):
        """Reset trigger count."""
        self.triggers = 0
        self.trigger_log = []
        
    def analyze(self, data: Dict) -> Dict:
        factor = data.get("factor", "")
        if factor:
            return self.add_trigger(factor)
        return {
            "triggers": self.triggers,
            "threshold": self.threshold,
            "behavioral_release": self.check_release(),
            "log": self.trigger_log
        }


class ProjectionModel(PsychModel):
    """
    Projection Model
    Tracks instances where individuals project internal fears/motives onto others.
    Used in defensive attribution modeling and bias detection.
    """
    
    def __init__(self):
        super().__init__()
        self.triggers = []
        
    def register_projection(self, content: str) -> Dict:
        """Register a projection instance."""
        self.triggers.append({
            "content": content,
            "timestamp": len(self.triggers)
        })
        
        return {
            "projection_registered": True,
            "content": content,
            "total_projections": self.projection_count()
        }
        
    def projection_count(self) -> int:
        """Get total number of projections."""
        return len(self.triggers)
    
    def analyze_pattern(self) -> Dict:
        """Analyze projection patterns."""
        if not self.triggers:
            return {"pattern": "no_data"}
            
        frequency = len(self.triggers)
        if frequency > 10:
            pattern = "chronic_projection"
        elif frequency > 5:
            pattern = "frequent_projection"
        else:
            pattern = "occasional_projection"
            
        return {
            "pattern": pattern,
            "frequency": frequency,
            "recent_projections": self.triggers[-3:] if len(self.triggers) >= 3 else self.triggers
        }
    
    def analyze(self, data: Dict) -> Dict:
        content = data.get("content", "")
        if content:
            return self.register_projection(content)
        return self.analyze_pattern()


class ActorPartnerInterdependenceModel(PsychModel):
    """
    Actor-Partner Interdependence Model (APIM)
    Models dyadic relationships by accounting for both actor and partner effects.
    """
    
    def __init__(self):
        super().__init__()
        self.data = []
        
    def add_interaction(self, actor_score: float, partner_score: float) -> Dict:
        """Add an interaction data point."""
        self.data.append((actor_score, partner_score))
        
        return {
            "interaction_added": True,
            "actor_score": actor_score,
            "partner_score": partner_score,
            "total_interactions": len(self.data)
        }
        
    def compute_effects(self) -> Dict:
        """Compute actor and partner effects."""
        if not self.data:
            return {
                "error": "No interaction data",
                "actor_effect": 0,
                "partner_effect": 0
            }
            
        actor_effect = sum(a for a, _ in self.data) / len(self.data)
        partner_effect = sum(p for _, p in self.data) / len(self.data)
        
        # Calculate interdependence
        correlation = self._calculate_correlation()
        
        return {
            "actor_effect": actor_effect,
            "partner_effect": partner_effect,
            "interdependence_correlation": correlation,
            "total_interactions": len(self.data)
        }
    
    def _calculate_correlation(self) -> float:
        """Calculate simple correlation between actor and partner scores."""
        if len(self.data) < 2:
            return 0.0
            
        actors = [a for a, _ in self.data]
        partners = [p for _, p in self.data]
        
        # Simple correlation approximation
        mean_a = sum(actors) / len(actors)
        mean_p = sum(partners) / len(partners)
        
        numerator = sum((a - mean_a) * (p - mean_p) for a, p in zip(actors, partners))
        denom_a = sum((a - mean_a) ** 2 for a in actors) ** 0.5
        denom_p = sum((p - mean_p) ** 2 for p in partners) ** 0.5
        
        if denom_a == 0 or denom_p == 0:
            return 0.0
            
        return numerator / (denom_a * denom_p)
    
    def analyze(self, data: Dict) -> Dict:
        actor = data.get("actor_score")
        partner = data.get("partner_score")
        
        if actor is not None and partner is not None:
            return self.add_interaction(actor, partner)
        return self.compute_effects()


__all__ = [
    "MirrorNeuronSystem",
    "DisinhibitionModel",
    "ProjectionModel",
    "ActorPartnerInterdependenceModel"
]
