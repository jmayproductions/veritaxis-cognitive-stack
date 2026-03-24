"""
Front Company and Corporate Cover Deception Extension
======================================================

Extends Module 143 (Behavioral Deception) with front company detection
patterns from Chinese information warfare research.

Research Foundation:
- FBI: 2,000-3,000 Chinese front companies in US
- PLA operates: 8,000-10,000 businesses globally
- Defector testimony: "If it looks perfect, spend more time there"
- Pattern: Perfect compliance = red flag for front operations
- Doctrine: "First Principle of War is never to be at war with anyone"

Extension to Module 143 - Behavioral Deception Detection
Version: 1.0.1
Status: OPERATIONAL - Front Company Detection

New Detection Rules:
- R95: Perfect Compliance Paradox (too good to be true)
- R96: First Principle Denial (never admitting hostility)
- R97: State Ownership Obfuscation (rank removal, name changes)
- R98: Non-Profit Persistence (sustained losses defy business logic)
- R99: Strategic Asset Proximity (critical infrastructure clustering)

Integration: Cross-links with Module 146 (Proxy Networks domain)
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum


class FrontCompanyType(Enum):
    """Front company operational categories."""
    TECHNOLOGY = "technology"  # IP theft, R&D access
    LOGISTICS = "logistics"  # Supply chain positioning
    FINANCE = "finance"  # Money movement, influence
    REAL_ESTATE = "real_estate"  # EB-5 visa, asset control
    CONSULTING = "consulting"  # Information gathering
    TRADING = "trading"  # Export control evasion


@dataclass
class PerfectCompliance:
    """Perfect compliance paradox indicators."""
    regulatory_perfection: bool  # Never violates regulations
    audit_cleanliness: float  # 0-100 (100 = suspiciously perfect)
    documentation_completeness: float  # 0-100
    response_speed: float  # 0-100 (too fast = prepared)
    zero_employee_issues: bool  # No HR problems ever
    financial_transparency_facade: float  # 0-100 (appears transparent)
    research_note: str = "If it looks perfect, spend more time there"


@dataclass
class FirstPrincipleDenial:
    """Denial patterns following 'First Principle' doctrine."""
    never_hostile_narrative: bool  # "Never at war with anyone"
    commercial_only_claims: bool  # "It's just business"
    state_distance_messaging: List[str]  # Denies government links
    peaceful_intent_emphasis: float  # 0-100
    deflection_consistency: float  # 0-100 (never breaks character)
    research_note: str = "First Principle: Never to be at war"


@dataclass
class OwnershipObfuscation:
    """State ownership obfuscation patterns."""
    rank_removal_detected: bool  # PLA ranks removed from records
    name_change_frequency: int  # Frequent name changes
    holding_company_layers: int  # Nested ownership structure
    nominee_director_count: int  # Shell directors
    offshore_registration: bool
    state_subsidy_hidden: float  # 0-100 (subsidies not disclosed)
    research_note: str = "PLA: 8,000-10,000 businesses globally"


@dataclass
class NonProfitPersistence:
    """Sustained operations despite lack of profit."""
    consecutive_loss_years: int  # Years of losses
    market_logic_violation: float  # 0-100 (defies economics)
    below_cost_pricing: bool  # State subsidies enable this
    strategic_positioning_over_profit: bool
    state_financing_indicators: float  # 0-100
    commercial_implausibility: float  # 0-100
    research_note: str = "Only states sustain non-profitable ops for years"


@dataclass
class StrategicAssetProximity:
    """Proximity to strategic assets beyond business need."""
    critical_infrastructure_distance_km: float
    defense_contractor_proximity: bool
    research_facility_access: bool
    government_building_clustering: bool
    unnecessary_location_choice: float  # 0-100 (location illogical)
    dual_use_technology_focus: bool
    research_note: str = "Strategic acquisition of critical infrastructure"


class PerfectComplianceAnalyzer:
    """
    R95: Perfect Compliance Paradox Detector
    
    Detects suspiciously perfect compliance as front company indicator.
    
    Research: "If it looks perfect, spend more time there" (defector testimony)
    Pattern: Front companies maintain perfect facade
    """
    
    def analyze(self, compliance: PerfectCompliance) -> float:
        """
        Calculate Perfect Compliance Paradox Score (PCPS): 0-100
        
        Args:
            compliance: Perfect compliance indicators
            
        Returns:
            PCPS score (0-100), higher = more suspicious
        """
        # Perfect regulatory compliance = suspicious
        perfect_score = 100.0 if compliance.regulatory_perfection else 30.0
        
        # Audit cleanliness
        audit = compliance.audit_cleanliness
        
        # Documentation completeness (100% = suspicious)
        doc_score = compliance.documentation_completeness
        
        # Response speed (too fast = pre-prepared)
        speed = compliance.response_speed
        
        # Zero employee issues ever
        zero_issues = 90.0 if compliance.zero_employee_issues else 35.0
        
        # Transparency facade
        facade = compliance.financial_transparency_facade
        
        # If multiple perfection indicators, score increases
        perfection_count = sum([
            compliance.regulatory_perfection,
            compliance.audit_cleanliness > 90,
            compliance.documentation_completeness > 95,
            compliance.response_speed > 85,
            compliance.zero_employee_issues
        ])
        
        multiplier = 1.0 + (perfection_count * 0.1)
        
        pcps = (
            perfect_score * 0.25 +
            audit * 0.20 +
            doc_score * 0.15 +
            speed * 0.15 +
            zero_issues * 0.15 +
            facade * 0.10
        ) * multiplier
        
        return round(min(100.0, pcps), 2)


class FirstPrincipleDenialAnalyzer:
    """
    R96: First Principle Denial Detector
    
    Identifies denial patterns following "First Principle of War" doctrine.
    
    Research: "First Principle of War is never to be at war with anyone"
    Research: "Denial is a large part of this form of war"
    """
    
    def analyze(self, denial: FirstPrincipleDenial) -> float:
        """
        Calculate First Principle Denial Score (FPDS): 0-100
        
        Args:
            denial: First Principle denial indicators
            
        Returns:
            FPDS score (0-100)
        """
        # Never hostile narrative
        hostile_score = 100.0 if denial.never_hostile_narrative else 25.0
        
        # Commercial only claims
        commercial = 90.0 if denial.commercial_only_claims else 30.0
        
        # State distance messaging frequency
        distance = min(100.0, len(denial.state_distance_messaging) * 25)
        
        # Peaceful intent emphasis
        peaceful = denial.peaceful_intent_emphasis
        
        # Deflection consistency (never breaks character)
        consistency = denial.deflection_consistency
        
        fpds = (
            hostile_score * 0.25 +
            commercial * 0.20 +
            distance * 0.20 +
            peaceful * 0.15 +
            consistency * 0.20
        )
        
        return round(fpds, 2)


class OwnershipObfuscationAnalyzer:
    """
    R97: State Ownership Obfuscation Detector
    
    Detects patterns of hidden state ownership.
    
    Research: Rank removal, name changes, PLA 8,000-10,000 businesses
    Pattern: Layered holding companies, nominee directors
    """
    
    def analyze(self, obfuscation: OwnershipObfuscation) -> float:
        """
        Calculate Ownership Obfuscation Score (OOS): 0-100
        
        Args:
            obfuscation: Ownership obfuscation indicators
            
        Returns:
            OOS score (0-100)
        """
        # Rank removal (PLA officers)
        rank_score = 100.0 if obfuscation.rank_removal_detected else 20.0
        
        # Name change frequency
        name_changes = min(100.0, obfuscation.name_change_frequency * 30)
        
        # Holding company layers
        layers = min(100.0, obfuscation.holding_company_layers * 20)
        
        # Nominee directors
        nominees = min(100.0, obfuscation.nominee_director_count * 25)
        
        # Offshore registration
        offshore = 85.0 if obfuscation.offshore_registration else 35.0
        
        # Hidden state subsidies
        subsidies = obfuscation.state_subsidy_hidden
        
        oos = (
            rank_score * 0.20 +
            name_changes * 0.15 +
            layers * 0.15 +
            nominees * 0.15 +
            offshore * 0.15 +
            subsidies * 0.20
        )
        
        return round(oos, 2)


class NonProfitPersistenceAnalyzer:
    """
    R98: Non-Profit Persistence Detector
    
    Identifies sustained operations despite lack of commercial viability.
    
    Research: "Lowered price a little each day" (currency manipulation)
    Pattern: Below-cost pricing, state subsidies, multi-year losses
    """
    
    def analyze(self, persistence: NonProfitPersistence) -> float:
        """
        Calculate Non-Profit Persistence Score (NPPS): 0-100
        
        Args:
            persistence: Non-profit persistence indicators
            
        Returns:
            NPPS score (0-100)
        """
        # Consecutive loss years (3+ years = state backing)
        loss_score = min(100.0, (persistence.consecutive_loss_years / 3) * 100)
        
        # Market logic violation
        logic = persistence.market_logic_violation
        
        # Below-cost pricing
        pricing = 90.0 if persistence.below_cost_pricing else 30.0
        
        # Strategic positioning over profit
        strategic = 95.0 if persistence.strategic_positioning_over_profit else 35.0
        
        # State financing indicators
        financing = persistence.state_financing_indicators
        
        # Commercial implausibility
        implausibility = persistence.commercial_implausibility
        
        npps = (
            loss_score * 0.20 +
            logic * 0.15 +
            pricing * 0.15 +
            strategic * 0.20 +
            financing * 0.15 +
            implausibility * 0.15
        )
        
        return round(npps, 2)


class StrategicAssetProximityAnalyzer:
    """
    R99: Strategic Asset Proximity Detector
    
    Identifies proximity to strategic assets beyond commercial necessity.
    
    Research: Strategic acquisition targeting critical infrastructure
    Pattern: Front companies cluster near targets
    """
    
    def analyze(self, proximity: StrategicAssetProximity) -> float:
        """
        Calculate Strategic Asset Proximity Score (SAPS): 0-100
        
        Args:
            proximity: Strategic asset proximity indicators
            
        Returns:
            SAPS score (0-100)
        """
        # Critical infrastructure distance (inverse - closer = higher score)
        distance_score = max(0, 100 - (proximity.critical_infrastructure_distance_km * 10))
        distance_score = min(100.0, distance_score)
        
        # Defense contractor proximity
        defense = 90.0 if proximity.defense_contractor_proximity else 25.0
        
        # Research facility access
        research = 85.0 if proximity.research_facility_access else 30.0
        
        # Government building clustering
        gov = 80.0 if proximity.government_building_clustering else 20.0
        
        # Unnecessary location choice
        unnecessary = proximity.unnecessary_location_choice
        
        # Dual-use technology focus
        dual_use = 95.0 if proximity.dual_use_technology_focus else 35.0
        
        saps = (
            distance_score * 0.20 +
            defense * 0.15 +
            research * 0.15 +
            gov * 0.15 +
            unnecessary * 0.15 +
            dual_use * 0.20
        )
        
        return round(saps, 2)


class FrontCompanyDeceptionAnalyzer:
    """
    Unified Front Company and Corporate Cover Deception Analysis
    
    Extends Module 143 (Behavioral Deception) with front company patterns.
    
    Integrates with Module 146 (Proxy Networks domain).
    """
    
    def __init__(self):
        self.compliance_analyzer = PerfectComplianceAnalyzer()
        self.denial_analyzer = FirstPrincipleDenialAnalyzer()
        self.ownership_analyzer = OwnershipObfuscationAnalyzer()
        self.persistence_analyzer = NonProfitPersistenceAnalyzer()
        self.proximity_analyzer = StrategicAssetProximityAnalyzer()
    
    def comprehensive_analysis(
        self,
        compliance: Optional[PerfectCompliance] = None,
        denial: Optional[FirstPrincipleDenial] = None,
        obfuscation: Optional[OwnershipObfuscation] = None,
        persistence: Optional[NonProfitPersistence] = None,
        proximity: Optional[StrategicAssetProximity] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive front company deception analysis.
        
        Returns:
            Full analysis with individual scores and composite
        """
        scores = {}
        
        # R95: Perfect Compliance Paradox
        if compliance:
            scores['R95_PCPS'] = self.compliance_analyzer.analyze(compliance)
        
        # R96: First Principle Denial
        if denial:
            scores['R96_FPDS'] = self.denial_analyzer.analyze(denial)
        
        # R97: Ownership Obfuscation
        if obfuscation:
            scores['R97_OOS'] = self.ownership_analyzer.analyze(obfuscation)
        
        # R98: Non-Profit Persistence
        if persistence:
            scores['R98_NPPS'] = self.persistence_analyzer.analyze(persistence)
        
        # R99: Strategic Asset Proximity
        if proximity:
            scores['R99_SAPS'] = self.proximity_analyzer.analyze(proximity)
        
        # Calculate composite Front Company Deception Score (FCDS)
        if scores:
            fcds = sum(scores.values()) / len(scores)
            scores['FCDS'] = round(fcds, 2)
        else:
            scores['FCDS'] = 0.0
        
        # Interpretation
        scores['interpretation'] = self._interpret_fcds(scores.get('FCDS', 0.0))
        scores['research_note'] = "FBI: 2,000-3,000 Chinese front companies in US"
        
        return scores
    
    def _interpret_fcds(self, fcds: float) -> str:
        """Interpret FCDS score."""
        if fcds >= 80:
            return "CRITICAL: Strong front company indicators - likely state-backed operation"
        elif fcds >= 65:
            return "HIGH: Significant deception patterns consistent with front company"
        elif fcds >= 50:
            return "MODERATE: Notable indicators suggest possible front operation"
        elif fcds >= 35:
            return "LOW-MODERATE: Some suspicious patterns present"
        else:
            return "LOW: Minimal front company indicators"
    
    def cross_reference_module_146(self, module_146_pnss: float, fcds: float) -> Dict[str, Any]:
        """
        Cross-reference with Module 146 Proxy Networks domain.
        
        High PNSS + High FCDS = Confirmed front company operation
        
        Args:
            module_146_pnss: Proxy Network Suspicion Score from Module 146
            fcds: Front Company Deception Score from this extension
            
        Returns:
            Combined assessment
        """
        correlation = abs(module_146_pnss - fcds)
        
        if module_146_pnss >= 70 and fcds >= 70 and correlation <= 20:
            confidence = "VERY HIGH"
            assessment = "Confirmed front company with state backing"
        elif module_146_pnss >= 60 and fcds >= 60:
            confidence = "HIGH"
            assessment = "Likely front company operation"
        elif module_146_pnss >= 50 or fcds >= 50:
            confidence = "MODERATE"
            assessment = "Possible front company with some indicators"
        else:
            confidence = "LOW"
            assessment = "Insufficient correlation"
        
        return {
            'module_146_pnss': module_146_pnss,
            'module_143_ext_fcds': fcds,
            'correlation_strength': 100 - correlation,
            'confidence': confidence,
            'combined_assessment': assessment,
            'scale_note': "FBI: 2,000-3,000 in US, PLA: 8,000-10,000 globally"
        }


# Export key classes
__all__ = [
    'FrontCompanyType',
    'PerfectCompliance',
    'FirstPrincipleDenial',
    'OwnershipObfuscation',
    'NonProfitPersistence',
    'StrategicAssetProximity',
    'PerfectComplianceAnalyzer',
    'FirstPrincipleDenialAnalyzer',
    'OwnershipObfuscationAnalyzer',
    'NonProfitPersistenceAnalyzer',
    'StrategicAssetProximityAnalyzer',
    'FrontCompanyDeceptionAnalyzer',
]
