"""
Comparative Religious-Political Intelligence System

Main orchestration engine coordinating 8 AI agents and 4 processors
for Weberian comparative analysis of religious and political systems.
"""

from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime

# Import schemas
from .schemas import (
    ReligiousPoliticalAnalysis, BureaucraticSystem, ReligiousEthic,
    TaxationSystem, OrthodoxyConsolidation, HeresyControl, SectarianMovement,
    MoralPanicCascade, ComparativeReligiousAnalysis, BureaucracyResilienceScore,
    CivicComparison
)

# Import agents
from .agents.confucian_bureaucracy_analyzer import ConfucianBureaucracyAnalyzer
from .agents.religious_rationalization_engine import ReligiousRationalizationEngine
from .agents.heresy_control_simulator import HeresyControlSimulator
from .agents.socioreligious_reform_modeler import SocioreligiousReformModeler
from .agents.moral_panic_tracker import MoralPanicTracker
from .agents.taxation_state_evolver import TaxationStateEvolver
from .agents.cultural_canon_engine import CulturalCanonEngine
from .agents.comparative_civilization_mapper import ComparativeCivilizationMapper

# Import processors
from .processors.weberian_logic_processor import WeberianLogicProcessor
from .processors.historical_phase_transitioner import HistoricalPhaseTransitioner
from .processors.narrative_frame_detector import NarrativeFrameDetector
from .processors.policy_cascade_simulator import PolicyCascadeSimulator

# Import knowledge base
from .knowledge_base.knowledge_base import ReligiousPoliticalKnowledgeBase


