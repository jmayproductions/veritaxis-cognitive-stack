"""
Tradecraft Pattern Analyzer
============================

Analyzes operational patterns to identify tactics, techniques, and procedures (TTPs)
characteristic of specific threat actors, intelligence services, or criminal organizations.

Based on "Spycraft Manual" operational signature analysis.

Applications:
- Attribution of cyber operations
- APT group identification
- Criminal organization profiling
- Terrorist cell detection
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
from collections import defaultdict
import statistics


class TTPCategory(Enum):
    """TTP (Tactics, Techniques, Procedures) categories"""
    RECONNAISSANCE = "reconnaissance"
    RESOURCE_DEVELOPMENT = "resource_development"
    INITIAL_ACCESS = "initial_access"
    EXECUTION = "execution"
    PERSISTENCE = "persistence"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    DEFENSE_EVASION = "defense_evasion"
    CREDENTIAL_ACCESS = "credential_access"
    DISCOVERY = "discovery"
    LATERAL_MOVEMENT = "lateral_movement"
    COLLECTION = "collection"
    COMMAND_CONTROL = "command_control"
    EXFILTRATION = "exfiltration"
    IMPACT = "impact"


class SophisticationLevel(Enum):
    """Operational sophistication"""
    AMATEUR = "amateur"
    INTERMEDIATE = "intermediate"
    PROFESSIONAL = "professional"
    STATE_SPONSORED = "state_sponsored"
    ELITE = "elite"


class ThreatActorType(Enum):
    """Type of threat actor"""
    NATION_STATE = "nation_state"
    APT_GROUP = "apt_group"
    CRIMINAL_ORG = "criminal_org"
    HACKTIVIST = "hacktivist"
    INSIDER_THREAT = "insider_threat"
    TERRORIST_ORG = "terrorist_org"
    UNKNOWN = "unknown"


@dataclass
class TTP:
    """Individual tactic, technique, or procedure"""
    ttp_id: str
    name: str
    category: TTPCategory
    
    # Description
    description: str = ""
    
    # Technical details
    tools_used: List[str] = field(default_factory=list)
    infrastructure: List[str] = field(default_factory=list)
    
    # Timing
    observed_date: Optional[datetime] = None
    
    # Context
    target_type: str = ""
    target_sector: str = ""
    
    # Indicators
    iocs: List[str] = field(default_factory=list)  # Indicators of compromise
    
    # Attribution
    confidence: float = 0.0  # 0-1


@dataclass
class OperationalSignature:
    """Distinctive operational pattern (signature)"""
    signature_id: str
    name: str
    
    # Characteristics
    characteristic_ttps: List[str] = field(default_factory=list)  # TTP IDs
    distinctive_tools: List[str] = field(default_factory=list)
    distinctive_infrastructure: List[str] = field(default_factory=list)
    
    # Behavioral patterns
    preferred_targets: List[str] = field(default_factory=list)
    operational_tempo: str = ""  # slow, moderate, fast, burst
    time_patterns: List[int] = field(default_factory=list)  # Preferred hours
    
    # Sophistication
    sophistication: SophisticationLevel = SophisticationLevel.INTERMEDIATE
    
    # Attribution
    associated_actors: List[str] = field(default_factory=list)
    
    # Statistics
    observed_count: int = 0
    first_observed: Optional[datetime] = None
    last_observed: Optional[datetime] = None


@dataclass
class ThreatActor:
    """Known threat actor profile"""
    actor_id: str
    name: str
    actor_type: ThreatActorType
    
    # Attribution
    aliases: List[str] = field(default_factory=list)
    suspected_affiliation: str = ""  # Country, organization, etc.
    
    # Operational characteristics
    known_ttps: List[str] = field(default_factory=list)  # TTP IDs
    signature_patterns: List[str] = field(default_factory=list)  # Signature IDs
    
    # Targeting
    target_sectors: List[str] = field(default_factory=list)
    target_geographies: List[str] = field(default_factory=list)
    
    # Capabilities
    sophistication: SophisticationLevel = SophisticationLevel.INTERMEDIATE
    capabilities: List[str] = field(default_factory=list)
    
    # Historical
    first_observed: Optional[datetime] = None
    last_observed: Optional[datetime] = None
    confirmed_operations: int = 0
    
    # Confidence
    attribution_confidence: float = 0.0  # 0-1


@dataclass
class AttributionMatch:
    """Threat actor attribution match"""
    actor_id: str
    actor_name: str
    
    # Matching analysis
    matched_ttps: List[str] = field(default_factory=list)
    matched_signatures: List[str] = field(default_factory=list)
    matched_tools: List[str] = field(default_factory=list)
    matched_infrastructure: List[str] = field(default_factory=list)
    
    # Scoring
    ttp_match_score: float = 0.0  # 0-1
    signature_match_score: float = 0.0  # 0-1
    behavioral_match_score: float = 0.0  # 0-1
    overall_confidence: float = 0.0  # 0-1
    
    # Evidence
    evidence: List[str] = field(default_factory=list)
    contradictions: List[str] = field(default_factory=list)


@dataclass
class Operation:
    """Observed operational activity"""
    operation_id: str
    start_date: datetime
    end_date: Optional[datetime] = None
    
    # Target information
    target: str = ""
    target_sector: str = ""
    target_geography: str = ""
    
    # TTPs observed
    ttps_observed: List[TTP] = field(default_factory=list)
    
    # Infrastructure
    infrastructure_used: List[str] = field(default_factory=list)
    tools_used: List[str] = field(default_factory=list)
    
    # Attribution
    attributed_actor: Optional[str] = None
    attribution_confidence: float = 0.0


@dataclass
class TradecraftAnalysis:
    """Complete tradecraft pattern analysis"""
    analysis_id: str
    analysis_date: datetime
    
    # Scope
    operations_analyzed: int = 0
    ttps_analyzed: int = 0
    
    # Detected patterns
    detected_signatures: List[OperationalSignature] = field(default_factory=list)
    
    # Attribution
    attribution_matches: List[AttributionMatch] = field(default_factory=list)
    primary_attribution: Optional[AttributionMatch] = None
    
    # Pattern analysis
    ttp_frequency: Dict[str, int] = field(default_factory=dict)
    tool_frequency: Dict[str, int] = field(default_factory=dict)
    
    # Temporal patterns
    operational_tempo: str = ""
    peak_activity_hours: List[int] = field(default_factory=list)
    
    # Sophistication assessment
    assessed_sophistication: SophisticationLevel = SophisticationLevel.INTERMEDIATE
    sophistication_indicators: List[str] = field(default_factory=list)
    
    # Targeting analysis
    target_sectors: Dict[str, int] = field(default_factory=dict)
    target_geographies: Dict[str, int] = field(default_factory=dict)
    
    # Findings
    key_findings: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


class TradecraftPatternAnalyzer:
    """
    Tradecraft Pattern Analyzer
    
    Identifies operational signatures and attributes activities to threat actors by:
    - TTP pattern matching
    - Tool/infrastructure fingerprinting
    - Behavioral pattern analysis
    - Temporal pattern analysis
    - Sophistication assessment
    
    OSINT Applications:
    - APT group attribution
    - Criminal organization profiling
    - Threat actor tracking
    - Campaign correlation
    """
    
    # Analysis thresholds
    MIN_SIGNATURE_TTPS = 3
    ATTRIBUTION_CONFIDENCE_THRESHOLD = 0.6
    HIGH_CONFIDENCE_THRESHOLD = 0.8
    
    def __init__(self):
        self.operations: Dict[str, Operation] = {}
        self.threat_actors: Dict[str, ThreatActor] = {}
        self.signatures: Dict[str, OperationalSignature] = {}
        self.analysis_count = 0
    
    def add_operation(self, operation: Operation) -> None:
        """Add operation for analysis"""
        self.operations[operation.operation_id] = operation
    
    def add_threat_actor(self, actor: ThreatActor) -> None:
        """Add known threat actor profile"""
        self.threat_actors[actor.actor_id] = actor
    
    def add_signature(self, signature: OperationalSignature) -> None:
        """Add known operational signature"""
        self.signatures[signature.signature_id] = signature
    
    def analyze_tradecraft(
        self,
        operation_ids: Optional[List[str]] = None,
        analysis_id: str = "tradecraft_analysis_001"
    ) -> TradecraftAnalysis:
        """
        Perform comprehensive tradecraft pattern analysis.
        
        Args:
            operation_ids: Specific operations to analyze (None = all)
            analysis_id: Unique analysis identifier
            
        Returns:
            TradecraftAnalysis with detected patterns and attribution
        """
        self.analysis_count += 1
        
        # Filter operations
        if operation_ids:
            ops = [self.operations[oid] for oid in operation_ids if oid in self.operations]
        else:
            ops = list(self.operations.values())
        
        if not ops:
            return TradecraftAnalysis(
                analysis_id=analysis_id,
                analysis_date=datetime.now()
            )
        
        # Initialize analysis
        analysis = TradecraftAnalysis(
            analysis_id=analysis_id,
            analysis_date=datetime.now(),
            operations_analyzed=len(ops),
            ttps_analyzed=sum(len(op.ttps_observed) for op in ops)
        )
        
        # Collect all TTPs
        all_ttps = []
        for op in ops:
            all_ttps.extend(op.ttps_observed)
        
        # Analyze TTP patterns
        self._analyze_ttp_patterns(all_ttps, analysis)
        
        # Detect operational signatures
        self._detect_signatures(ops, all_ttps, analysis)
        
        # Attempt attribution
        self._perform_attribution(ops, all_ttps, analysis)
        
        # Temporal analysis
        self._analyze_temporal_patterns(all_ttps, analysis)
        
        # Sophistication assessment
        self._assess_sophistication(ops, all_ttps, analysis)
        
        # Targeting analysis
        self._analyze_targeting(ops, analysis)
        
        # Generate findings
        self._generate_findings(analysis)
        
        return analysis
    
    def _analyze_ttp_patterns(
        self,
        ttps: List[TTP],
        analysis: TradecraftAnalysis
    ) -> None:
        """Analyze TTP usage patterns"""
        # TTP frequency
        ttp_counts = defaultdict(int)
        tool_counts = defaultdict(int)
        
        for ttp in ttps:
            ttp_counts[ttp.name] += 1
            for tool in ttp.tools_used:
                tool_counts[tool] += 1
        
        analysis.ttp_frequency = dict(ttp_counts)
        analysis.tool_frequency = dict(tool_counts)
    
    def _detect_signatures(
        self,
        operations: List[Operation],
        ttps: List[TTP],
        analysis: TradecraftAnalysis
    ) -> None:
        """Detect operational signatures in observed activity"""
        # Match against known signatures
        for sig_id, signature in self.signatures.items():
            matched = False
            matching_ttps = []
            
            # Check TTP overlap
            observed_ttp_names = set(ttp.name for ttp in ttps)
            sig_ttps = set(signature.characteristic_ttps)
            
            overlap = observed_ttp_names & sig_ttps
            
            if len(overlap) >= self.MIN_SIGNATURE_TTPS:
                matched = True
                matching_ttps = list(overlap)
            
            # Check tool overlap
            observed_tools = set()
            for ttp in ttps:
                observed_tools.update(ttp.tools_used)
            
            tool_overlap = observed_tools & set(signature.distinctive_tools)
            
            if tool_overlap:
                matched = True
            
            if matched:
                # Create signature detection
                detected_sig = OperationalSignature(
                    signature_id=sig_id,
                    name=signature.name,
                    characteristic_ttps=matching_ttps,
                    distinctive_tools=list(tool_overlap),
                    sophistication=signature.sophistication,
                    associated_actors=signature.associated_actors,
                    observed_count=1
                )
                analysis.detected_signatures.append(detected_sig)
    
    def _perform_attribution(
        self,
        operations: List[Operation],
        ttps: List[TTP],
        analysis: TradecraftAnalysis
    ) -> None:
        """Attempt to attribute operations to known threat actors"""
        observed_ttp_names = set(ttp.name for ttp in ttps)
        observed_tools = set()
        observed_infrastructure = set()
        
        for ttp in ttps:
            observed_tools.update(ttp.tools_used)
            observed_infrastructure.update(ttp.infrastructure)
        
        # Score each known threat actor
        for actor_id, actor in self.threat_actors.items():
            match = AttributionMatch(
                actor_id=actor_id,
                actor_name=actor.name
            )
            
            # TTP matching
            actor_ttps = set(actor.known_ttps)
            ttp_overlap = observed_ttp_names & actor_ttps
            
            if actor_ttps:
                match.ttp_match_score = len(ttp_overlap) / len(actor_ttps)
                match.matched_ttps = list(ttp_overlap)
            
            # Tool matching
            actor_tools = set()
            for sig_id in actor.signature_patterns:
                if sig_id in self.signatures:
                    actor_tools.update(self.signatures[sig_id].distinctive_tools)
            
            tool_overlap = observed_tools & actor_tools
            if actor_tools:
                tool_match_score = len(tool_overlap) / len(actor_tools)
                match.matched_tools = list(tool_overlap)
            else:
                tool_match_score = 0.0
            
            # Signature matching
            detected_sig_ids = set(s.signature_id for s in analysis.detected_signatures)
            actor_sig_ids = set(actor.signature_patterns)
            sig_overlap = detected_sig_ids & actor_sig_ids
            
            if actor_sig_ids:
                match.signature_match_score = len(sig_overlap) / len(actor_sig_ids)
                match.matched_signatures = list(sig_overlap)
            
            # Behavioral matching (targeting)
            behavioral_score = 0.0
            if operations:
                target_sectors = set(op.target_sector for op in operations if op.target_sector)
                sector_overlap = target_sectors & set(actor.target_sectors)
                if actor.target_sectors:
                    behavioral_score = len(sector_overlap) / len(actor.target_sectors)
            
            match.behavioral_match_score = behavioral_score
            
            # Calculate overall confidence
            weights = {
                'ttp': 0.4,
                'signature': 0.3,
                'tool': 0.2,
                'behavioral': 0.1
            }
            
            match.overall_confidence = (
                match.ttp_match_score * weights['ttp'] +
                match.signature_match_score * weights['signature'] +
                tool_match_score * weights['tool'] +
                match.behavioral_match_score * weights['behavioral']
            )
            
            # Build evidence
            if match.matched_ttps:
                match.evidence.append(f"Matched {len(match.matched_ttps)} TTPs: {', '.join(match.matched_ttps[:3])}")
            if match.matched_signatures:
                match.evidence.append(f"Matched {len(match.matched_signatures)} operational signatures")
            if match.matched_tools:
                match.evidence.append(f"Matched tools: {', '.join(match.matched_tools[:3])}")
            
            # Only include if confidence above threshold
            if match.overall_confidence >= self.ATTRIBUTION_CONFIDENCE_THRESHOLD:
                analysis.attribution_matches.append(match)
        
        # Sort by confidence
        analysis.attribution_matches.sort(key=lambda m: m.overall_confidence, reverse=True)
        
        # Set primary attribution
        if analysis.attribution_matches:
            analysis.primary_attribution = analysis.attribution_matches[0]
    
    def _analyze_temporal_patterns(
        self,
        ttps: List[TTP],
        analysis: TradecraftAnalysis
    ) -> None:
        """Analyze temporal patterns in operations"""
        # Hour distribution
        hour_counts = defaultdict(int)
        timestamps = []
        
        for ttp in ttps:
            if ttp.observed_date:
                hour_counts[ttp.observed_date.hour] += 1
                timestamps.append(ttp.observed_date)
        
        if hour_counts:
            analysis.peak_activity_hours = sorted(
                hour_counts.keys(),
                key=lambda h: hour_counts[h],
                reverse=True
            )[:5]
        
        # Calculate operational tempo
        if len(timestamps) > 1:
            timestamps.sort()
            intervals = [(timestamps[i+1] - timestamps[i]).total_seconds() / 3600 
                        for i in range(len(timestamps)-1)]
            
            if intervals:
                avg_interval = statistics.mean(intervals)
                
                if avg_interval < 1:
                    analysis.operational_tempo = "burst"
                elif avg_interval < 24:
                    analysis.operational_tempo = "fast"
                elif avg_interval < 168:
                    analysis.operational_tempo = "moderate"
                else:
                    analysis.operational_tempo = "slow"
    
    def _assess_sophistication(
        self,
        operations: List[Operation],
        ttps: List[TTP],
        analysis: TradecraftAnalysis
    ) -> None:
        """Assess operational sophistication level"""
        indicators = []
        sophistication_score = 0
        
        # Check for advanced TTPs
        advanced_categories = [
            TTPCategory.DEFENSE_EVASION,
            TTPCategory.PERSISTENCE,
            TTPCategory.PRIVILEGE_ESCALATION
        ]
        
        advanced_ttp_count = sum(1 for ttp in ttps if ttp.category in advanced_categories)
        if advanced_ttp_count > 3:
            sophistication_score += 2
            indicators.append(f"{advanced_ttp_count} advanced TTPs observed")
        
        # Check for custom tools
        custom_tool_indicators = ["custom", "proprietary", "zero-day", "bespoke"]
        custom_tools = []
        for ttp in ttps:
            for tool in ttp.tools_used:
                if any(indicator in tool.lower() for indicator in custom_tool_indicators):
                    custom_tools.append(tool)
        
        if custom_tools:
            sophistication_score += 2
            indicators.append(f"{len(custom_tools)} custom tools detected")
        
        # Check for operational security
        opsec_ttps = [ttp for ttp in ttps if "cover" in ttp.name.lower() or "evasion" in ttp.name.lower()]
        if len(opsec_ttps) > 2:
            sophistication_score += 1
            indicators.append(f"{len(opsec_ttps)} operational security measures")
        
        # Check for multi-stage operations
        if len(operations) > 1:
            # Check for progression through kill chain
            categories_seen = set(ttp.category for ttp in ttps)
            if len(categories_seen) > 5:
                sophistication_score += 1
                indicators.append(f"Multi-stage operation ({len(categories_seen)} phases)")
        
        # Determine sophistication level
        if sophistication_score >= 5:
            analysis.assessed_sophistication = SophisticationLevel.STATE_SPONSORED
        elif sophistication_score >= 4:
            analysis.assessed_sophistication = SophisticationLevel.PROFESSIONAL
        elif sophistication_score >= 2:
            analysis.assessed_sophistication = SophisticationLevel.INTERMEDIATE
        else:
            analysis.assessed_sophistication = SophisticationLevel.AMATEUR
        
        analysis.sophistication_indicators = indicators
    
    def _analyze_targeting(
        self,
        operations: List[Operation],
        analysis: TradecraftAnalysis
    ) -> None:
        """Analyze targeting patterns"""
        sector_counts = defaultdict(int)
        geo_counts = defaultdict(int)
        
        for op in operations:
            if op.target_sector:
                sector_counts[op.target_sector] += 1
            if op.target_geography:
                geo_counts[op.target_geography] += 1
        
        analysis.target_sectors = dict(sector_counts)
        analysis.target_geographies = dict(geo_counts)
    
    def _generate_findings(self, analysis: TradecraftAnalysis) -> None:
        """Generate key findings and recommendations"""
        # Attribution findings
        if analysis.primary_attribution:
            attr = analysis.primary_attribution
            confidence_level = "HIGH" if attr.overall_confidence >= self.HIGH_CONFIDENCE_THRESHOLD else "MEDIUM"
            
            analysis.key_findings.append(
                f"{confidence_level} CONFIDENCE attribution to {attr.actor_name} "
                f"({attr.overall_confidence:.0%} match)"
            )
            
            if attr.matched_signatures:
                analysis.key_findings.append(
                    f"Matched {len(attr.matched_signatures)} known operational signatures"
                )
        
        # Signature findings
        if analysis.detected_signatures:
            analysis.key_findings.append(
                f"Detected {len(analysis.detected_signatures)} distinctive operational signatures"
            )
        
        # Sophistication findings
        analysis.key_findings.append(
            f"Assessed sophistication: {analysis.assessed_sophistication.value.upper()}"
        )
        
        # TTP findings
        if analysis.ttp_frequency:
            top_ttps = sorted(analysis.ttp_frequency.items(), key=lambda x: x[1], reverse=True)[:3]
            analysis.key_findings.append(
                f"Most common TTPs: {', '.join(ttp for ttp, _ in top_ttps)}"
            )
        
        # Recommendations
        if analysis.primary_attribution:
            analysis.recommendations.append(
                f"Review historical {analysis.primary_attribution.actor_name} operations for correlation"
            )
            analysis.recommendations.append(
                "Implement defenses specific to this threat actor's known TTPs"
            )
        
        if analysis.assessed_sophistication in [SophisticationLevel.STATE_SPONSORED, SophisticationLevel.PROFESSIONAL]:
            analysis.recommendations.append(
                "HIGH SOPHISTICATION detected - escalate to senior security team"
            )
        
        if analysis.detected_signatures:
            analysis.recommendations.append(
                "Update detection rules based on identified operational signatures"
            )
    
    def get_operation(self, operation_id: str) -> Optional[Operation]:
        """Get operation by ID"""
        return self.operations.get(operation_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics"""
        return {
            "total_operations": len(self.operations),
            "known_threat_actors": len(self.threat_actors),
            "known_signatures": len(self.signatures),
            "analyses_performed": self.analysis_count
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("TRADECRAFT PATTERN ANALYZER - Test Case")
    print("APT Group Attribution and Operational Signature Detection")
    print("=" * 80)
    
    analyzer = TradecraftPatternAnalyzer()
    
    # Create known threat actor (APT29 style)
    apt29 = ThreatActor(
        actor_id="apt29",
        name="APT29 (Cozy Bear)",
        actor_type=ThreatActorType.APT_GROUP,
        aliases=["Cozy Bear", "The Dukes"],
        suspected_affiliation="Russian Intelligence",
        known_ttps=["Spear Phishing", "WMI for Execution", "Custom Malware", "Credential Dumping"],
        signature_patterns=["apt29_sig"],
        target_sectors=["Government", "Defense", "Think Tanks"],
        target_geographies=["USA", "Europe"],
        sophistication=SophisticationLevel.STATE_SPONSORED,
        capabilities=["Zero-day exploits", "Custom malware", "Advanced persistence"],
        first_observed=datetime(2014, 1, 1),
        confirmed_operations=15,
        attribution_confidence=0.9
    )
    analyzer.add_threat_actor(apt29)
    
    # Create known signature
    apt29_sig = OperationalSignature(
        signature_id="apt29_sig",
        name="APT29 Operational Pattern",
        characteristic_ttps=["Spear Phishing", "WMI for Execution", "Custom Malware"],
        distinctive_tools=["CozyDuke", "MiniDuke", "WellMess"],
        sophistication=SophisticationLevel.STATE_SPONSORED,
        associated_actors=["apt29"],
        operational_tempo="slow"
    )
    analyzer.add_signature(apt29_sig)
    
    # Create observed operation matching APT29
    op1 = Operation(
        operation_id="op_001",
        start_date=datetime(2024, 10, 1),
        end_date=datetime(2024, 11, 1),
        target="Foreign Affairs Ministry",
        target_sector="Government",
        target_geography="USA"
    )
    
    # Add matching TTPs
    op1.ttps_observed.append(TTP(
        ttp_id="ttp_001",
        name="Spear Phishing",
        category=TTPCategory.INITIAL_ACCESS,
        description="Targeted phishing emails to government officials",
        tools_used=["Custom phishing kit"],
        observed_date=datetime(2024, 10, 1, 9, 0),
        target_sector="Government",
        confidence=0.9
    ))
    
    op1.ttps_observed.append(TTP(
        ttp_id="ttp_002",
        name="WMI for Execution",
        category=TTPCategory.EXECUTION,
        description="Used WMI to execute payload",
        tools_used=["WMI", "PowerShell"],
        observed_date=datetime(2024, 10, 1, 14, 30),
        confidence=0.85
    ))
    
    op1.ttps_observed.append(TTP(
        ttp_id="ttp_003",
        name="Custom Malware",
        category=TTPCategory.PERSISTENCE,
        description="Deployed custom backdoor",
        tools_used=["CozyDuke"],
        observed_date=datetime(2024, 10, 2, 2, 15),
        confidence=0.95
    ))
    
    op1.ttps_observed.append(TTP(
        ttp_id="ttp_004",
        name="Credential Dumping",
        category=TTPCategory.CREDENTIAL_ACCESS,
        description="Extracted credentials from memory",
        tools_used=["Mimikatz variant"],
        observed_date=datetime(2024, 10, 5, 3, 0),
        confidence=0.8
    ))
    
    op1.ttps_observed.append(TTP(
        ttp_id="ttp_005",
        name="Defense Evasion",
        category=TTPCategory.DEFENSE_EVASION,
        description="Anti-forensics techniques",
        tools_used=["Log wiping tool"],
        observed_date=datetime(2024, 10, 10, 1, 30),
        confidence=0.75
    ))
    
    analyzer.add_operation(op1)
    
    # Analyze
    print("\n" + "=" * 80)
    print("TRADECRAFT ANALYSIS REPORT")
    print("=" * 80)
    
    analysis = analyzer.analyze_tradecraft()
    
    print(f"\nAnalysis Date: {analysis.analysis_date.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Operations Analyzed: {analysis.operations_analyzed}")
    print(f"TTPs Analyzed: {analysis.ttps_analyzed}")
    
    print(f"\n{'=' * 80}")
    print("DETECTED OPERATIONAL SIGNATURES")
    print(f"{'=' * 80}")
    print(f"Total Signatures: {len(analysis.detected_signatures)}")
    
    for sig in analysis.detected_signatures:
        print(f"\n• {sig.name}")
        print(f"  Sophistication: {sig.sophistication.value.upper()}")
        print(f"  Matched TTPs: {', '.join(sig.characteristic_ttps)}")
        if sig.distinctive_tools:
            print(f"  Matched Tools: {', '.join(sig.distinctive_tools)}")
        if sig.associated_actors:
            print(f"  Associated Actors: {', '.join(sig.associated_actors)}")
    
    print(f"\n{'=' * 80}")
    print("THREAT ACTOR ATTRIBUTION")
    print(f"{'=' * 80}")
    
    if analysis.primary_attribution:
        attr = analysis.primary_attribution
        print(f"\nPrimary Attribution: {attr.actor_name}")
        print(f"Overall Confidence: {attr.overall_confidence:.0%}")
        print(f"\nScoring Breakdown:")
        print(f"  TTP Match: {attr.ttp_match_score:.0%}")
        print(f"  Signature Match: {attr.signature_match_score:.0%}")
        print(f"  Behavioral Match: {attr.behavioral_match_score:.0%}")
        
        print(f"\nEvidence:")
        for evidence in attr.evidence:
            print(f"  • {evidence}")
        
        if len(analysis.attribution_matches) > 1:
            print(f"\nAlternative Attributions:")
            for match in analysis.attribution_matches[1:3]:
                print(f"  • {match.actor_name}: {match.overall_confidence:.0%}")
    else:
        print("No attribution matches above confidence threshold")
    
    print(f"\n{'=' * 80}")
    print("TTP ANALYSIS")
    print(f"{'=' * 80}")
    
    if analysis.ttp_frequency:
        print("TTP Frequency:")
        for ttp, count in sorted(analysis.ttp_frequency.items(), key=lambda x: x[1], reverse=True):
            print(f"  • {ttp}: {count}")
    
    if analysis.tool_frequency:
        print("\nTool Usage:")
        for tool, count in sorted(analysis.tool_frequency.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  • {tool}: {count}")
    
    print(f"\n{'=' * 80}")
    print("TEMPORAL ANALYSIS")
    print(f"{'=' * 80}")
    print(f"Operational Tempo: {analysis.operational_tempo.upper()}")
    if analysis.peak_activity_hours:
        print(f"Peak Activity Hours: {', '.join(f'{h:02d}:00' for h in analysis.peak_activity_hours)}")
    
    print(f"\n{'=' * 80}")
    print("SOPHISTICATION ASSESSMENT")
    print(f"{'=' * 80}")
    print(f"Assessed Level: {analysis.assessed_sophistication.value.upper()}")
    if analysis.sophistication_indicators:
        print("\nIndicators:")
        for indicator in analysis.sophistication_indicators:
            print(f"  • {indicator}")
    
    print(f"\n{'=' * 80}")
    print("TARGETING ANALYSIS")
    print(f"{'=' * 80}")
    
    if analysis.target_sectors:
        print("Target Sectors:")
        for sector, count in analysis.target_sectors.items():
            print(f"  • {sector}: {count}")
    
    if analysis.target_geographies:
        print("\nTarget Geographies:")
        for geo, count in analysis.target_geographies.items():
            print(f"  • {geo}: {count}")
    
    print(f"\n{'=' * 80}")
    print("KEY FINDINGS")
    print(f"{'=' * 80}")
    
    for i, finding in enumerate(analysis.key_findings, 1):
        print(f"{i}. {finding}")
    
    print(f"\n{'=' * 80}")
    print("RECOMMENDATIONS")
    print(f"{'=' * 80}")
    
    for i, rec in enumerate(analysis.recommendations, 1):
        print(f"{i}. {rec}")
    
    print("\n" + "=" * 80)
    print("ANALYZER STATISTICS")
    print("=" * 80)
    
    stats = analyzer.get_statistics()
    for key, value in stats.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Tradecraft Pattern Analyzer: OPERATIONAL")
