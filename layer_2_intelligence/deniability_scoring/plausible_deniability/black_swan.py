"""
Black Swan Event Detection
===========================

Detects plausible deniability in black swan events - unexpected high-impact
incidents that may have been engineered or exploited with foreknowledge.

5 Specialized Sub-Layers:
1. Early-Warning Drift: Suppression of predictive alerts
2. Market & Economic Shock: Abnormal market movements pre-event
3. Crisis Narrative Diffusion: Coordinated post-event messaging
4. Institutional Memory Rewrites: Ex-post record alterations
5. Post-Event Opportunity Index: Policy/financial advantages from crisis

BSPD Components (Black Swan Plausible Deniability Score):
- early_warning_suppression_score: 0-20
- market_anomaly_score: 0-20
- narrative_coordination_score: 0-20
- memory_rewrite_score: 0-20
- opportunity_exploitation_score: 0-20
Total BSPD: 0-100
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from enum import Enum


class EventType(Enum):
    """Black swan event types"""
    FINANCIAL_CRISIS = "financial_crisis"
    PANDEMIC = "pandemic"
    TERRORIST_ATTACK = "terrorist_attack"
    NATURAL_DISASTER = "natural_disaster"
    CYBERATTACK = "cyberattack"
    MARKET_CRASH = "market_crash"


@dataclass
class Layer1_EarlyWarningDrift:
    """
    Layer 1: Early-Warning Drift Detection
    
    Description: Detect suppression or dismissal of predictive alerts,
    intelligence warnings, or scientific forecasts before event.
    
    Indicators:
    - Intelligence reports dismissed
    - Scientific warnings ignored
    - Whistleblower suppression
    """
    
    # Warning tracking
    intelligence_warnings: List[Dict[str, Any]] = field(default_factory=list)
    scientific_forecasts: List[Dict[str, Any]] = field(default_factory=list)
    whistleblower_reports: List[str] = field(default_factory=list)
    
    # Suppression evidence
    warnings_dismissed: List[str] = field(default_factory=list)
    dismissal_timing_suspicious: bool = False
    
    # Institutional response
    no_action_taken: bool = False
    preparation_efforts_blocked: List[str] = field(default_factory=list)
    
    # Accuracy of warnings
    warnings_later_validated: int = 0
    
    def calculate_suspicion(self) -> float:
        """Calculate early-warning suppression suspicion"""
        suspicion = 0.0
        
        # Existence of warnings
        total_warnings = (len(self.intelligence_warnings) + 
                         len(self.scientific_forecasts) + 
                         len(self.whistleblower_reports))
        
        if total_warnings > 5:
            suspicion += 20
        elif total_warnings > 2:
            suspicion += 12
        
        # Warnings dismissed
        suspicion += min(len(self.warnings_dismissed) * 8, 25)
        
        # No action despite warnings
        if self.no_action_taken and total_warnings > 0:
            suspicion += 20
        
        # Preparation blocked
        suspicion += min(len(self.preparation_efforts_blocked) * 10, 25)
        
        # Warnings validated post-event
        if self.warnings_later_validated > 0:
            suspicion += min(self.warnings_later_validated * 8, 20)
        
        return min(100.0, suspicion)


@dataclass
class Layer2_MarketEconomicShock:
    """
    Layer 2: Market & Economic Shock Analysis
    
    Description: Detect abnormal market movements, hedging patterns,
    or capital repositioning before event that suggest foreknowledge.
    
    Indicators:
    - Unusual options activity
    - Large short positions
    - Capital flight pre-event
    """
    
    # Market anomalies
    event_date: Optional[datetime] = None
    unusual_trading_days_before: int = 0
    options_volume_spike_percent: float = 0.0
    
    # Hedging patterns
    large_short_positions: List[Dict[str, Any]] = field(default_factory=list)
    put_call_ratio_anomaly: bool = False
    
    # Capital movements
    capital_repositioning: List[Dict[str, Any]] = field(default_factory=list)
    offshore_transfers_pre_event: List[str] = field(default_factory=list)
    
    # Beneficiaries
    entities_profiting: List[str] = field(default_factory=list)
    insider_connections: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate market anomaly suspicion"""
        suspicion = 0.0
        
        # Unusual trading timing (<30 days before)
        if self.unusual_trading_days_before > 0:
            if self.unusual_trading_days_before < 7:
                suspicion += 25
            elif self.unusual_trading_days_before < 14:
                suspicion += 18
            elif self.unusual_trading_days_before < 30:
                suspicion += 12
        
        # Options volume spike
        if self.options_volume_spike_percent > 500:
            suspicion += 20
        elif self.options_volume_spike_percent > 200:
            suspicion += 12
        
        # Large short positions
        suspicion += min(len(self.large_short_positions) * 8, 20)
        
        # Put/call ratio anomaly
        if self.put_call_ratio_anomaly:
            suspicion += 15
        
        # Capital repositioning
        suspicion += min(len(self.capital_repositioning) * 7, 20)
        suspicion += min(len(self.offshore_transfers_pre_event) * 6, 15)
        
        # Entities profiting (suspicious if >5)
        if len(self.entities_profiting) > 5:
            suspicion += 20
        
        # Insider connections
        suspicion += min(len(self.insider_connections) * 10, 25)
        
        return min(100.0, suspicion)


