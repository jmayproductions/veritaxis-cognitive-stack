"""
Module 146: Economic Coercion Domain (R65-R69)
===============================================

Source: "The Chinese Information War" - Chapters on Economic Warfare and Trade Manipulation

Detection of state-sponsored economic coercion including:
- Systematic intellectual property theft
- Forced technology transfer requirements
- Bid rigging and contract manipulation
- Currency manipulation for trade advantage
- Strategic acquisitions targeting critical infrastructure

Key Findings from Research:
- Trade deficit: $342.6 billion (U.S.-China)
- "The Chinese steal our technology, rack up sales back to us, counterfeit our goods"
- "They leverage those things to manipulate our business and politics"
- Product certification espionage: "knockoffs show up before formal production"
- Currency manipulation: "They lowered the price of their currency, a little each day"
- Forced partnerships: GE $2 billion program "to help the Chinese learn"
- Counterfeit goods: "$1 billion a year lost to counterfeit goods made in China"

Detection Rules: R65-R69
------------------------
R65: Systematic IP Theft - Identify trade secret exfiltration patterns
R66: Forced Tech Transfer - Detect coerced joint venture requirements
R67: Bid Rigging - Analyze competitor intelligence for contracts
R68: Currency Manipulation - Track exchange rate manipulation for advantage
R69: Strategic Acquisitions - Identify critical infrastructure targeting

Economic Coercion Severity Score (ECSS): 0-100
"""

from typing import Dict, List, Optional, Set, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum


class IPTheftType(Enum):
    """Types of intellectual property theft."""
    TRADE_SECRETS = "trade_secrets"
    PATENTS = "patents"
    SOURCE_CODE = "source_code"
    PRODUCT_DESIGNS = "product_designs"
    MANUFACTURING_PROCESSES = "manufacturing_processes"
    CUSTOMER_DATA = "customer_data"
    R_AND_D = "research_and_development"


class CoercionTactic(Enum):
    """Economic coercion tactics."""
    JOINT_VENTURE_REQUIREMENT = "joint_venture_requirement"
    TECHNOLOGY_LICENSING_MANDATE = "technology_licensing_mandate"
    LOCAL_PARTNERSHIP_REQUIREMENT = "local_partnership_requirement"
    MARKET_ACCESS_RESTRICTION = "market_access_restriction"
    REGULATORY_BARRIER = "regulatory_barrier"
    CERTIFICATION_REQUIREMENT = "certification_requirement"  # Research: espionage vector


class InfrastructureSector(Enum):
    """Critical infrastructure sectors."""
    ENERGY = "energy"
    TELECOMMUNICATIONS = "telecommunications"
    TRANSPORTATION = "transportation"
    FINANCIAL = "financial"
    HEALTHCARE = "healthcare"
    DEFENSE = "defense"
    AGRICULTURE = "agriculture"
    TECHNOLOGY = "technology"


@dataclass
class IPTheftIndicator:
    """Indicators of systematic IP theft."""
    target_company: str
    ip_type: IPTheftType
    theft_date: datetime
    
    # Exfiltration patterns
    data_volume_exfiltrated: float  # GB
    exfiltration_method: str  # cyber, insider, certification_process
    destination_indicators: List[str]  # State-linked entities
    
    # Pattern characteristics
    systematic_targeting: bool  # Repeated targeting of same technology
    competitive_advantage_timing: bool  # Knockoff appears before production
    state_benefit: float  # 0.0-1.0 (how much state actor benefits)
    
    # Research finding: "Product certifications give access to proprietary code"
    certification_abuse: bool
    regulatory_access_exploitation: bool
    
    # Attribution
    beneficiary_entities: List[str]  # Companies that benefit
    time_to_market_anomaly: int  # Days (negative = appeared before original)


@dataclass
class ForcedTransfer:
    """Forced technology transfer requirements."""
    foreign_company: str
    host_country: str
    technology_category: str
    
    # Coercion tactics
    coercion_type: CoercionTactic
    market_access_leverage: float  # 0.0-1.0 (how much market access is leveraged)
    alternative_availability: float  # 0.0-1.0 (0.0 = no alternatives)
    
    # Transfer details
    technology_value: float  # USD
    forced_partnership_terms: Dict[str, str]
    intellectual_property_transferred: List[str]
    
    # Research: "GE $2 billion program to help the Chinese learn"
    training_requirements: List[str]
    knowledge_transfer_mandate: bool
    
    # Timing
    requirement_date: datetime
    transfer_completion_date: Optional[datetime]


