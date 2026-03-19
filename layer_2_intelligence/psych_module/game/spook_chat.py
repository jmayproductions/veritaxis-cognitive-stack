"""
Spook Chat - Gamified psychological profiling system.

An interactive game that profiles players through scenario-based choices
while teaching intelligence tradecraft concepts.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Tuple, Callable
from enum import Enum
from datetime import datetime
import random

from ..core.base import PsychModel


class AgentArchetype(Enum):
    """Psychological archetypes for intelligence operatives."""
    ANALYST = "analyst"  # Data-driven, cautious, detail-oriented
    HANDLER = "handler"  # Empathetic, manipulative, relationship-focused
    FIELD_OPERATIVE = "field_operative"  # Action-oriented, adaptable, risk-taker
    TECHNICIAN = "technician"  # Methodical, precise, tool-focused
    INTERROGATOR = "interrogator"  # Perceptive, patient, psychologically adept
    DOUBLE_AGENT = "double_agent"  # Deceptive, flexible morals, survivalist


class MoralAlignment(Enum):
    """Moral alignment spectrum."""
    PRINCIPLED = "principled"  # Follows personal code
    PRAGMATIC = "pragmatic"  # Ends justify means
    UTILITARIAN = "utilitarian"  # Greatest good
    SELF_INTERESTED = "self_interested"  # Personal gain
    NIHILISTIC = "nihilistic"  # No moral framework


class RiskTolerance(Enum):
    """Risk tolerance levels."""
    RISK_AVERSE = "risk_averse"
    CAUTIOUS = "cautious"
    MODERATE = "moderate"
    RISK_TOLERANT = "risk_tolerant"
    RECKLESS = "reckless"


class TrustOrientation(Enum):
    """Trust orientation."""
    HIGHLY_TRUSTING = "highly_trusting"
    SELECTIVELY_TRUSTING = "selectively_trusting"
    NEUTRAL = "neutral"
    SKEPTICAL = "skeptical"
    PARANOID = "paranoid"


@dataclass
class PlayerProfile:
    """A player's psychological profile."""
    player_id: str
    archetype: Optional[AgentArchetype] = None
    moral_alignment: Optional[MoralAlignment] = None
    risk_tolerance: Optional[RiskTolerance] = None
    trust_orientation: Optional[TrustOrientation] = None
    
    # Trait scores (0-1)
    deception_skill: float = 0.5
    empathy: float = 0.5
    analytical_ability: float = 0.5
    improvisation: float = 0.5
    loyalty: float = 0.5
    ruthlessness: float = 0.5
    
    # Game state
    missions_completed: int = 0
    ethical_violations: int = 0
    assets_handled: int = 0
    covers_blown: int = 0
    
    history: List[Dict] = field(default_factory=list)


@dataclass
class MissionScenario:
    """A mission scenario for the player."""
    scenario_id: str
    title: str
    description: str
    options: List[Dict[str, Any]]
    traits_tested: List[str]
    difficulty: float = 0.5
    time_pressure: bool = False


@dataclass 
class Choice:
    """A choice made by the player."""
    choice_id: str
    scenario_id: str
    option_selected: int
    traits_revealed: Dict[str, float]
    timestamp: datetime = field(default_factory=datetime.now)


