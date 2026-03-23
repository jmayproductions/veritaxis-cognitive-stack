"""
Information Warfare Denial Detection
=====================================

Detects plausible deniability patterns specific to information warfare doctrine,
particularly the "First Principle of War is never to be at war with anyone"
strategy used by state actors to operate below traditional warfare thresholds.

Research Foundation:
- Source: "The Chinese Information War" by Dennis F. Poindexter (2nd Ed.)
- Core Doctrine: "First Principle of War is never to be at war with anyone"
- Strategy: "Denial is a large part of this form of war"
- Concept: Operations below enemy's radar, never admitting hostility

Extension to Module 145 v1.0.1 (Political Gaslighting)
Version: 1.0.2
Status: OPERATIONAL - Information Warfare Denial Detection

Detection Rules:
- R85: Below-Threshold Operations (non-kinetic warfare denial)
- R86: State-Business Fusion Denial (PLA 8,000-10,000 businesses global)
- R87: Strategic Patience Patterns (multi-year operations)
- R88: "Just Business" Deflection (commercial cover for state operations)
- R89: Plausible Attribution Confusion (multiple actor obfuscation)

Integration: Cross-links with Module 146 (Information Warfare Detection)
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from enum import Enum


class WarfareThreshold(Enum):
    """Threshold levels for warfare classification."""
    KINETIC = "kinetic"  # Traditional military operations
    CYBER = "cyber"  # Digital attacks
    ECONOMIC = "economic"  # Trade/financial warfare
    POLITICAL = "political"  # Influence operations
    INFORMATION = "information"  # Narrative control
    SUBTHRESHOLD = "subthreshold"  # Below traditional war definitions


class DenialStrategy(Enum):
    """Types of information warfare denial strategies."""
    NEVER_AT_WAR = "never_at_war"  # "First Principle" - deny hostility exists
    COMMERCIAL_COVER = "commercial_cover"  # "It's just business"
    ROGUE_ACTOR = "rogue_actor"  # "Not state-sponsored"
    MUTUAL_BEHAVIOR = "mutual_behavior"  # "Everyone does this"
    DEFENSIVE_ONLY = "defensive_only"  # "Protecting our interests"
    MISUNDERSTANDING = "misunderstanding"  # "Cultural differences"


@dataclass
class BelowThresholdOperation:
    """Evidence of operations designed to stay below war thresholds."""
    operation_type: WarfareThreshold
    intensity_level: float  # 0-100 (threshold typically at 70-80)
    duration_months: int
    escalation_avoidance: bool  # Active de-escalation when approaching threshold
    plausible_alternative: str  # Non-hostile explanation provided
    state_attribution_distance: float  # 0-100 (100 = complete deniability)
    evidence_strength: float  # 0-100


@dataclass
class StateFusion:
    """State-business fusion indicators with denial patterns."""
    entity_name: str
    state_ownership_obscured: bool
    pla_military_links: bool  # PLA operates 8,000-10,000 businesses globally
    perfect_compliance_flag: bool  # "If it looks perfect, spend more time"
    commercial_narrative: str  # "Just business" messaging
    denial_consistency: float  # 0-100 (consistency of denials over time)
    research_note: str = "FBI: 2,000-3,000 Chinese front companies in US"


@dataclass
class StrategicPatience:
    """Multi-year operations indicating state-level patience."""
    dwell_time_months: int  # "Over a year" undetected = APT pattern
    infrastructure_persistence: bool
    long_term_positioning: bool  # Not immediate profit-seeking
    gradual_escalation: bool  # "Lowered price a little each day"
    state_resource_commitment: float  # 0-100 (only states sustain this)
    non_commercial_logic: float  # 0-100 (defies business rationale)


@dataclass
class JustBusinessDeflection:
    """Detection of commercial cover narratives for state operations."""
    commercial_explanation: str
    profit_motive_plausibility: float  # 0-100 (0 = implausible)
    market_logic_violation: float  # 0-100 (100 = defies economics)
    state_subsidy_evidence: float  # 0-100
    strategic_asset_targeting: bool  # Critical infrastructure focus
    denial_phrases: List[str]  # "Just business", "competitive marketplace"
    research_note: str = "State subsidies enable below-cost bidding"


@dataclass
class AttributionConfusion:
    """Deliberate attribution obfuscation patterns."""
    multiple_actor_signatures: int  # APT groups with overlapping TTPs
    false_flag_artifacts: List[str]  # Planted attribution indicators
    proxy_layer_count: int  # Front companies, cutouts, intermediaries
    technical_sophistication: float  # 0-100 (state-level capabilities)
    resource_inconsistency: float  # 0-100 (resources exceed claimed actor)
    denial_narrative_count: int  # Competing explanations promoted


class BelowThresholdAnalyzer:
    """
    R85: Below-Threshold Operations Detector
    
    Identifies operations deliberately designed to stay below traditional warfare
    thresholds while achieving strategic objectives.
    
    Research: "First Principle of War is never to be at war with anyone"
    Strategy: Operate below enemy's radar, never admit hostility
    """
    
    def analyze(self, operation: BelowThresholdOperation) -> float:
        """
        Calculate Below-Threshold Operation Score (BTOS): 0-100
        
        Args:
            operation: Evidence of sub-threshold operations
            
        Returns:
            BTOS score (0-100), higher = more likely deliberate denial strategy
        """
        # Intensity clustering just below threshold (sweet spot: 60-75)
        threshold_proximity = 0.0
        if 60 <= operation.intensity_level <= 75:
            threshold_proximity = 100.0  # Perfect positioning
        elif 50 <= operation.intensity_level <= 85:
            threshold_proximity = 70.0  # Still strategic
        else:
            threshold_proximity = 30.0  # Either too weak or crossed threshold
        
        # Duration indicates state-level commitment
        duration_score = min(100.0, (operation.duration_months / 24) * 100)
        
        # Active escalation avoidance = sophisticated control
        escalation_control = 100.0 if operation.escalation_avoidance else 20.0
        
        # Plausible alternative narrative prepared
        narrative_score = 80.0 if operation.plausible_alternative else 30.0
        
        # State attribution distance
        deniability = operation.state_attribution_distance
        
        # Evidence strength (inverse - stronger evidence reduces deniability)
        evidence_factor = (100 - operation.evidence_strength) * 0.5
        
        # Weighted average
        btos = (
            threshold_proximity * 0.25 +
            duration_score * 0.15 +
            escalation_control * 0.20 +
            narrative_score * 0.15 +
            deniability * 0.15 +
            evidence_factor * 0.10
        )
        
        return round(btos, 2)


class StateFusionDenialAnalyzer:
    """
    R86: State-Business Fusion Denial Detector
    
    Identifies patterns where state military/intelligence operations are denied
    through commercial entity cover.
    
    Research: PLA operates 8,000-10,000 businesses globally
    Research: "If it looks perfect, spend more time there" (defector testimony)
    FBI: 2,000-3,000 Chinese front companies in US alone
    """
    
    def analyze(self, fusion: StateFusion) -> float:
        """
        Calculate State-Fusion Denial Score (SFDS): 0-100
        
        Args:
            fusion: State-business fusion evidence with denial patterns
            
        Returns:
            SFDS score (0-100), higher = more likely front company with denial
        """
        # State ownership obscured = primary indicator
        ownership_score = 100.0 if fusion.state_ownership_obscured else 30.0
        
        # PLA military links (8,000-10,000 global businesses)
        pla_score = 100.0 if fusion.pla_military_links else 0.0
        
        # Perfect compliance paradox: "If perfect, spend more time"
        perfect_flag = 90.0 if fusion.perfect_compliance_flag else 40.0
        
        # "Just business" narrative consistency
        narrative_persistence = fusion.denial_consistency
        
        # Composite score
        sfds = (
            ownership_score * 0.30 +
            pla_score * 0.25 +
            perfect_flag * 0.20 +
            narrative_persistence * 0.25
        )
        
        return round(sfds, 2)


class StrategicPatienceAnalyzer:
    """
    R87: Strategic Patience Pattern Detector
    
    Identifies multi-year operations that defy commercial logic but align with
    state-level strategic objectives.
    
    Research: "Cozy Bear had been inside the network for over a year"
    Research: Currency manipulation - "lowered price a little each day"
    Pattern: Only state actors sustain non-profitable operations for years
    """
    
    def analyze(self, patience: StrategicPatience) -> float:
        """
        Calculate Strategic Patience Score (SPS): 0-100
        
        Args:
            patience: Multi-year operation indicators
            
        Returns:
            SPS score (0-100), higher = more likely state actor with denial cover
        """
        # Dwell time: "Over a year" = APT-level patience
        dwell_score = min(100.0, (patience.dwell_time_months / 18) * 100)
        
        # Infrastructure persistence (maintaining presence despite detection risk)
        persistence_score = 100.0 if patience.infrastructure_persistence else 40.0
        
        # Long-term positioning vs immediate profit
        positioning_score = 100.0 if patience.long_term_positioning else 30.0
        
        # Gradual escalation ("lowered a little each day" = state patience)
        gradual_score = 90.0 if patience.gradual_escalation else 50.0
        
        # State resource commitment level
        resource_score = patience.state_resource_commitment
        
        # Non-commercial logic (defies business rationale)
        logic_violation = patience.non_commercial_logic
        
        # Weighted composite
        sps = (
            dwell_score * 0.20 +
            persistence_score * 0.15 +
            positioning_score * 0.15 +
            gradual_score * 0.15 +
            resource_score * 0.20 +
            logic_violation * 0.15
        )
        
        return round(sps, 2)


class JustBusinessDeflectionAnalyzer:
    """
    R88: "Just Business" Deflection Detector
    
    Identifies commercial cover narratives used to deny state operations.
    
    Research: "It Is Just Business" (Chapter 8 title)
    Research: State subsidies enable below-cost bidding
    Pattern: Strategic asset targeting disguised as market competition
    """
    
    def analyze(self, deflection: JustBusinessDeflection) -> float:
        """
        Calculate Just-Business Deflection Score (JBDS): 0-100
        
        Args:
            deflection: Commercial cover narrative evidence
            
        Returns:
            JBDS score (0-100), higher = more likely state operation with commercial cover
        """
        # Profit motive implausibility (inverse - low plausibility = high score)
        profit_implausibility = 100 - deflection.profit_motive_plausibility
        
        # Market logic violation (actions that defy economics)
        market_violation = deflection.market_logic_violation
        
        # State subsidy evidence (enables irrational pricing)
        subsidy_score = deflection.state_subsidy_evidence
        
        # Strategic asset targeting (not random market behavior)
        strategic_score = 100.0 if deflection.strategic_asset_targeting else 30.0
        
        # "Just business" phrase count
        phrase_persistence = min(100.0, len(deflection.denial_phrases) * 25)
        
        # Weighted composite
        jbds = (
            profit_implausibility * 0.25 +
            market_violation * 0.20 +
            subsidy_score * 0.20 +
            strategic_score * 0.20 +
            phrase_persistence * 0.15
        )
        
        return round(jbds, 2)


class AttributionConfusionAnalyzer:
    """
    R89: Plausible Attribution Confusion Detector
    
    Identifies deliberate obfuscation of attribution through multiple conflicting
    indicators and competing narratives.
    
    Research: APT28 (Russia) and APT29 (Russia) both in DNC simultaneously
    Research: "Two agencies working on the same place at the same time"
    Pattern: Multiple actor signatures beyond coincidence threshold
    """
    
    def analyze(self, confusion: AttributionConfusion) -> float:
        """
        Calculate Attribution Confusion Score (ACS): 0-100
        
        Args:
            confusion: Attribution obfuscation evidence
            
        Returns:
            ACS score (0-100), higher = more likely deliberate confusion strategy
        """
        # Multiple actor signatures (>2 = deliberate confusion)
        actor_score = min(100.0, (confusion.multiple_actor_signatures / 3) * 100)
        
        # False flag artifacts planted
        false_flag_score = min(100.0, len(confusion.false_flag_artifacts) * 30)
        
        # Proxy layer count (each layer adds deniability)
        proxy_score = min(100.0, confusion.proxy_layer_count * 25)
        
        # Technical sophistication (state-level capabilities)
        sophistication = confusion.technical_sophistication
        
        # Resource inconsistency (resources exceed claimed actor)
        resource_mismatch = confusion.resource_inconsistency
        
        # Competing denial narratives
        narrative_count = min(100.0, confusion.denial_narrative_count * 20)
        
        # Weighted composite
        acs = (
            actor_score * 0.20 +
            false_flag_score * 0.15 +
            proxy_score * 0.15 +
            sophistication * 0.20 +
            resource_mismatch * 0.15 +
            narrative_count * 0.15
        )
        
        return round(acs, 2)


class InformationWarDenialAnalyzer:
    """
    Unified Information Warfare Denial Detection
    
    Combines all 5 detection rules (R85-R89) into comprehensive Information War
    Denial Score (IWDS).
    
    Core Doctrine: "First Principle of War is never to be at war with anyone"
    Strategy: "Denial is a large part of this form of war"
    
    Integrates with:
    - Module 145: Political Gaslighting (R55-R59)
    - Module 146: Information Warfare Detection (R60-R84)
    """
    
    def __init__(self):
        self.threshold_analyzer = BelowThresholdAnalyzer()
        self.fusion_analyzer = StateFusionDenialAnalyzer()
        self.patience_analyzer = StrategicPatienceAnalyzer()
        self.business_analyzer = JustBusinessDeflectionAnalyzer()
        self.attribution_analyzer = AttributionConfusionAnalyzer()
    
    def analyze_comprehensive(
        self,
        threshold_op: Optional[BelowThresholdOperation] = None,
        fusion: Optional[StateFusion] = None,
        patience: Optional[StrategicPatience] = None,
        deflection: Optional[JustBusinessDeflection] = None,
        confusion: Optional[AttributionConfusion] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive information warfare denial analysis.
        
        Args:
            threshold_op: Below-threshold operation evidence
            fusion: State-business fusion evidence
            patience: Strategic patience indicators
            deflection: Commercial cover narratives
            confusion: Attribution confusion evidence
            
        Returns:
            Dictionary with individual scores and composite IWDS
        """
        scores = {}
        
        # R85: Below-Threshold Operations
        if threshold_op:
            scores['R85_BTOS'] = self.threshold_analyzer.analyze(threshold_op)
        
        # R86: State-Business Fusion Denial
        if fusion:
            scores['R86_SFDS'] = self.fusion_analyzer.analyze(fusion)
        
        # R87: Strategic Patience
        if patience:
            scores['R87_SPS'] = self.patience_analyzer.analyze(patience)
        
        # R88: "Just Business" Deflection
        if deflection:
            scores['R88_JBDS'] = self.business_analyzer.analyze(deflection)
        
        # R89: Attribution Confusion
        if confusion:
            scores['R89_ACS'] = self.attribution_analyzer.analyze(confusion)
        
        # Calculate composite IWDS (Information War Denial Score)
        if scores:
            iwds = sum(scores.values()) / len(scores)
            scores['IWDS'] = round(iwds, 2)
        else:
            scores['IWDS'] = 0.0
        
        # Add interpretation
        scores['interpretation'] = self._interpret_iwds(scores.get('IWDS', 0.0))
        scores['doctrine_reference'] = "First Principle: Never to be at war with anyone"
        
        return scores
    
    def _interpret_iwds(self, iwds: float) -> str:
        """Interpret IWDS score."""
        if iwds >= 80:
            return "CRITICAL: Strong indicators of state information warfare with systematic denial strategy"
        elif iwds >= 65:
            return "HIGH: Significant information warfare denial patterns detected"
        elif iwds >= 50:
            return "MODERATE: Notable denial patterns consistent with sub-threshold operations"
        elif iwds >= 35:
            return "LOW-MODERATE: Some denial indicators present"
        else:
            return "LOW: Minimal information warfare denial patterns"
    
    def cross_reference_module_146(self, module_146_iwts: float, iwds: float) -> Dict[str, Any]:
        """
        Cross-reference with Module 146 (Information Warfare Detection).
        
        High IWTS + High IWDS = State information warfare with active denial
        
        Args:
            module_146_iwts: Information Warfare Threat Score from Module 146
            iwds: Information War Denial Score from this module
            
        Returns:
            Combined assessment with correlation analysis
        """
        # Correlation strength
        correlation = abs(module_146_iwts - iwds)
        
        # If both high and correlated, very strong indicator
        if module_146_iwts >= 70 and iwds >= 70 and correlation <= 20:
            confidence = "VERY HIGH"
            assessment = "State information warfare with coordinated denial strategy detected"
        elif module_146_iwts >= 60 and iwds >= 60:
            confidence = "HIGH"
            assessment = "Likely state information warfare with denial operations"
        elif module_146_iwts >= 50 or iwds >= 50:
            confidence = "MODERATE"
            assessment = "Possible information warfare with some denial elements"
        else:
            confidence = "LOW"
            assessment = "Minimal correlation between warfare and denial indicators"
        
        return {
            'module_146_iwts': module_146_iwts,
            'module_145_ext_iwds': iwds,
            'correlation_strength': 100 - correlation,
            'confidence': confidence,
            'combined_assessment': assessment,
            'doctrine_note': "First Principle of War is never to be at war with anyone"
        }


# Export key classes
__all__ = [
    'WarfareThreshold',
    'DenialStrategy',
    'BelowThresholdOperation',
    'StateFusion',
    'StrategicPatience',
    'JustBusinessDeflection',
    'AttributionConfusion',
    'BelowThresholdAnalyzer',
    'StateFusionDenialAnalyzer',
    'StrategicPatienceAnalyzer',
    'JustBusinessDeflectionAnalyzer',
    'AttributionConfusionAnalyzer',
    'InformationWarDenialAnalyzer',
]
