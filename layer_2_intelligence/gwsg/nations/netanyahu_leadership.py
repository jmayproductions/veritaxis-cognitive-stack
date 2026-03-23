"""
Benjamin Netanyahu Leadership Profile Module
===========================================

Comprehensive analysis of Benjamin "Bibi" Netanyahu's political leadership,
strategic decision-making, coalition management, and security doctrine.

Based on "Bibi: The Turbulent Life and Times of Benjamin Netanyahu" by Anshel Pfeffer (2018)
- 434 pages, extensive biographical and political analysis
- Netanyahu mentions: 1,774 | Iran: 231 | Coalition: 92 | Palestinian: 311

Key Themes:
- Special forces background (IDF lieutenant, classified commando operations)
- Economic liberalization ("fat man carried by lean man" - cut public sector)
- Iran nuclear threat obsession (military strike planning vs. US pressure)
- Coalition survival mastery (navigating religious/secular/nationalist factions)
- Media manipulation & messaging ("peace" 62 times, zero Arafat mentions)
- Corruption allegations & scandal management

Leadership Patterns:
- Risk calculation (bluff vs. genuine Iran strike threat)
- Tactical agility (flip-flopping on settlements, two-state solution)
- US-Israel relationship navigation (Clinton clashes, Obama friction, Congress alliance)
- Economic transformation (privatization, tax cuts, tech boom enabler)

Applications:
- Israeli government stability prediction
- Iran confrontation risk assessment
- Coalition collapse forecasting
- Netanyahu decision-making simulation

Framework: Veritaxis Nations Module - Israel Leadership Extension
Version: 1.0.0
Status: Operational
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple, Any
from enum import Enum
from datetime import datetime


# ============================================================================
# ENUMS - NETANYAHU LEADERSHIP CLASSIFICATION
# ============================================================================

class NetanyahuEra(Enum):
    """Netanyahu's distinct political eras"""
    FIRST_TERM = "first_term"  # 1996-1999 (youngest PM, inexperienced)
    OPPOSITION_YEARS = "opposition_years"  # 1999-2009 (Likud rebuilding)
    SECOND_ERA = "second_era"  # 2009-2021 (longest-serving PM)
    POST_POWER = "post_power"  # 2021+ (opposition/legal battles)


class LeadershipStyle(Enum):
    """Netanyahu's leadership characteristics"""
    RISK_AVERSE = "risk_averse"  # Iran bluffing, avoid military commitments
    TACTICAL_AGILITY = "tactical_agility"  # Policy flip-flopping for survival
    MEDIA_SAVVY = "media_savvy"  # Message control, branding mastery
    COALITION_SURVIVAL = "coalition_survival"  # Political maneuvering priority
    ECONOMIC_LIBERALISM = "economic_liberalism"  # Free markets, privatization
    SECURITY_HARDLINER = "security_hardliner"  # Iran obsession, Palestinian distrust


class CoalitionFaction(Enum):
    """Israeli coalition faction types"""
    LIKUD_CORE = "likud_core"  # Netanyahu's Likud party base
    ULTRA_ORTHODOX = "ultra_orthodox"  # Haredi parties (Shas, UTJ)
    RELIGIOUS_ZIONIST = "religious_zionist"  # National Religious, settlers
    SECULAR_RIGHT = "secular_right"  # Yisrael Beiteinu (Russian immigrants)
    CENTRIST = "centrist"  # Blue & White, Yesh Atid (opposition/partners)
    LEFT_LABOR = "left_labor"  # Labor, Meretz (rarely in Netanyahu coalitions)


class PoliticalThreat(Enum):
    """Threats to Netanyahu's political survival"""
    CORRUPTION_CHARGES = "corruption_charges"  # Bribery, fraud, breach of trust
    COALITION_COLLAPSE = "coalition_collapse"  # Partner defection
    LIKUD_CHALLENGER = "likud_challenger"  # Internal party rivals
    CENTRIST_SURGE = "centrist_surge"  # Gantz, Lapid electoral threat
    IRAN_FAILURE = "iran_failure"  # Nuclear program advancement despite rhetoric
    ECONOMIC_CRISIS = "economic_crisis"  # Recession, inequality backlash
    US_PRESSURE = "us_pressure"  # Democratic administration friction