@dataclass
class Layer3_CrisisNarrativeDiffusion:
    """
    Layer 3: Crisis Narrative Diffusion Analysis
    
    Description: Detect coordinated post-event narrative amplification
    that suggests pre-planned messaging strategy.
    
    Indicators:
    - Coordinated media messaging
    - Pre-prepared talking points
    - Synchronized expert commentary
    """
    
    # Narrative coordination
    event_date: Optional[datetime] = None
    coordinated_messaging_sources: List[str] = field(default_factory=list)
    identical_framing_count: int = 0
    
    # Preparation evidence
    pre_prepared_materials: List[str] = field(default_factory=list)
    talking_points_uniformity: bool = False
    
    # Expert coordination
    synchronized_expert_commentary: List[str] = field(default_factory=list)
    experts_with_prior_connections: List[str] = field(default_factory=list)
    
    # Timing
    narrative_launch_hours_after_event: int = 0
    
    def calculate_suspicion(self) -> float:
        """Calculate narrative coordination suspicion"""
        suspicion = 0.0
        
        # Coordinated messaging
        if len(self.coordinated_messaging_sources) > 10:
            suspicion += 25
        elif len(self.coordinated_messaging_sources) > 5:
            suspicion += 15
        
        # Identical framing
        if self.identical_framing_count > 8:
            suspicion += 20
        elif self.identical_framing_count > 4:
            suspicion += 12
        
        # Pre-prepared materials (smoking gun)
        suspicion += min(len(self.pre_prepared_materials) * 15, 30)
        
        # Talking points uniformity
        if self.talking_points_uniformity:
            suspicion += 18
        
        # Synchronized expert commentary
        suspicion += min(len(self.synchronized_expert_commentary) * 6, 20)
        
        # Experts with connections
        suspicion += min(len(self.experts_with_prior_connections) * 8, 20)
        
        # Rapid narrative launch (<6 hours)
        if self.narrative_launch_hours_after_event < 6:
            suspicion += 15
        
        return min(100.0, suspicion)


