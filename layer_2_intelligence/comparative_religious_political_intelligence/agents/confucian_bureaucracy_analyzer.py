"""
Confucian Bureaucracy Analyzer Agent

Models patrimonial states, prebendal systems, and ritual legitimacy
based on Weber's analysis of Imperial China.
"""

from typing import List, Dict, Optional
from ..schemas import (
    BureaucraticSystem, BureaucraticOffice, PrebendSystem,
    BureaucracyResilienceScore, SystemType
)


class ConfucianBureaucracyAnalyzer:
    """
    Analyzes bureaucratic systems using Confucian-Weberian frameworks.
    
    Focuses on:
    - Patrimonial state structures
    - Prebendal income systems
    - Ritual legitimacy mechanisms
    - Office qualification paths
    - Administrative fragmentation
    """
    
    def __init__(self):
        self.name = "ConfucianBureaucracyAnalyzer"
        
    def analyze_system(self, 
                       centralization: float,
                       exam_system: bool = False,
                       ritual_based: bool = True,
                       legal_formalism: bool = False) -> BureaucraticSystem:
        """
        Analyze a bureaucratic system structure.
        
        Args:
            centralization: Degree of central control (0-100)
            exam_system: Merit-based selection via exams
            ritual_based: Legitimacy through ritual
            legal_formalism: Codified law vs patriarchal discretion
            
        Returns:
            BureaucraticSystem model
        """
        # Determine system type
        if centralization > 70 and exam_system:
            system_type = SystemType.BUREAUCRATIC
        elif centralization > 50 and not exam_system:
            system_type = SystemType.PREBENDAL
        elif centralization < 50:
            system_type = SystemType.FEUDAL
        else:
            system_type = SystemType.PATRIMONIAL
        
        # Create sample offices
        offices = self._generate_offices(exam_system, centralization)
        
        # Create prebend system if applicable
        prebend = self._create_prebend_system(centralization) if centralization > 40 else None
        
        system = BureaucraticSystem(
            system_type=system_type,
            centralization_score=centralization,
            offices=offices,
            prebend_system=prebend,
            exam_based_merit=exam_system,
            ritual_legitimacy=ritual_based,
            legal_formalism=legal_formalism,
            administrative_reach=centralization * 0.8  # Real control is less than formal
        )
        
        return system
    
    def _generate_offices(self, exam_based: bool, centralization: float) -> List[BureaucraticOffice]:
        """Generate representative offices"""
        offices = []
        
        if centralization > 60:
            # Central government structure
            offices.append(BureaucraticOffice(
                title="Provincial Governor",
                qualification_path="exam" if exam_based else "favor",
                income_source="prebend" if centralization < 80 else "salary",
                term_duration_years=3,
                rotation_required=True,
                home_province_ban=True
            ))
            
            offices.append(BureaucraticOffice(
                title="District Magistrate",
                qualification_path="exam" if exam_based else "favor",
                income_source="tax_surplus",
                term_duration_years=3,
                rotation_required=True,
                home_province_ban=True
            ))
        
        if centralization < 70:
            # More feudal/prebendal structure
            offices.append(BureaucraticOffice(
                title="Feudal Lord",
                qualification_path="hereditary",
                income_source="prebend",
                term_duration_years=None,  # Hereditary
                rotation_required=False,
                home_province_ban=False
            ))
        
        # Universal positions
        offices.append(BureaucraticOffice(
            title="Court Scholar",
            qualification_path="exam" if exam_based else "favor",
            income_source="fees",
            term_duration_years=None,
            rotation_required=False,
            home_province_ban=False
        ))
        
        return offices
    
    def _create_prebend_system(self, centralization: float) -> PrebendSystem:
        """Create prebendal taxation model"""
        # Higher centralization = lower surplus retention
        surplus_ratio = max(0.1, 1.0 - (centralization / 100))
        
        fixed_quota = 10000.0  # Base quota
        actual_collection = fixed_quota / (1.0 - surplus_ratio)
        surplus_retained = actual_collection - fixed_quota
        
        return PrebendSystem(
            fixed_quota=fixed_quota,
            actual_collection=actual_collection,
            surplus_retained=surplus_retained,
            surtax_multiplier=1.1 + (surplus_ratio * 0.5),  # More corruption = higher surtax
            exchange_arbitrage=centralization < 60,  # Weaker control = more arbitrage
            corruption_normalized=True
        )
    
    def calculate_resilience(self,
                            river_control: float,
                            tax_efficiency: float,
                            guild_cooperation: float,
                            ritual_legitimacy: float) -> BureaucracyResilienceScore:
        """
        Calculate bureaucratic stability using Weber's factors.
        
        Args:
            river_control: Infrastructure control (0-100)
            tax_efficiency: Revenue collection effectiveness (0-100)
            guild_cooperation: Economic actor compliance (0-100)
            ritual_legitimacy: Confucian ritual authority (0-100)
            
        Returns:
            Resilience score with breakdown risk
        """
        # Weighted scoring
        weights = {
            'river': 0.35,  # Most important - irrigation = legitimacy
            'tax': 0.25,
            'guild': 0.20,
            'ritual': 0.20
        }
        
        overall = (
            river_control * weights['river'] +
            tax_efficiency * weights['tax'] +
            guild_cooperation * weights['guild'] +
            ritual_legitimacy * weights['ritual']
        )
        
        # Breakdown risk inversely related to resilience
        # But non-linear: weak systems fail catastrophically
        if overall < 40:
            breakdown_risk = 90.0
        elif overall < 60:
            breakdown_risk = 60.0 - overall * 0.5
        else:
            breakdown_risk = max(5.0, 100.0 - overall * 1.2)
        
        return BureaucracyResilienceScore(
            overall_score=overall,
            river_control=river_control,
            tax_efficiency=tax_efficiency,
            guild_cooperation=guild_cooperation,
            ritual_legitimacy=ritual_legitimacy,
            breakdown_risk=breakdown_risk
        )
    
    def simulate_reform(self, current_system: BureaucraticSystem,
                       reform_type: str) -> Dict[str, any]:
        """
        Simulate bureaucratic reform attempt.
        
        Args:
            current_system: Existing bureaucracy
            reform_type: "wang_an_shih" (centralization), "exam_expansion", "tax_standardization"
            
        Returns:
            Reform outcome analysis
        """
        outcomes = {
            'reform_type': reform_type,
            'initial_centralization': current_system.centralization_score,
            'success_probability': 0.0,
            'resistance_sources': [],
            'outcome': ''
        }
        
        if reform_type == "wang_an_shih":
            # Centralize financial control - historically diluted
            outcomes['resistance_sources'] = [
                'Provincial governors protecting prebends',
                'Local subordinates with real power',
                'Guild interests',
                'Customary law inertia'
            ]
            outcomes['success_probability'] = 0.25  # Wang An-shih failed historically
            outcomes['new_centralization'] = current_system.centralization_score + 5  # Minor increase
            outcomes['outcome'] = "Reform diluted by provincial interests ('watered wine logic')"
            
        elif reform_type == "exam_expansion":
            # Increase meritocracy
            if not current_system.exam_based_merit:
                outcomes['success_probability'] = 0.65
                outcomes['resistance_sources'] = ['Hereditary nobility', 'Eunuchs']
                outcomes['new_centralization'] = current_system.centralization_score + 10
                outcomes['outcome'] = "Literati class expands, merit increases"
            else:
                outcomes['success_probability'] = 0.80
                outcomes['resistance_sources'] = ['Office purchasers']
                outcomes['new_centralization'] = current_system.centralization_score + 5
                outcomes['outcome'] = "Further refinement of exam system"
        
        elif reform_type == "tax_standardization":
            # Eliminate prebendal corruption
            outcomes['resistance_sources'] = [
                'All officials (rational self-interest)',
                'Local bailiwicks protecting autonomy',
                'Customary tax arrangements'
            ]
            outcomes['success_probability'] = 0.15  # Very hard - threatens all officials
            outcomes['new_centralization'] = current_system.centralization_score + 3
            outcomes['outcome'] = "Officials sabotage reform to protect income streams"
        
        return outcomes
    
    def compare_to_western_model(self, chinese_system: BureaucraticSystem) -> Dict[str, str]:
        """
        Compare Chinese bureaucracy to Western feudalism/capitalism.
        
        Returns:
            Comparative analysis
        """
        return {
            'origin': {
                'chinese': 'State-initiated, administrative necessity',
                'western': 'Bottom-up merchant alliances, defense guilds'
            },
            'legal_status': {
                'chinese': f"No charters, legal personality = {chinese_system.legal_formalism}",
                'western': 'Guild rights, corporate charters, lawsuits'
            },
            'capitalism': {
                'chinese': 'Bureaucratic extraction, stunted civic autonomy',
                'western': 'Guild-protected proto-capitalism, legal contracts'
            },
            'military': {
                'chinese': 'No citizen militias, dependent on empire',
                'western': 'Armed guilds, fortified civic rights'
            },
            'religion': {
                'chinese': f"State-delegated deity, ritual legitimacy = {chinese_system.ritual_legitimacy}",
                'western': 'Civic deities, communal rites, ecclesiastical independence'
            }
        }


