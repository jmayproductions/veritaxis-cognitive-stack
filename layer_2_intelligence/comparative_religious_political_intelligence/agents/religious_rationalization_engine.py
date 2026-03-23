"""
Religious Rationalization Engine

Compares religious systems on rationalization spectrum (magic elimination)
following Weber's Protestant Ethic vs Confucian Ethics framework.
"""

from typing import Dict, List
from ..schemas import (
    ReligiousEthic, ReligiousOrientation, RationalizationLevel,
    ConfucianEthic, PuritanEthic, ComparativeReligiousAnalysis
)


class ReligiousRationalizationEngine:
    """
    Analyzes degree of religious rationalization and worldview orientation.
    
    Key dimensions:
    - Magic elimination (disenchantment)
    - Ethical world-orientation (affirming vs rejecting)
    - Salvation modes
    - Economic implications
    - Social ideal types
    """
    
    def __init__(self):
        self.name = "ReligiousRationalizationEngine"
        
    def create_confucian_ethic(self,
                              classical_literacy: float = 85.0,
                              propriety_emphasis: float = 90.0) -> ConfucianEthic:
        """
        Create Confucian ethical model.
        
        Args:
            classical_literacy: Mastery of canonical texts (0-100)
            propriety_emphasis: Importance of Li/ritual (0-100)
            
        Returns:
            ConfucianEthic model
        """
        return ConfucianEthic(
            ritual_mastery_required=True,
            classical_literacy_score=classical_literacy,
            propriety_emphasis=propriety_emphasis,
            piety_structure="both",  # Vertical (ancestors) + horizontal (officials)
            gentleman_ideal=True,  # Junzi as goal
            natural_law_absent=True,  # No universal law concept
            professionalism_downgraded=True,  # Generalist > specialist
            harmony_over_change=True  # Preserve order vs transform
        )
    
    def create_puritan_ethic(self) -> PuritanEthic:
        """
        Create Puritan/Protestant ethical model.
        
        Returns:
            PuritanEthic model
        """
        return PuritanEthic(
            calling_doctrine=True,  # Divine vocation
            ascetic_discipline=True,  # Inner-worldly asceticism
            grace_dependence=True,  # Salvation by grace alone
            bible_centered=True,  # Sola scriptura
            ecclesiastical_community=True,  # Strong church structure
            capitalist_spirit=True,  # Rationalized economic calculation
            inner_worldly_asceticism=True,  # Transform world through labor
            radical_sin_concept=True  # Original sin, total depravity
        )
    
    def create_religious_ethic(self,
                              name: str,
                              orientation: ReligiousOrientation,
                              rationalization: RationalizationLevel,
                              magic_retained: bool,
                              salvation_mode: str,
                              sin_concept: str,
                              economic_logic: str,
                              social_ideal: str,
                              vocation: bool = False) -> ReligiousEthic:
        """
        Create generic religious ethic model.
        
        Args:
            name: Religious tradition name
            orientation: World-affirming/rejecting/escaping/transforming
            rationalization: Degree of magic elimination
            magic_retained: Whether magical elements persist
            salvation_mode: Path to spiritual fulfillment
            sin_concept: Definition of moral failure
            economic_logic: Relationship to wealth/profit
            social_ideal: Perfect person archetype
            vocation: Divine calling concept
            
        Returns:
            ReligiousEthic model
        """
        return ReligiousEthic(
            name=name,
            orientation=orientation,
            rationalization_level=rationalization,
            magic_retained=magic_retained,
            salvation_mode=salvation_mode,
            sin_concept=sin_concept,
            vocation_concept=vocation,
            economic_logic=economic_logic,
            social_ideal=social_ideal
        )
    
    def compare_systems(self,
                       confucian: ConfucianEthic,
                       puritan: PuritanEthic) -> ComparativeReligiousAnalysis:
        """
        Weberian comparative analysis: Confucianism vs Puritanism.
        
        Args:
            confucian: Confucian ethical model
            puritan: Puritan ethical model
            
        Returns:
            Comparative framework with tension scores
        """
        # Calculate tension score (0-10)
        tension = 0.0
        
        # Magic dimension
        tension += 2.0  # Confucian retains magic, Puritan rejects
        
        # Worldview dimension
        tension += 2.5  # Harmony vs transformation
        
        # Economic dimension
        tension += 2.0  # Traditional moralism vs capitalist spirit
        
        # Salvation dimension
        tension += 1.5  # Education/ritual vs grace/discipline
        
        # Community dimension
        tension += 1.0  # Weak sib-based vs strong ecclesia
        
        # Vocation dimension
        tension += 1.0  # No calling vs divine vocation
        
        comparison = {
            'magic': {
                'confucian': 'Integrated (ancestor worship, geomancy, Taoist elements)',
                'puritan': 'Completely rejected as demonic'
            },
            'worldview': {
                'confucian': 'Positive adaptation - world is harmonious',
                'puritan': 'Ascetic domination - world must be transformed'
            },
            'ethics': {
                'confucian': 'Harmonization with cosmic-social order (Tao)',
                'puritan': 'Internalized divine command via vocation'
            },
            'economic': {
                'confucian': 'Traditionalist bureaucratic moralism',
                'puritan': 'Proto-capitalist rational enterprise'
            },
            'sin': {
                'confucian': 'Custom violation (not metaphysical)',
                'puritan': 'Moral depravity, grace dependence'
            },
            'salvation': {
                'confucian': 'Education + ritual propriety',
                'puritan': 'Faith + disciplined labor'
            },
            'community': {
                'confucian': 'Kinship-based sibs, weak structure',
                'puritan': 'Church-based ethical fellowships'
            },
            'work_ethic': {
                'confucian': 'Means of self-cultivation',
                'puritan': 'Divine duty - "calling"'
            },
            'personality_ideal': {
                'confucian': 'Balanced microcosm of tradition (Junzi)',
                'puritan': 'Unified moral agent against sin'
            },
            'final_goal': {
                'confucian': 'Social order and personal honor',
                'puritan': 'Glorification of God through worldly labor'
            }
        }
        
        return ComparativeReligiousAnalysis(
            confucian_ethic=confucian,
            puritan_ethic=puritan,
            tension_score=tension,
            capitalism_compatibility={'confucian': 0.3, 'puritan': 0.9},
            rationalization_comparison=comparison
        )
    
    def assess_rationalization_level(self,
                                    magic_elimination: float,
                                    ethical_systematization: float,
                                    metaphysical_unity: float) -> RationalizationLevel:
        """
        Determine overall rationalization level.
        
        Args:
            magic_elimination: Degree of disenchantment (0-100)
            ethical_systematization: Unified ethical doctrine (0-100)
            metaphysical_unity: God-world ethical integration (0-100)
            
        Returns:
            RationalizationLevel enum
        """
        avg_score = (magic_elimination + ethical_systematization + metaphysical_unity) / 3
        
        if avg_score >= 85:
            return RationalizationLevel.COMPLETE  # Puritanism
        elif avg_score >= 65:
            return RationalizationLevel.HIGH  # Judaism, Islam
        elif avg_score >= 40:
            return RationalizationLevel.MODERATE  # Catholicism
        else:
            return RationalizationLevel.LOW  # Confucianism, folk religions
    
    def analyze_capitalism_compatibility(self, ethic: ReligiousEthic) -> Dict[str, any]:
        """
        Analyze religious ethic's compatibility with capitalist development.
        
        Based on Weber's Protestant Ethic thesis.
        
        Args:
            ethic: Religious ethical system
            
        Returns:
            Analysis of capitalism compatibility
        """
        score = 0.0
        factors = []
        
        # Vocation concept
        if ethic.vocation_concept:
            score += 0.25
            factors.append("Divine calling to work (+)")
        else:
            factors.append("No vocational imperative (-)")
        
        # Rationalization
        if ethic.rationalization_level in [RationalizationLevel.HIGH, RationalizationLevel.COMPLETE]:
            score += 0.25
            factors.append("High rationalization, magic eliminated (+)")
        else:
            score += 0.05
            factors.append("Magic retained, less rationalized (-)")
        
        # World orientation
        if ethic.orientation == ReligiousOrientation.WORLD_TRANSFORMING:
            score += 0.25
            factors.append("Active world transformation (+)")
        elif ethic.orientation == ReligiousOrientation.WORLD_AFFIRMING:
            score += 0.15
            factors.append("World-affirming but conservative (-)")
        else:
            score += 0.05
            factors.append("World-rejecting or escaping (-)")
        
        # Economic logic analysis
        if "rational" in ethic.economic_logic.lower() or "calculation" in ethic.economic_logic.lower():
            score += 0.25
            factors.append("Rationalized economic calculation (+)")
        elif "moral" in ethic.economic_logic.lower() and "embedded" in ethic.economic_logic.lower():
            score += 0.10
            factors.append("Morally embedded economics (-)")
        
        return {
            'compatibility_score': min(score, 1.0),
            'factors': factors,
            'verdict': self._capitalism_verdict(score)
        }
    
    def _capitalism_verdict(self, score: float) -> str:
        """Generate verdict on capitalism compatibility"""
        if score >= 0.8:
            return "High compatibility - likely to develop rational capitalism"
        elif score >= 0.5:
            return "Moderate compatibility - may develop with external factors"
        elif score >= 0.3:
            return "Low compatibility - structural barriers to rational capitalism"
        else:
            return "Incompatible - ethical system opposes capitalist development"
    
    def simulate_rationalization_path(self,
                                     starting_ethic: ReligiousEthic,
                                     reform_pressure: str) -> Dict[str, any]:
        """
        Simulate religious rationalization process.
        
        Args:
            starting_ethic: Initial religious system
            reform_pressure: "protestant_reformation", "enlightenment", "modernization"
            
        Returns:
            Rationalization trajectory
        """
        trajectory = {
            'starting_rationalization': starting_ethic.rationalization_level,
            'reform_pressure': reform_pressure,
            'resistance_factors': [],
            'potential_outcome': ''
        }
        
        if reform_pressure == "protestant_reformation":
            if starting_ethic.magic_retained:
                trajectory['resistance_factors'].append("Entrenched magical practices")
            if starting_ethic.orientation == ReligiousOrientation.WORLD_AFFIRMING:
                trajectory['resistance_factors'].append("Conservative harmony ethics")
            
            if len(trajectory['resistance_factors']) > 1:
                trajectory['potential_outcome'] = "Rationalization blocked - magic and tradition too strong"
            else:
                trajectory['potential_outcome'] = "Partial rationalization possible"
        
        elif reform_pressure == "enlightenment":
            trajectory['potential_outcome'] = "Secular rationalization - reduces religious authority"
            trajectory['resistance_factors'].append("Traditionalist elites")
            
        elif reform_pressure == "modernization":
            trajectory['potential_outcome'] = "Forced rationalization via state power"
            if starting_ethic.rationalization_level == RationalizationLevel.LOW:
                trajectory['resistance_factors'].extend([
                    "Popular magical practices",
                    "Lack of doctrinal consistency",
                    "Ritualistic inertia"
                ])
        
        return trajectory
