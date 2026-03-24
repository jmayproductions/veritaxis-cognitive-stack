"""
Polarization and Echo Chamber Analysis.

Models for analyzing political polarization, echo chambers,
and identity-based belief systems based on "Wrong" frameworks.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import math

from ..core.base import PsychModel, PsychOutput, AnalysisDomain, RiskLevel
from ..core.schemas import IdentityMarker, IdentityType, BiasMatch, BiasCategory
from ..core.metrics import (
    calculate_polarization_index,
    calculate_belief_entrenchment,
    calculate_anchoring_resistance,
    calculate_disruption_potential,
)


class PolarizationType(Enum):
    """Types of polarization."""
    IDEOLOGICAL = "ideological"  # Policy differences
    AFFECTIVE = "affective"  # Emotional hostility
    BEHAVIORAL = "behavioral"  # Avoiding other side
    PERCEIVED = "perceived"  # Exaggerated differences


class EchoChamberStrength(Enum):
    """Echo chamber strength levels."""
    MINIMAL = "minimal"
    MILD = "mild"
    MODERATE = "moderate"
    STRONG = "strong"
    SEALED = "sealed"


@dataclass
class EchoChamber:
    """
    Represents an echo chamber environment.
    
    From "Wrong": Echo chambers create shared reality that
    reinforces beliefs through social validation.
    """
    name: str
    topic_domain: str
    
    # Chamber characteristics
    information_diversity: float = 0.5  # Higher = more diverse
    outgroup_exposure: float = 0.5  # Exposure to opposing views
    conformity_pressure: float = 0.5  # Pressure to agree
    
    # Social dynamics
    group_cohesion: float = 0.5
    identity_fusion: float = 0.5
    shared_reality_strength: float = 0.5
    
    # Content characteristics
    emotional_content_ratio: float = 0.5
    outrage_amplification: float = 0.5
    
    @property
    def strength(self) -> EchoChamberStrength:
        """Calculate echo chamber strength."""
        # Invert diversity for echo effect
        echo_score = (
            (1 - self.information_diversity) * 0.3 +
            (1 - self.outgroup_exposure) * 0.3 +
            self.conformity_pressure * 0.2 +
            self.shared_reality_strength * 0.2
        )
        
        if echo_score < 0.2:
            return EchoChamberStrength.MINIMAL
        elif echo_score < 0.4:
            return EchoChamberStrength.MILD
        elif echo_score < 0.6:
            return EchoChamberStrength.MODERATE
        elif echo_score < 0.8:
            return EchoChamberStrength.STRONG
        else:
            return EchoChamberStrength.SEALED


@dataclass
class PolarizationProfile:
    """
    Profile of an individual's polarization state.
    """
    # Polarization dimensions
    ideological_distance: float = 0.5  # Distance from center
    affective_polarization: float = 0.5  # Hostility toward outgroup
    perceived_polarization: float = 0.5  # Perception of how polarized others are
    
    # Identity factors
    political_identity_strength: float = 0.5
    identity_centrality: float = 0.5
    
    # Information environment
    media_diet_diversity: float = 0.5
    echo_chamber_exposure: float = 0.5
    
    # Behavioral indicators
    outgroup_contact: float = 0.5
    bridge_building_tendency: float = 0.5
    
    @property
    def polarization_risk(self) -> float:
        """Calculate overall polarization risk."""
        risk_factors = [
            self.affective_polarization,
            self.political_identity_strength,
            1 - self.media_diet_diversity,
            self.echo_chamber_exposure,
            1 - self.outgroup_contact,
        ]
        return sum(risk_factors) / len(risk_factors)


@dataclass
class BeliefSystem:
    """
    Represents a connected belief system.
    
    From "Wrong": Beliefs cluster around identity and
    become resistant to change as a system.
    """
    core_beliefs: List[str]
    peripheral_beliefs: List[str]
    
    # System properties
    coherence: float = 0.5  # Internal consistency
    flexibility: float = 0.5  # Openness to revision
    identity_integration: float = 0.5  # Connection to identity
    
    # Entrenchment factors
    emotional_attachment: float = 0.5
    social_reinforcement: float = 0.5
    years_held: int = 0
    
    @property
    def entrenchment_score(self) -> float:
        """Calculate belief system entrenchment."""
        return calculate_belief_entrenchment(
            self.emotional_attachment * 10,  # Scale to 0-10
            int(self.social_reinforcement * 100),  # Social rewards
            self.identity_integration
        )


# =============================================================================
# POLARIZATION DYNAMICS
# =============================================================================

POLARIZATION_MECHANISMS: Dict[str, Dict[str, Any]] = {
    "false_polarization": {
        "name": "False Polarization",
        "description": "Perceiving opponents as more extreme than they are",
        "symptoms": [
            "stereotyping opposing views",
            "assuming worst about other side",
            "inability to accurately describe opponent's position",
        ],
        "intervention": "Accurate information about opposing views",
    },
    "moral_reframing": {
        "name": "Moral Reframing Failure",
        "description": "Inability to frame arguments in opponent's moral language",
        "symptoms": [
            "using own moral foundations exclusively",
            "dismissing opponent's values",
            "ineffective persuasion attempts",
        ],
        "intervention": "Learn opponent's moral foundations and reframe",
    },
    "tribal_epistemology": {
        "name": "Tribal Epistemology",
        "description": "Determining truth based on group membership",
        "symptoms": [
            "believing claims from in-group sources only",
            "rejecting valid information from out-group",
            "equating source identity with credibility",
        ],
        "intervention": "Focus on evidence quality, not source identity",
    },
    "mega_identity": {
        "name": "Mega-Identity Formation",
        "description": "Multiple identities fusing into one political identity",
        "symptoms": [
            "political identity predicts other identities",
            "intense emotional response to political disagreement",
            "viewing politics as existential",
        ],
        "intervention": "Cultivate cross-cutting identities",
    },
    "outrage_addiction": {
        "name": "Outrage Addiction",
        "description": "Seeking outrage-inducing content for emotional reward",
        "symptoms": [
            "seeking content that makes you angry",
            "sharing before verifying",
            "dopamine response to outrage",
        ],
        "intervention": "Outrage fasting and mindful media consumption",
    },
}


class PolarizationAnalyzer(PsychModel):
    """
    Analyzes polarization patterns and echo chamber dynamics.
    
    Based on concepts from "Wrong" by Dannagal Young and
    polarization research.
    """
    
    def __init__(self):
        self.mechanisms = POLARIZATION_MECHANISMS
        self.profiles: List[PolarizationProfile] = []
        self.echo_chambers: List[EchoChamber] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze polarization patterns."""
        profile = self.build_profile(input_data)
        
        # Detect mechanisms
        mechanisms = self._detect_mechanisms(input_data)
        
        # Analyze echo chamber
        chamber = self._analyze_echo_chamber(input_data)
        
        # Build identity markers
        identity_markers = [
            IdentityMarker(
                identity_type=IdentityType.POLITICAL,
                strength=profile.political_identity_strength,
                rigidity=1 - profile.bridge_building_tendency,
                associated_beliefs=input_data.get("beliefs", []),
            )
        ]
        
        # Risk factors
        risk_factors = []
        if profile.polarization_risk > 0.7:
            risk_factors.append("High polarization risk")
        if profile.affective_polarization > 0.7:
            risk_factors.append("High affective polarization")
        if chamber and chamber.strength in [EchoChamberStrength.STRONG, EchoChamberStrength.SEALED]:
            risk_factors.append("Strong echo chamber exposure")
        
        return PsychOutput(
            biases=[],
            emotions=[],
            behaviors=[],
            identity_markers=identity_markers,
            risk_factors=risk_factors,
            confidence=0.7,
            raw_output={
                "profile": profile.__dict__,
                "echo_chamber": chamber.__dict__ if chamber else None,
                "mechanisms": mechanisms,
                "polarization_risk": profile.polarization_risk,
            }
        )
    
    def build_profile(self, data: Dict[str, Any]) -> PolarizationProfile:
        """Build polarization profile from data."""
        profile = PolarizationProfile(
            ideological_distance=data.get("ideological_distance", 0.5),
            affective_polarization=data.get("affective_polarization", 0.5),
            perceived_polarization=data.get("perceived_polarization", 0.5),
            political_identity_strength=data.get("political_identity_strength", 0.5),
            identity_centrality=data.get("identity_centrality", 0.5),
            media_diet_diversity=data.get("media_diversity", 0.5),
            echo_chamber_exposure=data.get("echo_exposure", 0.5),
            outgroup_contact=data.get("outgroup_contact", 0.5),
            bridge_building_tendency=data.get("bridge_building", 0.5),
        )
        
        self.profiles.append(profile)
        return profile
    
    def _detect_mechanisms(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect active polarization mechanisms."""
        detected = []
        
        # Check behavioral indicators
        behaviors = data.get("behaviors", [])
        beliefs = data.get("beliefs", [])
        
        for mech_id, mechanism in self.mechanisms.items():
            symptoms = mechanism.get("symptoms", [])
            evidence = []
            
            for symptom in symptoms:
                if any(symptom.lower() in b.lower() for b in behaviors + beliefs):
                    evidence.append(symptom)
            
            if evidence:
                detected.append({
                    "mechanism": mechanism["name"],
                    "evidence": evidence,
                    "intervention": mechanism["intervention"],
                })
        
        return detected
    
    def _analyze_echo_chamber(
        self,
        data: Dict[str, Any]
    ) -> Optional[EchoChamber]:
        """Analyze echo chamber characteristics."""
        media_sources = data.get("media_sources", [])
        if not media_sources:
            return None
        
        chamber = EchoChamber(
            name="Primary Information Environment",
            topic_domain=data.get("primary_topic", "general"),
            information_diversity=data.get("source_diversity", 0.5),
            outgroup_exposure=data.get("outgroup_exposure", 0.5),
            conformity_pressure=data.get("conformity_pressure", 0.5),
            group_cohesion=data.get("group_cohesion", 0.5),
            identity_fusion=data.get("identity_fusion", 0.5),
            shared_reality_strength=data.get("shared_reality", 0.5),
            emotional_content_ratio=data.get("emotional_content", 0.5),
            outrage_amplification=data.get("outrage_amplification", 0.5),
        )
        
        self.echo_chambers.append(chamber)
        return chamber
    
    def calculate_polarization_index(
        self,
        profile: PolarizationProfile,
        echo_chamber: Optional[EchoChamber] = None
    ) -> Dict[str, Any]:
        """
        Calculate comprehensive polarization index.
        """
        # Core polarization from profile
        pol_index = calculate_polarization_index(
            identity_rigidity=profile.political_identity_strength,
            echo_exposure=profile.echo_chamber_exposure,
            outgroup_animosity=profile.affective_polarization,
            media_fragmentation=1 - profile.media_diet_diversity
        )
        
        # Adjust for echo chamber if present
        if echo_chamber:
            chamber_effect = (1 - echo_chamber.information_diversity) * 0.1
            pol_index = min(pol_index + chamber_effect, 1.0)
        
        return {
            "polarization_index": pol_index,
            "category": self._categorize_polarization(pol_index),
            "risk_level": RiskLevel.CRITICAL if pol_index > 0.8 else 
                         RiskLevel.HIGH if pol_index > 0.6 else
                         RiskLevel.MODERATE if pol_index > 0.4 else
                         RiskLevel.LOW,
            "components": {
                "ideological": profile.ideological_distance,
                "affective": profile.affective_polarization,
                "perceived": profile.perceived_polarization,
                "behavioral": 1 - profile.outgroup_contact,
            },
            "recommendations": self._generate_depolarization_recommendations(
                pol_index, profile
            ),
        }
    
    def _categorize_polarization(self, index: float) -> str:
        """Categorize polarization level."""
        if index < 0.2:
            return "minimal"
        elif index < 0.4:
            return "mild"
        elif index < 0.6:
            return "moderate"
        elif index < 0.8:
            return "high"
        else:
            return "severe"
    
    def _generate_depolarization_recommendations(
        self,
        index: float,
        profile: PolarizationProfile
    ) -> List[str]:
        """Generate depolarization recommendations."""
        recommendations = []
        
        if profile.media_diet_diversity < 0.4:
            recommendations.append(
                "Diversify media diet - add sources from different perspectives"
            )
        
        if profile.outgroup_contact < 0.4:
            recommendations.append(
                "Increase positive contact with people holding different views"
            )
        
        if profile.affective_polarization > 0.6:
            recommendations.append(
                "Practice humanizing the other side - seek individual stories"
            )
        
        if profile.political_identity_strength > 0.7:
            recommendations.append(
                "Cultivate non-political identities and cross-cutting affiliations"
            )
        
        if index > 0.6:
            recommendations.append(
                "Consider 'outrage fasting' - limit outrage-inducing content"
            )
        
        recommendations.append(
            "Focus on understanding before persuading"
        )
        
        return recommendations[:5]
    
    def simulate_belief_resistance(
        self,
        belief_system: BeliefSystem,
        challenge: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Simulate resistance to belief challenge.
        
        Based on Identity Anchoring Resistance Model (IARM).
        """
        # Calculate anchoring resistance
        resistance = calculate_anchoring_resistance(
            media_reinforcement=challenge.get("counter_media", 0.5),
            social_reward=belief_system.social_reinforcement,
            cognitive_load=challenge.get("complexity", 0.5)
        )
        
        # Calculate disruption potential
        disruption = calculate_disruption_potential(
            humility=challenge.get("messenger_humility", 0.5),
            vulnerability=challenge.get("messenger_vulnerability", 0.5),
            ingroup_status=challenge.get("messenger_ingroup", 0.5),
            correction_accuracy=challenge.get("accuracy", 0.5)
        )
        
        # Net effect
        net_change_potential = max(0, disruption - resistance)
        
        # Predict response
        if net_change_potential < 0.1:
            response = "Strong resistance - belief likely strengthened (backfire effect)"
        elif net_change_potential < 0.3:
            response = "Moderate resistance - belief maintained but doubt introduced"
        elif net_change_potential < 0.5:
            response = "Mild acceptance - peripheral belief adjustment possible"
        else:
            response = "Openness to change - core belief revision possible"
        
        return {
            "resistance_score": resistance,
            "disruption_potential": disruption,
            "net_change_potential": net_change_potential,
            "predicted_response": response,
            "recommendations": self._recommend_persuasion_approach(
                belief_system, resistance
            ),
        }
    
    def _recommend_persuasion_approach(
        self,
        belief_system: BeliefSystem,
        resistance: float
    ) -> List[str]:
        """Recommend persuasion approach based on resistance."""
        recommendations = []
        
        if resistance > 0.7:
            recommendations.extend([
                "Avoid direct confrontation - use curiosity instead",
                "Focus on shared values, not disputed facts",
                "Use in-group messenger if possible",
                "Small, incremental steps rather than big changes",
            ])
        elif resistance > 0.4:
            recommendations.extend([
                "Acknowledge valid concerns before presenting alternatives",
                "Use narrative and story over statistics",
                "Create safe space for belief exploration",
            ])
        else:
            recommendations.extend([
                "Present clear evidence with credible sources",
                "Address both emotional and logical components",
                "Provide face-saving alternatives",
            ])
        
        return recommendations
    
    def analyze_mega_identity(
        self,
        identities: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze mega-identity formation.
        
        Mega-identity = fusion of multiple identities into
        one dominant political/social identity.
        """
        # Check for alignment across identities
        political_aligned = 0
        total_identities = len(identities)
        
        if total_identities == 0:
            return {"mega_identity_risk": 0.0, "status": "insufficient data"}
        
        # Look for identity alignment
        for identity in identities:
            if identity.get("politically_aligned", False):
                political_aligned += 1
        
        alignment_ratio = political_aligned / total_identities
        
        # Calculate mega-identity risk
        mega_risk = alignment_ratio * 0.7
        
        # Add for identity strength
        avg_strength = sum(i.get("strength", 0.5) for i in identities) / total_identities
        mega_risk += avg_strength * 0.3
        
        return {
            "mega_identity_risk": mega_risk,
            "identity_alignment": alignment_ratio,
            "status": self._interpret_mega_identity(mega_risk),
            "cross_cutting_count": total_identities - political_aligned,
            "recommendations": [
                "Cultivate identities that cross political lines",
                "Join groups with diverse political compositions",
                "Focus on shared non-political interests",
            ] if mega_risk > 0.5 else [],
        }
    
    def _interpret_mega_identity(self, risk: float) -> str:
        """Interpret mega-identity risk."""
        if risk < 0.3:
            return "Low mega-identity fusion - healthy identity diversity"
        elif risk < 0.5:
            return "Moderate alignment - some identity sorting present"
        elif risk < 0.7:
            return "High alignment - mega-identity forming"
        else:
            return "Severe fusion - single mega-identity dominating"
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train on polarization examples."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export analyzer configuration."""
        return {
            "type": "polarization_analyzer",
            "profile_count": len(self.profiles),
            "chamber_count": len(self.echo_chambers),
        }
    
    def reset(self) -> None:
        """Reset analyzer state."""
        self.profiles = []
        self.echo_chambers = []