@dataclass
class BidRigging:
    """Bid rigging and contract manipulation."""
    contract_name: str
    contract_value: float  # USD
    bidding_date: datetime
    
    # Competitor intelligence
    competitor_bid_access: bool  # Obtained competitor bids before decision
    pricing_undercut_pattern: float  # Percentage below competitors
    technical_specs_mirror: bool  # Technical proposal mirrors competitor
    
    # State support
    state_subsidization: float  # USD (hidden subsidies)
    below_cost_bidding: bool
    loss_tolerance: bool  # Willing to take loss for strategic gain
    
    # Intelligence indicators
    cyber_intrusion_correlation: bool  # Cyber attack on competitors before bid
    insider_recruitment: bool
    timing_anomalies: List[str]


@dataclass
class CurrencyManipulation:
    """Currency manipulation for trade advantage."""
    currency_pair: str  # e.g., "USD/CNY"
    manipulation_date: datetime
    
    # Manipulation indicators
    exchange_rate_change: float  # Percentage
    intervention_volume: float  # USD (central bank purchases)
    deviation_from_fundamentals: float  # Percentage from economic fundamentals
    
    # Research: "They lowered the price of their currency, a little each day"
    gradual_devaluation: bool
    coordinated_timing: bool  # Timed with political events
    
    # Impact
    trade_balance_impact: float  # USD (estimated impact on trade deficit)
    competitive_advantage_gained: float  # Percentage
    
    # Pattern
    frequency: int  # Number of interventions in period
    political_correlation: List[str]  # Political events that triggered intervention


@dataclass
class StrategicAcquisition:
    """Strategic acquisition of critical infrastructure."""
    target_company: str
    acquiring_entity: str
    acquisition_date: datetime
    acquisition_value: float  # USD
    
    # Strategic characteristics
    infrastructure_sector: InfrastructureSector
    critical_to_national_security: bool
    monopoly_or_dominance: bool
    
    # State linkage
    state_ownership_level: float  # 0.0-1.0
    state_financing: float  # USD
    political_backing: bool
    
    # Concerns
    data_access: List[str]  # Types of data accessible
    supply_chain_control: bool
    technology_access: List[str]
    dual_use_capabilities: List[str]
    
    # Defensive response
    national_security_review: bool
    foreign_investment_screening: bool
    acquisition_blocked: bool