@dataclass
class Layer4_InstitutionalMemoryRewrites:
    """
    Layer 4: Institutional Memory Rewrites Detection
    
    Description: Detect ex-post alterations to records, reports, or
    historical documentation to sanitize foreknowledge or negligence.
    
    Indicators:
    - Document version changes
    - Retroactive classification
    - Record deletions post-event
    """
    
    # Document alterations
    altered_documents: List[Dict[str, Any]] = field(default_factory=list)
    version_discrepancies: List[str] = field(default_factory=list)
    
    # Classification changes
    retroactive_classification: bool = False
    classification_timing_post_event_days: int = 0
    
    # Deletions
    records_deleted: List[str] = field(default_factory=list)
    deletion_timing_suspicious: bool = False
    
    # Metadata manipulation
    metadata_alterations: List[str] = field(default_factory=list)
    timestamp_inconsistencies: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """Calculate memory rewrite suspicion"""
        suspicion = 0.0
        
        # Document alterations
        suspicion += min(len(self.altered_documents) * 10, 25)
        suspicion += min(len(self.version_discrepancies) * 8, 20)
        
        # Retroactive classification
        if self.retroactive_classification:
            suspicion += 20
            if self.classification_timing_post_event_days < 30:
                suspicion += 10  # Bonus for rapid classification
        
        # Record deletions
        suspicion += min(len(self.records_deleted) * 12, 30)
        if self.deletion_timing_suspicious:
            suspicion += 15
        
        # Metadata manipulation
        suspicion += min(len(self.metadata_alterations) * 7, 20)
        suspicion += min(len(self.timestamp_inconsistencies) * 6, 15)
        
        return min(100.0, suspicion)


@dataclass
class Layer5_PostEventOpportunityIndex:
    """
    Layer 5: Post-Event Opportunity Index
    
    Description: Cui bono analysis - track policy changes, budget increases,
    and institutional advantages gained from crisis.
    
    Indicators:
    - Emergency powers granted
    - Budget reallocations
    - New surveillance authorities
    """
    
    # Policy changes
    emergency_powers_granted: List[str] = field(default_factory=list)
    policy_changes: List[Dict[str, Any]] = field(default_factory=list)
    
    # Budget impacts
    budget_increases: List[Dict[str, Any]] = field(default_factory=list)
    emergency_funding: List[str] = field(default_factory=list)
    
    # Institutional advantages
    new_authorities_granted: List[str] = field(default_factory=list)
    surveillance_expansion: bool = False
    civil_liberties_restrictions: List[str] = field(default_factory=list)
    
    # Beneficiaries
    primary_beneficiaries: List[str] = field(default_factory=list)
    
    # Timing
    days_to_first_major_change: int = 0
    
    def calculate_suspicion(self) -> float:
        """Calculate opportunity exploitation suspicion"""
        suspicion = 0.0
        
        # Emergency powers
        suspicion += min(len(self.emergency_powers_granted) * 8, 20)
        
        # Policy changes
        suspicion += min(len(self.policy_changes) * 6, 18)
        
        # Budget increases
        suspicion += min(len(self.budget_increases) * 7, 20)
        suspicion += min(len(self.emergency_funding) * 6, 15)
        
        # New authorities
        suspicion += min(len(self.new_authorities_granted) * 8, 20)
        
        # Surveillance expansion
        if self.surveillance_expansion:
            suspicion += 15
        
        # Civil liberties restrictions
        suspicion += min(len(self.civil_liberties_restrictions) * 7, 18)
        
        # Rapid changes (<30 days)
        if self.days_to_first_major_change > 0:
            if self.days_to_first_major_change < 14:
                suspicion += 20
            elif self.days_to_first_major_change < 30:
                suspicion += 12
        
        return min(100.0, suspicion)