class ComparativeReligiousPoliticalEngine:
    """
    Main engine for comparative religious-political intelligence analysis.
    
    Coordinates 8 specialized agents:
    1. ConfucianBureaucracyAnalyzer - Patrimonial/prebendal systems
    2. ReligiousRationalizationEngine - Confucian vs Puritan ethics
    3. HeresyControlSimulator - Orthodoxy enforcement
    4. SocioreligiousReformModeler - Syncretic movements, reforms
    5. MoralPanicTracker - Satanic panic, Islamophobia, persecution
    6. TaxationStateEvolver - Corvée → tax state transitions
    7. CulturalCanonEngine - Canonical authority, textual power
    8. ComparativeCivilizationMapper - China vs West comparisons
    
    And 4 processors:
    1. WeberianLogicProcessor - Ideal type analysis
    2. HistoricalPhaseTransitioner - Feudal → bureaucratic transitions
    3. NarrativeFrameDetector - Folk devil, rescue narratives
    4. PolicyCascadeSimulator - Media → policy feedback loops
    """
    
    def __init__(self):
        # Initialize agents
        self.bureaucracy_analyzer = ConfucianBureaucracyAnalyzer()
        self.rationalization_engine = ReligiousRationalizationEngine()
        self.heresy_simulator = HeresyControlSimulator()
        self.reform_modeler = SocioreligiousReformModeler()
        self.panic_tracker = MoralPanicTracker()
        self.taxation_evolver = TaxationStateEvolver()
        self.canon_engine = CulturalCanonEngine()
        self.civilization_mapper = ComparativeCivilizationMapper()
        
        # Initialize processors
        self.weberian_processor = WeberianLogicProcessor()
        self.phase_transitioner = HistoricalPhaseTransitioner()
        self.narrative_detector = NarrativeFrameDetector()
        self.cascade_simulator = PolicyCascadeSimulator()
        
        # Initialize knowledge base
        self.knowledge_base = ReligiousPoliticalKnowledgeBase()
        
        # Statistics
        self.analyses_generated = 0
        
    def load_knowledge(self, filepath: Optional[str] = None) -> int:
        """
        Load knowledge base from religion.md file.
        
        Args:
            filepath: Path to knowledge file (default: ../religion.md)
            
        Returns:
            Number of entries indexed
        """
        if filepath is None:
            # Default to religion.md in parent directory
            current_dir = Path(__file__).parent
            filepath = str(current_dir.parent / "religion.md")
        
        count = self.knowledge_base.load_from_file(filepath)
        return count
    
    def analyze_bureaucratic_system(self,
                                   centralization: float,
                                   exam_system: bool = False,
                                   ritual_based: bool = True) -> BureaucraticSystem:
        """
        Analyze bureaucratic system using Confucian frameworks.
        
        Args:
            centralization: Degree of central control (0-100)
            exam_system: Merit-based selection
            ritual_based: Ritual legitimacy
            
        Returns:
            BureaucraticSystem analysis
        """
        system = self.bureaucracy_analyzer.analyze_system(
            centralization=centralization,
            exam_system=exam_system,
            ritual_based=ritual_based
        )
        self.analyses_generated += 1
        return system
    
    def compare_confucian_puritan_ethics(self) -> ComparativeReligiousAnalysis:
        """
        Generate Weberian comparison of Confucianism vs Puritanism.
        
        Returns:
            Comprehensive comparative analysis
        """
        confucian = self.rationalization_engine.create_confucian_ethic()
        puritan = self.rationalization_engine.create_puritan_ethic()
        
        comparison = self.rationalization_engine.compare_systems(confucian, puritan)
        self.analyses_generated += 1
        return comparison
    
    def simulate_taiping_rebellion(self) -> SectarianMovement:
        """
        Model the T'ai P'ing Rebellion (1850-1864).
        
        Returns:
            Complete sectarian movement model
        """
        rebellion = self.heresy_simulator.simulate_tai_ping_rebellion()
        self.analyses_generated += 1
        return rebellion
    
    def model_satanic_panic(self) -> MoralPanicCascade:
        """
        Model the Satanic Panic moral cascade (1980s-1990s).
        
        Returns:
            Complete moral panic analysis
        """
        panic = self.panic_tracker.model_satanic_panic()
        cascade_analysis = self.cascade_simulator.simulate_cascade(
            media_trigger=panic.trigger.initial_claim,
            emotional_saturation=90.0,
            institutional_actors=panic.trigger.validation_actors,
            mass_uptake=panic.social_spread
        )
        self.analyses_generated += 1
        return panic
    
    def calculate_bureaucracy_resilience(self,
                                        river_control: float,
                                        tax_efficiency: float,
                                        guild_cooperation: float,
                                        ritual_legitimacy: float) -> BureaucracyResilienceScore:
        """
        Calculate bureaucratic system stability.
        
        Args:
            river_control: Infrastructure control (0-100)
            tax_efficiency: Revenue effectiveness (0-100)
            guild_cooperation: Economic compliance (0-100)
            ritual_legitimacy: Confucian authority (0-100)
            
        Returns:
            Resilience score with breakdown risk
        """
        score = self.bureaucracy_analyzer.calculate_resilience(
            river_control, tax_efficiency, guild_cooperation, ritual_legitimacy
        )
        self.analyses_generated += 1
        return score
    
    def model_taxation_transition(self,
                                  currency_stability: float,
                                  military_threat: float,
                                  administrative_reach: float) -> Dict[str, Any]:
        """
        Model corvée → tax state transition.
        
        Args:
            currency_stability: Money system reliability (0-100)
            military_threat: War pressure (0-100)
            administrative_reach: Bureaucratic control (0-100)
            
        Returns:
            Transition analysis with timeline
        """
        system_type = self.taxation_evolver.determine_state_model(
            currency_stability, military_threat, administrative_reach
        )
        
        transition = self.taxation_evolver.model_transition(
            current_system=system_type,
            currency_fluctuation=100 - currency_stability,
            imperial_stability=(administrative_reach + currency_stability) / 2
        )
        
        self.analyses_generated += 1
        return transition
    
    def compare_chinese_western_cities(self) -> CivicComparison:
        """
        Compare Chinese vs Western urban civic structures.
        
        Returns:
            Civic comparison with autonomy differential
        """
        comparison = self.civilization_mapper.compare_chinese_western_cities()
        self.analyses_generated += 1
        return comparison
    
    def analyze_canonical_power(self) -> Dict[str, Any]:
        """
        Analyze how canonical texts confer political authority.
        
        Returns:
            Canonical power logic analysis
        """
        analysis = self.canon_engine.analyze_canonical_power()
        self.analyses_generated += 1
        return analysis
    
    def detect_narrative_frame(self, narrative_elements: List[str]) -> Dict[str, Any]:
        """
        Detect propaganda narrative frame from elements.
        
        Args:
            narrative_elements: List of narrative components
            
        Returns:
            Frame detection with interpretation
        """
        detection = self.narrative_detector.detect_frame(narrative_elements)
        self.analyses_generated += 1
        return detection
    
    def simulate_policy_cascade(self,
                                media_trigger: str,
                                emotional_saturation: float,
                                institutional_actors: List[str],
                                mass_uptake: float) -> Dict[str, Any]:
        """
        Simulate media → institutional → policy cascade.
        
        Args:
            media_trigger: Initial media event
            emotional_saturation: Emotive intensity (0-100)
            institutional_actors: Amplifying institutions
            mass_uptake: Public response (0-100)
            
        Returns:
            Complete cascade simulation
        """
        cascade = self.cascade_simulator.simulate_cascade(
            media_trigger, emotional_saturation, institutional_actors, mass_uptake
        )
        self.analyses_generated += 1
        return cascade
    
    def search_knowledge(self, query: str, domain: Optional[str] = None,
                        chapter: Optional[int] = None, top_k: int = 5) -> List:
        """
        Search knowledge base semantically.
        
        Args:
            query: Search query
            domain: Filter by domain (optional)
            chapter: Filter by chapter (optional)
            top_k: Number of results
            
        Returns:
            List of relevant knowledge entries
        """
        return self.knowledge_base.search(query, domain, chapter, top_k)
    
    def generate_comprehensive_analysis(self,
                                       civilization: str,
                                       include_moral_panic: bool = False) -> ReligiousPoliticalAnalysis:
        """
        Generate comprehensive multi-dimensional analysis.
        
        Args:
            civilization: "chinese", "western", "mesopotamian", "egyptian"
            include_moral_panic: Include moral panic analysis (modern contexts)
            
        Returns:
            Complete ReligiousPoliticalAnalysis
        """
        analysis_id = f"{civilization}_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Bureaucratic system
        bureaucracy = None
        if civilization == "chinese":
            bureaucracy = self.analyze_bureaucratic_system(
                centralization=70.0, exam_system=True, ritual_based=True
            )
        
        # Religious ethic
        religious_ethic = None
        if civilization == "chinese":
            confucian = self.rationalization_engine.create_confucian_ethic()
            religious_ethic = self.rationalization_engine.create_religious_ethic(
                name="Confucianism",
                orientation="world_affirming",
                rationalization="low",
                magic_retained=True,
                salvation_mode="Education + ritual propriety",
                sin_concept="Custom violation",
                economic_logic="Traditionalist bureaucratic moralism",
                social_ideal="Gentleman (Junzi)",
                vocation=False
            )
        
        # Taxation system
        taxation = None
        if civilization == "chinese":
            system_type = self.taxation_evolver.determine_state_model(
                currency_stability=60.0,
                military_threat=50.0,
                administrative_reach=70.0
            )
            # Create placeholder taxation system based on type
            # (In production, would create full TaxationSystem object)
        
        # Orthodoxy model
        orthodoxy = self.heresy_simulator.model_orthodoxy_consolidation(
            competing_schools=[
                {'name': 'Yang Chu', 'stance': 'Epicurean fatalism, anti-education'},
                {'name': 'Mo Ti', 'stance': 'Radical egalitarian, universal love'},
                {'name': 'Hsü Hsing', 'stance': 'Physiocrat agrarian utopianism'}
            ],
            imperial_strength=70.0
        ) if civilization == "chinese" else None
        
        # Moral panics (if requested)
        moral_panics = []
        if include_moral_panic:
            moral_panics.append(self.panic_tracker.model_satanic_panic())
            moral_panics.append(self.panic_tracker.model_anti_polygamy_enforcement())
        
        # Comparative framework
        comparative = self.compare_confucian_puritan_ethics() if civilization == "chinese" else None
        
        # Resilience score
        resilience = self.calculate_bureaucracy_resilience(
            river_control=85.0,
            tax_efficiency=60.0,
            guild_cooperation=70.0,
            ritual_legitimacy=90.0
        ) if civilization == "chinese" else None
        
        # Generate insights
        insights = self._generate_insights(civilization, bureaucracy, religious_ethic)
        recommendations = self._generate_recommendations(civilization)
        
        analysis = ReligiousPoliticalAnalysis(
            analysis_id=analysis_id,
            timestamp=datetime.now(),
            bureaucratic_system=bureaucracy,
            religious_ethic=religious_ethic,
            taxation_system=taxation,
            orthodoxy_model=orthodoxy,
            heresy_controls=[],
            moral_panics=moral_panics,
            comparative_framework=comparative,
            resilience_score=resilience,
            insights=insights,
            recommendations=recommendations
        )
        
        self.analyses_generated += 1
        return analysis
    
    def _generate_insights(self, civilization: str,
                          bureaucracy: Optional[BureaucraticSystem],
                          ethic: Optional[ReligiousEthic]) -> List[str]:
        """Generate analytical insights"""
        insights = []
        
        if civilization == "chinese":
            insights.extend([
                "Chinese bureaucracy achieved remarkable stability through ritual legitimacy, not legal formalism",
                "Confucian ethics suppressed capitalism by embedding economics in morality",
                "River control was silent backbone of imperial legitimacy",
                "Prebendal corruption was normalized and structural, not aberrant"
            ])
        
        return insights
    
    def _generate_recommendations(self, civilization: str) -> List[str]:
        """Generate recommendations"""
        return [
            f"Apply Weberian comparative frameworks to understand {civilization} uniqueness",
            "Consider structural factors (geography, economics) alongside cultural ones",
            "Avoid teleological assumptions about 'progress' or 'backwardness'",
            "Recognize elective affinities between religion and economic systems"
        ]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get engine statistics.
        
        Returns:
            Statistics dictionary
        """
        kb_stats = self.knowledge_base.get_statistics() if self.knowledge_base.indexed else {}
        
        return {
            'analyses_generated': self.analyses_generated,
            'knowledge_base': kb_stats,
            'agents': {
                'bureaucracy_analyzer': self.bureaucracy_analyzer.name,
                'rationalization_engine': self.rationalization_engine.name,
                'heresy_simulator': self.heresy_simulator.name,
                'reform_modeler': self.reform_modeler.name,
                'panic_tracker': self.panic_tracker.name,
                'taxation_evolver': self.taxation_evolver.name,
                'canon_engine': self.canon_engine.name,
                'civilization_mapper': self.civilization_mapper.name
            },
            'processors': {
                'weberian_processor': self.weberian_processor.name,
                'phase_transitioner': self.phase_transitioner.name,
                'narrative_detector': self.narrative_detector.name,
                'cascade_simulator': self.cascade_simulator.name
            }
        }