class IPTheftAnalyzer:
    """
    R65: Systematic IP Theft Detection
    
    Identifies trade secret exfiltration patterns.
    Research: "The Chinese steal our technology... counterfeit our goods"
    
    Scoring: 0-20 points
    - <5: Isolated incident, not systematic
    - 5-10: Pattern of IP targeting
    - 10-15: Systematic theft campaign
    - 15-20: State-sponsored IP exfiltration
    """
    
    def __init__(self):
        # High-value technologies (research priorities)
        self.strategic_technologies = {
            "semiconductor_manufacturing": 0.95,
            "AI_machine_learning": 0.90,
            "5G_telecommunications": 0.90,
            "aerospace": 0.85,
            "biotechnology": 0.85,
            "quantum_computing": 0.95,
            "advanced_materials": 0.80,
            "medical_imaging": 0.75  # Research: GE Healthcare to China
        }
    
    def analyze_ip_theft(
        self,
        theft_indicators: List[IPTheftIndicator],
        time_window_days: int = 365
    ) -> Dict:
        """
        Analyze IP theft patterns for systematic targeting.
        
        Args:
            theft_indicators: List of IP theft incidents
            time_window_days: Analysis time window
        
        Returns:
            Dictionary with IP theft score and evidence
        """
        if not theft_indicators:
            return {
                "R65_ip_theft_score": 0.0,
                "evidence": [],
                "classification": "NO_DATA"
            }
        
        ip_score = 0.0
        evidence = []
        
        # R65.1: Systematic targeting (repeated targeting of same tech)
        systematic_targeting_count = sum(1 for ind in theft_indicators if ind.systematic_targeting)
        if systematic_targeting_count >= 3:
            points = min(6.0, systematic_targeting_count * 1.5)
            ip_score += points
            evidence.append({
                "indicator": "systematic_targeting",
                "count": systematic_targeting_count,
                "points": points,
                "note": "Repeated targeting of same technology categories"
            })
        
        # R65.2: Certification abuse (research: "Product certifications give access to proprietary code")
        certification_abuse_count = sum(1 for ind in theft_indicators if ind.certification_abuse)
        if certification_abuse_count >= 2:
            points = 5.0
            ip_score += points
            evidence.append({
                "indicator": "certification_process_exploitation",
                "count": certification_abuse_count,
                "points": points,
                "note": "Product certification used for espionage (research finding)"
            })
        
        # R65.3: Competitive advantage timing (knockoffs before production)
        time_anomalies = [
            ind for ind in theft_indicators
            if ind.time_to_market_anomaly < 0  # Negative = appeared before original
        ]
        if time_anomalies:
            points = min(5.0, len(time_anomalies) * 2.0)
            ip_score += points
            evidence.append({
                "indicator": "time_to_market_anomaly",
                "count": len(time_anomalies),
                "points": points,
                "note": "Knockoffs appeared before original products (research: 'before formal production')"
            })
        
        # R65.4: State benefit level
        avg_state_benefit = sum(ind.state_benefit for ind in theft_indicators) / len(theft_indicators)
        if avg_state_benefit >= 0.7:
            points = 3.0
            ip_score += points
            evidence.append({
                "indicator": "high_state_benefit",
                "avg_benefit": avg_state_benefit,
                "points": points,
                "note": "Stolen IP directly benefits state-linked entities"
            })
        
        # R65.5: Volume and frequency
        total_volume = sum(ind.data_volume_exfiltrated for ind in theft_indicators)
        if total_volume >= 100:  # 100+ GB exfiltrated
            points = 1.0
            ip_score += points
            evidence.append({
                "indicator": "high_volume_exfiltration",
                "total_gb": total_volume,
                "points": points
            })
        
        # Cap at 20 points
        ip_score = min(20.0, ip_score)
        
        return {
            "R65_ip_theft_score": round(ip_score, 2),
            "evidence_count": len(evidence),
            "evidence": evidence,
            "systematic_pattern": systematic_targeting_count >= 3,
            "incidents_analyzed": len(theft_indicators),
            "classification": self._classify_ip_theft(ip_score),
            "affected_technologies": self._identify_targeted_technologies(theft_indicators)
        }
    
    def _identify_targeted_technologies(self, indicators: List[IPTheftIndicator]) -> List[str]:
        """Identify most targeted technology categories."""
        tech_counts = {}
        for ind in indicators:
            # Extract technology category from indicator
            tech = ind.ip_type.value
            tech_counts[tech] = tech_counts.get(tech, 0) + 1
        
        # Return top 5
        sorted_techs = sorted(tech_counts.items(), key=lambda x: x[1], reverse=True)
        return [tech for tech, _ in sorted_techs[:5]]
    
    def _classify_ip_theft(self, score: float) -> str:
        """Classify IP theft severity."""
        if score < 5:
            return "ISOLATED_INCIDENT"
        elif score < 10:
            return "PATTERN_OF_TARGETING"
        elif score < 15:
            return "SYSTEMATIC_CAMPAIGN"
        else:
            return "STATE_SPONSORED_EXFILTRATION"