@dataclass
class R25_WarningSuppression:
    """
    R25: Warning Suppression Detection
    
    Logic: IF >2 validated warnings dismissed AND no preparation action
    THEN increase 'early_warning_suppression_score'
    """
    
    rule_id: str = "R25"
    triggered: bool = False
    
    # Warning analysis
    validated_warnings: int = 0
    dismissed_warnings: int = 0
    no_action_taken: bool = False
    
    def evaluate(self) -> float:
        """Evaluate warning suppression (0-20)"""
        score = 0.0
        
        if self.validated_warnings > 2 and self.dismissed_warnings > 0:
            score += min(self.dismissed_warnings * 6, 15)
            self.triggered = True
        
        if self.no_action_taken and self.validated_warnings > 0:
            score += 10
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R26_MarketForeknowledge:
    """
    R26: Market Foreknowledge Detection
    
    Logic: IF unusual trading <14 days before event AND entities profit >$1M
    THEN increase 'market_anomaly_score'
    """
    
    rule_id: str = "R26"
    triggered: bool = False
    
    # Trading analysis
    unusual_trading_days_before: int = 0
    total_profit_amount: float = 0.0
    insider_connections: int = 0
    
    def evaluate(self) -> float:
        """Evaluate market foreknowledge (0-20)"""
        score = 0.0
        
        if self.unusual_trading_days_before > 0 and self.unusual_trading_days_before < 14:
            score += 12
            self.triggered = True
        
        if self.total_profit_amount > 1000000:  # >$1M
            score += 10
            self.triggered = True
        
        if self.insider_connections > 0:
            score += min(self.insider_connections * 4, 8)
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R27_NarrativePreparation:
    """
    R27: Narrative Preparation Detection
    
    Logic: IF pre-prepared materials OR narrative launch <6 hours post-event
    THEN increase 'narrative_coordination_score'
    """
    
    rule_id: str = "R27"
    triggered: bool = False
    
    # Preparation evidence
    pre_prepared_materials_count: int = 0
    narrative_launch_hours: int = 0
    
    def evaluate(self) -> float:
        """Evaluate narrative preparation (0-20)"""
        score = 0.0
        
        if self.pre_prepared_materials_count > 0:
            score += min(self.pre_prepared_materials_count * 10, 15)
            self.triggered = True
        
        if self.narrative_launch_hours < 6:
            score += 12
            self.triggered = True
        
        return min(score, 20.0)


@dataclass
class R28_RecordSanitization:
    """
    R28: Record Sanitization Detection
    
    Logic: IF document alterations OR record deletions within 60 days post-event
    THEN increase 'memory_rewrite_score'
    """
    
    rule_id: str = "R28"
    triggered: bool = False
    
    # Sanitization tracking
    alterations_count: int = 0
    deletions_count: int = 0
    timing_days_post_event: int = 0
    
    def evaluate(self) -> float:
        """Evaluate record sanitization (0-20)"""
        score = 0.0
        
        if self.alterations_count > 0:
            score += min(self.alterations_count * 7, 12)
            self.triggered = True
        
        if self.deletions_count > 0:
            score += min(self.deletions_count * 8, 15)
            self.triggered = True
        
        # Bonus if within 60 days
        if self.timing_days_post_event > 0 and self.timing_days_post_event < 60:
            if score > 0:
                score += 5
        
        return min(score, 20.0)


@dataclass
class R29_CrisisExploitation:
    """
    R29: Crisis Exploitation Detection
    
    Logic: IF emergency powers granted OR budget increases within 30 days
    THEN increase 'opportunity_exploitation_score'
    """
    
    rule_id: str = "R29"
    triggered: bool = False
    
    # Exploitation tracking
    emergency_powers_count: int = 0
    budget_increases_count: int = 0
    days_to_first_change: int = 0
    
    def evaluate(self) -> float:
        """Evaluate crisis exploitation (0-20)"""
        score = 0.0
        
        if self.emergency_powers_count > 0:
            score += min(self.emergency_powers_count * 6, 12)
            self.triggered = True
        
        if self.budget_increases_count > 0:
            score += min(self.budget_increases_count * 5, 10)
            self.triggered = True
        
        # Rapid exploitation (<30 days)
        if self.days_to_first_change > 0 and self.days_to_first_change < 30:
            score += 8
            self.triggered = True
        
        return min(score, 20.0)


