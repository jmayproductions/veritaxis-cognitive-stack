"""
Diplomatic Relations Mapping - Diplomatic Intelligence Module

Maps diplomatic relations including:
- Embassy network mapping and analysis
- Diplomatic channel tracking (official and back-channel)
- Protocol analysis and compliance
- Crisis diplomacy patterns
- Diplomatic rank and precedence

Based on SAGE Handbook of Diplomacy (8 embassy mentions, 7 ambassador, 9 crisis)
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Set
import json


class DiplomaticRank(Enum):
    """Diplomatic ranks according to Vienna Convention"""
    AMBASSADOR = "ambassador"
    MINISTER = "minister"
    CHARGE_D_AFFAIRES = "charge_d_affaires"
    COUNSELOR = "counselor"
    FIRST_SECRETARY = "first_secretary"
    SECOND_SECRETARY = "second_secretary"
    THIRD_SECRETARY = "third_secretary"
    ATTACHE = "attache"


class ChannelType(Enum):
    """Types of diplomatic channels"""
    OFFICIAL = "official"
    BACK_CHANNEL = "back_channel"
    TRACK_TWO = "track_two"
    PUBLIC = "public"
    CONSULAR = "consular"
    MILITARY = "military"


class ProtocolLevel(Enum):
    """Levels of diplomatic protocol"""
    STATE_VISIT = "state_visit"
    OFFICIAL_VISIT = "official_visit"
    WORKING_VISIT = "working_visit"
    BILATERAL_MEETING = "bilateral_meeting"
    MULTILATERAL_SUMMIT = "multilateral_summit"


class CrisisType(Enum):
    """Types of diplomatic crises"""
    BORDER_DISPUTE = "border_dispute"
    DIPLOMATIC_EXPULSION = "diplomatic_expulsion"
    TRADE_CONFLICT = "trade_conflict"
    MILITARY_INCIDENT = "military_incident"
    ESPIONAGE_SCANDAL = "espionage_scandal"
    TREATY_VIOLATION = "treaty_violation"


@dataclass
class EmbassyNetwork:
    """Embassy network for a country"""
    country: str
    total_embassies: int
    embassy_locations: List[str]
    consulates: List[str]
    diplomatic_staff_size: int
    intelligence_presence: Optional[int] = None
    regional_concentration: Dict[str, int] = field(default_factory=dict)
    
    def calculate_diplomatic_reach(self) -> Decimal:
        """Calculate diplomatic reach based on embassy network"""
        base_score = Decimal(str(self.total_embassies))
        consulate_bonus = Decimal(str(len(self.consulates))) * Decimal('0.5')
        staff_factor = Decimal(str(self.diplomatic_staff_size)) / Decimal('100')
        
        return base_score + consulate_bonus + staff_factor
    
    def identify_priority_regions(self) -> List[str]:
        """Identify regions with highest embassy concentration"""
        sorted_regions = sorted(self.regional_concentration.items(), key=lambda x: x[1], reverse=True)
        return [region for region, _ in sorted_regions[:3]]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'country': self.country,
            'total_embassies': self.total_embassies,
            'embassy_locations': self.embassy_locations,
            'consulates': self.consulates,
            'diplomatic_staff_size': self.diplomatic_staff_size,
            'intelligence_presence': self.intelligence_presence,
            'regional_concentration': self.regional_concentration,
            'diplomatic_reach': float(self.calculate_diplomatic_reach())
        }


@dataclass
class DiplomaticChannel:
    """Diplomatic communication channel"""
    channel_id: str
    channel_type: ChannelType
    participants: List[str]
    established_date: datetime
    active: bool = True
    confidentiality_level: Decimal = Decimal('80.0')  # 0-100
    messages_exchanged: int = 0
    successful_negotiations: int = 0
    
    def assess_effectiveness(self) -> Decimal:
        """Assess channel effectiveness"""
        if self.messages_exchanged == 0:
            return Decimal('0')
        
        success_rate = Decimal(str(self.successful_negotiations)) / Decimal(str(self.messages_exchanged))
        return success_rate * Decimal('100')
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'channel_id': self.channel_id,
            'channel_type': self.channel_type.value,
            'participants': self.participants,
            'established_date': self.established_date.isoformat(),
            'active': self.active,
            'confidentiality_level': float(self.confidentiality_level),
            'messages_exchanged': self.messages_exchanged,
            'successful_negotiations': self.successful_negotiations,
            'effectiveness': float(self.assess_effectiveness())
        }


@dataclass
class ProtocolAnalysis:
    """Analysis of diplomatic protocol compliance"""
    event_id: str
    protocol_level: ProtocolLevel
    participants: List[Dict[str, str]]  # name, rank, country
    location: str
    date: datetime
    protocol_violations: List[str] = field(default_factory=list)
    precedence_order: List[str] = field(default_factory=list)
    ceremonial_elements: List[str] = field(default_factory=list)
    media_coverage: str = "moderate"
    
    def calculate_protocol_score(self) -> Decimal:
        """Calculate protocol compliance score"""
        base_score = Decimal('100')
        violation_penalty = Decimal(str(len(self.protocol_violations))) * Decimal('10')
        
        return max(Decimal('0'), base_score - violation_penalty)
    
    def identify_protocol_breaches(self) -> List[str]:
        """Identify significant protocol breaches"""
        return [v for v in self.protocol_violations if 'serious' in v.lower() or 'major' in v.lower()]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'event_id': self.event_id,
            'protocol_level': self.protocol_level.value,
            'participants': self.participants,
            'location': self.location,
            'date': self.date.isoformat(),
            'protocol_violations': self.protocol_violations,
            'precedence_order': self.precedence_order,
            'ceremonial_elements': self.ceremonial_elements,
            'media_coverage': self.media_coverage,
            'protocol_score': float(self.calculate_protocol_score())
        }


@dataclass
class CrisisDiplomacy:
    """Crisis diplomacy analysis"""
    crisis_id: str
    crisis_type: CrisisType
    involved_parties: List[str]
    start_date: datetime
    end_date: Optional[datetime]
    escalation_level: Decimal  # 0-100
    resolution_attempts: List[Dict] = field(default_factory=list)
    mediators: List[str] = field(default_factory=list)
    diplomatic_costs: List[str] = field(default_factory=list)
    resolved: bool = False
    
    def track_escalation(self, new_level: Decimal):
        """Track crisis escalation"""
        self.escalation_level = new_level
    
    def add_resolution_attempt(self, attempt_date: datetime, method: str, outcome: str):
        """Add resolution attempt"""
        self.resolution_attempts.append({
            'date': attempt_date.isoformat(),
            'method': method,
            'outcome': outcome
        })
    
    def calculate_crisis_duration(self) -> float:
        """Calculate crisis duration in days"""
        if self.end_date:
            duration = (self.end_date - self.start_date).total_seconds()
            return duration / 86400  # Convert to days
        else:
            duration = (datetime.now() - self.start_date).total_seconds()
            return duration / 86400
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'crisis_id': self.crisis_id,
            'crisis_type': self.crisis_type.value,
            'involved_parties': self.involved_parties,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'escalation_level': float(self.escalation_level),
            'resolution_attempts': self.resolution_attempts,
            'mediators': self.mediators,
            'diplomatic_costs': self.diplomatic_costs,
            'resolved': self.resolved,
            'duration_days': self.calculate_crisis_duration()
        }


class DiplomaticRelationsMapper:
    """
    Maps and analyzes diplomatic relations and networks
    
    Capabilities:
    - Map embassy networks globally
    - Track diplomatic channels (official and back-channel)
    - Analyze protocol compliance
    - Monitor crisis diplomacy
    - Assess diplomatic precedence
    """
    
    def __init__(self):
        """Initialize diplomatic relations mapper"""
        self.embassy_networks: Dict[str, EmbassyNetwork] = {}
        self.diplomatic_channels: Dict[str, DiplomaticChannel] = {}
        self.protocol_events: Dict[str, ProtocolAnalysis] = {}
        self.crises: Dict[str, CrisisDiplomacy] = {}
    
    def map_embassy_network(
        self,
        country: str,
        embassy_locations: List[str],
        consulates: Optional[List[str]] = None,
        staff_size: int = 0
    ) -> EmbassyNetwork:
        """
        Map country's embassy network
        
        Args:
            country: Country name
            embassy_locations: List of countries with embassies
            consulates: Optional list of consulate locations
            staff_size: Total diplomatic staff size
        
        Returns:
            EmbassyNetwork with analysis
        """
        network = EmbassyNetwork(
            country=country,
            total_embassies=len(embassy_locations),
            embassy_locations=embassy_locations,
            consulates=consulates or [],
            diplomatic_staff_size=staff_size
        )
        
        self.embassy_networks[country] = network
        return network
    
    def establish_diplomatic_channel(
        self,
        channel_id: str,
        channel_type: ChannelType,
        participants: List[str],
        confidentiality_level: Decimal = Decimal('80.0')
    ) -> DiplomaticChannel:
        """Establish and track diplomatic channel"""
        channel = DiplomaticChannel(
            channel_id=channel_id,
            channel_type=channel_type,
            participants=participants,
            established_date=datetime.now(),
            confidentiality_level=confidentiality_level
        )
        
        self.diplomatic_channels[channel_id] = channel
        return channel
    
    def analyze_protocol_event(
        self,
        event_id: str,
        protocol_level: ProtocolLevel,
        participants: List[Dict[str, str]],
        location: str
    ) -> ProtocolAnalysis:
        """Analyze diplomatic protocol event"""
        analysis = ProtocolAnalysis(
            event_id=event_id,
            protocol_level=protocol_level,
            participants=participants,
            location=location,
            date=datetime.now()
        )
        
        # Determine precedence order based on diplomatic rank
        rank_order = {
            DiplomaticRank.AMBASSADOR: 1,
            DiplomaticRank.MINISTER: 2,
            DiplomaticRank.CHARGE_D_AFFAIRES: 3,
            DiplomaticRank.COUNSELOR: 4,
        }
        
        # Sort participants by rank
        sorted_participants = sorted(
            participants,
            key=lambda p: rank_order.get(DiplomaticRank(p.get('rank', 'attache')), 10)
        )
        analysis.precedence_order = [p['name'] for p in sorted_participants]
        
        self.protocol_events[event_id] = analysis
        return analysis
    
    def monitor_crisis(
        self,
        crisis_id: str,
        crisis_type: CrisisType,
        involved_parties: List[str],
        escalation_level: Decimal = Decimal('50.0')
    ) -> CrisisDiplomacy:
        """Monitor diplomatic crisis"""
        crisis = CrisisDiplomacy(
            crisis_id=crisis_id,
            crisis_type=crisis_type,
            involved_parties=involved_parties,
            start_date=datetime.now(),
            end_date=None,
            escalation_level=escalation_level
        )
        
        self.crises[crisis_id] = crisis
        return crisis
    
    def compare_embassy_networks(self, countries: List[str]) -> Dict:
        """Compare embassy networks of multiple countries"""
        networks = [self.embassy_networks[c] for c in countries if c in self.embassy_networks]
        
        if not networks:
            return {}
        
        return {
            'countries': countries,
            'total_embassies': sum(n.total_embassies for n in networks),
            'average_reach': float(sum(n.calculate_diplomatic_reach() for n in networks) / len(networks)),
            'largest_network': max(networks, key=lambda n: n.total_embassies).country,
            'most_concentrated_regions': self._identify_common_regions(networks)
        }
    
    def _identify_common_regions(self, networks: List[EmbassyNetwork]) -> List[str]:
        """Identify regions with high embassy concentration across countries"""
        all_regions = {}
        for network in networks:
            for region, count in network.regional_concentration.items():
                all_regions[region] = all_regions.get(region, 0) + count
        
        sorted_regions = sorted(all_regions.items(), key=lambda x: x[1], reverse=True)
        return [region for region, _ in sorted_regions[:3]]
    
    def to_json(self, data_type: str, data_id: str) -> str:
        """Export diplomatic relations data to JSON"""
        data_map = {
            'embassy': self.embassy_networks,
            'channel': self.diplomatic_channels,
            'protocol': self.protocol_events,
            'crisis': self.crises
        }
        
        if data_type not in data_map or data_id not in data_map[data_type]:
            return "{}"
        
        return json.dumps(data_map[data_type][data_id].to_dict(), indent=2)


# Demo function
def demonstrate_diplomatic_relations():
    """Demonstrate diplomatic relations mapping capabilities"""
    print("="*80)
    print("DIPLOMATIC RELATIONS MAPPING DEMONSTRATION")
    print("="*80)
    
    mapper = DiplomaticRelationsMapper()
    
    # Map US embassy network
    us_network = mapper.map_embassy_network(
        country="United States",
        embassy_locations=["United Kingdom", "France", "Germany", "Japan", "South Korea", "Israel"],
        consulates=["Hong Kong", "Mumbai", "Dubai", "Toronto"],
        staff_size=8500
    )
    
    us_network.regional_concentration = {
        "Europe": 35,
        "Asia": 28,
        "Middle East": 15,
        "Americas": 22
    }
    
    print(f"\nEmbassy Network: {us_network.country}")
    print(f"Total Embassies: {us_network.total_embassies}")
    print(f"Consulates: {len(us_network.consulates)}")
    print(f"Diplomatic Staff: {us_network.diplomatic_staff_size}")
    print(f"Diplomatic Reach Score: {us_network.calculate_diplomatic_reach()}")
    print(f"Priority Regions: {', '.join(us_network.identify_priority_regions())}")
    
    # Establish back-channel
    channel = mapper.establish_diplomatic_channel(
        channel_id="US_IRAN_BACKCHANNEL",
        channel_type=ChannelType.BACK_CHANNEL,
        participants=["United States", "Iran"],
        confidentiality_level=Decimal('95.0')
    )
    
    channel.messages_exchanged = 12
    channel.successful_negotiations = 3
    
    print(f"\nDiplomatic Channel: {channel.channel_id}")
    print(f"Type: {channel.channel_type.value}")
    print(f"Participants: {', '.join(channel.participants)}")
    print(f"Confidentiality: {channel.confidentiality_level}%")
    print(f"Messages Exchanged: {channel.messages_exchanged}")
    print(f"Effectiveness: {channel.assess_effectiveness()}%")
    
    # Analyze protocol event
    protocol = mapper.analyze_protocol_event(
        event_id="G7_SUMMIT_2025",
        protocol_level=ProtocolLevel.MULTILATERAL_SUMMIT,
        participants=[
            {"name": "US President", "rank": "ambassador", "country": "United States"},
            {"name": "UK Prime Minister", "rank": "ambassador", "country": "United Kingdom"},
            {"name": "French President", "rank": "ambassador", "country": "France"}
        ],
        location="Brussels, Belgium"
    )
    
    protocol.ceremonial_elements = ["State arrival", "National anthems", "Joint photo"]
    protocol.protocol_violations = ["Minor seating arrangement error"]
    
    print(f"\nProtocol Event: {protocol.event_id}")
    print(f"Level: {protocol.protocol_level.value}")
    print(f"Participants: {len(protocol.participants)}")
    print(f"Precedence Order: {', '.join(protocol.precedence_order)}")
    print(f"Protocol Score: {protocol.calculate_protocol_score()}%")
    print(f"Violations: {len(protocol.protocol_violations)}")
    
    # Monitor crisis
    crisis = mapper.monitor_crisis(
        crisis_id="TRADE_DISPUTE_2025",
        crisis_type=CrisisType.TRADE_CONFLICT,
        involved_parties=["United States", "China"],
        escalation_level=Decimal('65.0')
    )
    
    crisis.add_resolution_attempt(
        datetime.now(),
        "WTO arbitration",
        "Ongoing negotiations"
    )
    crisis.mediators = ["European Union", "World Trade Organization"]
    crisis.diplomatic_costs = ["Tariff increases", "Reduced trade volume", "Strained bilateral relations"]
    
    print(f"\nCrisis Diplomacy: {crisis.crisis_id}")
    print(f"Type: {crisis.crisis_type.value}")
    print(f"Parties: {', '.join(crisis.involved_parties)}")
    print(f"Escalation Level: {crisis.escalation_level}%")
    print(f"Mediators: {', '.join(crisis.mediators)}")
    print(f"Resolution Attempts: {len(crisis.resolution_attempts)}")
    print(f"Duration: {crisis.calculate_crisis_duration():.1f} days")
    print(f"Resolved: {crisis.resolved}")
    
    print("\n" + "="*80)
    print("Diplomatic relations mapping operational - networks and protocols tracked")
    print("="*80)


if __name__ == "__main__":
    demonstrate_diplomatic_relations()