class ForcedTransferAnalyzer:
    """
    R66: Forced Technology Transfer Detection
    
    Detects coerced joint venture and technology sharing requirements.
    Research: GE $2B program "to help the Chinese learn the medical imaging business"
    
    Scoring: 0-20 points
    - <5: Voluntary technology sharing
    - 5-10: Some market access leverage
    - 10-15: Clear coercion tactics
    - 15-20: Systematic forced transfer policy
    """
    
    def analyze_forced_transfer(
        self,
        transfers: List[ForcedTransfer]
    ) -> Dict:
        """
        Analyze forced technology transfer patterns.
        
        Args:
            transfers: List of forced transfer incidents
        
        Returns:
            Dictionary with forced transfer score
        """
        if not transfers:
            return {
                "R66_forced_transfer_score": 0.0,
                "evidence": [],
                "classification": "NO_DATA"
            }
        
        transfer_score = 0.0
        evidence = []
        
        # R66.1: Joint venture requirements (most common tactic)
        jv_requirements = [
            t for t in transfers
            if t.coercion_type == CoercionTactic.JOINT_VENTURE_REQUIREMENT
        ]
        if jv_requirements:
            points = min(6.0, len(jv_requirements) * 1.5)
            transfer_score += points
            evidence.append({
                "indicator": "joint_venture_mandates",
                "count": len(jv_requirements),
                "points": points,
                "note": "Market access requires forced partnerships"
            })
        
        # R66.2: Market access leverage (how much leverage is used)
        avg_market_leverage = sum(t.market_access_leverage for t in transfers) / len(transfers)
        if avg_market_leverage >= 0.7:
            points = 5.0
            transfer_score += points
            evidence.append({
                "indicator": "high_market_leverage",
                "avg_leverage": avg_market_leverage,
                "points": points,
                "note": "High leverage on market access to force transfers"
            })
        
        # R66.3: Lack of alternatives (companies have no choice)
        low_alternatives = [
            t for t in transfers
            if t.alternative_availability <= 0.3
        ]
        if low_alternatives:
            points = 4.0
            transfer_score += points
            evidence.append({
                "indicator": "no_alternatives",
                "count": len(low_alternatives),
                "points": points,
                "note": "Companies forced to accept terms (no alternatives)"
            })
        
        # R66.4: Knowledge transfer mandates (research: "help them learn")
        knowledge_transfers = [
            t for t in transfers
            if t.knowledge_transfer_mandate
        ]
        if knowledge_transfers:
            points = 3.0
            transfer_score += points
            evidence.append({
                "indicator": "knowledge_transfer_mandates",
                "count": len(knowledge_transfers),
                "points": points,
                "note": "Training and knowledge transfer requirements (GE pattern)"
            })
        
        # R66.5: Total technology value transferred
        total_value = sum(t.technology_value for t in transfers)
        if total_value >= 1_000_000_000:  # $1B+
            points = 2.0
            transfer_score += points
            evidence.append({
                "indicator": "high_value_transfers",
                "total_value_usd": total_value,
                "points": points
            })
        
        # Cap at 20 points
        transfer_score = min(20.0, transfer_score)
        
        return {
            "R66_forced_transfer_score": round(transfer_score, 2),
            "evidence_count": len(evidence),
            "evidence": evidence,
            "transfers_analyzed": len(transfers),
            "total_value_transferred": total_value,
            "classification": self._classify_forced_transfer(transfer_score)
        }
    
    def _classify_forced_transfer(self, score: float) -> str:
        """Classify forced transfer severity."""
        if score < 5:
            return "VOLUNTARY_SHARING"
        elif score < 10:
            return "MARKET_LEVERAGE"
        elif score < 15:
            return "CLEAR_COERCION"
        else:
            return "SYSTEMATIC_POLICY"


class BidRiggingAnalyzer:
    """
    R67: Bid Rigging Detection
    
    Analyzes competitor intelligence use for contract manipulation.
    Detects state-subsidized bidding and cyber-enabled bid rigging.
    
    Scoring: 0-20 points
    - <5: Normal competitive bidding
    - 5-10: Suspicious bidding patterns
    - 10-15: Likely bid rigging
    - 15-20: State-sponsored contract manipulation
    """
    
    def analyze_bid_rigging(
        self,
        bids: List[BidRigging]
    ) -> Dict:
        """
        Analyze bid rigging patterns.
        
        Args:
            bids: List of suspicious bidding incidents
        
        Returns:
            Dictionary with bid rigging score
        """
        if not bids:
            return {
                "R67_bid_rigging_score": 0.0,
                "evidence": [],
                "classification": "NO_DATA"
            }
        
        rigging_score = 0.0
        evidence = []
        
        # R67.1: Competitor bid access (obtained bids before decision)
        bid_access_count = sum(1 for b in bids if b.competitor_bid_access)
        if bid_access_count >= 2:
            points = 6.0
            rigging_score += points
            evidence.append({
                "indicator": "competitor_bid_access",
                "count": bid_access_count,
                "points": points,
                "note": "Obtained competitor bids before contract decision"
            })
        
        # R67.2: Cyber intrusion correlation (hacked competitors before bid)
        cyber_correlation_count = sum(1 for b in bids if b.cyber_intrusion_correlation)
        if cyber_correlation_count >= 1:
            points = 5.0
            rigging_score += points
            evidence.append({
                "indicator": "cyber_intrusion_correlation",
                "count": cyber_correlation_count,
                "points": points,
                "note": "Cyber attacks on competitors before bidding"
            })
        
        # R67.3: Below-cost bidding with state subsidies
        subsidized_bids = [b for b in bids if b.below_cost_bidding and b.state_subsidization > 0]
        if subsidized_bids:
            points = 4.0
            rigging_score += points
            total_subsidy = sum(b.state_subsidization for b in subsidized_bids)
            evidence.append({
                "indicator": "state_subsidized_bidding",
                "count": len(subsidized_bids),
                "total_subsidy_usd": total_subsidy,
                "points": points,
                "note": "Below-cost bidding with hidden state subsidies"
            })
        
        # R67.4: Technical specification mirroring (exact match to competitor)
        spec_mirror_count = sum(1 for b in bids if b.technical_specs_mirror)
        if spec_mirror_count >= 2:
            points = 3.0
            rigging_score += points
            evidence.append({
                "indicator": "technical_spec_mirroring",
                "count": spec_mirror_count,
                "points": points,
                "note": "Technical proposals mirror competitor submissions"
            })
        
        # R67.5: Pricing undercut pattern (consistently just below competitors)
        avg_undercut = sum(b.pricing_undercut_pattern for b in bids) / len(bids)
        if avg_undercut >= 5.0:  # 5%+ below competitors consistently
            points = 2.0
            rigging_score += points
            evidence.append({
                "indicator": "consistent_undercutting",
                "avg_undercut_pct": avg_undercut,
                "points": points,
                "note": "Consistently undercuts competitors by precise margins"
            })
        
        # Cap at 20 points
        rigging_score = min(20.0, rigging_score)
        
        return {
            "R67_bid_rigging_score": round(rigging_score, 2),
            "evidence_count": len(evidence),
            "evidence": evidence,
            "bids_analyzed": len(bids),
            "classification": self._classify_bid_rigging(rigging_score)
        }
    
    def _classify_bid_rigging(self, score: float) -> str:
        """Classify bid rigging severity."""
        if score < 5:
            return "NORMAL_COMPETITION"
        elif score < 10:
            return "SUSPICIOUS_PATTERNS"
        elif score < 15:
            return "LIKELY_BID_RIGGING"
        else:
            return "STATE_SPONSORED_MANIPULATION"