class BSPD_Calculator:
    """
    Black Swan Plausible Deniability Score Calculator
    
    Aggregates R25-R29 rule outputs into composite BSPD (0-100)
    """
    
    def __init__(self):
        self.rules: Dict[str, Any] = {}
    
    def add_rule(self, rule):
        """Register detection rule"""
        self.rules[rule.rule_id] = rule
    
    def calculate_bspd(self) -> Dict[str, Any]:
        """Calculate BSPD from registered rules"""
        # Evaluate all rules
        r25_score = self.rules.get("R25").evaluate() if "R25" in self.rules else 0.0
        r26_score = self.rules.get("R26").evaluate() if "R26" in self.rules else 0.0
        r27_score = self.rules.get("R27").evaluate() if "R27" in self.rules else 0.0
        r28_score = self.rules.get("R28").evaluate() if "R28" in self.rules else 0.0
        r29_score = self.rules.get("R29").evaluate() if "R29" in self.rules else 0.0
        
        # Map to BSPD components
        early_warning_suppression = r25_score  # 0-20
        market_anomaly = r26_score  # 0-20
        narrative_coordination = r27_score  # 0-20
        memory_rewrite = r28_score  # 0-20
        opportunity_exploitation = r29_score  # 0-20
        
        # Total BSPD
        bspd_total = (
            early_warning_suppression + 
            market_anomaly + 
            narrative_coordination + 
            memory_rewrite + 
            opportunity_exploitation
        )
        
        # Categorize
        if bspd_total >= 80:
            category = "critical"
        elif bspd_total >= 60:
            category = "high"
        elif bspd_total >= 30:
            category = "moderate"
        else:
            category = "low"
        
        return {
            "bspd_total": round(bspd_total, 2),
            "category": category,
            "components": {
                "early_warning_suppression": round(early_warning_suppression, 2),
                "market_anomaly": round(market_anomaly, 2),
                "narrative_coordination": round(narrative_coordination, 2),
                "memory_rewrite": round(memory_rewrite, 2),
                "opportunity_exploitation": round(opportunity_exploitation, 2)
            },
            "rules_triggered": [
                rule.rule_id 
                for rule in self.rules.values() 
                if rule.triggered
            ]
        }


class BlackSwanPD:
    """
    Comprehensive Black Swan Event Analyzer
    
    Integrates all 5 layers with BSPD calculation
    """
    
    def __init__(self):
        self.layers: Dict[str, Any] = {}
        self.calculator = BSPD_Calculator()
    
    def analyze_layer_1(self, layer: Layer1_EarlyWarningDrift) -> float:
        """Analyze Layer 1: Early-Warning Drift"""
        self.layers["layer_1_early_warning"] = layer
        return layer.calculate_suspicion()
    
    def analyze_layer_2(self, layer: Layer2_MarketEconomicShock) -> float:
        """Analyze Layer 2: Market & Economic Shock"""
        self.layers["layer_2_market_shock"] = layer
        return layer.calculate_suspicion()
    
    def analyze_layer_3(self, layer: Layer3_CrisisNarrativeDiffusion) -> float:
        """Analyze Layer 3: Crisis Narrative Diffusion"""
        self.layers["layer_3_narrative"] = layer
        return layer.calculate_suspicion()
    
    def analyze_layer_4(self, layer: Layer4_InstitutionalMemoryRewrites) -> float:
        """Analyze Layer 4: Institutional Memory Rewrites"""
        self.layers["layer_4_memory_rewrite"] = layer
        return layer.calculate_suspicion()
    
    def analyze_layer_5(self, layer: Layer5_PostEventOpportunityIndex) -> float:
        """Analyze Layer 5: Post-Event Opportunity Index"""
        self.layers["layer_5_opportunity"] = layer
        return layer.calculate_suspicion()
    
    def calculate_comprehensive_bspd(self) -> Dict[str, Any]:
        """Calculate complete BSPD with all layers and rules"""
        bspd_result = self.calculator.calculate_bspd()
        
        # Add layer suspicions
        layer_suspicions = {
            layer_name: layer.calculate_suspicion()
            for layer_name, layer in self.layers.items()
        }
        
        bspd_result["black_swan_layers"] = layer_suspicions
        bspd_result["highest_suspicion_layer"] = max(
            layer_suspicions.items(), 
            key=lambda x: x[1]
        )[0] if layer_suspicions else None
        
        return bspd_result
