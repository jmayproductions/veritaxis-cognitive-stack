# Cialdini Principles of Influence and Persuasion Systems
"""
Comprehensive implementation of Robert Cialdini's 7 Principles of Influence:
1. Reciprocity
2. Scarcity
3. Authority
4. Commitment & Consistency
5. Liking
6. Social Proof
7. Unity

These foundational psychology principles drive compliance, persuasion, and behavioral change.
Extracted from embedded Python classes throughout psychological operations research.
"""

from ..core.base_model import PsychModel
from typing import Dict, List, Tuple, Optional, Any
import numpy as np
from dataclasses import dataclass
from enum import Enum


class InfluencePrinciple(Enum):
    RECIPROCITY = "reciprocity"
    SCARCITY = "scarcity"
    AUTHORITY = "authority"
    COMMITMENT = "commitment"
    LIKING = "liking"
    SOCIAL_PROOF = "social_proof"
    UNITY = "unity"


@dataclass
class InfluenceEvent:
    principle: InfluencePrinciple
    intensity: float
    compliance_result: bool
    context: Dict[str, Any]
    timestamp: str


class ReciprocityEngine(PsychModel):
    """
    Reciprocity Principle Implementation
    People feel obligated to return favors and concessions.
    
    Models:
    - Favor exchange and obligation accumulation
    - Reciprocity exploitation detection
    - Gift-based persuasion analysis
    """
    
    def __init__(self):
        super().__init__()
        self.favors_given = 0
        self.favors_received = 0
        self.exploit_attempts = 0
        self.obligation_history = []
        
    def give_favor(self, value: float = 1.0):
        """Give a favor to create obligation."""
        self.favors_given += 1
        self.obligation_history.append({
            "type": "given",
            "value": value,
            "timestamp": self._get_timestamp()
        })
    
    def receive_favor(self, value: float = 1.0):
        """Receive a favor."""
        self.favors_received += 1
        self.obligation_history.append({
            "type": "received",
            "value": value,
            "timestamp": self._get_timestamp()
        })
    
    def exploit(self):
        """Track exploitation of reciprocity obligation."""
        self.exploit_attempts += 1
    
    def obligation_index(self) -> float:
        """Calculate obligation intensity (0-1 scale)."""
        return min(1.0, self.favors_given * 0.3)
    
    def exploit_ratio(self) -> float:
        """Calculate ratio of exploitation to favors given."""
        if self.favors_given == 0:
            return 0.0
        return self.exploit_attempts / self.favors_given
    
    def compliance_probability(self) -> float:
        """Estimate compliance probability based on favor balance."""
        return min(1.0, self.favors_received * 0.2)
    
    def reciprocity_balance(self) -> int:
        """Calculate balance of favors (negative = in debt)."""
        return self.favors_received - self.favors_given
    
    def analyze(self, interaction_history: List[Dict[str, Any]]) -> Dict[str, float]:
        """Comprehensive reciprocity analysis."""
        for interaction in interaction_history:
            if interaction.get("action") == "give":
                self.give_favor(interaction.get("value", 1.0))
            elif interaction.get("action") == "receive":
                self.receive_favor(interaction.get("value", 1.0))
            elif interaction.get("action") == "exploit":
                self.exploit()
        
        return {
            "obligation_index": self.obligation_index(),
            "exploit_ratio": self.exploit_ratio(),
            "compliance_probability": self.compliance_probability(),
            "reciprocity_balance": float(self.reciprocity_balance()),
            "total_favors_given": self.favors_given,
            "total_favors_received": self.favors_received,
            "manipulation_risk": self.exploit_ratio()
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train reciprocity pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export reciprocity analysis."""
        return {
            "favors_given": self.favors_given,
            "favors_received": self.favors_received,
            "exploit_attempts": self.exploit_attempts,
            "obligation_history": self.obligation_history,
            "metrics": self.analyze([])
        }
    
    def reset(self):
        """Reset tracking."""
        self.favors_given = 0
        self.favors_received = 0
        self.exploit_attempts = 0
        self.obligation_history.clear()


class ScarcityEngine(PsychModel):
    """
    Scarcity Principle Implementation
    Limited availability increases perceived value and urgency to act.
    
    Models:
    - Scarcity-driven urgency
    - Perceived value amplification
    - Stock depletion effects
    """
    
    def __init__(self, initial_stock: int = 10, base_value: float = 1.0):
        super().__init__()
        self.stock = initial_stock
        self.base_value = base_value
        self.stock_history = [initial_stock]
        
    def reduce_stock(self, amount: int = 1):
        """Reduce available stock."""
        self.stock = max(0, self.stock - amount)
        self.stock_history.append(self.stock)
    
    def scarcity_index(self) -> float:
        """Calculate scarcity intensity (0-1 scale)."""
        return max(0.0, min(1.0, (10 - self.stock) * 0.1))
    
    def urgency_index(self) -> float:
        """Calculate urgency based on remaining stock."""
        return min(1.0, (10 - self.stock) * 0.1)
    
    def perceived_value(self, availability_ratio: Optional[float] = None) -> float:
        """
        Calculate perceived value based on scarcity.
        Lower availability = higher perceived value.
        """
        if availability_ratio is None:
            availability_ratio = self.stock / 10.0
        
        scarcity_factor = max(1.0, 2.0 - availability_ratio)
        return self.base_value * scarcity_factor
    
    def analyze(self, stock_changes: List[int]) -> Dict[str, float]:
        """Comprehensive scarcity analysis."""
        for change in stock_changes:
            self.reduce_stock(change)
        
        return {
            "current_stock": float(self.stock),
            "scarcity_index": self.scarcity_index(),
            "urgency_index": self.urgency_index(),
            "perceived_value": self.perceived_value(),
            "value_multiplier": self.perceived_value() / self.base_value,
            "depletion_rate": len(self.stock_history) / max(1, len([s for s in self.stock_history if s > 0]))
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train scarcity pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export scarcity analysis."""
        return {
            "current_stock": self.stock,
            "base_value": self.base_value,
            "stock_history": self.stock_history,
            "metrics": self.analyze([])
        }
    
    def reset(self):
        """Reset to initial state."""
        self.stock = 10
        self.stock_history = [10]


class AuthorityEngine(PsychModel):
    """
    Authority Principle Implementation
    People comply with instructions from perceived authority figures.
    
    Models:
    - Authority-driven compliance
    - Credibility assessment
    - Hierarchical influence
    """
    
    def __init__(self, initial_authority: float = 1.0):
        super().__init__()
        self.authority_level = initial_authority  # 0-1 scale
        self.commands = []
        self.compliance_events = []
        
    def issue_command(self) -> float:
        """Issue command and return expected compliance."""
        compliance_expectation = self.authority_level * 0.9
        
        self.commands.append({
            "authority_level": self.authority_level,
            "expected_compliance": compliance_expectation,
            "timestamp": self._get_timestamp()
        })
        
        return compliance_expectation
    
    def add_command(self, authority_level: float, compliance_rate: float):
        """Track command with its compliance result."""
        self.commands.append({
            "authority_level": authority_level,
            "compliance_rate": compliance_rate,
            "timestamp": self._get_timestamp()
        })
    
    def reduce_authority(self, decrement: float):
        """Reduce authority level (e.g., due to failed prediction or scandal)."""
        self.authority_level = max(0.0, self.authority_level - decrement)
    
    def increase_authority(self, increment: float):
        """Increase authority level (e.g., due to success or credentials)."""
        self.authority_level = min(1.0, self.authority_level + increment)
    
    def compliance_probability(self, authority_score: Optional[float] = None) -> float:
        """Calculate compliance probability."""
        score = authority_score if authority_score is not None else self.authority_level
        return score * 0.9
    
    def average_compliance(self) -> float:
        """Calculate average compliance across all commands."""
        if not self.commands:
            return 0.0
        
        total = sum(cmd.get("compliance_rate", cmd.get("expected_compliance", 0.0)) 
                   for cmd in self.commands)
        return total / len(self.commands)
    
    def analyze(self, command_history: List[Dict[str, float]]) -> Dict[str, float]:
        """Comprehensive authority analysis."""
        for cmd in command_history:
            self.add_command(
                authority_level=cmd.get("authority_level", self.authority_level),
                compliance_rate=cmd.get("compliance_rate", 0.0)
            )
        
        return {
            "current_authority_level": self.authority_level,
            "compliance_probability": self.compliance_probability(),
            "average_compliance": self.average_compliance(),
            "total_commands": len(self.commands),
            "authority_effectiveness": self.average_compliance() / max(0.01, self.authority_level)
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train authority pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export authority analysis."""
        return {
            "authority_level": self.authority_level,
            "commands": self.commands,
            "metrics": self.analyze([])
        }
    
    def reset(self):
        """Reset authority tracking."""
        self.authority_level = 1.0
        self.commands.clear()
        self.compliance_events.clear()


class CommitmentConsistencyEngine(PsychModel):
    """
    Commitment & Consistency Principle Implementation
    People strive for consistency between commitments and future behavior.
    
    Models:
    - Commitment escalation
    - Consistency pressure
    - Behavioral prediction based on prior commitments
    """
    
    def __init__(self, escalation_point: int = 4):
        super().__init__()
        self.commitments = []
        self.compliance_count = 0
        self.escalation_point = escalation_point
        
    def add_commitment(self, commitment: str, size: str = "small"):
        """Add a commitment."""
        self.commitments.append({
            "commitment": commitment,
            "size": size,
            "timestamp": self._get_timestamp()
        })
    
    def comply(self):
        """Track compliance behavior."""
        self.compliance_count += 1
    
    def consistency_index(self) -> float:
        """Calculate consistency pressure (0-1 scale)."""
        return min(1.0, len(self.commitments) * 0.1)
    
    def is_escalated(self) -> bool:
        """Check if commitment has escalated past threshold."""
        return self.compliance_count >= self.escalation_point
    
    def foot_in_door_effect(self, initial_request: str, escalated_request: str) -> float:
        """
        Model foot-in-door technique.
        Small initial commitment increases likelihood of larger later commitment.
        """
        if len(self.commitments) == 0:
            return 0.3  # Low baseline
        else:
            return min(0.9, 0.3 + (len(self.commitments) * 0.15))
    
    def analyze(self, commitment_history: List[str]) -> Dict[str, Any]:
        """Comprehensive commitment analysis."""
        for commitment in commitment_history:
            self.add_commitment(commitment)
        
        return {
            "total_commitments": len(self.commitments),
            "consistency_index": self.consistency_index(),
            "compliance_count": self.compliance_count,
            "is_escalated": self.is_escalated(),
            "escalation_risk": min(1.0, len(self.commitments) / self.escalation_point),
            "consistency_pressure": self.consistency_index()
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train commitment pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export commitment analysis."""
        return {
            "commitments": self.commitments,
            "compliance_count": self.compliance_count,
            "escalation_point": self.escalation_point,
            "metrics": self.analyze([])
        }
    
    def reset(self):
        """Reset commitment tracking."""
        self.commitments.clear()
        self.compliance_count = 0


class LikingEngine(PsychModel):
    """
    Liking Principle Implementation
    People comply more with requests from those they like or find attractive.
    
    Models:
    - Rapport building effects
    - Similarity influence
    - Attractiveness bias
    - Mere exposure effect
    """
    
    def __init__(self, initial_liking: float = 0.5):
        super().__init__()
        self.liking_score = initial_liking  # 0-1 scale
        self.exposures = 0
        self.positive_interactions = 0
        self.negative_interactions = 0
        self.similarity_factors = []
        
    def increase_liking(self, amount: float):
        """Increase liking score."""
        self.liking_score = min(1.0, self.liking_score + amount)
        self.positive_interactions += 1
    
    def decrease_liking(self, amount: float):
        """Decrease liking score."""
        self.liking_score = max(0.0, self.liking_score - amount)
        self.negative_interactions += 1
    
    def expose(self):
        """Track exposure (mere exposure effect)."""
        self.exposures += 1
        # Mere exposure gradually increases liking
        self.liking_score = min(1.0, self.liking_score + 0.02)
    
    def add_similarity(self, similarity_factor: str):
        """Add similarity factor (increases liking)."""
        self.similarity_factors.append(similarity_factor)
        self.increase_liking(0.1)
    
    def compliance_probability(self) -> float:
        """Calculate compliance probability based on liking."""
        return self.liking_score * 0.8
    
    def liking_from_exposure(self) -> float:
        """Calculate liking boost from mere exposure effect."""
        return min(1.0, self.exposures * 0.05)
    
    def analyze(self, interaction_history: List[Dict[str, Any]]) -> Dict[str, float]:
        """Comprehensive liking analysis."""
        for interaction in interaction_history:
            if interaction.get("type") == "positive":
                self.increase_liking(interaction.get("amount", 0.1))
            elif interaction.get("type") == "negative":
                self.decrease_liking(interaction.get("amount", 0.1))
            elif interaction.get("type") == "exposure":
                self.expose()
            elif interaction.get("type") == "similarity":
                self.add_similarity(interaction.get("factor", "unknown"))
        
        return {
            "liking_score": self.liking_score,
            "compliance_probability": self.compliance_probability(),
            "exposures": float(self.exposures),
            "mere_exposure_effect": self.liking_from_exposure(),
            "positive_interactions": float(self.positive_interactions),
            "negative_interactions": float(self.negative_interactions),
            "interaction_ratio": self.positive_interactions / max(1, self.positive_interactions + self.negative_interactions),
            "similarity_factors": float(len(self.similarity_factors))
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train liking pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export liking analysis."""
        return {
            "liking_score": self.liking_score,
            "exposures": self.exposures,
            "positive_interactions": self.positive_interactions,
            "negative_interactions": self.negative_interactions,
            "similarity_factors": self.similarity_factors,
            "metrics": self.analyze([])
        }
    
    def reset(self):
        """Reset liking tracking."""
        self.liking_score = 0.5
        self.exposures = 0
        self.positive_interactions = 0
        self.negative_interactions = 0
        self.similarity_factors.clear()


class SocialProofEngine(PsychModel):
    """
    Social Proof Principle Implementation
    People copy the actions of others to reflect correct behavior.
    
    Models:
    - Conformity effects
    - Crowd behavior
    - Bandwagon effects
    - Viral dynamics
    """
    
    def __init__(self):
        super().__init__()
        self.observer_count = 0
        self.observations = []
        self.conformity_events = []
        
    def add_observer(self):
        """Add an observer (increases social proof)."""
        self.observer_count += 1
    
    def add_observation(self, behavior: str, count: int):
        """Track observed behavior with number of people doing it."""
        self.observations.append({
            "behavior": behavior,
            "count": count,
            "timestamp": self._get_timestamp()
        })
    
    def influence_index(self) -> float:
        """Calculate influence strength from social proof (0-1 scale)."""
        return min(1.0, self.observer_count * 0.05)
    
    def conformity_index(self, observer_count: Optional[int] = None) -> float:
        """Calculate conformity pressure."""
        count = observer_count if observer_count is not None else self.observer_count
        return min(1.0, count * 0.05)
    
    def most_influential_behavior(self) -> Optional[str]:
        """Identify behavior with most social proof."""
        if not self.observations:
            return None
        
        return max(self.observations, key=lambda x: x["count"])["behavior"]
    
    def bandwagon_effect(self, adoption_count: int) -> float:
        """
        Calculate bandwagon effect strength.
        More adopters = stronger influence to adopt.
        """
        return min(1.0, adoption_count * 0.08)
    
    def analyze(self, observation_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Comprehensive social proof analysis."""
        for obs in observation_history:
            if "behavior" in obs and "count" in obs:
                self.add_observation(obs["behavior"], obs["count"])
            if obs.get("type") == "observer":
                self.add_observer()
        
        return {
            "observer_count": float(self.observer_count),
            "influence_index": self.influence_index(),
            "conformity_index": self.conformity_index(),
            "total_observations": len(self.observations),
            "most_influential_behavior": self.most_influential_behavior(),
            "average_crowd_size": np.mean([o["count"] for o in self.observations]) if self.observations else 0.0
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train social proof pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export social proof analysis."""
        return {
            "observer_count": self.observer_count,
            "observations": self.observations,
            "metrics": self.analyze([])
        }
    
    def reset(self):
        """Reset social proof tracking."""
        self.observer_count = 0
        self.observations.clear()
        self.conformity_events.clear()


class UnityEngine(PsychModel):
    """
    Unity Principle Implementation (Cialdini's 7th principle)
    People are more influenced by those they consider part of their "tribe" or in-group.
    
    Models:
    - In-group/out-group dynamics
    - Shared identity effects
    - Tribal compliance
    """
    
    def __init__(self):
        super().__init__()
        self.in_group_markers = []
        self.shared_identities = []
        self.tribal_compliance_events = []
        
    def add_in_group_marker(self, marker: str):
        """Add an in-group identity marker."""
        self.in_group_markers.append(marker)
    
    def add_shared_identity(self, identity: str):
        """Add a shared identity or "we" connection."""
        self.shared_identities.append(identity)
    
    def unity_index(self) -> float:
        """Calculate unity/tribal connection strength."""
        return min(1.0, (len(self.in_group_markers) + len(self.shared_identities)) * 0.15)
    
    def tribal_compliance_probability(self) -> float:
        """Calculate compliance probability based on tribal unity."""
        return self.unity_index() * 0.85
    
    def analyze(self, unity_events: List[Dict[str, str]]) -> Dict[str, float]:
        """Comprehensive unity analysis."""
        for event in unity_events:
            if event.get("type") == "in_group":
                self.add_in_group_marker(event.get("marker", ""))
            elif event.get("type") == "shared_identity":
                self.add_shared_identity(event.get("identity", ""))
        
        return {
            "in_group_markers": float(len(self.in_group_markers)),
            "shared_identities": float(len(self.shared_identities)),
            "unity_index": self.unity_index(),
            "tribal_compliance_probability": self.tribal_compliance_probability(),
            "total_unity_connections": float(len(self.in_group_markers) + len(self.shared_identities))
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train unity pattern recognition."""
        pass
    
    def export(self) -> Dict:
        """Export unity analysis."""
        return {
            "in_group_markers": self.in_group_markers,
            "shared_identities": self.shared_identities,
            "metrics": self.analyze([])
        }
    
    def reset(self):
        """Reset unity tracking."""
        self.in_group_markers.clear()
        self.shared_identities.clear()
        self.tribal_compliance_events.clear()


class CialdiniInfluenceOrchestrator(PsychModel):
    """
    Master Orchestrator for all 7 Cialdini Principles
    Combines multiple influence principles for maximum persuasive effect.
    """
    
    def __init__(self):
        super().__init__()
        self.reciprocity = ReciprocityEngine()
        self.scarcity = ScarcityEngine()
        self.authority = AuthorityEngine()
        self.commitment = CommitmentConsistencyEngine()
        self.liking = LikingEngine()
        self.social_proof = SocialProofEngine()
        self.unity = UnityEngine()
        
        self.influence_events = []
        
    def apply_reciprocity(self, **kwargs) -> float:
        """Apply reciprocity principle."""
        return self.reciprocity.obligation_index()
    
    def apply_scarcity(self, **kwargs) -> float:
        """Apply scarcity principle."""
        return self.scarcity.urgency_index()
    
    def apply_authority(self, **kwargs) -> float:
        """Apply authority principle."""
        return self.authority.compliance_probability()
    
    def apply_commitment(self, **kwargs) -> float:
        """Apply commitment principle."""
        return self.commitment.consistency_index()
    
    def apply_liking(self, **kwargs) -> float:
        """Apply liking principle."""
        return self.liking.compliance_probability()
    
    def apply_social_proof(self, **kwargs) -> float:
        """Apply social proof principle."""
        return self.social_proof.influence_index()
    
    def apply_unity(self, **kwargs) -> float:
        """Apply unity principle."""
        return self.unity.tribal_compliance_probability()
    
    def calculate_combined_influence(self, active_principles: List[InfluencePrinciple]) -> float:
        """
        Calculate combined influence when multiple principles are active.
        Principles have synergistic effects.
        """
        scores = []
        
        if InfluencePrinciple.RECIPROCITY in active_principles:
            scores.append(self.apply_reciprocity())
        if InfluencePrinciple.SCARCITY in active_principles:
            scores.append(self.apply_scarcity())
        if InfluencePrinciple.AUTHORITY in active_principles:
            scores.append(self.apply_authority())
        if InfluencePrinciple.COMMITMENT in active_principles:
            scores.append(self.apply_commitment())
        if InfluencePrinciple.LIKING in active_principles:
            scores.append(self.apply_liking())
        if InfluencePrinciple.SOCIAL_PROOF in active_principles:
            scores.append(self.apply_social_proof())
        if InfluencePrinciple.UNITY in active_principles:
            scores.append(self.apply_unity())
        
        if not scores:
            return 0.0
        
        # Combined influence with synergy factor
        base_influence = np.mean(scores)
        synergy = 1.0 + (len(scores) - 1) * 0.15  # Each additional principle adds 15% synergy
        
        return min(1.0, base_influence * synergy)
    
    def analyze(self, influence_campaign: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive analysis of all influence principles."""
        return {
            "reciprocity": self.reciprocity.analyze([]),
            "scarcity": self.scarcity.analyze([]),
            "authority": self.authority.analyze([]),
            "commitment": self.commitment.analyze([]),
            "liking": self.liking.analyze([]),
            "social_proof": self.social_proof.analyze([]),
            "unity": self.unity.analyze([]),
            "combined_influence": self.calculate_combined_influence([
                InfluencePrinciple.RECIPROCITY,
                InfluencePrinciple.SCARCITY,
                InfluencePrinciple.AUTHORITY,
                InfluencePrinciple.COMMITMENT,
                InfluencePrinciple.LIKING,
                InfluencePrinciple.SOCIAL_PROOF,
                InfluencePrinciple.UNITY
            ])
        }
    
    def train(self, training_data: List[Dict], epochs: int = 10):
        """Train all influence engines."""
        self.reciprocity.train(training_data, epochs)
        self.scarcity.train(training_data, epochs)
        self.authority.train(training_data, epochs)
        self.commitment.train(training_data, epochs)
        self.liking.train(training_data, epochs)
        self.social_proof.train(training_data, epochs)
        self.unity.train(training_data, epochs)
    
    def export(self) -> Dict:
        """Export all influence analyses."""
        return {
            "reciprocity": self.reciprocity.export(),
            "scarcity": self.scarcity.export(),
            "authority": self.authority.export(),
            "commitment": self.commitment.export(),
            "liking": self.liking.export(),
            "social_proof": self.social_proof.export(),
            "unity": self.unity.export(),
            "influence_events": self.influence_events
        }
    
    def reset(self):
        """Reset all influence engines."""
        self.reciprocity.reset()
        self.scarcity.reset()
        self.authority.reset()
        self.commitment.reset()
        self.liking.reset()
        self.social_proof.reset()
        self.unity.reset()
        self.influence_events.clear()