class IranStrategy(Enum):
    """Netanyahu's Iran confrontation strategies"""
    MILITARY_STRIKE_THREAT = "military_strike_threat"  # IAF planning, bunker busters
    BLUFF_DIPLOMACY = "bluff_diplomacy"  # Pressure US to act
    ASSASSINATION_CAMPAIGN = "assassination_campaign"  # Mossad scientist killings
    SABOTAGE_OPERATIONS = "sabotage_operations"  # Stuxnet, facility explosions
    DIPLOMATIC_ISOLATION = "diplomatic_isolation"  # UN speeches, sanctions push
    ACCEPTANCE_CONTAINMENT = "acceptance_containment"  # Live with nuclear-capable Iran


# ============================================================================
# DATA STRUCTURES
# ============================================================================

@dataclass
class NetanyahuProfile:
    """Netanyahu leadership profile for analysis"""
    profile_id: str
    era: NetanyahuEra
    term_start: str  # Date
    term_end: Optional[str] = None  # Date or None if ongoing
    
    # Leadership characteristics (0-1 scale)
    risk_appetite: float = 0.3  # Low - avoids direct military action
    tactical_flexibility: float = 0.9  # High - flip-flops for survival
    media_control: float = 0.85  # High - message discipline
    coalition_management: float = 0.8  # High - survival master
    economic_liberalism: float = 0.75  # Pro-market, anti-regulation
    security_hardline: float = 0.9  # Iran hawk, Palestinian distrust
    
    # Coalition composition
    coalition_partners: List[CoalitionFaction] = field(default_factory=list)
    knesset_seats: int = 61  # Minimum 61/120 for majority
    coalition_stability: float = 0.5  # 0=fragile, 1=solid
    
    # Political threats
    active_threats: List[PoliticalThreat] = field(default_factory=list)
    corruption_cases: int = 0  # Active legal cases
    poll_support: float = 0.30  # % voter support
    
    # Iran confrontation
    iran_strategy: IranStrategy = IranStrategy.BLUFF_DIPLOMACY
    iran_strike_probability: float = 0.15  # Actual willingness to attack
    iran_nuclear_progress: float = 0.70  # 0=far, 1=weapons-capable
    
    # US relationship
    us_president: str = "Biden"
    us_relationship_quality: float = 0.4  # 0=hostile, 1=aligned
    congressional_support: float = 0.75  # Republican backing strong
    
    # Economic record
    gdp_growth_annual: float = 3.0  # % growth
    inequality_gini: float = 0.39  # High inequality
    privatization_index: float = 0.70  # Extent of state divestment
    tech_sector_growth: float = 0.80  # Startup nation success


@dataclass
class NetanyahuDecisionAnalysis:
    """Analysis of Netanyahu decision-making"""
    decision_id: str
    decision_type: str  # "Iran strike", "Coalition formation", "Settlement expansion"
    
    # Decision prediction
    predicted_action: str
    probability: float
    
    # Factors considered
    survival_priority_weight: float  # Coalition survival > ideology
    us_pressure_weight: float  # American influence
    security_threat_weight: float  # Iran/Palestinian threat
    economic_impact_weight: float  # Market reactions
    public_opinion_weight: float  # Polls, protests
    
    # Risk calculation
    political_risk: float  # Coalition collapse risk
    military_risk: float  # Operational failure risk
    diplomatic_risk: float  # US/international backlash
    legal_risk: float  # Corruption case implications
    
    # Historical patterns
    similar_past_decisions: List[str] = field(default_factory=list)
    typical_netanyahu_behavior: str = "Tactical delay, avoid commitment"
    
    # Recommendations
    predicted_outcome: str = ""
    confidence_level: float = 0.5


@dataclass
class CoalitionStabilityAssessment:
    """Israeli government coalition stability analysis"""
    coalition_id: str
    formation_date: str
    
    # Composition
    total_seats: int  # Current coalition size
    minimum_majority: int = 61  # Knesset threshold
    buffer_seats: int = 0  # Seats above minimum
    
    # Faction dynamics
    factions: Dict[CoalitionFaction, int] = field(default_factory=dict)  # Faction → seat count
    ideological_coherence: float = 0.5  # 0=fragmented, 1=unified
    
    # Stability factors
    budget_agreement: bool = False  # Annual budget passed
    major_crises: int = 0  # Defection threats in last year
    netanyahu_control: float = 0.7  # PM's internal power
    
    # Collapse risks
    ultra_orthodox_defection_risk: float = 0.3  # Haredi parties walk
    settler_revolt_risk: float = 0.2  # Religious Zionists quit
    corruption_fallout_risk: float = 0.4  # Legal cases force resignation
    
    # Predictions
    collapse_probability_6mo: float = 0.3  # % chance within 6 months
    collapse_probability_12mo: float = 0.5
    predicted_trigger: str = "Corruption conviction or ultra-Orthodox budget demands"