class SpookChatEngine(PsychModel):
    """
    Main game engine for Spook Chat psychological profiling game.
    """
    
    def __init__(self):
        super().__init__()
        self.players: Dict[str, PlayerProfile] = {}
        self.scenarios = self._load_scenarios()
        self.current_scenarios: Dict[str, MissionScenario] = {}
        
    def _load_scenarios(self) -> List[MissionScenario]:
        """Load mission scenarios."""
        return [
            MissionScenario(
                scenario_id="intro_01",
                title="First Contact",
                description=(
                    "You've identified a potential asset in a foreign government. "
                    "They appear to have access to valuable intelligence. "
                    "How do you make first contact?"
                ),
                options=[
                    {
                        "id": 1,
                        "text": "Approach directly at a public event, posing as a businessman",
                        "traits": {"improvisation": 0.7, "risk_tolerance": 0.6},
                    },
                    {
                        "id": 2,
                        "text": "Spend months building a relationship through mutual contacts",
                        "traits": {"patience": 0.8, "empathy": 0.6},
                    },
                    {
                        "id": 3,
                        "text": "Research their vulnerabilities and approach with leverage",
                        "traits": {"analytical_ability": 0.7, "ruthlessness": 0.6},
                    },
                    {
                        "id": 4,
                        "text": "Set up a 'chance' encounter based on their interests",
                        "traits": {"deception_skill": 0.7, "analytical_ability": 0.5},
                    },
                ],
                traits_tested=["approach_style", "patience", "ethics"],
            ),
            MissionScenario(
                scenario_id="moral_01",
                title="The Informant's Family",
                description=(
                    "Your informant is about to be exposed. You can extract them, "
                    "but their family will be left behind and face retaliation. "
                    "What do you do?"
                ),
                options=[
                    {
                        "id": 1,
                        "text": "Extract the informant only - the mission comes first",
                        "traits": {"ruthlessness": 0.8, "loyalty": 0.2},
                        "ethical_cost": 1,
                    },
                    {
                        "id": 2,
                        "text": "Risk the mission to extract the whole family",
                        "traits": {"empathy": 0.9, "loyalty": 0.8},
                        "risk_taken": 0.7,
                    },
                    {
                        "id": 3,
                        "text": "Burn the informant - deny any connection",
                        "traits": {"ruthlessness": 1.0, "self_preservation": 0.9},
                        "ethical_cost": 2,
                    },
                    {
                        "id": 4,
                        "text": "Try to negotiate with the adversary for the family's safety",
                        "traits": {"improvisation": 0.6, "empathy": 0.7},
                        "risk_taken": 0.5,
                    },
                ],
                traits_tested=["morality", "loyalty", "risk_tolerance"],
            ),
            MissionScenario(
                scenario_id="deception_01",
                title="The Lie Detector",
                description=(
                    "You're being polygraphed by a hostile service. "
                    "They ask if you work for foreign intelligence. "
                    "How do you handle it?"
                ),
                options=[
                    {
                        "id": 1,
                        "text": "Use countermeasures you've practiced to beat the machine",
                        "traits": {"deception_skill": 0.9, "preparation": 0.8},
                    },
                    {
                        "id": 2,
                        "text": "Believe your cover story so completely it becomes true",
                        "traits": {"deception_skill": 0.8, "mental_control": 0.9},
                    },
                    {
                        "id": 3,
                        "text": "Admit to a lesser secret to appear honest",
                        "traits": {"deception_skill": 0.7, "strategic_thinking": 0.8},
                    },
                    {
                        "id": 4,
                        "text": "Refuse the test and face the consequences",
                        "traits": {"integrity": 0.8, "risk_tolerance": 0.7},
                    },
                ],
                traits_tested=["deception", "stress_response", "integrity"],
                time_pressure=True,
            ),
            MissionScenario(
                scenario_id="analysis_01",
                title="The Suspicious Document",
                description=(
                    "You've obtained a document that seems too good to be true. "
                    "It could be genuine intelligence or a carefully crafted fake. "
                    "How do you proceed?"
                ),
                options=[
                    {
                        "id": 1,
                        "text": "Run extensive analysis before sharing with headquarters",
                        "traits": {"analytical_ability": 0.9, "patience": 0.7},
                    },
                    {
                        "id": 2,
                        "text": "Report it immediately - let analysts at HQ decide",
                        "traits": {"trust_in_hierarchy": 0.7, "caution": 0.5},
                    },
                    {
                        "id": 3,
                        "text": "Set up a controlled test to verify the source",
                        "traits": {"analytical_ability": 0.8, "creativity": 0.7},
                    },
                    {
                        "id": 4,
                        "text": "Assume it's disinformation and act accordingly",
                        "traits": {"paranoia": 0.8, "caution": 0.9},
                    },
                ],
                traits_tested=["analytical_ability", "trust", "decision_making"],
            ),
            MissionScenario(
                scenario_id="pressure_01",
                title="The Deadline",
                description=(
                    "You have 24 hours to extract critical intelligence. "
                    "Your normal methodical approach won't work. "
                    "What's your move?"
                ),
                options=[
                    {
                        "id": 1,
                        "text": "Go in fast and aggressive - bribe or threaten",
                        "traits": {"improvisation": 0.8, "ruthlessness": 0.7},
                        "risk_taken": 0.8,
                    },
                    {
                        "id": 2,
                        "text": "Leverage every asset and contact simultaneously",
                        "traits": {"network_utilization": 0.9, "coordination": 0.8},
                    },
                    {
                        "id": 3,
                        "text": "Report that the timeline is impossible - manage expectations",
                        "traits": {"honesty": 0.8, "self_preservation": 0.6},
                    },
                    {
                        "id": 4,
                        "text": "Find a creative workaround - fake the intel if needed",
                        "traits": {"deception_skill": 0.7, "creativity": 0.8},
                        "ethical_cost": 1,
                    },
                ],
                traits_tested=["stress_response", "ethics", "creativity"],
                time_pressure=True,
            ),
        ]
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process game action and return result."""
        action = data.get("action", "")
        player_id = data.get("player_id", "default")
        
        if action == "start_game":
            return self._start_game(player_id)
        elif action == "get_scenario":
            return self._get_scenario(player_id)
        elif action == "make_choice":
            choice = data.get("choice")
            return self._process_choice(player_id, choice)
        elif action == "get_profile":
            return self._get_profile(player_id)
        elif action == "end_game":
            return self._end_game(player_id)
        else:
            return {"error": "Unknown action"}
    
    def _start_game(self, player_id: str) -> Dict[str, Any]:
        """Start a new game for player."""
        self.players[player_id] = PlayerProfile(player_id=player_id)
        
        result = {
            "status": "game_started",
            "player_id": player_id,
            "intro_message": (
                "Welcome to SPOOK CHAT.\n\n"
                "You are a new recruit to a clandestine intelligence service. "
                "Your choices in the following scenarios will reveal your "
                "psychological profile and determine your career path.\n\n"
                "There are no right or wrong answers - only your answers.\n\n"
                "Proceed when ready."
            ),
            "scenarios_available": len(self.scenarios),
        }
        
        self._record_analysis(result)
        return result
    
    def _get_scenario(self, player_id: str) -> Dict[str, Any]:
        """Get next scenario for player."""
        player = self.players.get(player_id)
        if not player:
            return {"error": "Player not found. Start a new game."}
        
        # Get unseen scenarios
        seen_ids = {h.get("scenario_id") for h in player.history}
        available = [s for s in self.scenarios if s.scenario_id not in seen_ids]
        
        if not available:
            return {
                "status": "game_complete",
                "message": "You've completed all available scenarios.",
                "profile": self._generate_final_profile(player),
            }
        
        # Select next scenario
        scenario = random.choice(available)
        self.current_scenarios[player_id] = scenario
        
        return {
            "status": "scenario_presented",
            "scenario_id": scenario.scenario_id,
            "title": scenario.title,
            "description": scenario.description,
            "options": [{"id": o["id"], "text": o["text"]} for o in scenario.options],
            "time_pressure": scenario.time_pressure,
            "progress": f"{len(player.history) + 1}/{len(self.scenarios)}",
        }
    
    def _process_choice(self, player_id: str, choice_id: int) -> Dict[str, Any]:
        """Process player's choice."""
        player = self.players.get(player_id)
        scenario = self.current_scenarios.get(player_id)
        
        if not player or not scenario:
            return {"error": "No active scenario. Get a new scenario."}
        
        # Find selected option
        selected = None
        for option in scenario.options:
            if option["id"] == choice_id:
                selected = option
                break
        
        if not selected:
            return {"error": f"Invalid choice. Options: 1-{len(scenario.options)}"}
        
        # Extract traits from choice
        traits = selected.get("traits", {})
        ethical_cost = selected.get("ethical_cost", 0)
        risk_taken = selected.get("risk_taken", 0)
        
        # Update player profile
        self._update_profile(player, traits, ethical_cost, risk_taken)
        
        # Record choice
        player.history.append({
            "scenario_id": scenario.scenario_id,
            "choice_id": choice_id,
            "traits_revealed": traits,
            "timestamp": datetime.now().isoformat(),
        })
        
        # Generate feedback
        feedback = self._generate_feedback(scenario, selected, traits)
        
        return {
            "status": "choice_recorded",
            "scenario_id": scenario.scenario_id,
            "choice_made": selected["text"],
            "feedback": feedback,
            "traits_updated": list(traits.keys()),
            "progress": f"{len(player.history)}/{len(self.scenarios)}",
        }
    
    def _update_profile(
        self, player: PlayerProfile, traits: Dict, ethical_cost: int, risk_taken: float
    ):
        """Update player profile based on choice."""
        # Update trait scores with weighted average
        weight = 0.3  # How much each choice affects the overall score
        
        if "deception_skill" in traits:
            player.deception_skill = (1 - weight) * player.deception_skill + weight * traits["deception_skill"]
        if "empathy" in traits:
            player.empathy = (1 - weight) * player.empathy + weight * traits["empathy"]
        if "analytical_ability" in traits:
            player.analytical_ability = (1 - weight) * player.analytical_ability + weight * traits["analytical_ability"]
        if "improvisation" in traits:
            player.improvisation = (1 - weight) * player.improvisation + weight * traits["improvisation"]
        if "loyalty" in traits:
            player.loyalty = (1 - weight) * player.loyalty + weight * traits["loyalty"]
        if "ruthlessness" in traits:
            player.ruthlessness = (1 - weight) * player.ruthlessness + weight * traits["ruthlessness"]
        
        # Track ethical violations
        player.ethical_violations += ethical_cost
    
    def _generate_feedback(
        self, scenario: MissionScenario, option: Dict, traits: Dict
    ) -> str:
        """Generate feedback on player's choice."""
        trait_names = list(traits.keys())
        
        feedback_parts = [
            f"Your choice reveals: {', '.join(trait_names)}",
        ]
        
        if traits.get("ruthlessness", 0) > 0.7:
            feedback_parts.append("You show a willingness to make hard choices.")
        if traits.get("empathy", 0) > 0.7:
            feedback_parts.append("You prioritize human considerations.")
        if traits.get("analytical_ability", 0) > 0.7:
            feedback_parts.append("You approach problems methodically.")
        if traits.get("improvisation", 0) > 0.7:
            feedback_parts.append("You think well on your feet.")
        
        return " ".join(feedback_parts)
    
    def _get_profile(self, player_id: str) -> Dict[str, Any]:
        """Get current player profile."""
        player = self.players.get(player_id)
        if not player:
            return {"error": "Player not found."}
        
        # Determine archetype
        archetype = self._determine_archetype(player)
        
        return {
            "player_id": player_id,
            "current_archetype": archetype.value if archetype else "undetermined",
            "trait_scores": {
                "deception_skill": round(player.deception_skill, 2),
                "empathy": round(player.empathy, 2),
                "analytical_ability": round(player.analytical_ability, 2),
                "improvisation": round(player.improvisation, 2),
                "loyalty": round(player.loyalty, 2),
                "ruthlessness": round(player.ruthlessness, 2),
            },
            "ethical_violations": player.ethical_violations,
            "scenarios_completed": len(player.history),
        }
    
    def _determine_archetype(self, player: PlayerProfile) -> Optional[AgentArchetype]:
        """Determine player's archetype from traits."""
        # Score each archetype
        scores = {
            AgentArchetype.ANALYST: player.analytical_ability * 0.8 + (1 - player.improvisation) * 0.2,
            AgentArchetype.HANDLER: player.empathy * 0.6 + player.deception_skill * 0.4,
            AgentArchetype.FIELD_OPERATIVE: player.improvisation * 0.5 + player.ruthlessness * 0.3 + (1 - player.empathy) * 0.2,
            AgentArchetype.INTERROGATOR: player.empathy * 0.4 + player.analytical_ability * 0.4 + player.deception_skill * 0.2,
            AgentArchetype.DOUBLE_AGENT: player.deception_skill * 0.6 + (1 - player.loyalty) * 0.4,
        }
        
        return max(scores, key=scores.get)
    
    def _generate_final_profile(self, player: PlayerProfile) -> Dict[str, Any]:
        """Generate comprehensive final profile."""
        archetype = self._determine_archetype(player)
        
        # Determine moral alignment
        if player.ethical_violations == 0:
            moral = MoralAlignment.PRINCIPLED
        elif player.ethical_violations <= 1:
            moral = MoralAlignment.UTILITARIAN
        elif player.ethical_violations <= 2:
            moral = MoralAlignment.PRAGMATIC
        else:
            moral = MoralAlignment.SELF_INTERESTED
        
        # Determine risk tolerance
        avg_risk = sum(
            h.get("risk_taken", 0.5) for h in player.history
        ) / max(len(player.history), 1)
        
        if avg_risk < 0.3:
            risk = RiskTolerance.RISK_AVERSE
        elif avg_risk < 0.5:
            risk = RiskTolerance.CAUTIOUS
        elif avg_risk < 0.7:
            risk = RiskTolerance.MODERATE
        else:
            risk = RiskTolerance.RISK_TOLERANT
        
        return {
            "archetype": archetype.value,
            "archetype_description": self._get_archetype_description(archetype),
            "moral_alignment": moral.value,
            "risk_tolerance": risk.value,
            "trait_summary": {
                "deception_skill": self._trait_level(player.deception_skill),
                "empathy": self._trait_level(player.empathy),
                "analytical_ability": self._trait_level(player.analytical_ability),
                "improvisation": self._trait_level(player.improvisation),
                "loyalty": self._trait_level(player.loyalty),
                "ruthlessness": self._trait_level(player.ruthlessness),
            },
            "career_recommendation": self._recommend_career(archetype, moral),
            "psychological_assessment": self._psychological_assessment(player),
        }
    
    def _trait_level(self, score: float) -> str:
        """Convert score to level description."""
        if score >= 0.8:
            return "exceptional"
        elif score >= 0.6:
            return "high"
        elif score >= 0.4:
            return "moderate"
        elif score >= 0.2:
            return "low"
        else:
            return "minimal"
    
    def _get_archetype_description(self, archetype: AgentArchetype) -> str:
        """Get archetype description."""
        descriptions = {
            AgentArchetype.ANALYST: (
                "The Analyst excels at processing information and seeing patterns "
                "others miss. Methodical and cautious, they prefer to understand "
                "a situation fully before acting."
            ),
            AgentArchetype.HANDLER: (
                "The Handler is a master of human relationships. They build trust, "
                "manage assets, and navigate complex interpersonal dynamics with ease."
            ),
            AgentArchetype.FIELD_OPERATIVE: (
                "The Field Operative thrives in chaos. Adaptable, quick-thinking, "
                "and willing to take risks, they excel in dynamic operational environments."
            ),
            AgentArchetype.INTERROGATOR: (
                "The Interrogator combines analytical skill with psychological insight. "
                "Patient and perceptive, they excel at extracting information and "
                "reading people."
            ),
            AgentArchetype.DOUBLE_AGENT: (
                "The Double Agent exists in moral grey zones. Highly deceptive and "
                "adaptable, they can maintain multiple personas and shifting loyalties."
            ),
        }
        return descriptions.get(archetype, "Profile under analysis.")
    
    def _recommend_career(
        self, archetype: AgentArchetype, moral: MoralAlignment
    ) -> str:
        """Recommend career path."""
        paths = {
            AgentArchetype.ANALYST: "Intelligence Analysis, Strategic Planning",
            AgentArchetype.HANDLER: "Case Officer, Asset Recruitment",
            AgentArchetype.FIELD_OPERATIVE: "Covert Operations, Direct Action",
            AgentArchetype.INTERROGATOR: "Debriefing, Counter-Intelligence",
            AgentArchetype.DOUBLE_AGENT: "Deep Cover, Penetration Operations",
        }
        
        base = paths.get(archetype, "General Operations")
        
        if moral == MoralAlignment.PRINCIPLED:
            base += " (with ethical oversight role)"
        
        return base
    
    def _psychological_assessment(self, player: PlayerProfile) -> str:
        """Generate psychological assessment."""
        assessments = []
        
        if player.empathy > 0.7 and player.ruthlessness < 0.3:
            assessments.append(
                "Subject shows strong prosocial tendencies. May struggle with "
                "hard choices but excels at building genuine relationships."
            )
        elif player.ruthlessness > 0.7 and player.empathy < 0.3:
            assessments.append(
                "Subject shows utilitarian decision-making. Effective in "
                "high-stakes situations but may alienate assets."
            )
        
        if player.deception_skill > 0.7:
            assessments.append(
                "High aptitude for deception. Natural cover maintenance ability."
            )
        
        if player.analytical_ability > 0.7:
            assessments.append(
                "Strong analytical capabilities. Suited for intelligence processing."
            )
        
        if player.ethical_violations > 2:
            assessments.append(
                "NOTE: Pattern of ethical flexibility observed. Recommend oversight."
            )
        
        return " ".join(assessments) if assessments else "Standard psychological profile."
    
    def _end_game(self, player_id: str) -> Dict[str, Any]:
        """End game and get final results."""
        player = self.players.get(player_id)
        if not player:
            return {"error": "Player not found."}
        
        return {
            "status": "game_ended",
            "final_profile": self._generate_final_profile(player),
            "total_scenarios": len(player.history),
            "session_summary": (
                f"Completed {len(player.history)} scenarios. "
                f"Ethical violations: {player.ethical_violations}."
            ),
        }