class CurrencyManipulationAnalyzer:
    """
    R68: Currency Manipulation Detection
    
    Tracks exchange rate manipulation for trade advantage.
    Research: "They lowered the price of their currency, a little each day"
    
    Scoring: 0-20 points
    - <5: Normal market fluctuations
    - 5-10: Possible intervention
    - 10-15: Clear manipulation pattern
    - 15-20: Systematic currency warfare
    """
    
    def analyze_currency_manipulation(
        self,
        manipulations: List[CurrencyManipulation],
        baseline_volatility: float = 0.5  # Normal daily volatility %
    ) -> Dict:
        """
        Analyze currency manipulation patterns.
        
        Args:
            manipulations: List of suspected manipulation events
            baseline_volatility: Normal market volatility (%)
        
        Returns:
            Dictionary with currency manipulation score
        """
        if not manipulations:
            return {
                "R68_currency_manipulation_score": 0.0,
                "evidence": [],
                "classification": "NO_DATA"
            }
        
        manipulation_score = 0.0
        evidence = []
        
        # R68.1: Gradual devaluation pattern (research: "a little each day")
        gradual_devaluation_count = sum(1 for m in manipulations if m.gradual_devaluation)
        if gradual_devaluation_count >= 3:
            points = 6.0
            manipulation_score += points
            evidence.append({
                "indicator": "gradual_devaluation_pattern",
                "count": gradual_devaluation_count,
                "points": points,
                "note": "Systematic gradual devaluation (research: 'a little each day')"
            })
        
        # R68.2: Deviation from economic fundamentals
        avg_deviation = sum(m.deviation_from_fundamentals for m in manipulations) / len(manipulations)
        if avg_deviation >= 5.0:  # 5%+ deviation from fundamentals
            points = 5.0
            manipulation_score += points
            evidence.append({
                "indicator": "fundamental_deviation",
                "avg_deviation_pct": avg_deviation,
                "points": points,
                "note": "Exchange rate deviates significantly from economic fundamentals"
            })
        
        # R68.3: Political timing correlation (coordinated with events)
        coordinated_timing_count = sum(1 for m in manipulations if m.coordinated_timing)
        if coordinated_timing_count >= 2:
            points = 4.0
            manipulation_score += points
            
            # Collect political events
            political_events = []
            for m in manipulations:
                if m.coordinated_timing:
                    political_events.extend(m.political_correlation)
            
            evidence.append({
                "indicator": "political_timing",
                "count": coordinated_timing_count,
                "events": list(set(political_events))[:5],  # Unique events, top 5
                "points": points,
                "note": "Currency moves timed with political events (research: response to tariff bills)"
            })
        
        # R68.4: Intervention volume (central bank purchases)
        total_intervention = sum(m.intervention_volume for m in manipulations)
        if total_intervention >= 10_000_000_000:  # $10B+
            points = 3.0
            manipulation_score += points
            evidence.append({
                "indicator": "high_intervention_volume",
                "total_usd": total_intervention,
                "points": points
            })
        
        # R68.5: Trade balance impact
        total_trade_impact = sum(m.trade_balance_impact for m in manipulations)
        if total_trade_impact >= 1_000_000_000:  # $1B+ impact
            points = 2.0
            manipulation_score += points
            evidence.append({
                "indicator": "trade_balance_impact",
                "total_impact_usd": total_trade_impact,
                "points": points,
                "note": "Significant impact on trade deficit"
            })
        
        # Cap at 20 points
        manipulation_score = min(20.0, manipulation_score)
        
        return {
            "R68_currency_manipulation_score": round(manipulation_score, 2),
            "evidence_count": len(evidence),
            "evidence": evidence,
            "events_analyzed": len(manipulations),
            "total_trade_impact": total_trade_impact,
            "classification": self._classify_currency_manipulation(manipulation_score)
        }
    
    def _classify_currency_manipulation(self, score: float) -> str:
        """Classify currency manipulation severity."""
        if score < 5:
            return "NORMAL_FLUCTUATIONS"
        elif score < 10:
            return "POSSIBLE_INTERVENTION"
        elif score < 15:
            return "CLEAR_MANIPULATION"
        else:
            return "SYSTEMATIC_CURRENCY_WARFARE"


