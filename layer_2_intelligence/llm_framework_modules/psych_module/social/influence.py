"""
Social Influence Analysis.

Models for analyzing social influence, conformity,
and group dynamics.
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

from ..core.base import PsychModel, PsychOutput, AnalysisDomain
from ..core.schemas import InfluenceVector


class InfluenceType(Enum):
    """Types of social influence."""
    INFORMATIONAL = "informational"  # Accepting info from others
    NORMATIVE = "normative"  # Conforming to be accepted
    IDENTIFICATION = "identification"  # Influence from admired groups
    INTERNALIZATION = "internalization"  # Fully adopting beliefs


class ConformityLevel(Enum):
    """Levels of conformity behavior."""
    INDEPENDENT = "independent"
    MILD_CONFORMITY = "mild_conformity"
    MODERATE_CONFORMITY = "moderate_conformity"
    HIGH_CONFORMITY = "high_conformity"
    TOTAL_CONFORMITY = "total_conformity"


class GroupRole(Enum):
    """Roles within groups."""
    LEADER = "leader"
    FOLLOWER = "follower"
    INFLUENCER = "influencer"
    GATEKEEPER = "gatekeeper"
    BRIDGE = "bridge"
    PERIPHERAL = "peripheral"
    DEVIANT = "deviant"


@dataclass
class SocialNetwork:
    """Represents an individual's social network."""
    
    name: str
    
    # Network structure
    network_size: int = 0
    close_ties: int = 0  # Strong relationships
    weak_ties: int = 0  # Acquaintances
    
    # Network properties
    density: float = 0.5  # How connected contacts are
    diversity: float = 0.5  # Viewpoint diversity
    centrality: float = 0.5  # Individual's position
    
    # Influence dynamics
    influence_received: float = 0.5
    influence_exerted: float = 0.5
    
    @property
    def bridging_capital(self) -> float:
        """Calculate bridging social capital (diverse connections)."""
        return self.diversity * (self.weak_ties / max(self.network_size, 1))
    
    @property
    def bonding_capital(self) -> float:
        """Calculate bonding social capital (close connections)."""
        return (1 - self.diversity) * (self.close_ties / max(self.network_size, 1)) * self.density


@dataclass
class InfluenceProfile:
    """Profile of social influence patterns."""
    
    # Susceptibility to influence
    conformity_tendency: float = 0.5
    authority_deference: float = 0.5
    peer_influence_susceptibility: float = 0.5
    
    # Influence style
    primary_influence_type: InfluenceType = InfluenceType.INFORMATIONAL
    persuadability: float = 0.5
    
    # Group dynamics
    group_identification: float = 0.5
    independent_thinking: float = 0.5
    
    # Social comparison
    upward_comparison: float = 0.5
    downward_comparison: float = 0.5
    
    @property
    def influence_resistance(self) -> float:
        """Calculate resistance to social influence."""
        return (
            self.independent_thinking * 0.4 +
            (1 - self.conformity_tendency) * 0.3 +
            (1 - self.authority_deference) * 0.15 +
            (1 - self.peer_influence_susceptibility) * 0.15
        )


# =============================================================================
# INFLUENCE TACTICS
# =============================================================================

INFLUENCE_TACTICS: Dict[str, Dict[str, Any]] = {
    "reciprocity": {
        "name": "Reciprocity",
        "description": "People feel obligated to return favors",
        "triggers": ["free gift", "favor", "helped me"],
        "defense": "Accept gifts without feeling obligated",
        "effectiveness": 0.8,
    },
    "commitment_consistency": {
        "name": "Commitment and Consistency",
        "description": "People want to be consistent with prior commitments",
        "triggers": ["you said", "you agreed", "you promised"],
        "defense": "Recognize when consistency is being exploited",
        "effectiveness": 0.7,
    },
    "social_proof": {
        "name": "Social Proof",
        "description": "People follow what others do",
        "triggers": ["everyone", "popular", "trending", "bestselling"],
        "defense": "Evaluate independently of crowd behavior",
        "effectiveness": 0.8,
    },
    "authority": {
        "name": "Authority",
        "description": "People defer to experts and authorities",
        "triggers": ["expert", "doctor", "studies show", "research"],
        "defense": "Verify credentials and relevance",
        "effectiveness": 0.7,
    },
    "liking": {
        "name": "Liking",
        "description": "People say yes to those they like",
        "triggers": ["friend", "similar", "compliment", "attractive"],
        "defense": "Separate the person from the proposal",
        "effectiveness": 0.7,
    },
    "scarcity": {
        "name": "Scarcity",
        "description": "People want what's limited",
        "triggers": ["limited", "only", "last chance", "exclusive"],
        "defense": "Evaluate based on need, not availability",
        "effectiveness": 0.8,
    },
    "unity": {
        "name": "Unity",
        "description": "People favor those in their in-group",
        "triggers": ["we", "us", "our people", "family"],
        "defense": "Recognize in-group manipulation",
        "effectiveness": 0.9,
    },
}