# ============================================================================
# CORE NETANYAHU ANALYSIS SYSTEM
# ============================================================================

class NetanyahuLeadershipSystem:
    """
    Benjamin Netanyahu Leadership Analysis System
    
    Models Netanyahu's decision-making patterns, coalition management,
    Iran strategy, and political survival tactics based on Pfeffer biography.
    
    Core Patterns:
    - Survival > Ideology (coalition preservation priority)
    - Bluff Diplomacy (Iran military threats to pressure US)
    - Tactical Agility (flip-flop on settlements, peace process)
    - Media Control ("peace" 62 times, no Arafat mentions)
    - Economic Liberalism (privatization, tax cuts, tech boom)
    """
    
    def __init__(self):
        self.name = "Netanyahu Leadership Analysis System"
        self.version = "1.0.0"
        self.source = "Bibi: The Turbulent Life and Times of Benjamin Netanyahu (Pfeffer 2018)"
        
        # Historical decision patterns
        self.decision_patterns = {
            "iran_strike": "Bluff to pressure US, avoid direct action",
            "coalition_formation": "Prioritize ultra-Orthodox & settlers over ideology",
            "settlement_expansion": "Tactical announcements during US pressure to signal hardline base",
            "palestinian_negotiations": "Rhetorical commitment ('peace' 62x), minimal substantive concessions",
            "economic_policy": "Free market liberalism, privatization, low taxes",
            "corruption_response": "Delegitimize prosecutors, claim 'witch hunt', survive through coalition"
        }
        
        # Iran strategy evolution (2012-2018)
        self.iran_strike_threshold = 0.20  # Actual willingness to strike (low)
        self.iran_bluff_effectiveness = 0.65  # Success at pressuring US/getting aid
    
    
    def analyze_decision(self, profile: NetanyahuProfile, decision_type: str,
                        context: Dict[str, Any]) -> NetanyahuDecisionAnalysis:
        """
        Predict Netanyahu's decision based on leadership patterns
        
        Methodology:
        1. Assess coalition survival impact (primary factor)
        2. Calculate US pressure influence
        3. Evaluate security threat weight
        4. Consider economic/legal implications
        5. Apply historical pattern matching
        """
        
        # Factor weights (Netanyahu's priorities)
        survival_weight = 0.40  # Coalition survival paramount
        us_pressure_weight = 0.25  # American influence significant
        security_weight = 0.15  # Iran threat rhetoric
        economic_weight = 0.10  # Market reactions
        opinion_weight = 0.10  # Public polls
        
        # Get historical pattern
        pattern = self.decision_patterns.get(decision_type, "Tactical delay, avoid commitment")
        
        # Calculate risks
        political_risk = self._calculate_political_risk(profile, decision_type, context)
        military_risk = self._calculate_military_risk(decision_type, context)
        diplomatic_risk = self._calculate_diplomatic_risk(profile, decision_type, context)
        legal_risk = self._calculate_legal_risk(profile, context)
        
        # Predict action based on risk-averse pattern
        if decision_type == "iran_strike":
            predicted_action = "Threaten strike, defer to US pressure, continue sabotage/assassination"
            probability = min(0.25, profile.iran_strike_probability)  # Low actual strike probability
        
        elif decision_type == "coalition_formation":
            predicted_action = "Include ultra-Orthodox & Religious Zionists, maximum seats"
            probability = 0.85  # High certainty - survival priority
        
        elif decision_type == "settlement_expansion":
            if profile.us_relationship_quality < 0.5:
                predicted_action = "Announce expansion to signal hardline base, anger US"
                probability = 0.70
            else:
                predicted_action = "Tactical restraint to maintain US support"
                probability = 0.60
        
        elif decision_type == "palestinian_negotiations":
            predicted_action = "Rhetorical commitment to peace, minimal concessions, blame Palestinians"
            probability = 0.90  # Consistent pattern
        
        else:
            predicted_action = "Tactical delay, avoid firm commitment"
            probability = 0.60
        
        return NetanyahuDecisionAnalysis(
            decision_id=f"{decision_type}_{datetime.now().strftime('%Y%m%d')}",
            decision_type=decision_type,
            predicted_action=predicted_action,
            probability=probability,
            survival_priority_weight=survival_weight,
            us_pressure_weight=us_pressure_weight,
            security_threat_weight=security_weight,
            economic_impact_weight=economic_weight,
            public_opinion_weight=opinion_weight,
            political_risk=political_risk,
            military_risk=military_risk,
            diplomatic_risk=diplomatic_risk,
            legal_risk=legal_risk,
            similar_past_decisions=self._find_similar_decisions(decision_type),
            typical_netanyahu_behavior=pattern,
            predicted_outcome=self._predict_outcome(predicted_action, probability),
            confidence_level=probability
        )
    
    
    def assess_coalition_stability(self, coalition_data: CoalitionStabilityAssessment) -> Dict[str, Any]:
        """Assess Israeli coalition government stability"""
        
        # Calculate buffer
        buffer = coalition_data.total_seats - coalition_data.minimum_majority
        
        # Stability factors
        buffer_score = min(1.0, buffer / 10.0)  # 10+ seat buffer = strong
        budget_score = 0.3 if coalition_data.budget_agreement else 0.0
        control_score = coalition_data.netanyahu_control
        coherence_score = coalition_data.ideological_coherence
        
        # Crisis penalties
        crisis_penalty = min(0.5, coalition_data.major_crises * 0.15)
        
        # Overall stability
        stability = (
            buffer_score * 0.30 +
            budget_score * 0.20 +
            control_score * 0.25 +
            coherence_score * 0.25
        ) - crisis_penalty
        
        stability = min(1.0, max(0.0, stability))
        
        # Collapse probability (inverse of stability + specific risks)
        base_collapse_6mo = (1.0 - stability) * 0.5
        corruption_boost = coalition_data.corruption_fallout_risk * 0.3
        ultra_orthodox_boost = coalition_data.ultra_orthodox_defection_risk * 0.2
        
        collapse_6mo = min(0.90, base_collapse_6mo + corruption_boost + ultra_orthodox_boost)
        collapse_12mo = min(0.95, collapse_6mo * 1.5)
        
        # Identify most likely trigger
        if coalition_data.corruption_fallout_risk > 0.5:
            trigger = "Corruption conviction forces resignation/snap elections"
        elif coalition_data.ultra_orthodox_defection_risk > 0.4:
            trigger = "Ultra-Orthodox parties defect over budget/conscription"
        elif buffer < 3:
            trigger = "Narrow majority - single defection collapses government"
        else:
            trigger = "Policy dispute or coalition blackmail over key legislation"
        
        return {
            "coalition_id": coalition_data.coalition_id,
            "stability_score": stability,
            "collapse_probability_6mo": collapse_6mo,
            "collapse_probability_12mo": collapse_12mo,
            "seat_buffer": buffer,
            "most_likely_trigger": trigger,
            "risk_factors": {
                "corruption_cases": coalition_data.corruption_fallout_risk > 0.4,
                "ultra_orthodox_threat": coalition_data.ultra_orthodox_defection_risk > 0.3,
                "settler_revolt": coalition_data.settler_revolt_risk > 0.3,
                "narrow_majority": buffer < 5
            },
            "survival_strategies": self._generate_survival_strategies(coalition_data, stability)
        }
    
    
    def _calculate_political_risk(self, profile: NetanyahuProfile, decision: str, context: Dict) -> float:
        """Calculate political risk to coalition survival"""
        
        base_risk = 0.3
        
        if profile.coalition_stability < 0.5:
            base_risk += 0.3  # Fragile coalition
        
        if PoliticalThreat.CORRUPTION_CHARGES in profile.active_threats:
            base_risk += 0.2  # Legal vulnerability
        
        if decision in ["iran_strike", "settlement_expansion"]:
            base_risk += 0.15  # High-stakes decisions
        
        return min(1.0, base_risk)
    
    
    def _calculate_military_risk(self, decision: str, context: Dict) -> float:
        """Calculate military operational risk"""
        
        if decision != "iran_strike":
            return 0.1  # Low for non-military decisions
        
        # Iran strike risk factors
        distance_risk = 0.4  # Long-range operation
        defenses_risk = 0.3  # S-300/400 air defenses
        retaliation_risk = 0.5  # Hezbollah/Iran response
        
        return (distance_risk + defenses_risk + retaliation_risk) / 3.0
    
    
    def _calculate_diplomatic_risk(self, profile: NetanyahuProfile, decision: str, context: Dict) -> float:
        """Calculate diplomatic fallout risk"""
        
        if profile.us_relationship_quality < 0.5:
            base_risk = 0.5  # Already strained
        else:
            base_risk = 0.2
        
        if decision == "iran_strike":
            base_risk += 0.4  # Massive US anger
        elif decision == "settlement_expansion":
            base_risk += 0.3  # Predictable US criticism
        
        return min(1.0, base_risk)
    
    
    def _calculate_legal_risk(self, profile: NetanyahuProfile, context: Dict) -> float:
        """Calculate legal case impact risk"""
        
        return min(0.9, profile.corruption_cases * 0.25)
    
    
    def _find_similar_decisions(self, decision_type: str) -> List[str]:
        """Find historical analogous decisions"""
        
        historical = {
            "iran_strike": [
                "2012: 'Cocked gun' threat, deterred by Obama/Barak",
                "2015: Congress speech against Iran deal, failed to stop agreement",
                "2018: 'Iran lied' archives revelation, pressured Trump exit JCPOA"
            ],
            "coalition_formation": [
                "1996: First coalition with ultra-Orthodox & Shas",
                "2009: Right-wing coalition with Lieberman, settlers",
                "2020-2021: 5 elections, finally ousted by Bennett unity govt"
            ],
            "settlement_expansion": [
                "1998: Wye River - grudging partial freeze under Clinton pressure",
                "2010: Settlement freeze to restart talks, expired after 10 months",
                "2016: UN Resolution 2334 - announced expansion in defiance"
            ]
        }
        
        return historical.get(decision_type, [])
    
    
    def _predict_outcome(self, action: str, probability: float) -> str:
        """Predict likely outcome of decision"""
        
        if "Threaten" in action or "bluff" in action.lower():
            return "Tactical posturing for domestic/US audience, likely no follow-through"
        elif "coalition" in action.lower():
            return "Government formed, fragile majority, constant crisis management"
        elif "delay" in action.lower():
            return "Status quo maintained, issue kicked down road"
        else:
            return "Action consistent with historical pattern, outcome uncertain"
    
    
    def _generate_survival_strategies(self, coalition: CoalitionStabilityAssessment, stability: float) -> List[str]:
        """Generate Netanyahu's likely survival strategies"""
        
        strategies = []
        
        if stability < 0.5:
            strategies.append("Offer ministerial positions to wavering partners")
            strategies.append("Tactical policy concessions to ultra-Orthodox (draft exemptions, budgets)")
        
        if coalition.corruption_fallout_risk > 0.4:
            strategies.append("Delegitimize legal system, claim 'deep state coup'")
            strategies.append("Rally base with nationalism/security threats")
        
        if coalition.buffer_seats < 5:
            strategies.append("Poach opposition MKs with promises")
            strategies.append("Delay controversial legislation to avoid defections")
        
        strategies.append("Control media narrative through friendly outlets")
        strategies.append("Escalate security situation (Iran/Gaza) to unify coalition")
        
        return strategies


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def quick_netanyahu_decision(
    decision_type: str,
    coalition_strength: float,
    us_pressure: float,
    corruption_cases: int = 0
) -> Dict[str, Any]:
    """Quick Netanyahu decision prediction"""
    
    profile = NetanyahuProfile(
        profile_id="current",
        era=NetanyahuEra.SECOND_ERA,
        term_start="2009",
        coalition_stability=coalition_strength,
        corruption_cases=corruption_cases,
        us_relationship_quality=1.0 - us_pressure
    )
    
    system = NetanyahuLeadershipSystem()
    analysis = system.analyze_decision(profile, decision_type, {})
    
    return {
        "decision_type": decision_type,
        "predicted_action": analysis.predicted_action,
        "probability": f"{analysis.probability:.0%}",
        "typical_pattern": analysis.typical_netanyahu_behavior,
        "political_risk": f"{analysis.political_risk:.0%}",
        "confidence": f"{analysis.confidence_level:.0%}"
    }