class StrategicAcquisitionAnalyzer:
    """
    R69: Strategic Acquisitions Detection
    
    Identifies critical infrastructure targeting through acquisitions.
    Focus on state-backed purchases of strategically important companies.
    
    Scoring: 0-20 points
    - <5: Normal commercial acquisition
    - 5-10: Some strategic concerns
    - 10-15: National security implications
    - 15-20: Critical infrastructure threat
    """
    
    def analyze_strategic_acquisition(
        self,
        acquisitions: List[StrategicAcquisition]
    ) -> Dict:
        """
        Analyze strategic acquisition patterns.
        
        Args:
            acquisitions: List of strategic acquisitions
        
        Returns:
            Dictionary with strategic acquisition score
        """
        if not acquisitions:
            return {
                "R69_strategic_acquisition_score": 0.0,
                "evidence": [],
                "classification": "NO_DATA"
            }
        
        acquisition_score = 0.0
        evidence = []
        
        # R69.1: Critical infrastructure targeting
        critical_acquisitions = [
            a for a in acquisitions
            if a.critical_to_national_security
        ]
        if critical_acquisitions:
            points = min(7.0, len(critical_acquisitions) * 2.0)
            acquisition_score += points
            
            sectors = [a.infrastructure_sector.value for a in critical_acquisitions]
            evidence.append({
                "indicator": "critical_infrastructure_targeting",
                "count": len(critical_acquisitions),
                "sectors": list(set(sectors)),
                "points": points,
                "note": "Acquisitions target critical national infrastructure"
            })
        
        # R69.2: State ownership linkage
        state_backed_count = sum(1 for a in acquisitions if a.state_ownership_level >= 0.5)
        if state_backed_count >= 2:
            points = 5.0
            acquisition_score += points
            evidence.append({
                "indicator": "state_backed_acquisitions",
                "count": state_backed_count,
                "points": points,
                "note": "Acquiring entities have significant state ownership"
            })
        
        # R69.3: Monopoly or market dominance
        monopoly_acquisitions = [a for a in acquisitions if a.monopoly_or_dominance]
        if monopoly_acquisitions:
            points = 4.0
            acquisition_score += points
            evidence.append({
                "indicator": "monopoly_seeking",
                "count": len(monopoly_acquisitions),
                "points": points,
                "note": "Acquisitions create monopolies or market dominance"
            })
        
        # R69.4: Dual-use capabilities access
        dual_use_acquisitions = [
            a for a in acquisitions
            if len(a.dual_use_capabilities) >= 2
        ]
        if dual_use_acquisitions:
            points = 3.0
            acquisition_score += points
            evidence.append({
                "indicator": "dual_use_access",
                "count": len(dual_use_acquisitions),
                "points": points,
                "note": "Acquisitions provide access to dual-use technologies"
            })
        
        # R69.5: Blocked acquisitions (national security review failures)
        blocked_count = sum(1 for a in acquisitions if a.acquisition_blocked)
        if blocked_count >= 1:
            points = 1.0
            acquisition_score += points
            evidence.append({
                "indicator": "blocked_acquisitions",
                "count": blocked_count,
                "points": points,
                "note": "Some acquisitions blocked on national security grounds"
            })
        
        # Cap at 20 points
        acquisition_score = min(20.0, acquisition_score)
        
        return {
            "R69_strategic_acquisition_score": round(acquisition_score, 2),
            "evidence_count": len(evidence),
            "evidence": evidence,
            "acquisitions_analyzed": len(acquisitions),
            "critical_infrastructure_count": len(critical_acquisitions),
            "classification": self._classify_strategic_acquisition(acquisition_score),
            "targeted_sectors": self._identify_targeted_sectors(acquisitions)
        }
    
    def _identify_targeted_sectors(self, acquisitions: List[StrategicAcquisition]) -> List[str]:
        """Identify most targeted infrastructure sectors."""
        sector_counts = {}
        for acq in acquisitions:
            sector = acq.infrastructure_sector.value
            sector_counts[sector] = sector_counts.get(sector, 0) + 1
        
        sorted_sectors = sorted(sector_counts.items(), key=lambda x: x[1], reverse=True)
        return [sector for sector, _ in sorted_sectors]
    
    def _classify_strategic_acquisition(self, score: float) -> str:
        """Classify strategic acquisition threat."""
        if score < 5:
            return "NORMAL_COMMERCIAL"
        elif score < 10:
            return "STRATEGIC_CONCERNS"
        elif score < 15:
            return "NATIONAL_SECURITY_RISK"
        else:
            return "CRITICAL_INFRASTRUCTURE_THREAT"