class SocialInfluenceAnalyzer(PsychModel):
    """
    Analyzes social influence patterns and dynamics.
    """
    
    def __init__(self):
        self.tactics = INFLUENCE_TACTICS
        self.profiles: List[InfluenceProfile] = []
        self.networks: List[SocialNetwork] = []
        
    def analyze(self, input_data: Dict[str, Any]) -> PsychOutput:
        """Analyze social influence patterns."""
        text = input_data.get("text", "")
        context = input_data.get("context", {})
        
        # Detect influence tactics
        tactics_detected = self.detect_influence_tactics(text)
        
        # Build profile
        profile = self.build_profile(context)
        
        # Analyze network if data provided
        network = self._parse_network(input_data.get("network", {}))
        
        # Build influence vectors
        influences = [
            InfluenceVector(
                source=t["name"],
                target="subject",
                mechanism=t["name"],
                strength=t["confidence"],
                direction="inward",
            )
            for t in tactics_detected
        ]
        
        return PsychOutput(
            biases=[],
            emotions=[],
            behaviors=[],
            identity_markers=[],
            risk_factors=[
                f"{len(tactics_detected)} influence tactics detected"
            ] if tactics_detected else [],
            confidence=0.7,
            raw_output={
                "tactics": tactics_detected,
                "profile": profile.__dict__,
                "network": network.__dict__ if network else None,
                "influence_resistance": profile.influence_resistance,
            }
        )
    
    def detect_influence_tactics(
        self,
        text: str
    ) -> List[Dict[str, Any]]:
        """Detect influence tactics in text."""
        text_lower = text.lower()
        detected = []
        
        for tactic_id, tactic_info in self.tactics.items():
            triggers = tactic_info.get("triggers", [])
            matches = sum(1 for t in triggers if t.lower() in text_lower)
            
            if matches > 0:
                confidence = min(matches / len(triggers) * 1.5, 1.0)
                detected.append({
                    "tactic_id": tactic_id,
                    "name": tactic_info["name"],
                    "description": tactic_info["description"],
                    "confidence": confidence,
                    "defense": tactic_info["defense"],
                    "match_count": matches,
                })
        
        detected.sort(key=lambda x: x["confidence"], reverse=True)
        return detected
    
    def build_profile(self, context: Dict[str, Any]) -> InfluenceProfile:
        """Build influence profile from context."""
        profile = InfluenceProfile(
            conformity_tendency=context.get("conformity", 0.5),
            authority_deference=context.get("authority_deference", 0.5),
            peer_influence_susceptibility=context.get("peer_influence", 0.5),
            persuadability=context.get("persuadability", 0.5),
            group_identification=context.get("group_id", 0.5),
            independent_thinking=context.get("independence", 0.5),
        )
        
        self.profiles.append(profile)
        return profile
    
    def _parse_network(
        self,
        network_data: Dict[str, Any]
    ) -> Optional[SocialNetwork]:
        """Parse network data."""
        if not network_data:
            return None
        
        network = SocialNetwork(
            name=network_data.get("name", "Primary Network"),
            network_size=network_data.get("size", 0),
            close_ties=network_data.get("close_ties", 0),
            weak_ties=network_data.get("weak_ties", 0),
            density=network_data.get("density", 0.5),
            diversity=network_data.get("diversity", 0.5),
            centrality=network_data.get("centrality", 0.5),
        )
        
        self.networks.append(network)
        return network
    
    def assess_conformity_pressure(
        self,
        group_size: int,
        unanimity: bool,
        public_response: bool,
        expertise_gap: float
    ) -> Dict[str, Any]:
        """
        Assess conformity pressure in a situation.
        
        Based on Asch conformity research.
        """
        # Base pressure from group size (peaks around 4-5)
        size_factor = min(group_size / 5, 1.0)
        
        # Unanimity dramatically increases pressure
        unanimity_factor = 1.0 if unanimity else 0.5
        
        # Public response increases pressure
        public_factor = 1.0 if public_response else 0.7
        
        # Expertise gap (if group seems more expert)
        expertise_factor = 0.5 + expertise_gap * 0.5
        
        pressure = (
            size_factor * 0.3 +
            unanimity_factor * 0.3 +
            public_factor * 0.2 +
            expertise_factor * 0.2
        )
        
        return {
            "conformity_pressure": pressure,
            "pressure_category": self._categorize_pressure(pressure),
            "factors": {
                "group_size": size_factor,
                "unanimity": unanimity_factor,
                "public_response": public_factor,
                "expertise_gap": expertise_factor,
            },
            "resistance_strategies": self._suggest_resistance(pressure),
        }
    
    def _categorize_pressure(self, pressure: float) -> str:
        """Categorize conformity pressure."""
        if pressure < 0.3:
            return "low"
        elif pressure < 0.5:
            return "moderate"
        elif pressure < 0.7:
            return "high"
        else:
            return "very_high"
    
    def _suggest_resistance(self, pressure: float) -> List[str]:
        """Suggest resistance strategies."""
        strategies = [
            "Form your opinion before hearing group views",
            "Seek out dissenting opinions",
            "Consider writing your view before sharing",
        ]
        
        if pressure > 0.5:
            strategies.extend([
                "Remember: group consensus doesn't equal truth",
                "Find allies who share different views",
            ])
        
        if pressure > 0.7:
            strategies.extend([
                "Consider if public conformity is strategic (vs private)",
                "Prepare for social cost of independence",
            ])
        
        return strategies
    
    def analyze_group_dynamics(
        self,
        group_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze group dynamics."""
        members = group_data.get("members", [])
        
        if not members:
            return {"status": "insufficient data"}
        
        # Analyze role distribution
        roles = {}
        for member in members:
            role = member.get("role", "follower")
            roles[role] = roles.get(role, 0) + 1
        
        # Calculate group cohesion
        cohesion = group_data.get("cohesion", 0.5)
        
        # Calculate groupthink risk
        groupthink_risk = self._calculate_groupthink_risk(
            cohesion,
            roles.get("deviant", 0) / max(len(members), 1),
            group_data.get("leader_power", 0.5),
            group_data.get("external_pressure", 0.5)
        )
        
        return {
            "group_size": len(members),
            "role_distribution": roles,
            "cohesion": cohesion,
            "groupthink_risk": groupthink_risk,
            "risk_level": "high" if groupthink_risk > 0.7 else 
                         "moderate" if groupthink_risk > 0.4 else "low",
            "recommendations": self._groupthink_recommendations(groupthink_risk),
        }
    
    def _calculate_groupthink_risk(
        self,
        cohesion: float,
        dissent_ratio: float,
        leader_power: float,
        external_pressure: float
    ) -> float:
        """Calculate risk of groupthink."""
        risk = (
            cohesion * 0.3 +
            (1 - dissent_ratio) * 0.25 +
            leader_power * 0.25 +
            external_pressure * 0.2
        )
        return min(risk, 1.0)
    
    def _groupthink_recommendations(self, risk: float) -> List[str]:
        """Recommendations to prevent groupthink."""
        if risk < 0.4:
            return ["Continue encouraging diverse perspectives"]
        
        recommendations = [
            "Assign devil's advocate role",
            "Bring in outside experts",
            "Allow anonymous idea submission",
            "Leader should withhold opinion initially",
        ]
        
        if risk > 0.7:
            recommendations.extend([
                "Create subgroups for independent analysis",
                "Conduct second-chance meetings",
            ])
        
        return recommendations
    
    def train(self, examples: List[Dict[str, Any]]) -> None:
        """Train on social influence examples."""
        pass
    
    def export(self) -> Dict[str, Any]:
        """Export analyzer configuration."""
        return {
            "type": "social_influence_analyzer",
            "profile_count": len(self.profiles),
            "network_count": len(self.networks),
        }
    
    def reset(self) -> None:
        """Reset analyzer state."""
        self.profiles = []
        self.networks = []