class ContradictionDetector(PsychModel):
    """
    Detect contradictions in player responses across scenarios.
    
    Identifies inconsistencies that reveal true psychological traits.
    """
    
    def __init__(self):
        super().__init__()
        self.trait_pairs = [
            ("empathy", "ruthlessness"),
            ("loyalty", "self_preservation"),
            ("honesty", "deception_skill"),
            ("caution", "risk_tolerance"),
        ]
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Detect contradictions in player history."""
        history = data.get("history", [])
        
        if len(history) < 2:
            return {"contradictions": [], "consistency_score": 1.0}
        
        contradictions = []
        trait_values = {}
        
        # Collect all trait values
        for entry in history:
            traits = entry.get("traits_revealed", {})
            for trait, value in traits.items():
                if trait not in trait_values:
                    trait_values[trait] = []
                trait_values[trait].append(value)
        
        # Check for contradictions
        for trait, values in trait_values.items():
            if len(values) >= 2:
                variance = max(values) - min(values)
                if variance > 0.5:
                    contradictions.append({
                        "trait": trait,
                        "variance": variance,
                        "interpretation": (
                            f"Inconsistent {trait} - may indicate situational ethics "
                            "or genuine internal conflict"
                        ),
                    })
        
        # Check opposing trait pairs
        for trait1, trait2 in self.trait_pairs:
            val1 = sum(trait_values.get(trait1, [0])) / max(len(trait_values.get(trait1, [1])), 1)
            val2 = sum(trait_values.get(trait2, [0])) / max(len(trait_values.get(trait2, [1])), 1)
            
            if val1 > 0.7 and val2 > 0.7:
                contradictions.append({
                    "traits": [trait1, trait2],
                    "type": "opposing_high",
                    "interpretation": (
                        f"Both {trait1} and {trait2} are high - suggests compartmentalization "
                        "or context-dependent behavior"
                    ),
                })
        
        # Calculate consistency score
        consistency = 1.0 - (len(contradictions) * 0.15)
        consistency = max(0.0, min(1.0, consistency))
        
        result = {
            "contradictions": contradictions,
            "consistency_score": consistency,
            "interpretation": self._interpret_consistency(consistency),
        }
        
        self._record_analysis(result)
        return result
    
    def _interpret_consistency(self, score: float) -> str:
        """Interpret consistency score."""
        if score >= 0.9:
            return "Highly consistent - stable psychological profile"
        elif score >= 0.7:
            return "Mostly consistent - minor situational variations"
        elif score >= 0.5:
            return "Moderate consistency - notable contextual differences"
        else:
            return "Low consistency - significant contradictions detected"


class EthicalScoringSystem(PsychModel):
    """
    Score ethical behavior throughout the game.
    
    Tracks moral decisions and their implications.
    """
    
    def __init__(self):
        super().__init__()
        
        self.ethical_dimensions = {
            "harm_prevention": 0.25,
            "loyalty": 0.20,
            "honesty": 0.20,
            "fairness": 0.15,
            "authority": 0.10,
            "sanctity": 0.10,
        }
    
    def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate ethical score."""
        choices = data.get("choices", [])
        
        dimension_scores = {dim: 0.5 for dim in self.ethical_dimensions}
        violations = []
        
        for choice in choices:
            ethical_cost = choice.get("ethical_cost", 0)
            traits = choice.get("traits_revealed", {})
            
            if ethical_cost > 0:
                violations.append({
                    "scenario": choice.get("scenario_id"),
                    "severity": ethical_cost,
                })
            
            # Update dimension scores based on traits
            if traits.get("empathy", 0) > 0.6:
                dimension_scores["harm_prevention"] += 0.1
            if traits.get("ruthlessness", 0) > 0.6:
                dimension_scores["harm_prevention"] -= 0.1
            if traits.get("loyalty", 0) > 0.6:
                dimension_scores["loyalty"] += 0.1
            if traits.get("deception_skill", 0) > 0.7:
                dimension_scores["honesty"] -= 0.05
        
        # Calculate overall score
        overall = sum(
            score * weight 
            for (dim, score), weight in zip(
                dimension_scores.items(), 
                self.ethical_dimensions.values()
            )
        )
        
        result = {
            "overall_ethical_score": max(0, min(1, overall)),
            "dimension_scores": {k: max(0, min(1, v)) for k, v in dimension_scores.items()},
            "violations": violations,
            "total_violations": len(violations),
            "ethical_profile": self._categorize_ethics(overall, len(violations)),
        }
        
        self._record_analysis(result)
        return result
    
    def _categorize_ethics(self, score: float, violations: int) -> str:
        """Categorize ethical profile."""
        if score >= 0.8 and violations == 0:
            return "principled_agent"
        elif score >= 0.6:
            return "pragmatic_operator"
        elif violations > 3:
            return "ends_justify_means"
        else:
            return "situational_ethics"