class EconomicCoercionAnalyzer:
    """
    Main analyzer for Economic Coercion Severity Score (ECSS).
    
    ECSS Formula:
    ECSS = 0.25×R65 + 0.25×R66 + 0.20×R67 + 0.15×R68 + 0.15×R69
    
    Where:
    - R65 = IP Theft Score (0-20)
    - R66 = Forced Transfer Score (0-20)
    - R67 = Bid Rigging Score (0-20)
    - R68 = Currency Manipulation Score (0-20)
    - R69 = Strategic Acquisition Score (0-20)
    
    ECSS Range: 0-100
    - 0-20: LOW - Normal economic competition
    - 20-40: MODERATE - Some unfair practices
    - 40-60: SUBSTANTIAL - Economic coercion tactics
    - 60-80: HIGH - Systematic economic warfare
    - 80-100: CRITICAL - State-directed economic attack
    """
    
    def __init__(self):
        self.ip_theft_analyzer = IPTheftAnalyzer()
        self.forced_transfer_analyzer = ForcedTransferAnalyzer()
        self.bid_rigging_analyzer = BidRiggingAnalyzer()
        self.currency_analyzer = CurrencyManipulationAnalyzer()
        self.acquisition_analyzer = StrategicAcquisitionAnalyzer()
    
    def calculate_ecss(
        self,
        ip_theft_data: List[IPTheftIndicator],
        forced_transfer_data: List[ForcedTransfer],
        bid_rigging_data: List[BidRigging],
        currency_data: List[CurrencyManipulation],
        acquisition_data: List[StrategicAcquisition]
    ) -> Dict:
        """
        Calculate Economic Coercion Severity Score.
        
        Args:
            ip_theft_data: IP theft incidents
            forced_transfer_data: Forced technology transfers
            bid_rigging_data: Bid rigging incidents
            currency_data: Currency manipulation events
            acquisition_data: Strategic acquisitions
        
        Returns:
            Complete ECSS analysis with component scores
        """
        # Calculate component scores
        r65_result = self.ip_theft_analyzer.analyze_ip_theft(ip_theft_data)
        r66_result = self.forced_transfer_analyzer.analyze_forced_transfer(forced_transfer_data)
        r67_result = self.bid_rigging_analyzer.analyze_bid_rigging(bid_rigging_data)
        r68_result = self.currency_analyzer.analyze_currency_manipulation(currency_data)
        r69_result = self.acquisition_analyzer.analyze_strategic_acquisition(acquisition_data)
        
        # Extract scores
        r65_score = r65_result["R65_ip_theft_score"]
        r66_score = r66_result["R66_forced_transfer_score"]
        r67_score = r67_result["R67_bid_rigging_score"]
        r68_score = r68_result["R68_currency_manipulation_score"]
        r69_score = r69_result["R69_strategic_acquisition_score"]
        
        # Calculate ECSS (weighted average)
        ecss = (0.25 * r65_score +
                0.25 * r66_score +
                0.20 * r67_score +
                0.15 * r68_score +
                0.15 * r69_score)
        
        # Overall confidence
        confidence = self._calculate_overall_confidence(
            len(ip_theft_data),
            len(forced_transfer_data),
            len(bid_rigging_data),
            len(currency_data),
            len(acquisition_data)
        )
        
        return {
            "ecss": round(ecss, 2),
            "confidence": round(confidence, 3),
            "interpretation": self._interpret_ecss(ecss),
            "component_scores": {
                "R65_ip_theft": r65_score,
                "R66_forced_transfer": r66_score,
                "R67_bid_rigging": r67_score,
                "R68_currency_manipulation": r68_score,
                "R69_strategic_acquisition": r69_score
            },
            "detailed_results": {
                "R65": r65_result,
                "R66": r66_result,
                "R67": r67_result,
                "R68": r68_result,
                "R69": r69_result
            },
            "economic_impact_summary": self._calculate_economic_impact(
                ip_theft_data, forced_transfer_data, currency_data
            ),
            "primary_tactics": self._identify_primary_tactics({
                "ip_theft": r65_score,
                "forced_transfer": r66_score,
                "bid_rigging": r67_score,
                "currency_manipulation": r68_score,
                "strategic_acquisition": r69_score
            }),
            "timestamp": datetime.now().isoformat()
        }
    
    def _calculate_overall_confidence(self, *data_counts) -> float:
        """Calculate overall confidence based on data availability."""
        total_data_points = sum(data_counts)
        
        # Base confidence on data volume
        if total_data_points == 0:
            return 0.0
        elif total_data_points < 5:
            return 0.4
        elif total_data_points < 10:
            return 0.6
        elif total_data_points < 20:
            return 0.75
        else:
            return 0.9
    
    def _interpret_ecss(self, ecss: float) -> Dict:
        """Interpret ECSS value."""
        if ecss < 20:
            level = "LOW"
            description = "Normal economic competition"
            recommendation = "Standard monitoring of trade practices"
        elif ecss < 40:
            level = "MODERATE"
            description = "Some unfair economic practices detected"
            recommendation = "Enhanced trade enforcement; document violations"
        elif ecss < 60:
            level = "SUBSTANTIAL"
            description = "Economic coercion tactics identified"
            recommendation = "Trade countermeasures; protect critical technologies; review investment screening"
        elif ecss < 80:
            level = "HIGH"
            description = "Systematic economic warfare campaign"
            recommendation = "Comprehensive trade response; enhance IP protection; restrict technology transfers; coalition building"
        else:
            level = "CRITICAL"
            description = "State-directed economic attack"
            recommendation = "Maximum trade restrictions; emergency IP protection measures; critical infrastructure protection; diplomatic/economic countermeasures"
        
        return {
            "level": level,
            "description": description,
            "recommendation": recommendation,
            "range": self._get_range_description(ecss)
        }
    
    def _get_range_description(self, ecss: float) -> str:
        """Get ECSS range description."""
        if ecss < 20:
            return "0-20 (LOW)"
        elif ecss < 40:
            return "20-40 (MODERATE)"
        elif ecss < 60:
            return "40-60 (SUBSTANTIAL)"
        elif ecss < 80:
            return "60-80 (HIGH)"
        else:
            return "80-100 (CRITICAL)"
    
    def _calculate_economic_impact(
        self,
        ip_theft: List[IPTheftIndicator],
        forced_transfers: List[ForcedTransfer],
        currency_manip: List[CurrencyManipulation]
    ) -> Dict:
        """Calculate total economic impact."""
        # IP theft impact (volume of data)
        ip_impact_gb = sum(ind.data_volume_exfiltrated for ind in ip_theft) if ip_theft else 0
        
        # Forced transfer impact (value)
        transfer_impact_usd = sum(t.technology_value for t in forced_transfers) if forced_transfers else 0
        
        # Currency manipulation impact
        currency_impact_usd = sum(m.trade_balance_impact for m in currency_manip) if currency_manip else 0
        
        total_impact_usd = transfer_impact_usd + currency_impact_usd
        
        return {
            "ip_theft_volume_gb": round(ip_impact_gb, 2),
            "forced_transfer_value_usd": transfer_impact_usd,
            "currency_manipulation_impact_usd": currency_impact_usd,
            "total_economic_impact_usd": total_impact_usd,
            "impact_note": "Research: '$342.6B trade deficit' context"
        }
    
    def _identify_primary_tactics(self, component_scores: Dict[str, float]) -> List[Dict]:
        """Identify the top 3 economic coercion tactics."""
        sorted_components = sorted(
            component_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        return [
            {
                "tactic": component,
                "score": score,
                "severity": round((score / 20.0) * 100, 1)
            }
            for component, score in sorted_components[:3]
        ]


# Export all classes
__all__ = [
    "IPTheftType",
    "CoercionTactic",
    "InfrastructureSector",
    "IPTheftIndicator",
    "ForcedTransfer",
    "BidRigging",
    "CurrencyManipulation",
    "StrategicAcquisition",
    "IPTheftAnalyzer",
    "ForcedTransferAnalyzer",
    "BidRiggingAnalyzer",
    "CurrencyManipulationAnalyzer",
    "StrategicAcquisitionAnalyzer",
    "EconomicCoercionAnalyzer"
]
