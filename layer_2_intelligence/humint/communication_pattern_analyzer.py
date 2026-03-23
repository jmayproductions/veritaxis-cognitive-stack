"""
Communication Pattern Analyzer
===============================

Analyzes communication patterns to detect covert channels, anomalous behavior,
and operational security violations.

Based on "Spycraft Manual" signal analysis techniques adapted for OSINT.

Applications:
- Social media communication analysis
- Email pattern detection
- Meeting frequency analysis
- Coordination detection
- Covert channel identification
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
from collections import defaultdict
import statistics
import re


class CommunicationType(Enum):
    """Types of communications"""
    EMAIL = "email"
    MESSAGE = "message"
    PHONE_CALL = "phone_call"
    MEETING = "meeting"
    SOCIAL_MEDIA = "social_media"
    LETTER = "letter"
    SIGNAL = "signal"  # Dead drop, brush pass signals


class ChannelType(Enum):
    """Communication channel types"""
    OVERT = "overt"  # Normal, open communication
    COVERT = "covert"  # Hidden, encrypted
    CLANDESTINE = "clandestine"  # Secret meeting
    STEGANOGRAPHIC = "steganographic"  # Hidden in plain sight


class AnomalyIndicator(Enum):
    """Communication anomaly indicators"""
    FREQUENCY_SPIKE = "frequency_spike"
    UNUSUAL_TIMING = "unusual_timing"
    NEW_CONTACT = "new_contact"
    BURST_COMMUNICATION = "burst_communication"
    PATTERN_BREAK = "pattern_break"
    STEGANOGRAPHY_SUSPECTED = "steganography_suspected"
    ENCRYPTION_DETECTED = "encryption_detected"
    COORDINATED_TIMING = "coordinated_timing"


@dataclass
class Communication:
    """Individual communication event"""
    comm_id: str
    timestamp: datetime
    comm_type: CommunicationType
    
    # Parties
    sender: str
    recipient: str
    
    # Content analysis
    subject: Optional[str] = None
    content_length: int = 0
    has_attachment: bool = False
    attachment_types: List[str] = field(default_factory=list)
    
    # Metadata
    duration_seconds: Optional[int] = None  # For calls/meetings
    location: Optional[str] = None
    
    # Security
    encrypted: bool = False
    channel_type: ChannelType = ChannelType.OVERT
    
    # Analysis
    steganography_score: float = 0.0  # 0-1 suspicion level
    anomaly_flags: List[AnomalyIndicator] = field(default_factory=list)
    
    # Temporal
    hour_of_day: Optional[int] = None
    day_of_week: Optional[int] = None
    
    def __post_init__(self):
        if isinstance(self.timestamp, str):
            self.timestamp = datetime.fromisoformat(self.timestamp)
        if not self.hour_of_day:
            self.hour_of_day = self.timestamp.hour
        if not self.day_of_week:
            self.day_of_week = self.timestamp.weekday()


@dataclass
class CommunicationPattern:
    """Detected communication pattern"""
    pattern_id: str
    
    # Parties
    party_a: str
    party_b: str
    
    # Pattern characteristics
    comm_types: Set[CommunicationType] = field(default_factory=set)
    frequency_per_day: float = 0.0
    typical_hours: Set[int] = field(default_factory=set)
    typical_days: Set[int] = field(default_factory=set)
    
    # Statistics
    total_communications: int = 0
    avg_content_length: float = 0.0
    encrypted_percentage: float = 0.0
    
    # Temporal
    first_contact: Optional[datetime] = None
    last_contact: Optional[datetime] = None
    relationship_duration_days: int = 0
    
    # Assessment
    baseline_established: bool = False
    confidence: float = 0.0


@dataclass
class CovertChannel:
    """Suspected covert communication channel"""
    channel_id: str
    detection_date: datetime
    
    # Participants
    participants: List[str] = field(default_factory=list)
    
    # Channel characteristics
    suspected_method: str = ""
    communication_ids: List[str] = field(default_factory=list)
    
    # Evidence
    steganography_indicators: List[str] = field(default_factory=list)
    timing_indicators: List[str] = field(default_factory=list)
    content_indicators: List[str] = field(default_factory=list)
    
    # Assessment
    confidence: float = 0.0  # 0-1
    sophistication: str = "unknown"  # amateur, professional, state_sponsored


@dataclass
class BurstCommunication:
    """Burst of communications (operational indicator)"""
    burst_id: str
    start_time: datetime
    end_time: datetime
    
    # Characteristics
    participants: Set[str] = field(default_factory=set)
    communication_count: int = 0
    communication_ids: List[str] = field(default_factory=list)
    
    # Context
    preceded_by: Optional[str] = None  # What event preceded burst
    followed_by: Optional[str] = None  # What event followed burst
    
    # Assessment
    operational_indicator: bool = False
    description: str = ""


@dataclass
class CommPatternAnalysis:
    """Complete communication pattern analysis"""
    analysis_id: str
    analysis_date: datetime
    
    # Scope
    actors_analyzed: Set[str] = field(default_factory=set)
    total_communications: int = 0
    analysis_start: datetime = field(default_factory=datetime.now)
    analysis_end: datetime = field(default_factory=datetime.now)
    
    # Patterns
    communication_patterns: List[CommunicationPattern] = field(default_factory=list)
    
    # Anomalies
    anomalies_detected: List[Tuple[AnomalyIndicator, str]] = field(default_factory=list)
    burst_communications: List[BurstCommunication] = field(default_factory=list)
    
    # Covert channels
    suspected_covert_channels: List[CovertChannel] = field(default_factory=list)
    
    # Network analysis
    most_active_pairs: List[Tuple[str, str, int]] = field(default_factory=list)  # (A, B, count)
    isolated_communications: int = 0
    
    # Temporal analysis
    peak_hours: List[int] = field(default_factory=list)
    unusual_timing_count: int = 0
    
    # Security
    encryption_usage: float = 0.0  # Percentage
    steganography_suspected: int = 0
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    investigation_targets: List[str] = field(default_factory=list)
    
    # Findings
    findings: Dict[str, Any] = field(default_factory=dict)


class CommunicationPatternAnalyzer:
    """
    Communication Pattern Analyzer
    
    Analyzes communication patterns to:
    - Establish communication baselines
    - Detect anomalous communication behavior
    - Identify covert channels and steganography
    - Detect burst communications (operational indicators)
    - Analyze network topology
    
    OSINT Applications:
    - Social media message pattern analysis
    - Email traffic analysis
    - Meeting coordination detection
    - Covert communication identification
    """
    
    # Analysis thresholds
    MIN_PATTERN_COMMS = 5
    BURST_THRESHOLD_HOURS = 6
    BURST_MIN_COMMS = 5
    UNUSUAL_HOUR_RANGE = [22, 23, 0, 1, 2, 3, 4, 5]  # 10PM-5AM
    FREQUENCY_SPIKE_MULTIPLIER = 3.0  # 3x normal = spike
    
    # Steganography indicators (simple heuristics)
    STEGO_PATTERNS = [
        r'[A-Z]{10,}',  # Long uppercase sequences
        r'\d{15,}',  # Long number sequences
        r'[^\w\s]{5,}',  # Long special character sequences
    ]
    
    def __init__(self):
        self.communications: Dict[str, Communication] = {}
        self.analysis_count = 0
    
    def add_communication(self, comm: Communication) -> None:
        """Add communication to analyzer"""
        self.communications[comm.comm_id] = comm
    
    def analyze_patterns(
        self,
        actors: Optional[List[str]] = None,
        analysis_id: str = "comm_analysis_001"
    ) -> CommPatternAnalysis:
        """
        Perform comprehensive communication pattern analysis.
        
        Args:
            actors: Specific actors to analyze (None = all)
            analysis_id: Unique analysis identifier
            
        Returns:
            CommPatternAnalysis with detected patterns and anomalies
        """
        self.analysis_count += 1
        
        # Filter communications
        if actors:
            relevant_comms = [
                c for c in self.communications.values()
                if c.sender in actors or c.recipient in actors
            ]
        else:
            relevant_comms = list(self.communications.values())
        
        if not relevant_comms:
            return CommPatternAnalysis(
                analysis_id=analysis_id,
                analysis_date=datetime.now()
            )
        
        # Sort chronologically
        relevant_comms.sort(key=lambda c: c.timestamp)
        
        # Initialize analysis
        analysis = CommPatternAnalysis(
            analysis_id=analysis_id,
            analysis_date=datetime.now(),
            actors_analyzed=set(c.sender for c in relevant_comms) | set(c.recipient for c in relevant_comms),
            total_communications=len(relevant_comms),
            analysis_start=relevant_comms[0].timestamp,
            analysis_end=relevant_comms[-1].timestamp
        )
        
        # Detect communication patterns
        self._detect_communication_patterns(relevant_comms, analysis)
        
        # Detect anomalies
        self._detect_anomalies(relevant_comms, analysis)
        
        # Detect burst communications
        self._detect_burst_communications(relevant_comms, analysis)
        
        # Detect covert channels
        self._detect_covert_channels(relevant_comms, analysis)
        
        # Network analysis
        self._analyze_network(relevant_comms, analysis)
        
        # Temporal analysis
        self._analyze_temporal_patterns(relevant_comms, analysis)
        
        # Security analysis
        self._analyze_security(relevant_comms, analysis)
        
        # Generate recommendations
        self._generate_recommendations(analysis)
        
        return analysis
    
    def _detect_communication_patterns(
        self,
        communications: List[Communication],
        analysis: CommPatternAnalysis
    ) -> None:
        """Detect regular communication patterns between parties"""
        # Group by sender-recipient pairs
        pairs = defaultdict(list)
        for comm in communications:
            # Normalize pair (A-B = B-A)
            pair = tuple(sorted([comm.sender, comm.recipient]))
            pairs[pair].append(comm)
        
        # Analyze each pair
        for (party_a, party_b), comms in pairs.items():
            if len(comms) < self.MIN_PATTERN_COMMS:
                continue
            
            # Calculate statistics
            timestamps = [c.timestamp for c in comms]
            durations = [(timestamps[i+1] - timestamps[i]).total_seconds() / 86400 
                        for i in range(len(timestamps)-1)]
            
            pattern = CommunicationPattern(
                pattern_id=f"pattern_{party_a}_{party_b}",
                party_a=party_a,
                party_b=party_b,
                comm_types=set(c.comm_type for c in comms),
                frequency_per_day=len(comms) / ((timestamps[-1] - timestamps[0]).days + 1),
                typical_hours=set(c.hour_of_day for c in comms if c.hour_of_day is not None),
                typical_days=set(c.day_of_week for c in comms if c.day_of_week is not None),
                total_communications=len(comms),
                avg_content_length=statistics.mean([c.content_length for c in comms if c.content_length]),
                encrypted_percentage=sum(1 for c in comms if c.encrypted) / len(comms) * 100,
                first_contact=timestamps[0],
                last_contact=timestamps[-1],
                relationship_duration_days=(timestamps[-1] - timestamps[0]).days,
                baseline_established=len(comms) >= 10,
                confidence=min(1.0, len(comms) / 20)
            )
            
            analysis.communication_patterns.append(pattern)
    
    def _detect_anomalies(
        self,
        communications: List[Communication],
        analysis: CommPatternAnalysis
    ) -> None:
        """Detect anomalous communication behavior"""
        # Check against established patterns
        for pattern in analysis.communication_patterns:
            pair_comms = [c for c in communications 
                         if {c.sender, c.recipient} == {pattern.party_a, pattern.party_b}]
            
            # Check for frequency spikes
            if pattern.baseline_established:
                # Group by day
                by_day = defaultdict(int)
                for comm in pair_comms:
                    day = comm.timestamp.date()
                    by_day[day] += 1
                
                if by_day:
                    avg_per_day = pattern.frequency_per_day
                    max_day = max(by_day.values())
                    
                    if max_day > avg_per_day * self.FREQUENCY_SPIKE_MULTIPLIER:
                        analysis.anomalies_detected.append((
                            AnomalyIndicator.FREQUENCY_SPIKE,
                            f"{pattern.party_a} <-> {pattern.party_b}: {max_day} comms in one day "
                            f"(avg: {avg_per_day:.1f})"
                        ))
            
            # Check for unusual timing
            for comm in pair_comms:
                if comm.hour_of_day in self.UNUSUAL_HOUR_RANGE:
                    if comm.hour_of_day not in pattern.typical_hours:
                        analysis.anomalies_detected.append((
                            AnomalyIndicator.UNUSUAL_TIMING,
                            f"{comm.comm_id}: Communication at {comm.hour_of_day:02d}:00 "
                            f"(unusual for this pair)"
                        ))
                        analysis.unusual_timing_count += 1
        
        # Detect new contacts
        first_contacts = defaultdict(datetime)
        for comm in sorted(communications, key=lambda c: c.timestamp):
            pair = tuple(sorted([comm.sender, comm.recipient]))
            if pair not in first_contacts:
                first_contacts[pair] = comm.timestamp
        
        # Check for suspicious new contacts (first contact with encrypted/covert)
        for comm in communications:
            pair = tuple(sorted([comm.sender, comm.recipient]))
            if comm.timestamp == first_contacts[pair]:
                if comm.encrypted or comm.channel_type == ChannelType.COVERT:
                    analysis.anomalies_detected.append((
                        AnomalyIndicator.NEW_CONTACT,
                        f"{comm.sender} <-> {comm.recipient}: First contact with encryption/covert channel"
                    ))
    
    def _detect_burst_communications(
        self,
        communications: List[Communication],
        analysis: CommPatternAnalysis
    ) -> None:
        """Detect bursts of communications (operational indicator)"""
        # Group by time windows
        i = 0
        while i < len(communications):
            burst_start = communications[i].timestamp
            burst_end = burst_start + timedelta(hours=self.BURST_THRESHOLD_HOURS)
            
            # Collect communications in window
            burst_comms = []
            participants = set()
            
            for j in range(i, len(communications)):
                if communications[j].timestamp <= burst_end:
                    burst_comms.append(communications[j])
                    participants.add(communications[j].sender)
                    participants.add(communications[j].recipient)
                else:
                    break
            
            # Check if qualifies as burst
            if len(burst_comms) >= self.BURST_MIN_COMMS:
                burst = BurstCommunication(
                    burst_id=f"burst_{len(analysis.burst_communications)}",
                    start_time=burst_start,
                    end_time=burst_comms[-1].timestamp,
                    participants=participants,
                    communication_count=len(burst_comms),
                    communication_ids=[c.comm_id for c in burst_comms],
                    operational_indicator=True,
                    description=f"{len(burst_comms)} comms among {len(participants)} actors in "
                               f"{(burst_comms[-1].timestamp - burst_start).total_seconds()/3600:.1f} hours"
                )
                
                analysis.burst_communications.append(burst)
                analysis.anomalies_detected.append((
                    AnomalyIndicator.BURST_COMMUNICATION,
                    burst.description
                ))
            
            i += max(1, len(burst_comms))
    
    def _detect_covert_channels(
        self,
        communications: List[Communication],
        analysis: CommPatternAnalysis
    ) -> None:
        """Detect suspected covert communication channels"""
        # Check for steganography patterns
        for comm in communications:
            stego_score = self._calculate_steganography_score(comm)
            
            if stego_score > 0.5:
                # Find or create covert channel for this pair
                pair = tuple(sorted([comm.sender, comm.recipient]))
                
                # Check if channel exists
                existing_channel = None
                for channel in analysis.suspected_covert_channels:
                    if set(channel.participants) == set(pair):
                        existing_channel = channel
                        break
                
                if existing_channel:
                    existing_channel.communication_ids.append(comm.comm_id)
                    existing_channel.steganography_indicators.append(
                        f"High steganography score ({stego_score:.2f}) in {comm.comm_id}"
                    )
                else:
                    channel = CovertChannel(
                        channel_id=f"covert_{len(analysis.suspected_covert_channels)}",
                        detection_date=datetime.now(),
                        participants=list(pair),
                        suspected_method="steganography",
                        communication_ids=[comm.comm_id],
                        steganography_indicators=[
                            f"High steganography score ({stego_score:.2f})"
                        ],
                        confidence=stego_score
                    )
                    analysis.suspected_covert_channels.append(channel)
        
        # Check for coordinated timing (signal-based communication)
        # Group by time windows (1-hour windows)
        time_windows = defaultdict(list)
        for comm in communications:
            window = comm.timestamp.replace(minute=0, second=0, microsecond=0)
            time_windows[window].append(comm)
        
        # Look for precise timing correlations
        for window, comms in time_windows.items():
            # Check for multiple encrypted comms at same time
            encrypted_comms = [c for c in comms if c.encrypted]
            if len(encrypted_comms) >= 2:
                participants = set()
                for c in encrypted_comms:
                    participants.add(c.sender)
                    participants.add(c.recipient)
                
                if len(participants) > 2:
                    analysis.anomalies_detected.append((
                        AnomalyIndicator.COORDINATED_TIMING,
                        f"{len(encrypted_comms)} encrypted communications at {window.strftime('%Y-%m-%d %H:00')} "
                        f"among {len(participants)} actors"
                    ))
    
    def _calculate_steganography_score(self, comm: Communication) -> float:
        """Calculate steganography suspicion score"""
        score = 0.0
        
        # Check if already flagged
        if comm.steganography_score > 0:
            return comm.steganography_score
        
        # Pattern matching (simplified)
        if comm.subject:
            for pattern in self.STEGO_PATTERNS:
                if re.search(pattern, comm.subject):
                    score += 0.3
        
        # Unusual content length
        if comm.content_length > 0:
            if comm.content_length % 128 == 0:  # Suspicious alignment
                score += 0.2
        
        # Encrypted with attachments
        if comm.encrypted and comm.has_attachment:
            score += 0.3
        
        # Unusual file types
        suspicious_types = ['bmp', 'wav', 'png']  # Common stego containers
        if any(t in comm.attachment_types for t in suspicious_types):
            score += 0.2
        
        return min(1.0, score)
    
    def _analyze_network(
        self,
        communications: List[Communication],
        analysis: CommPatternAnalysis
    ) -> None:
        """Analyze communication network"""
        # Count communications per pair
        pair_counts = defaultdict(int)
        for comm in communications:
            pair = tuple(sorted([comm.sender, comm.recipient]))
            pair_counts[pair] += 1
        
        # Most active pairs
        analysis.most_active_pairs = sorted(
            [(a, b, count) for (a, b), count in pair_counts.items()],
            key=lambda x: x[2],
            reverse=True
        )[:10]
        
        # Count isolated communications
        analysis.isolated_communications = sum(1 for count in pair_counts.values() if count == 1)
    
    def _analyze_temporal_patterns(
        self,
        communications: List[Communication],
        analysis: CommPatternAnalysis
    ) -> None:
        """Analyze temporal communication patterns"""
        # Hour distribution
        hour_counts = defaultdict(int)
        for comm in communications:
            if comm.hour_of_day is not None:
                hour_counts[comm.hour_of_day] += 1
        
        if hour_counts:
            analysis.peak_hours = sorted(
                hour_counts.keys(),
                key=lambda h: hour_counts[h],
                reverse=True
            )[:5]
    
    def _analyze_security(
        self,
        communications: List[Communication],
        analysis: CommPatternAnalysis
    ) -> None:
        """Analyze security aspects"""
        # Encryption usage
        encrypted_count = sum(1 for c in communications if c.encrypted)
        analysis.encryption_usage = (encrypted_count / len(communications)) * 100 if communications else 0
        
        # Steganography suspicion
        analysis.steganography_suspected = len([c for c in communications 
                                               if self._calculate_steganography_score(c) > 0.5])
    
    def _generate_recommendations(self, analysis: CommPatternAnalysis) -> None:
        """Generate analysis recommendations"""
        # Covert channels
        if analysis.suspected_covert_channels:
            analysis.recommendations.append(
                f"PRIORITY: Investigate {len(analysis.suspected_covert_channels)} suspected covert channels"
            )
            analysis.investigation_targets.extend(
                [f"Covert channel: {' <-> '.join(ch.participants)}" 
                 for ch in analysis.suspected_covert_channels]
            )
        
        # Burst communications
        if analysis.burst_communications:
            analysis.recommendations.append(
                f"Analyze {len(analysis.burst_communications)} communication bursts for operational planning"
            )
        
        # Unusual timing
        if analysis.unusual_timing_count > 5:
            analysis.recommendations.append(
                f"Investigate {analysis.unusual_timing_count} communications at unusual hours"
            )
        
        # High encryption usage
        if analysis.encryption_usage > 50:
            analysis.recommendations.append(
                f"High encryption usage ({analysis.encryption_usage:.0f}%) - monitor for operational security"
            )
        
        # Steganography
        if analysis.steganography_suspected > 0:
            analysis.recommendations.append(
                f"Forensic analysis of {analysis.steganography_suspected} suspected steganographic communications"
            )
    
    def get_communication(self, comm_id: str) -> Optional[Communication]:
        """Get communication by ID"""
        return self.communications.get(comm_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics"""
        return {
            "total_communications": len(self.communications),
            "analyses_performed": self.analysis_count,
            "unique_actors": len(set(c.sender for c in self.communications.values()) | 
                               set(c.recipient for c in self.communications.values())),
            "encrypted_percentage": sum(1 for c in self.communications.values() if c.encrypted) / 
                                   max(1, len(self.communications)) * 100
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("COMMUNICATION PATTERN ANALYZER - Test Case")
    print("Covert Channel Detection and Pattern Analysis")
    print("=" * 80)
    
    analyzer = CommunicationPatternAnalyzer()
    
    # Normal baseline communications
    alice = "Alice Johnson"
    bob = "Bob Smith"
    
    # Regular daily communications (establish baseline)
    for day in range(20):
        for hour in [9, 12, 17]:  # Morning, lunch, evening
            analyzer.add_communication(Communication(
                comm_id=f"normal_{day}_{hour}",
                timestamp=datetime(2024, 11, 1 + day, hour, 0),
                comm_type=CommunicationType.EMAIL,
                sender=alice,
                recipient=bob,
                subject="Daily update",
                content_length=500,
                encrypted=False
            ))
    
    # Add covert channel - steganography suspected
    for i in range(5):
        analyzer.add_communication(Communication(
            comm_id=f"stego_{i}",
            timestamp=datetime(2024, 11, 21, 2 + i, 30),  # Unusual hours
            comm_type=CommunicationType.EMAIL,
            sender=alice,
            recipient=bob,
            subject="ABCDEFGHIJKLMNOPQRSTUVWXYZ",  # Suspicious pattern
            content_length=1024,  # Suspicious alignment
            encrypted=True,
            has_attachment=True,
            attachment_types=["png"],
            channel_type=ChannelType.COVERT
        ))
    
    # Add burst communication (operational indicator)
    charlie = "Charlie Davis"
    david = "David Evans"
    
    burst_start = datetime(2024, 11, 25, 14, 0)
    for i in range(8):  # 8 comms in short time
        analyzer.add_communication(Communication(
            comm_id=f"burst_{i}",
            timestamp=burst_start + timedelta(minutes=i*15),
            comm_type=CommunicationType.MESSAGE,
            sender=alice if i % 2 == 0 else charlie,
            recipient=bob if i % 2 == 0 else david,
            content_length=200,
            encrypted=True
        ))
    
    # Add coordinated timing (signal-based)
    signal_time = datetime(2024, 11, 26, 23, 0)  # Unusual hour
    for person in [alice, charlie, david]:
        analyzer.add_communication(Communication(
            comm_id=f"coordinated_{person}",
            timestamp=signal_time,
            comm_type=CommunicationType.MESSAGE,
            sender=person,
            recipient=bob,
            content_length=50,
            encrypted=True
        ))
    
    # Analyze
    print("\n" + "=" * 80)
    print("COMMUNICATION PATTERN ANALYSIS")
    print("=" * 80)
    
    analysis = analyzer.analyze_patterns()
    
    print(f"\nAnalysis Period: {analysis.analysis_start.strftime('%Y-%m-%d')} to "
          f"{analysis.analysis_end.strftime('%Y-%m-%d')}")
    print(f"Total Communications: {analysis.total_communications}")
    print(f"Actors Analyzed: {len(analysis.actors_analyzed)}")
    
    print(f"\nCommunication Patterns: {len(analysis.communication_patterns)}")
    for pattern in analysis.communication_patterns:
        print(f"  • {pattern.party_a} <-> {pattern.party_b}")
        print(f"    Total: {pattern.total_communications}, Frequency: {pattern.frequency_per_day:.1f}/day")
        print(f"    Encrypted: {pattern.encrypted_percentage:.0f}%")
        print(f"    Baseline: {'Established' if pattern.baseline_established else 'Insufficient data'}")
    
    print(f"\nAnomalies Detected: {len(analysis.anomalies_detected)}")
    for indicator, description in analysis.anomalies_detected:
        print(f"  • [{indicator.value}] {description}")
    
    print(f"\nBurst Communications: {len(analysis.burst_communications)}")
    for burst in analysis.burst_communications:
        print(f"  • {burst.description}")
        print(f"    Time: {burst.start_time.strftime('%Y-%m-%d %H:%M')} - "
              f"{burst.end_time.strftime('%H:%M')}")
        print(f"    Participants: {', '.join(burst.participants)}")
    
    print(f"\nSuspected Covert Channels: {len(analysis.suspected_covert_channels)}")
    for channel in analysis.suspected_covert_channels:
        print(f"  • Channel {channel.channel_id}: {' <-> '.join(channel.participants)}")
        print(f"    Method: {channel.suspected_method}")
        print(f"    Confidence: {channel.confidence:.0%}")
        print(f"    Evidence: {len(channel.steganography_indicators)} indicators")
        for ind in channel.steganography_indicators[:3]:
            print(f"      - {ind}")
    
    print(f"\nNetwork Analysis:")
    print(f"  Most Active Pairs:")
    for a, b, count in analysis.most_active_pairs[:5]:
        print(f"    • {a} <-> {b}: {count} communications")
    print(f"  Isolated Communications: {analysis.isolated_communications}")
    
    print(f"\nTemporal Analysis:")
    print(f"  Peak Hours: {[f'{h:02d}:00' for h in analysis.peak_hours]}")
    print(f"  Unusual Timing Events: {analysis.unusual_timing_count}")
    
    print(f"\nSecurity Analysis:")
    print(f"  Encryption Usage: {analysis.encryption_usage:.0f}%")
    print(f"  Steganography Suspected: {analysis.steganography_suspected} communications")
    
    print(f"\nRecommendations:")
    for i, rec in enumerate(analysis.recommendations, 1):
        print(f"  {i}. {rec}")
    
    if analysis.investigation_targets:
        print(f"\nInvestigation Targets:")
        for target in analysis.investigation_targets:
            print(f"  • {target}")
    
    print("\n" + "=" * 80)
    print("ANALYZER STATISTICS")
    print("=" * 80)
    stats = analyzer.get_statistics()
    for key, value in stats.items():
        if "percentage" in key:
            print(f"{key.replace('_', ' ').title()}: {value:.1f}%")
        else:
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Communication Pattern Analyzer: OPERATIONAL")
