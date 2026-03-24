"""
Mega-Identity Construction and Analysis.

Advanced models for understanding identity fusion,
mega-identity formation, and identity-based polarization.

Based on concepts from "Wrong" by Dannagal Young.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import math

from ..core.base import PsychModel, PsychOutput, AnalysisDomain
from ..core.schemas import IdentityMarker, IdentityType


class IdentityFusionLevel(Enum):
    """Levels of identity fusion."""
    DISTINCT = "distinct"  # Identities are separate
    OVERLAPPING = "overlapping"  # Some connection
    ALIGNED = "aligned"  # Move together
    FUSED = "fused"  # Inseparable
    SINGULAR = "singular"  # One identity dominates all


class IdentityThreatType(Enum):
    """Types of identity threats."""
    DISTINCTIVENESS = "distinctiveness"  # Group not unique
    STATUS = "status"  # Group status challenged
    LEGITIMACY = "legitimacy"  # Group existence questioned
    CATEGORIZATION = "categorization"  # Forced into wrong category


@dataclass
class IdentityComponent:
    """Represents a single identity component."""
    
    name: str
    type: IdentityType
    
    # Centrality and strength
    centrality: float = 0.5  # How central to self-concept
    strength: float = 0.5  # How strongly held
    
    # Social aspects
    in_group_size: str = "medium"  # small, medium, large
    social_identification: float = 0.5  # Identification with group
    
    # Alignment
    politically_aligned: bool = False
    aligned_with: List[str] = field(default_factory=list)
    
    # Threat sensitivity
    threat_sensitivity: float = 0.5
    
    @property
    def fusion_readiness(self) -> float:
        """How ready this identity is to fuse with others."""
        return (
            self.centrality * 0.3 +
            self.strength * 0.3 +
            self.social_identification * 0.2 +
            self.threat_sensitivity * 0.2
        )


@dataclass
class MegaIdentity:
    """
    Represents a mega-identity structure.
    
    Mega-identity = multiple identities (political, religious, 
    cultural, etc.) fused into one super-identity.
    """
    
    name: str
    core_identity: str  # The dominant identity anchor
    
    # Component identities
    components: List[IdentityComponent] = field(default_factory=list)
    
    # Fusion metrics
    fusion_level: IdentityFusionLevel = IdentityFusionLevel.DISTINCT
    fusion_score: float = 0.0
    
    # Characteristics
    rigidity: float = 0.5
    emotional_intensity: float = 0.5
    threat_response: float = 0.5  # Response to perceived threats
    
    # Social dynamics
    in_group_commitment: float = 0.5
    out_group_hostility: float = 0.5
    
    @property
    def polarization_potential(self) -> float:
        """Calculate polarization potential."""
        return (
            self.fusion_score * 0.3 +
            self.rigidity * 0.2 +
            self.emotional_intensity * 0.2 +
            self.out_group_hostility * 0.3
        )


@dataclass
class SharedReality:
    """
    Represents shared reality with a group.
    
    From "Wrong": Shared reality is the experience of having
    one's inner states validated by others.
    """
    
    group_name: str
    
    # Shared reality dimensions
    epistemic_trust: float = 0.5  # Trust in group's knowledge
    relational_connection: float = 0.5  # Connection to group members
    identity_expression: float = 0.5  # Express identity through group
    
    # Content
    shared_beliefs: List[str] = field(default_factory=list)
    shared_enemies: List[str] = field(default_factory=list)
    shared_narratives: List[str] = field(default_factory=list)
    
    @property
    def shared_reality_score(self) -> float:
        """Calculate shared reality strength."""
        base = (
            self.epistemic_trust * 0.35 +
            self.relational_connection * 0.35 +
            self.identity_expression * 0.3
        )
        
        # Boost for shared enemies (they strengthen bonding)
        enemy_boost = min(len(self.shared_enemies) * 0.05, 0.2)
        
        return min(base + enemy_boost, 1.0)


class MegaIdentityEngine(PsychModel):
    """
    Engine for analyzing and modeling mega-identity dynamics.
    
    The MICE (Mega-Identity Construction Engine) from "Wrong".
    """
    
    def __init__(self):
        self.mega_identities: List[MegaIdentity] = []
        self.shared_realities: List[SharedReality] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze mega-identity patterns."""
        components = self._parse_identity_components(
            input_data.get("identities", [])
        )
        
        # Construct mega-identity
        mega = self.construct_mega_identity(
            components,
            core_identity=input_data.get("core_identity", "political")
        )
        
        # Analyze shared reality
        shared_reality = self._build_shared_reality(input_data)
        
        # Build identity markers
        markers = [
            IdentityMarker(
                identity_type=c.type,
                strength=c.strength,
                rigidity=mega.rigidity,
                associated_beliefs=c.aligned_with,
            )
            for c in components[:3]  # Top 3
        ]
        
        return PsychOutput(
            biases=[],
            emotions=[],
            behaviors=[],
            identity_markers=markers,
            risk_factors=[
                f"Mega-identity polarization potential: {mega.polarization_potential:.0%}"
            ] if mega.polarization_potential > 0.5 else [],
            confidence=0.7,
            raw_output={
                "mega_identity": {
                    "name": mega.name,
                    "core": mega.core_identity,
                    "fusion_level": mega.fusion_level.value,
                    "fusion_score": mega.fusion_score,
                    "polarization_potential": mega.polarization_potential,
                },
                "shared_reality": shared_reality.__dict__ if shared_reality else None,
                "component_count": len(components),
            }
        )
    
    def _parse_identity_components(
        self,
        identity_data: List[Dict[str, Any]]
    ) -> List[IdentityComponent]:
        """Parse identity data into components."""
        components = []
        
        for data in identity_data:
            component = IdentityComponent(
                name=data.get("name", "Unknown"),
                type=IdentityType(data.get("type", "social")),
                centrality=data.get("centrality", 0.5),
                strength=data.get("strength", 0.5),
                social_identification=data.get("social_identification", 0.5),
                politically_aligned=data.get("politically_aligned", False),
                aligned_with=data.get("aligned_with", []),
                threat_sensitivity=data.get("threat_sensitivity", 0.5),
            )
            components.append(component)
        
        return components
    
    def _build_shared_reality(
        self,
        data: Dict[str, Any]
    ) -> Optional[SharedReality]:
        """Build shared reality from data."""
        if not data.get("group_name"):
            return None
        
        shared_reality = SharedReality(
            group_name=data.get("group_name", ""),
            epistemic_trust=data.get("epistemic_trust", 0.5),
            relational_connection=data.get("relational_connection", 0.5),
            identity_expression=data.get("identity_expression", 0.5),
            shared_beliefs=data.get("shared_beliefs", []),
            shared_enemies=data.get("shared_enemies", []),
            shared_narratives=data.get("shared_narratives", []),
        )
        
        self.shared_realities.append(shared_reality)
        return shared_reality
    
    def construct_mega_identity(
        self,
        components: List[IdentityComponent],
        core_identity: str = "political"
    ) -> MegaIdentity:
        """
        Construct mega-identity from component identities.
        """
        if not components:
            return MegaIdentity(
                name="Empty",
                core_identity=core_identity,
                fusion_level=IdentityFusionLevel.DISTINCT,
            )
        
        # Calculate fusion score
        fusion_score = self._calculate_fusion_score(components)
        
        # Determine fusion level
        fusion_level = self._determine_fusion_level(fusion_score)
        
        # Calculate aggregate properties
        avg_rigidity = sum(1 - c.fusion_readiness for c in components) / len(components)
        avg_emotional = sum(c.threat_sensitivity for c in components) / len(components)
        
        # Out-group hostility increases with alignment
        aligned_count = sum(1 for c in components if c.politically_aligned)
        hostility = (aligned_count / len(components)) * 0.6
        
        mega = MegaIdentity(
            name=f"{core_identity.title()} Mega-Identity",
            core_identity=core_identity,
            components=components,
            fusion_level=fusion_level,
            fusion_score=fusion_score,
            rigidity=avg_rigidity,
            emotional_intensity=avg_emotional,
            threat_response=avg_emotional * 0.8,
            in_group_commitment=fusion_score * 0.9,
            out_group_hostility=hostility,
        )
        
        self.mega_identities.append(mega)
        return mega
    
    def _calculate_fusion_score(
        self,
        components: List[IdentityComponent]
    ) -> float:
        """Calculate identity fusion score."""
        if len(components) < 2:
            return 0.0
        
        # Check alignment
        aligned_count = sum(1 for c in components if c.politically_aligned)
        alignment_ratio = aligned_count / len(components)
        
        # Check strength convergence
        strengths = [c.strength for c in components]
        avg_strength = sum(strengths) / len(strengths)
        
        # Check centrality overlap
        centralities = [c.centrality for c in components]
        centrality_concentration = max(centralities) - min(centralities)
        centrality_factor = 1 - centrality_concentration  # Higher when similar
        
        fusion = (
            alignment_ratio * 0.5 +
            avg_strength * 0.25 +
            centrality_factor * 0.25
        )
        
        return min(fusion, 1.0)
    
    def _determine_fusion_level(self, score: float) -> IdentityFusionLevel:
        """Determine fusion level from score."""
        if score < 0.2:
            return IdentityFusionLevel.DISTINCT
        elif score < 0.4:
            return IdentityFusionLevel.OVERLAPPING
        elif score < 0.6:
            return IdentityFusionLevel.ALIGNED
        elif score < 0.8:
            return IdentityFusionLevel.FUSED
        else:
            return IdentityFusionLevel.SINGULAR
    
    def simulate_identity_threat(
        self,
        mega: MegaIdentity,
        threat: IdentityThreatType,
        intensity: float
    ) -> Dict[str, Any]:
        """
        Simulate response to identity threat.
        """
        # Calculate threat response
        base_response = mega.threat_response * intensity
        
        # Fusion amplifies threat response
        fusion_amplifier = 1 + (mega.fusion_score * 0.5)
        amplified_response = base_response * fusion_amplifier
        
        # Predict behaviors
        behaviors = self._predict_threat_behaviors(
            amplified_response,
            mega.out_group_hostility
        )
        
        # Calculate defensive mechanisms
        defenses = self._calculate_defenses(mega, threat)
        
        return {
            "threat_type": threat.value,
            "threat_intensity": intensity,
            "response_intensity": min(amplified_response, 1.0),
            "fusion_amplification": fusion_amplifier,
            "predicted_behaviors": behaviors,
            "defensive_mechanisms": defenses,
            "risk_level": "high" if amplified_response > 0.7 else 
                         "moderate" if amplified_response > 0.4 else "low",
            "de_escalation_strategies": self._recommend_de_escalation(
                mega, amplified_response
            ),
        }
    
    def _predict_threat_behaviors(
        self,
        response_intensity: float,
        hostility: float
    ) -> List[str]:
        """Predict behaviors in response to threat."""
        behaviors = []
        
        if response_intensity > 0.3:
            behaviors.append("Increased in-group bonding")
        if response_intensity > 0.5:
            behaviors.append("Defensive information seeking")
        if response_intensity > 0.6:
            behaviors.append("Out-group derogation")
        if response_intensity > 0.7:
            behaviors.append("Identity assertion behaviors")
        if response_intensity > 0.8 and hostility > 0.6:
            behaviors.append("Aggressive out-group confrontation")
        
        return behaviors
    
    def _calculate_defenses(
        self,
        mega: MegaIdentity,
        threat: IdentityThreatType
    ) -> List[str]:
        """Calculate activated defensive mechanisms."""
        defenses = []
        
        if mega.rigidity > 0.6:
            defenses.append("Belief rigidification")
        
        if mega.emotional_intensity > 0.6:
            defenses.append("Emotional reasoning activation")
        
        if threat == IdentityThreatType.DISTINCTIVENESS:
            defenses.append("Group differentiation emphasis")
        elif threat == IdentityThreatType.STATUS:
            defenses.append("In-group favoritism increase")
        elif threat == IdentityThreatType.LEGITIMACY:
            defenses.append("Historical narrative reinforcement")
        
        if mega.fusion_score > 0.7:
            defenses.append("All-or-nothing thinking")
        
        return defenses
    
    def _recommend_de_escalation(
        self,
        mega: MegaIdentity,
        response: float
    ) -> List[str]:
        """Recommend de-escalation strategies."""
        strategies = []
        
        strategies.append(
            "Acknowledge the validity of identity concerns"
        )
        
        if response > 0.6:
            strategies.append(
                "Provide face-saving alternatives"
            )
        
        if mega.fusion_score > 0.6:
            strategies.append(
                "Appeal to cross-cutting identities"
            )
        
        if mega.out_group_hostility > 0.5:
            strategies.append(
                "Humanize the perceived out-group"
            )
        
        strategies.append(
            "Create superordinate goals requiring cooperation"
        )
        
        return strategies
    
    def analyze_identity_sort(
        self,
        historical_alignments: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Analyze identity sorting over time.
        
        Identity sorting = identities becoming predictive of each other
        """
        if len(historical_alignments) < 2:
            return {"status": "insufficient data"}
        
        # Calculate alignment trends
        alignment_scores = []
        for period in historical_alignments:
            aligned = sum(1 for i in period.get("identities", []) 
                         if i.get("politically_aligned", False))
            total = len(period.get("identities", [1]))
            alignment_scores.append(aligned / max(total, 1))
        
        # Calculate trend
        trend = alignment_scores[-1] - alignment_scores[0]
        
        return {
            "current_alignment": alignment_scores[-1] if alignment_scores else 0,
            "alignment_trend": trend,
            "trend_direction": "increasing" if trend > 0.1 else 
                             "decreasing" if trend < -0.1 else "stable",
            "sorting_risk": alignment_scores[-1] > 0.7,
            "historical_scores": alignment_scores,
            "interpretation": self._interpret_sorting(alignment_scores[-1], trend),
        }
    
    def _interpret_sorting(self, current: float, trend: float) -> str:
        """Interpret identity sorting."""
        if current > 0.8:
            return "Severe sorting - identities highly predictive of politics"
        elif current > 0.6:
            if trend > 0:
                return "High and increasing sorting - concerning trajectory"
            else:
                return "High but stabilizing sorting"
        elif current > 0.4:
            return "Moderate sorting - some cross-cutting identities remain"
        else:
            return "Low sorting - healthy identity diversity"
    
    def calculate_belief_recalibration_score(
        self,
        messenger_humility: float,
        messenger_vulnerability: float,
        in_group_status: float,
        correction_accuracy: float
    ) -> Dict[str, Any]:
        """
        Calculate potential for belief recalibration.
        
        BRS = (H + V + S) × C
        """
        from ..core.metrics import calculate_disruption_potential
        
        brs = calculate_disruption_potential(
            humility=messenger_humility,
            vulnerability=messenger_vulnerability,
            ingroup_status=in_group_status,
            correction_accuracy=correction_accuracy
        )
        
        return {
            "recalibration_score": brs,
            "components": {
                "humility_effect": messenger_humility / 3,
                "vulnerability_effect": messenger_vulnerability / 3,
                "ingroup_effect": in_group_status / 3,
                "accuracy_multiplier": correction_accuracy,
            },
            "interpretation": self._interpret_brs(brs),
            "recommendations": self._recommend_recalibration_approach(brs),
        }
    
    def _interpret_brs(self, score: float) -> str:
        """Interpret belief recalibration score."""
        if score > 0.7:
            return "High recalibration potential - conditions favorable"
        elif score > 0.5:
            return "Moderate potential - some resistance expected"
        elif score > 0.3:
            return "Low potential - significant barriers present"
        else:
            return "Very low potential - approach may backfire"
    
    def _recommend_recalibration_approach(self, score: float) -> List[str]:
        """Recommend recalibration approach."""
        if score > 0.5:
            return [
                "Direct but respectful correction may work",
                "Provide clear evidence from trusted sources",
                "Focus on accuracy over identity",
            ]
        else:
            return [
                "Indirect approaches recommended",
                "Focus on messenger credibility first",
                "Use in-group messengers if possible",
                "Avoid direct confrontation",
                "Plant seeds, don't force harvest",
            ]
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train on identity examples."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export engine configuration."""
        return {
            "type": "mega_identity_engine",
            "mega_identity_count": len(self.mega_identities),
            "shared_reality_count": len(self.shared_realities),
        }
    
    def reset(self) -> None:
        """Reset engine state."""
        self.mega_identities = []
        self.shared_realities = []
