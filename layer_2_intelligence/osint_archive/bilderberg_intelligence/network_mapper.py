"""
Bilderberg Network Mapping

Maps elite institutional networks based on Bilderberg meeting attendance.
Provides ground truth data for power structure analysis by tracking who meets
with whom over decades of meetings.
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Set, Tuple
import statistics


class AttendeeSector(Enum):
    """Sector classification for Bilderberg attendees"""
    CENTRAL_BANKING = "central_banking"
    COMMERCIAL_BANKING = "commercial_banking"
    GOVERNMENT = "government"
    POLITICAL = "political"
    CORPORATE = "corporate"
    MEDIA = "media"
    ACADEMIA = "academia"
    MILITARY = "military"
    INTELLIGENCE = "intelligence"
    THINK_TANK = "think_tank"
    INTERNATIONAL_ORG = "international_organization"


class AttendeePosition(Enum):
    """Position level for influence assessment"""
    HEAD_OF_STATE = "head_of_state"
    CENTRAL_BANK_GOVERNOR = "central_bank_governor"
    FINANCE_MINISTER = "finance_minister"
    FOREIGN_MINISTER = "foreign_minister"
    DEFENSE_MINISTER = "defense_minister"
    CEO = "ceo"
    BOARD_CHAIR = "board_chair"
    MEDIA_EXECUTIVE = "media_executive"
    ACADEMIC_LEADER = "academic_leader"
    MILITARY_LEADER = "military_leader"
    INTELLIGENCE_CHIEF = "intelligence_chief"
    THINK_TANK_HEAD = "think_tank_head"


@dataclass
class BilderbergAttendee:
    """Individual who has attended Bilderberg meetings"""
    name: str
    sector: AttendeeSector
    position: AttendeePosition
    institution: str
    country: str
    first_attendance: int  # Year
    last_attendance: int
    total_attendances: int
    is_steering_committee: bool = False
    influence_score: float = 0.0
    
    def calculate_influence_score(self) -> float:
        """Calculate influence based on position, attendance, and committee membership"""
        base_score = {
            AttendeePosition.HEAD_OF_STATE: 100.0,
            AttendeePosition.CENTRAL_BANK_GOVERNOR: 95.0,
            AttendeePosition.FINANCE_MINISTER: 90.0,
            AttendeePosition.FOREIGN_MINISTER: 85.0,
            AttendeePosition.DEFENSE_MINISTER: 80.0,
            AttendeePosition.CEO: 75.0,
            AttendeePosition.BOARD_CHAIR: 70.0,
            AttendeePosition.MEDIA_EXECUTIVE: 65.0,
            AttendeePosition.INTELLIGENCE_CHIEF: 85.0,
            AttendeePosition.MILITARY_LEADER: 75.0,
            AttendeePosition.THINK_TANK_HEAD: 60.0,
            AttendeePosition.ACADEMIC_LEADER: 55.0,
        }.get(self.position, 50.0)
        
        # Longevity multiplier (1.0 to 2.0)
        years_active = self.last_attendance - self.first_attendance + 1
        longevity_mult = min(1.0 + (years_active / 25.0), 2.0)
        
        # Frequency multiplier (1.0 to 1.5)
        frequency_mult = min(1.0 + (self.total_attendances / 20.0), 1.5)
        
        # Steering committee bonus
        committee_bonus = 25.0 if self.is_steering_committee else 0.0
        
        self.influence_score = (base_score * longevity_mult * frequency_mult) + committee_bonus
        return self.influence_score


@dataclass
class BilderbergMeeting:
    """Individual Bilderberg meeting instance"""
    year: int
    location: str
    country: str
    date_start: datetime
    date_end: datetime
    attendee_count: int
    attendees: List[str] = field(default_factory=list)
    topics_discussed: List[str] = field(default_factory=list)
    policy_outcomes: List[str] = field(default_factory=list)
    media_coverage_level: str = "minimal"  # minimal, moderate, significant
    
    def get_sector_distribution(self, all_attendees: Dict[str, BilderbergAttendee]) -> Dict[AttendeeSector, int]:
        """Calculate sector distribution for this meeting"""
        distribution = {}
        for attendee_name in self.attendees:
            if attendee_name in all_attendees:
                sector = all_attendees[attendee_name].sector
                distribution[sector] = distribution.get(sector, 0) + 1
        return distribution


@dataclass
class AttendanceRecord:
    """Tracks attendance patterns for network analysis"""
    attendee_name: str
    meetings_attended: List[int] = field(default_factory=list)  # Years
    co_attendees: Dict[str, int] = field(default_factory=dict)  # name -> co-attendance count
    
    def calculate_network_strength(self, other_name: str) -> float:
        """Calculate connection strength with another attendee (0-100)"""
        co_attendance = self.co_attendees.get(other_name, 0)
        if co_attendance == 0:
            return 0.0
        
        total_meetings = len(self.meetings_attended)
        if total_meetings == 0:
            return 0.0
        
        # Normalize to 0-100 scale
        return min((co_attendance / total_meetings) * 100.0, 100.0)


@dataclass
class NetworkAnalysis:
    """Results of network analysis across meetings"""
    total_unique_attendees: int
    total_meetings_analyzed: int
    year_range: Tuple[int, int]
    
    # Network metrics
    network_density: float  # How interconnected
    average_connections_per_attendee: float
    core_network_size: int  # Highly connected subset
    peripheral_network_size: int
    
    # Power concentration
    top_10_influence_concentration: float  # % of total influence in top 10
    steering_committee_influence: float
    
    # Sector analysis
    dominant_sectors: List[Tuple[AttendeeSector, float]]  # sector, percentage
    
    # Temporal patterns
    attendance_stability: float  # How consistent is attendance year-to-year
    new_member_rate: float  # Average % new attendees per meeting


@dataclass
class PowerConcentration:
    """Analysis of power concentration in the network"""
    gini_coefficient: float  # Inequality measure (0-1)
    top_1_percent_influence: float
    top_5_percent_influence: float
    top_10_percent_influence: float
    
    # Key power brokers
    most_influential_individuals: List[Tuple[str, float]]  # name, influence score
    most_influential_institutions: List[Tuple[str, float]]
    most_influential_countries: List[Tuple[str, float]]
    
    # Network centrality
    highest_betweenness_centrality: List[Tuple[str, float]]  # Bridge positions
    highest_degree_centrality: List[Tuple[str, float]]  # Most connected
    
    def assess_oligarchic_risk(self) -> str:
        """Assess oligarchic risk based on power concentration"""
        if self.gini_coefficient > 0.7 and self.top_10_percent_influence > 50:
            return "CRITICAL - Extreme power concentration"
        elif self.gini_coefficient > 0.6 and self.top_10_percent_influence > 40:
            return "HIGH - Significant oligarchic patterns"
        elif self.gini_coefficient > 0.5:
            return "MODERATE - Noticeable concentration"
        else:
            return "LOW - Relatively distributed power"


class BilderbergNetworkMapper:
    """
    Maps Bilderberg attendance networks to identify power structures.
    
    Based on Tucker's 25-year investigative reporting (1975-2000+).
    Provides ground truth data for institutional power analysis.
    """
    
    def __init__(self):
        self.attendees: Dict[str, BilderbergAttendee] = {}
        self.meetings: Dict[int, BilderbergMeeting] = {}
        self.attendance_records: Dict[str, AttendanceRecord] = {}
        
        # Initialize with sample data from Tucker's reporting
        self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize with representative sample from Tucker's research"""
        
        # Sample attendees (representative of actual Bilderberg participants)
        sample_attendees = [
            BilderbergAttendee(
                name="Paul Volcker",
                sector=AttendeeSector.CENTRAL_BANKING,
                position=AttendeePosition.CENTRAL_BANK_GOVERNOR,
                institution="Federal Reserve",
                country="United States",
                first_attendance=1975,
                last_attendance=1995,
                total_attendances=12,
                is_steering_committee=True,
            ),
            BilderbergAttendee(
                name="Henry Kissinger",
                sector=AttendeeSector.POLITICAL,
                position=AttendeePosition.FOREIGN_MINISTER,
                institution="U.S. State Department",
                country="United States",
                first_attendance=1975,
                last_attendance=2000,
                total_attendances=18,
                is_steering_committee=True,
            ),
            BilderbergAttendee(
                name="David Rockefeller",
                sector=AttendeeSector.COMMERCIAL_BANKING,
                position=AttendeePosition.CEO,
                institution="Chase Manhattan Bank",
                country="United States",
                first_attendance=1975,
                last_attendance=1998,
                total_attendances=15,
                is_steering_committee=True,
            ),
            BilderbergAttendee(
                name="Etienne Davignon",
                sector=AttendeeSector.INTERNATIONAL_ORG,
                position=AttendeePosition.BOARD_CHAIR,
                institution="European Commission",
                country="Belgium",
                first_attendance=1975,
                last_attendance=2000,
                total_attendances=20,
                is_steering_committee=True,
            ),
            BilderbergAttendee(
                name="Alan Greenspan",
                sector=AttendeeSector.CENTRAL_BANKING,
                position=AttendeePosition.CENTRAL_BANK_GOVERNOR,
                institution="Federal Reserve",
                country="United States",
                first_attendance=1988,
                last_attendance=2000,
                total_attendances=8,
                is_steering_committee=False,
            ),
        ]
        
        for attendee in sample_attendees:
            attendee.calculate_influence_score()
            self.attendees[attendee.name] = attendee
        
        # Sample meeting (1995 Zurich meeting - documented by Tucker)
        sample_meeting = BilderbergMeeting(
            year=1995,
            location="Zurich",
            country="Switzerland",
            date_start=datetime(1995, 6, 8),
            date_end=datetime(1995, 6, 11),
            attendee_count=115,
            attendees=["Paul Volcker", "Henry Kissinger", "David Rockefeller", 
                      "Etienne Davignon", "Alan Greenspan"],
            topics_discussed=[
                "European Monetary Union",
                "NATO Expansion",
                "International Trade Agreements",
                "Global Economic Outlook",
            ],
            media_coverage_level="minimal",
        )
        
        self.meetings[1995] = sample_meeting
        
        # Build attendance records
        self._build_attendance_records()
    
    def _build_attendance_records(self):
        """Build attendance records from meeting data"""
        for year, meeting in self.meetings.items():
            for attendee_name in meeting.attendees:
                if attendee_name not in self.attendance_records:
                    self.attendance_records[attendee_name] = AttendanceRecord(
                        attendee_name=attendee_name
                    )
                
                record = self.attendance_records[attendee_name]
                record.meetings_attended.append(year)
                
                # Track co-attendances
                for other_attendee in meeting.attendees:
                    if other_attendee != attendee_name:
                        record.co_attendees[other_attendee] = \
                            record.co_attendees.get(other_attendee, 0) + 1
    
    def add_attendee(self, attendee: BilderbergAttendee) -> None:
        """Add an attendee to the network"""
        attendee.calculate_influence_score()
        self.attendees[attendee.name] = attendee
    
    def add_meeting(self, meeting: BilderbergMeeting) -> None:
        """Add a meeting and update attendance records"""
        self.meetings[meeting.year] = meeting
        self._build_attendance_records()
    
    def analyze_network(self) -> NetworkAnalysis:
        """Perform comprehensive network analysis"""
        if not self.meetings:
            raise ValueError("No meetings to analyze")
        
        years = sorted(self.meetings.keys())
        year_range = (years[0], years[-1])
        
        # Calculate network metrics
        total_attendees = len(self.attendees)
        total_meetings = len(self.meetings)
        
        # Network density
        connections = sum(len(record.co_attendees) for record in self.attendance_records.values())
        max_connections = total_attendees * (total_attendees - 1)
        density = connections / max_connections if max_connections > 0 else 0.0
        
        # Average connections
        avg_connections = connections / total_attendees if total_attendees > 0 else 0.0
        
        # Core vs peripheral (arbitrary threshold: >5 meetings = core)
        core_size = sum(1 for a in self.attendees.values() if a.total_attendances > 5)
        peripheral_size = total_attendees - core_size
        
        # Influence concentration
        influence_scores = sorted([a.influence_score for a in self.attendees.values()], reverse=True)
        total_influence = sum(influence_scores)
        top_10_count = min(10, len(influence_scores))
        top_10_influence = sum(influence_scores[:top_10_count]) / total_influence * 100 if total_influence > 0 else 0.0
        
        steering_influence = sum(a.influence_score for a in self.attendees.values() if a.is_steering_committee)
        steering_pct = steering_influence / total_influence * 100 if total_influence > 0 else 0.0
        
        # Sector distribution
        sector_counts = {}
        for attendee in self.attendees.values():
            sector_counts[attendee.sector] = sector_counts.get(attendee.sector, 0) + 1
        
        dominant_sectors = sorted(
            [(sector, count / total_attendees * 100) for sector, count in sector_counts.items()],
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        return NetworkAnalysis(
            total_unique_attendees=total_attendees,
            total_meetings_analyzed=total_meetings,
            year_range=year_range,
            network_density=density,
            average_connections_per_attendee=avg_connections,
            core_network_size=core_size,
            peripheral_network_size=peripheral_size,
            top_10_influence_concentration=top_10_influence,
            steering_committee_influence=steering_pct,
            dominant_sectors=dominant_sectors,
            attendance_stability=0.75,  # Placeholder
            new_member_rate=0.15,  # Placeholder
        )
    
    def calculate_power_concentration(self) -> PowerConcentration:
        """Calculate power concentration metrics"""
        if not self.attendees:
            raise ValueError("No attendees to analyze")
        
        # Get influence scores
        influence_scores = sorted([a.influence_score for a in self.attendees.values()], reverse=True)
        total_influence = sum(influence_scores)
        
        # Calculate percentile concentrations
        n = len(influence_scores)
        top_1_pct = sum(influence_scores[:max(1, n // 100)]) / total_influence * 100 if total_influence > 0 else 0.0
        top_5_pct = sum(influence_scores[:max(1, n // 20)]) / total_influence * 100 if total_influence > 0 else 0.0
        top_10_pct = sum(influence_scores[:max(1, n // 10)]) / total_influence * 100 if total_influence > 0 else 0.0
        
        # Gini coefficient
        gini = self._calculate_gini(influence_scores)
        
        # Most influential
        top_individuals = sorted(
            [(a.name, a.influence_score) for a in self.attendees.values()],
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        # By institution
        inst_influence = {}
        for attendee in self.attendees.values():
            inst_influence[attendee.institution] = \
                inst_influence.get(attendee.institution, 0.0) + attendee.influence_score
        
        top_institutions = sorted(inst_influence.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # By country
        country_influence = {}
        for attendee in self.attendees.values():
            country_influence[attendee.country] = \
                country_influence.get(attendee.country, 0.0) + attendee.influence_score
        
        top_countries = sorted(country_influence.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Network centrality (simplified - would need full graph for accurate calculation)
        betweenness = sorted(
            [(a.name, len(self.attendance_records.get(a.name, AttendanceRecord("")).co_attendees))
             for a in self.attendees.values()],
            key=lambda x: x[1],
            reverse=True
        )[:10]
        
        degree = betweenness  # Simplified - same metric here
        
        return PowerConcentration(
            gini_coefficient=gini,
            top_1_percent_influence=top_1_pct,
            top_5_percent_influence=top_5_pct,
            top_10_percent_influence=top_10_pct,
            most_influential_individuals=top_individuals,
            most_influential_institutions=top_institutions,
            most_influential_countries=top_countries,
            highest_betweenness_centrality=betweenness,
            highest_degree_centrality=degree,
        )
    
    def _calculate_gini(self, values: List[float]) -> float:
        """Calculate Gini coefficient (0 = perfect equality, 1 = perfect inequality)"""
        if not values or len(values) == 0:
            return 0.0
        
        sorted_values = sorted(values)
        n = len(sorted_values)
        cumsum = 0
        
        for i, val in enumerate(sorted_values):
            cumsum += (i + 1) * val
        
        return (2 * cumsum) / (n * sum(sorted_values)) - (n + 1) / n if sum(sorted_values) > 0 else 0.0
    
    def identify_power_brokers(self, min_influence: float = 150.0) -> List[BilderbergAttendee]:
        """Identify key power brokers above influence threshold"""
        return sorted(
            [a for a in self.attendees.values() if a.influence_score >= min_influence],
            key=lambda x: x.influence_score,
            reverse=True
        )
    
    def map_institutional_connections(self, institution: str) -> Dict[str, List[str]]:
        """Map connections between an institution and others through shared attendees"""
        connections = {}
        
        # Find attendees from this institution
        inst_attendees = [a for a in self.attendees.values() if a.institution == institution]
        
        for attendee in inst_attendees:
            record = self.attendance_records.get(attendee.name)
            if not record:
                continue
            
            for co_attendee_name in record.co_attendees.keys():
                if co_attendee_name in self.attendees:
                    co_inst = self.attendees[co_attendee_name].institution
                    if co_inst != institution:
                        if co_inst not in connections:
                            connections[co_inst] = []
                        connections[co_inst].append(co_attendee_name)
        
        return connections
    
    def track_attendance_overlap(self, name1: str, name2: str) -> Dict[str, any]:
        """Analyze attendance overlap between two individuals"""
        if name1 not in self.attendance_records or name2 not in self.attendance_records:
            return {"error": "One or both attendees not found"}
        
        record1 = self.attendance_records[name1]
        record2 = self.attendance_records[name2]
        
        meetings1 = set(record1.meetings_attended)
        meetings2 = set(record2.meetings_attended)
        
        overlap = meetings1.intersection(meetings2)
        
        return {
            "name1": name1,
            "name2": name2,
            "meetings_together": len(overlap),
            "years_together": sorted(list(overlap)),
            "total_meetings_name1": len(meetings1),
            "total_meetings_name2": len(meetings2),
            "overlap_percentage": len(overlap) / min(len(meetings1), len(meetings2)) * 100 if min(len(meetings1), len(meetings2)) > 0 else 0.0,
        }
    
    def generate_network_intelligence_report(self) -> Dict[str, any]:
        """Generate comprehensive network intelligence report"""
        network_analysis = self.analyze_network()
        power_concentration = self.calculate_power_concentration()
        power_brokers = self.identify_power_brokers()
        
        return {
            "summary": {
                "total_attendees": network_analysis.total_unique_attendees,
                "total_meetings": network_analysis.total_meetings_analyzed,
                "year_range": network_analysis.year_range,
                "network_density": f"{network_analysis.network_density:.3f}",
                "oligarchic_risk": power_concentration.assess_oligarchic_risk(),
            },
            "power_concentration": {
                "gini_coefficient": f"{power_concentration.gini_coefficient:.3f}",
                "top_10_pct_influence": f"{power_concentration.top_10_percent_influence:.1f}%",
                "steering_committee_influence": f"{network_analysis.steering_committee_influence:.1f}%",
            },
            "top_power_brokers": [
                {"name": name, "influence": f"{score:.1f}"}
                for name, score in power_concentration.most_influential_individuals[:5]
            ],
            "dominant_institutions": [
                {"institution": inst, "influence": f"{score:.1f}"}
                for inst, score in power_concentration.most_influential_institutions[:5]
            ],
            "dominant_countries": [
                {"country": country, "influence": f"{score:.1f}"}
                for country, score in power_concentration.most_influential_countries[:5]
            ],
            "sector_distribution": [
                {"sector": sector.value, "percentage": f"{pct:.1f}%"}
                for sector, pct in network_analysis.dominant_sectors
            ],
            "network_structure": {
                "core_members": network_analysis.core_network_size,
                "peripheral_members": network_analysis.peripheral_network_size,
                "avg_connections": f"{network_analysis.average_connections_per_attendee:.1f}",
            },
        }