# ── CityPrinceGodLogic — religion.md § CityPrinceGod_Logic_01 ─────────────────

from dataclasses import dataclass, field


@dataclass
class CityAutonomyProfile:
    city_id: str
    city_type: str          # "episcopal" | "commune" | "imperial" | "guild_city"
    guild_power: float      # 0-1
    religious_role: float   # 0-1 (1 = major cult centre)
    imperial_garrison: bool = False
    charter_granted: bool = False


@dataclass
class DeityEvolutionStage:
    era: str
    deity_type: str         # "tribal_war_god" | "city_patron" | "state_deity" | "confucian_heaven"
    personhood: float       # 0-1 (1 = fully anthropomorphic, 0 = impersonal cosmic force)
    political_function: str


@dataclass
class PowerFactionMatrix:
    feudal_lords: float     # 0-1 influence
    bureaucrats: float
    literati: float
    eunuchs: float
    dominant_faction: str
    conflict_tension: float  # 0-1


@dataclass
class DynastyTransitionResult:
    from_dynasty: str
    to_dynasty: str
    prebendal_shift: float   # change in prebendalism score
    centralization_delta: float
    mechanism: str
    stability_forecast: float  # 0-1


class CityPrinceGodLogic:
    """
    religion.md § CityPrinceGod_Logic_01

    Models:
    - City autonomy scoring (guild power + religious role + charter status)
    - Deity evolution: tribal war god → state deity → impersonal Confucian Heaven
    - Dynasty transition algorithm (Zhou → Ch'in → Han prebendal logic)
    - Power faction conflict matrix (Feudal Lords / Bureaucrats / Literati / Eunuchs)
    """

    # Deity evolution chain (ordered by political centralisation)
    DEITY_EVOLUTION_CHAIN: List[DeityEvolutionStage] = [
        DeityEvolutionStage("Neolithic/Early Bronze", "tribal_war_god",   0.9, "Warband legitimation, clan identity"),
        DeityEvolutionStage("Spring & Autumn",         "city_patron",      0.8, "City-state ritual, civic cohesion"),
        DeityEvolutionStage("Warring States",          "state_deity",      0.6, "Dynastic mandate, territorial control"),
        DeityEvolutionStage("Han Empire",              "confucian_heaven", 0.1, "Impersonal moral order, bureaucratic legitimacy"),
    ]

    # Dynasty prebendalism scores (0=salary bureaucracy, 1=pure prebend)
    DYNASTY_PREBENDAL: Dict[str, float] = {
        "zhou":  0.90,   # feudal fiefdoms — high prebendalism
        "qin":   0.30,   # legalist centralisation — salaried officials
        "han":   0.50,   # hybrid — exam + prebend, eunuch court
        "tang":  0.55,
        "song":  0.35,   # peak civil service exam merit
        "ming":  0.60,   # eunuch power surges
        "qing":  0.65,
    }

    def city_autonomy_score(self, profile: CityAutonomyProfile) -> Dict[str, float]:
        """
        Score: 0-100 (100 = fully autonomous commune, 0 = imperial administrative node)

        Formula:
          base   = guild_power*35 + religious_role*25 + charter_granted*20
          penalty= imperial_garrison*25
          type   = episcopal/commune +15, imperial -10
        """
        base = profile.guild_power * 35.0 + profile.religious_role * 25.0
        if profile.charter_granted:
            base += 20.0
        if profile.imperial_garrison:
            base -= 25.0
        type_bonus = {
            "episcopal": 15.0,
            "commune":   15.0,
            "guild_city": 10.0,
            "imperial": -10.0,
        }.get(profile.city_type, 0.0)
        score = max(0.0, min(100.0, base + type_bonus))

        autonomy_tier = (
            "Free Commune" if score >= 70
            else "Semi-Autonomous" if score >= 40
            else "Administrative Node"
        )
        return {
            "autonomy_score": round(score, 2),
            "autonomy_tier": autonomy_tier,
            "guild_contribution": round(profile.guild_power * 35.0, 2),
            "religious_contribution": round(profile.religious_role * 25.0, 2),
            "charter_bonus": 20.0 if profile.charter_granted else 0.0,
            "garrison_penalty": -25.0 if profile.imperial_garrison else 0.0,
        }

    def deity_evolution(self, era: str) -> DeityEvolutionStage:
        """
        Return deity archetype for a given era.
        Fuzzy match: returns the closest era stage or last stage if unknown.
        """
        era_lower = era.lower()
        for stage in self.DEITY_EVOLUTION_CHAIN:
            if any(kw in era_lower for kw in stage.era.lower().split("/")):
                return stage
        # Era-keyword fallback
        if any(k in era_lower for k in ["han", "tang", "song", "ming", "qing", "imperial"]):
            return self.DEITY_EVOLUTION_CHAIN[-1]
        if any(k in era_lower for k in ["warring", "qin"]):
            return self.DEITY_EVOLUTION_CHAIN[2]
        return self.DEITY_EVOLUTION_CHAIN[0]

    def dynasty_transition(
        self,
        from_dynasty: str,
        to_dynasty: str,
    ) -> DynastyTransitionResult:
        """
        Compute prebendal shift and centralisation delta for a dynasty change.
        Mechanism is inferred from direction of change.
        """
        from_d = from_dynasty.lower()
        to_d   = to_dynasty.lower()
        pre_from = self.DYNASTY_PREBENDAL.get(from_d, 0.5)
        pre_to   = self.DYNASTY_PREBENDAL.get(to_d,   0.5)
        delta_pre  = round(pre_to - pre_from, 3)
        delta_cent = round(-delta_pre * 40.0, 2)  # less prebendalism ≈ more centralisation

        if delta_pre < -0.2:
            mechanism = "Legalist bureaucratisation — salaried officials replace fiefdoms"
        elif delta_pre > 0.2:
            mechanism = "Patrimonial fragmentation — court factions/eunuchs expand prebends"
        elif abs(delta_pre) < 0.05:
            mechanism = "Institutional continuity — prebendal equilibrium maintained"
        else:
            mechanism = "Gradual prebendal adjustment"

        stability = max(0.1, 1.0 - abs(delta_pre) * 1.5)

        return DynastyTransitionResult(
            from_dynasty=from_d,
            to_dynasty=to_d,
            prebendal_shift=delta_pre,
            centralization_delta=delta_cent,
            mechanism=mechanism,
            stability_forecast=round(stability, 3),
        )

    def power_faction_matrix(
        self,
        feudal_lords: float = 0.25,
        bureaucrats: float  = 0.25,
        literati: float     = 0.25,
        eunuchs: float      = 0.25,
    ) -> PowerFactionMatrix:
        """
        Normalise faction weights, identify dominant faction, score conflict tension.
        Tension = 1 - (max_share / sum) — highest when power is equally distributed.
        """
        total = feudal_lords + bureaucrats + literati + eunuchs
        if total == 0:
            total = 1.0
        fl = feudal_lords / total
        bc = bureaucrats  / total
        lt = literati     / total
        eu = eunuchs      / total

        factions = {"Feudal Lords": fl, "Bureaucrats": bc, "Literati": lt, "Eunuchs": eu}
        dominant = max(factions, key=factions.__getitem__)
        tension  = round(1.0 - factions[dominant], 3)

        return PowerFactionMatrix(
            feudal_lords=round(fl, 3),
            bureaucrats=round(bc, 3),
            literati=round(lt, 3),
            eunuchs=round(eu, 3),
            dominant_faction=dominant,
            conflict_tension=tension,
        )
