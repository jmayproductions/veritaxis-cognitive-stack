"""
MODULE 145: ESPIONAGE DOMAIN
Plausible Deniability Detection for Intelligence Operations

This module detects plausible deniability patterns in espionage operations - human
intelligence gathering with official denial mechanisms. Includes cutouts, compartments,
covert communications, deniable liaison, and intelligence tradecraft analysis.

Detection Rules R40-R44:
- R40: Cutout Chain Analysis (0-25) - Intermediary layers insulating handler from source
- R41: Compartmentation Breach (0-20) - Operational security failures revealing connections
- R42: Covert Communications Pattern (0-20) - Traceable secure comms infrastructure
- R43: Deniable Liaison (0-20) - Official/unofficial intelligence contact patterns
- R44: Tradecraft Signature (0-15) - Intelligence agency operational fingerprints

ESDS (Espionage Deniability Score): 0-100 aggregate suspicion
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Set, Tuple
from datetime import datetime, timedelta
from enum import Enum
import hashlib
import json


class CoverStatus(Enum):
    """Cover identity classification"""
    OFFICIAL = "official"  # Official diplomatic/business cover
    NON_OFFICIAL = "non_official"  # NOC (Non-Official Cover)
    JOURNALISTIC = "journalistic"  # Press credentials
    ACADEMIC = "academic"  # Academic/researcher cover
    COMMERCIAL = "commercial"  # Business cover
    BLOWN = "blown"  # Cover compromised


class CommsMethod(Enum):
    """Covert communications classification"""
    DEAD_DROP = "dead_drop"  # Physical dead drop
    BRUSH_PASS = "brush_pass"  # Brief physical handoff
    ENCRYPTED_DIGITAL = "encrypted_digital"  # Secure messaging
    STEGANOGRAPHY = "steganography"  # Hidden messages
    NUMBERS_STATION = "numbers_station"  # Radio broadcasts
    COURIER = "courier"  # Human courier


class IntelligenceAgency(Enum):
    """Known intelligence services"""
    CIA = "cia"
    MI6 = "mi6"
    MOSSAD = "mossad"
    FSB = "fsb"
    MSS = "mss"
    DGSE = "dgse"
    BND = "bnd"
    UNKNOWN = "unknown"


# ============================================================================
# ARCHETYPE 1: CUTOUT CHAIN ANALYSIS
# ============================================================================

@dataclass
class CutoutChainAnalysis:
    """
    Detection of intermediary layers between handler and source.
    
    Suspicion Triggers:
    - Multiple cutouts in chain (8 points per layer, max 30)
    - Cutouts with diplomatic immunity (20 points)
    - Financial transfers through multiple accounts (15 points)
    - Dead drops/brush passes used (12 points each, max 25)
    - Compartmentation prevents direct handler-source contact (20 points)
    """
    operation_name: str
    handler_identity: Optional[str] = None
    source_identity: Optional[str] = None
    cutout_layers: int = 0  # Number of intermediaries
    cutout_identities: List[str] = field(default_factory=list)
    cutouts_with_diplomatic_immunity: int = 0
    financial_transfer_hops: int = 0  # Bank account transfers
    dead_drops_used: int = 0
    brush_passes_used: int = 0
    direct_handler_source_contact: bool = False
    cutout_cover_blown: int = 0  # Compromised cutouts
    
    def calculate_suspicion(self) -> float:
        """
        Calculate cutout chain suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious insulation layers
        """
        score = 0.0
        
        # Multiple cutouts
        cutout_score = min(self.cutout_layers * 8, 30)
        score += cutout_score
        
        # Diplomatic immunity
        if self.cutouts_with_diplomatic_immunity > 0:
            score += 20
        
        # Financial transfers
        if self.financial_transfer_hops >= 3:
            score += 15
        
        # Dead drops and brush passes
        physical_handoff_score = min((self.dead_drops_used + self.brush_passes_used) * 12, 25)
        score += physical_handoff_score
        
        # No direct contact
        if not self.direct_handler_source_contact and self.cutout_layers > 0:
            score += 20
        
        # Blown cutouts (evidence of chain)
        if self.cutout_cover_blown > 0:
            score += min(self.cutout_cover_blown * 10, 25)
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 2: COMPARTMENTATION BREACH
# ============================================================================

@dataclass
class CompartmentationBreach:
    """
    Detection of operational security failures revealing connections.
    
    Suspicion Triggers:
    - Communications metadata linking operatives (25 points)
    - Operatives meeting at same locations (15 points)
    - Shared travel patterns (12 points)
    - Financial connections discovered (20 points)
    - Surveillance footage linking personnel (18 points)
    """
    operation_name: str
    operatives_identified: int = 0
    communications_metadata_links: int = 0  # Phone/email metadata connections
    shared_meeting_locations: int = 0
    travel_pattern_overlap: int = 0  # Trips to same cities/dates
    financial_connections: int = 0  # Shared bank accounts, wire transfers
    surveillance_footage_links: int = 0
    safe_house_compromise: int = 0
    shared_equipment_traced: bool = False
    simultaneous_communications: int = 0  # Comms at same time
    
    def calculate_suspicion(self) -> float:
        """
        Calculate compartmentation breach suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious OPSEC failures
        """
        score = 0.0
        
        # Communications metadata
        if self.communications_metadata_links >= 5:
            score += 25
        elif self.communications_metadata_links >= 2:
            score += 12
        
        # Shared locations
        if self.shared_meeting_locations >= 3:
            score += 15
        
        # Travel patterns
        if self.travel_pattern_overlap >= 3:
            score += 12
        
        # Financial connections
        if self.financial_connections > 0:
            score += 20
        
        # Surveillance footage
        if self.surveillance_footage_links >= 2:
            score += 18
        
        # Safe house compromise
        if self.safe_house_compromise > 0:
            score += min(self.safe_house_compromise * 15, 30)
        
        # Shared equipment
        if self.shared_equipment_traced:
            score += 15
        
        # Simultaneous comms (coordination)
        if self.simultaneous_communications >= 3:
            score += 12
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 3: COVERT COMMUNICATIONS PATTERN
# ============================================================================

@dataclass
class CovertCommunicationsPattern:
    """
    Detection of traceable secure communications infrastructure.
    
    Suspicion Triggers:
    - Encrypted communications to known intelligence nodes (30 points)
    - Numbers station broadcasts correlated with operations (25 points)
    - Steganography detected in communications (20 points)
    - Burst transmissions at operational timings (15 points)
    - Covert meeting locations identified (12 points each, max 30)
    """
    operation_name: str
    comms_methods_used: List[CommsMethod] = field(default_factory=list)
    encrypted_comms_to_known_nodes: int = 0
    numbers_station_broadcasts: int = 0
    broadcast_timing_correlation: bool = False
    steganography_detected: bool = False
    burst_transmissions: int = 0
    covert_meeting_locations: int = 0
    one_time_pads_recovered: int = 0
    code_words_identified: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """
        Calculate covert communications pattern suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious comms patterns
        """
        score = 0.0
        
        # Encrypted comms to known intel nodes
        if self.encrypted_comms_to_known_nodes >= 3:
            score += 30
        elif self.encrypted_comms_to_known_nodes >= 1:
            score += 15
        
        # Numbers stations
        if self.numbers_station_broadcasts > 0 and self.broadcast_timing_correlation:
            score += 25
        
        # Steganography
        if self.steganography_detected:
            score += 20
        
        # Burst transmissions
        if self.burst_transmissions >= 5:
            score += 15
        
        # Covert meetings
        meeting_score = min(self.covert_meeting_locations * 12, 30)
        score += meeting_score
        
        # One-time pads (classic intel tradecraft)
        if self.one_time_pads_recovered > 0:
            score += 25
        
        # Code words
        if len(self.code_words_identified) >= 5:
            score += 15
        
        # Advanced comms methods
        advanced_methods = [CommsMethod.STEGANOGRAPHY, CommsMethod.NUMBERS_STATION]
        if any(method in self.comms_methods_used for method in advanced_methods):
            score += 12
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 4: DENIABLE LIAISON
# ============================================================================

@dataclass
class DeniableLiaison:
    """
    Detection of official/unofficial intelligence contact patterns.
    
    Suspicion Triggers:
    - Unofficial meetings with known intelligence officers (25 points)
    - Third-country meetings (neutral territory) (20 points)
    - Back-channel communications documented (20 points)
    - Intelligence sharing without formal agreements (18 points)
    - Plausibly deniable cover for meetings (15 points)
    """
    operation_name: str
    liaison_meetings: int = 0
    unofficial_meetings: int = 0
    known_intelligence_officers: int = 0
    third_country_meetings: int = 0  # Meetings in neutral countries
    back_channel_comms: int = 0
    formal_intelligence_sharing_agreement: bool = False
    intelligence_shared: bool = False
    cover_stories_for_meetings: List[str] = field(default_factory=list)
    meeting_locations: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """
        Calculate deniable liaison suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious intelligence liaison
        """
        score = 0.0
        
        # Unofficial meetings with known intel officers
        if self.unofficial_meetings > 0 and self.known_intelligence_officers > 0:
            score += 25
        
        # Third-country meetings (classic tradecraft)
        if self.third_country_meetings >= 2:
            score += 20
        
        # Back-channel communications
        if self.back_channel_comms >= 3:
            score += 20
        
        # Intelligence sharing without formal agreement
        if self.intelligence_shared and not self.formal_intelligence_sharing_agreement:
            score += 18
        
        # Cover stories
        if len(self.cover_stories_for_meetings) >= 2:
            score += 15
        
        # Multiple meetings
        if self.liaison_meetings >= 5:
            score += 12
        
        return min(score, 100.0)


# ============================================================================
# ARCHETYPE 5: TRADECRAFT SIGNATURE
# ============================================================================

@dataclass
class TradecraftSignature:
    """
    Detection of intelligence agency operational fingerprints.
    
    Suspicion Triggers:
    - Techniques matching known agency methods (25 points)
    - Equipment traced to specific intelligence service (20 points)
    - Personnel identified as intelligence officers (18 points)
    - Operational pattern matches historical ops (15 points)
    - Cover identities linked to intelligence agencies (12 points)
    """
    operation_name: str
    suspected_agency: IntelligenceAgency = IntelligenceAgency.UNKNOWN
    techniques_used: List[str] = field(default_factory=list)
    techniques_matching_known_agency: int = 0
    equipment_traced_to_agency: bool = False
    personnel_identified_as_officers: int = 0
    historical_pattern_matches: int = 0  # Similar past operations
    cover_identities_linked: int = 0
    agency_specific_equipment: List[str] = field(default_factory=list)
    unique_operational_markers: List[str] = field(default_factory=list)
    
    def calculate_suspicion(self) -> float:
        """
        Calculate tradecraft signature suspicion (0-100).
        
        Returns:
            Float score where higher = more suspicious agency fingerprints
        """
        score = 0.0
        
        # Techniques matching known agency
        if self.techniques_matching_known_agency >= 3:
            score += 25
        elif self.techniques_matching_known_agency >= 1:
            score += 12
        
        # Equipment traced to agency
        if self.equipment_traced_to_agency:
            score += 20
        
        # Identified intelligence officers
        if self.personnel_identified_as_officers >= 2:
            score += 18
        elif self.personnel_identified_as_officers >= 1:
            score += 10
        
        # Historical pattern matches
        if self.historical_pattern_matches >= 2:
            score += 15
        
        # Cover identities linked
        if self.cover_identities_linked >= 2:
            score += 12
        
        # Agency-specific equipment
        if len(self.agency_specific_equipment) >= 2:
            score += 15
        
        # Unique markers
        if len(self.unique_operational_markers) >= 3:
            score += 12
        
        return min(score, 100.0)


# ============================================================================
# DETECTION RULES R40-R44
# ============================================================================

@dataclass
class R40_CutoutChainAnalysis:
    """
    Rule R40: Cutout Chain Analysis Detection
    
    Triggers when intermediary layers insulate handler from source.
    Score: 0-25
    """
    cutout_layers: int
    diplomatic_immunity_used: bool
    direct_contact: bool
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.cutout_layers >= 3:
            score += 25
        elif self.cutout_layers >= 2:
            score += 15
        elif self.cutout_layers >= 1:
            score += 8
        
        if self.diplomatic_immunity_used:
            score += 12
        
        if not self.direct_contact and self.cutout_layers > 0:
            score += 10
        
        return min(score, 25.0)


@dataclass
class R41_CompartmentationBreach:
    """
    Rule R41: Compartmentation Breach Detection
    
    Triggers when OPSEC failures reveal connections.
    Score: 0-20
    """
    metadata_links: int
    financial_connections: int
    surveillance_links: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.metadata_links >= 5:
            score += 20
        elif self.metadata_links >= 2:
            score += 10
        
        if self.financial_connections > 0:
            score += 15
        
        if self.surveillance_links >= 2:
            score += 12
        
        return min(score, 20.0)


@dataclass
class R42_CovertCommunicationsPattern:
    """
    Rule R42: Covert Communications Pattern Detection
    
    Triggers when traceable secure comms infrastructure identified.
    Score: 0-20
    """
    encrypted_comms_to_intel_nodes: int
    steganography_detected: bool
    one_time_pads_recovered: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.encrypted_comms_to_intel_nodes >= 3:
            score += 20
        elif self.encrypted_comms_to_intel_nodes >= 1:
            score += 10
        
        if self.steganography_detected:
            score += 15
        
        if self.one_time_pads_recovered > 0:
            score += 18
        
        return min(score, 20.0)


@dataclass
class R43_DeniableLiaison:
    """
    Rule R43: Deniable Liaison Detection
    
    Triggers when unofficial intelligence contacts documented.
    Score: 0-20
    """
    unofficial_meetings: int
    third_country_meetings: int
    intelligence_sharing_without_agreement: bool
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.unofficial_meetings >= 2:
            score += 20
        elif self.unofficial_meetings >= 1:
            score += 10
        
        if self.third_country_meetings >= 2:
            score += 15
        
        if self.intelligence_sharing_without_agreement:
            score += 12
        
        return min(score, 20.0)


@dataclass
class R44_TradecraftSignature:
    """
    Rule R44: Tradecraft Signature Detection
    
    Triggers when agency operational fingerprints identified.
    Score: 0-15
    """
    techniques_matching_agency: int
    equipment_traced: bool
    officers_identified: int
    
    def calculate(self) -> float:
        score = 0.0
        
        if self.techniques_matching_agency >= 3:
            score += 15
        elif self.techniques_matching_agency >= 1:
            score += 8
        
        if self.equipment_traced:
            score += 12
        
        if self.officers_identified >= 2:
            score += 10
        
        return min(score, 15.0)


# ============================================================================
# ESDS CALCULATOR (Espionage Deniability Score)
# ============================================================================

@dataclass
class ESDS_Calculator:
    """
    Espionage Deniability Score Calculator
    
    Aggregates detection rules R40-R44 into composite 0-100 score:
    - R40: Cutout Chain Analysis (0-25)
    - R41: Compartmentation Breach (0-20)
    - R42: Covert Communications Pattern (0-20)
    - R43: Deniable Liaison (0-20)
    - R44: Tradecraft Signature (0-15)
    
    ESDS = R40 + R41 + R42 + R43 + R44 (max 100)
    """
    rules: List = field(default_factory=list)
    
    def add_rule(self, rule) -> None:
        """Add detection rule to calculator"""
        self.rules.append(rule)
    
    def calculate_esds(self) -> Dict:
        """
        Calculate comprehensive ESDS.
        
        Returns:
            Dict with component scores and total ESDS
        """
        components = {
            "cutout_chain_analysis": 0.0,          # R40
            "compartmentation_breach": 0.0,        # R41
            "covert_communications_pattern": 0.0,  # R42
            "deniable_liaison": 0.0,               # R43
            "tradecraft_signature": 0.0            # R44
        }
        
        for rule in self.rules:
            score = rule.calculate()
            
            if isinstance(rule, R40_CutoutChainAnalysis):
                components["cutout_chain_analysis"] = score
            elif isinstance(rule, R41_CompartmentationBreach):
                components["compartmentation_breach"] = score
            elif isinstance(rule, R42_CovertCommunicationsPattern):
                components["covert_communications_pattern"] = score
            elif isinstance(rule, R43_DeniableLiaison):
                components["deniable_liaison"] = score
            elif isinstance(rule, R44_TradecraftSignature):
                components["tradecraft_signature"] = score
        
        total_esds = sum(components.values())
        
        return {
            "components": components,
            "esds": min(total_esds, 100.0),
            "category": self._categorize_esds(total_esds)
        }
    
    def _categorize_esds(self, score: float) -> str:
        """Categorize ESDS into risk levels"""
        if score >= 75:
            return "critical"  # Highly suspicious espionage operation
        elif score >= 55:
            return "high"
        elif score >= 35:
            return "medium"
        elif score >= 15:
            return "low"
        else:
            return "minimal"


# ============================================================================
# MAIN ANALYZER
# ============================================================================

class EspionagePD:
    """
    Main analyzer for espionage plausible deniability detection.
    
    Integrates all 5 archetypes and detection rules R40-R44 to produce
    comprehensive ESDS (Espionage Deniability Score).
    """
    
    def __init__(self):
        self.calculator = ESDS_Calculator()
        self.analysis_timestamp = datetime.now()
        self.archetypes_analyzed: List[str] = []
    
    def analyze_cutout_chain(self, cutout: CutoutChainAnalysis) -> float:
        """Analyze cutout chain archetype"""
        self.archetypes_analyzed.append("cutout_chain_analysis")
        return cutout.calculate_suspicion()
    
    def analyze_compartmentation_breach(self, breach: CompartmentationBreach) -> float:
        """Analyze compartmentation breach archetype"""
        self.archetypes_analyzed.append("compartmentation_breach")
        return breach.calculate_suspicion()
    
    def analyze_covert_comms(self, comms: CovertCommunicationsPattern) -> float:
        """Analyze covert communications pattern archetype"""
        self.archetypes_analyzed.append("covert_communications_pattern")
        return comms.calculate_suspicion()
    
    def analyze_deniable_liaison(self, liaison: DeniableLiaison) -> float:
        """Analyze deniable liaison archetype"""
        self.archetypes_analyzed.append("deniable_liaison")
        return liaison.calculate_suspicion()
    
    def analyze_tradecraft_signature(self, tradecraft: TradecraftSignature) -> float:
        """Analyze tradecraft signature archetype"""
        self.archetypes_analyzed.append("tradecraft_signature")
        return tradecraft.calculate_suspicion()
    
    def calculate_comprehensive_esds(self) -> Dict:
        """
        Calculate comprehensive ESDS from all detection rules.
        
        Returns:
            Dict with ESDS score, components, category, metadata
        """
        result = self.calculator.calculate_esds()
        
        result["metadata"] = {
            "analysis_timestamp": self.analysis_timestamp.isoformat(),
            "archetypes_analyzed": self.archetypes_analyzed,
            "rules_applied": len(self.calculator.rules),
            "provenance_hash": self._generate_provenance_hash(result)
        }
        
        return result
    
    def _generate_provenance_hash(self, result: Dict) -> str:
        """Generate SHA-512 hash for audit trail"""
        provenance_data = {
            "timestamp": self.analysis_timestamp.isoformat(),
            "esds": result["esds"],
            "components": result["components"],
            "archetypes": self.archetypes_analyzed
        }
        
        provenance_string = json.dumps(provenance_data, sort_keys=True)
        return hashlib.sha512(provenance_string.encode()).hexdigest()


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Example: Analyze suspected espionage operation
    
    analyzer = EspionagePD()
    
    # Archetype 1: Cutout Chain
    cutout = CutoutChainAnalysis(
        operation_name="Operation Nightshade",
        cutout_layers=3,
        cutouts_with_diplomatic_immunity=1,
        financial_transfer_hops=4,
        dead_drops_used=2,
        direct_handler_source_contact=False,
        cutout_cover_blown=1
    )
    
    cutout_suspicion = analyzer.analyze_cutout_chain(cutout)
    print(f"Cutout Chain Suspicion: {cutout_suspicion}/100")
    
    # Archetype 2: Compartmentation Breach
    breach = CompartmentationBreach(
        operation_name="Operation Nightshade",
        operatives_identified=5,
        communications_metadata_links=6,
        shared_meeting_locations=3,
        financial_connections=2,
        surveillance_footage_links=2
    )
    
    breach_suspicion = analyzer.analyze_compartmentation_breach(breach)
    print(f"Compartmentation Breach Suspicion: {breach_suspicion}/100")
    
    # Archetype 3: Covert Communications
    comms = CovertCommunicationsPattern(
        operation_name="Operation Nightshade",
        comms_methods_used=[CommsMethod.ENCRYPTED_DIGITAL, CommsMethod.DEAD_DROP],
        encrypted_comms_to_known_nodes=4,
        steganography_detected=True,
        one_time_pads_recovered=1,
        covert_meeting_locations=3
    )
    
    comms_suspicion = analyzer.analyze_covert_comms(comms)
    print(f"Covert Communications Suspicion: {comms_suspicion}/100")
    
    # Detection Rules
    analyzer.calculator.add_rule(R40_CutoutChainAnalysis(
        cutout_layers=3,
        diplomatic_immunity_used=True,
        direct_contact=False
    ))
    
    analyzer.calculator.add_rule(R41_CompartmentationBreach(
        metadata_links=6,
        financial_connections=2,
        surveillance_links=2
    ))
    
    analyzer.calculator.add_rule(R42_CovertCommunicationsPattern(
        encrypted_comms_to_intel_nodes=4,
        steganography_detected=True,
        one_time_pads_recovered=1
    ))
    
    analyzer.calculator.add_rule(R44_TradecraftSignature(
        techniques_matching_agency=3,
        equipment_traced=True,
        officers_identified=2
    ))
    
    # Calculate comprehensive ESDS
    result = analyzer.calculate_comprehensive_esds()
    
    print(f"\n{'='*60}")
    print(f"ESPIONAGE DENIABILITY SCORE (ESDS): {result['esds']}/100")
    print(f"Category: {result['category'].upper()}")
    print(f"\nComponents:")
    for component, score in result['components'].items():
        print(f"  {component}: {score}")
    print(f"\nProvenance Hash: {result['metadata']['provenance_hash'][:32]}...")
    print(f"{'='*60}")
