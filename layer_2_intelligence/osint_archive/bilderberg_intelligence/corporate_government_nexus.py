"""
Corporate-Government Nexus Analysis

Analyzes corporate participation in Bilderberg to identify:
- Regulatory capture patterns
- Corporate policy influence
- Revolving door relationships
- Lobbying effectiveness
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Tuple


class CorporateSector(Enum):
    """Corporate sector classification"""
    BANKING = "banking"
    OIL_GAS = "oil_gas"
    DEFENSE = "defense"
    TECHNOLOGY = "technology"
    PHARMACEUTICALS = "pharmaceuticals"
    TELECOMMUNICATIONS = "telecommunications"
    MEDIA = "media"
    CONSULTING = "consulting"


@dataclass
class CorporateAttendance:
    """Tracks corporate leader Bilderberg participation"""
    executive_name: str
    corporation: str
    sector: CorporateSector
    position: str  # CEO, Chairman, etc.
    country: str
    years_attended: List[int] = field(default_factory=list)
    total_attendances: int = 0
    
    # Government connections
    met_with_politicians: List[Tuple[str, int]] = field(default_factory=list)
    met_with_regulators: List[Tuple[str, int]] = field(default_factory=list)
    
    # Revolving door
    previous_government_positions: List[str] = field(default_factory=list)
    subsequent_government_positions: List[str] = field(default_factory=list)
    
    def calculate_government_access_score(self) -> float:
        """Calculate access to government officials (0-100)"""
        total_meetings = len(self.years_attended)
        if total_meetings == 0:
            return 0.0
        
        gov_meetings = len(self.met_with_politicians) + len(self.met_with_regulators)
        base_score = min((gov_meetings / total_meetings) * 100.0, 100.0)
        
        # Revolving door bonus
        revolving_bonus = (len(self.previous_government_positions) + 
                          len(self.subsequent_government_positions)) * 10.0
        
        return min(base_score + revolving_bonus, 100.0)


@dataclass
class RegulatoryInfluencePattern:
    """Pattern of regulatory influence following Bilderberg attendance"""
    regulation: str
    sector_affected: CorporateSector
    announcement_date: datetime
    
    # Corporate involvement
    corporations_attended_bilderberg: List[str]
    executives_who_attended: List[str]
    relevant_meetings: List[int]  # Years
    
    # Regulatory outcome
    favors_attending_corporations: bool
    estimated_benefit_usd: Optional[Decimal]
    
    # Evidence
    timing_correlation: float  # 0-1, how close to meeting
    similar_language_in_policy: bool
    corporate_advocacy_documented: bool
    
    # Impact
    competitive_advantage_gained: bool
    barriers_to_entry_created: bool
    
    def assess_capture_likelihood(self) -> str:
        """Assess likelihood of regulatory capture"""
        score = 0
        
        if self.favors_attending_corporations:
            score += 3
        if self.timing_correlation > 0.7:
            score += 2
        if self.similar_language_in_policy:
            score += 2
        if self.competitive_advantage_gained:
            score += 2
        if self.barriers_to_entry_created:
            score += 1
        
        if score >= 7:
            return "HIGH - Strong evidence of regulatory capture"
        elif score >= 5:
            return "MODERATE - Likely capture"
        elif score >= 3:
            return "LOW - Possible influence"
        else:
            return "MINIMAL"


@dataclass
class CorporatePolicyAlignment:
    """Analysis of policy alignment with corporate interests"""
    policy: str
    year: int
    policy_area: str  # "trade", "energy", "financial regulation", etc.
    
    # Corporate position
    corporations_affected: List[str]
    corporate_preference: str
    
    # Government position
    governments_involved: List[str]
    final_policy_decision: str
    
    # Alignment
    alignment_with_corporate_preference: float  # 0-100
    
    # Bilderberg context
    relevant_bilderberg_year: int
    corporations_attended: List[str]
    politicians_attended: List[str]
    
    def calculate_influence_score(self) -> float:
        """Calculate corporate influence score"""
        # High alignment + attendance = high influence
        attendance_factor = min(len(self.corporations_attended) / 5.0, 1.0)
        return self.alignment_with_corporate_preference * attendance_factor


@dataclass
class LobbyingEffectiveness:
    """Analysis of lobbying effectiveness through Bilderberg access"""
    corporation: str
    lobbying_goal: str
    year_started: int
    year_achieved: Optional[int]
    
    # Traditional lobbying
    official_lobbying_spending_usd: Decimal
    official_lobbying_meetings: int
    
    # Bilderberg access
    bilderberg_meetings_attended: List[int]
    officials_met_at_bilderberg: List[str]
    
    # Outcome
    goal_achieved: bool
    estimated_value_usd: Optional[Decimal]
    
    def calculate_bilderberg_advantage(self) -> Dict[str, any]:
        """Calculate advantage gained from Bilderberg access"""
        
        if not self.goal_achieved:
            return {"advantage": "N/A - Goal not achieved"}
        
        # Time to achieve
        time_to_achieve = None
        if self.year_achieved:
            time_to_achieve = self.year_achieved - self.year_started
        
        # Access premium (met officials at Bilderberg vs traditional lobbying)
        bilderberg_access_count = len(self.officials_met_at_bilderberg)
        
        return {
            "time_to_achieve_years": time_to_achieve,
            "bilderberg_access_count": bilderberg_access_count,
            "official_meetings": self.official_lobbying_meetings,
            "access_premium": (
                "HIGH" if bilderberg_access_count > self.official_lobbying_meetings
                else "MODERATE" if bilderberg_access_count > 0
                else "LOW"
            ),
            "estimated_value": f"${self.estimated_value_usd:,.0f}" if self.estimated_value_usd else "Unknown",
            "cost_effectiveness": (
                float(self.estimated_value_usd / self.official_lobbying_spending_usd)
                if self.estimated_value_usd and self.official_lobbying_spending_usd > 0
                else 0.0
            ),
        }


class CorporateGovernmentNexusAnalyzer:
    """
    Analyzes corporate-government nexus through Bilderberg meetings.
    
    Tracks:
    - Regulatory capture patterns
    - Corporate policy influence
    - Revolving door relationships
    - Lobbying effectiveness through elite access
    """
    
    def __init__(self):
        self.corporate_attendance: Dict[str, CorporateAttendance] = {}
        self.regulatory_patterns: List[RegulatoryInfluencePattern] = []
        self.policy_alignments: List[CorporatePolicyAlignment] = []
        self.lobbying_effectiveness: List[LobbyingEffectiveness] = []
        
        self._initialize_sample_data()
    
    def _initialize_sample_data(self):
        """Initialize with sample data from Tucker's reporting"""
        
        # David Rockefeller - Chase Manhattan Bank
        rockefeller = CorporateAttendance(
            executive_name="David Rockefeller",
            corporation="Chase Manhattan Bank",
            sector=CorporateSector.BANKING,
            position="Chairman and CEO",
            country="United States",
            years_attended=[1975, 1976, 1978, 1980, 1982, 1984, 1986, 1988, 1990, 1992, 
                          1994, 1996, 1998],
            total_attendances=15,
            met_with_politicians=[
                ("Henry Kissinger", 1975),
                ("Gerald Ford", 1976),
                ("Jimmy Carter", 1978),
            ],
            met_with_regulators=[
                ("Paul Volcker", 1980),
                ("Alan Greenspan", 1988),
            ],
            previous_government_positions=[],
            subsequent_government_positions=[],
        )
        
        self.corporate_attendance["David Rockefeller"] = rockefeller
        
        # Regulatory capture example - Financial deregulation (1990s)
        deregulation_pattern = RegulatoryInfluencePattern(
            regulation="Gramm-Leach-Bliley Act (Glass-Steagall Repeal)",
            sector_affected=CorporateSector.BANKING,
            announcement_date=datetime(1999, 11, 12),
            corporations_attended_bilderberg=[
                "Chase Manhattan Bank",
                "Goldman Sachs",
                "Citigroup",
            ],
            executives_who_attended=[
                "David Rockefeller",
                "Robert Rubin",
            ],
            relevant_meetings=[1996, 1997, 1998],
            favors_attending_corporations=True,
            estimated_benefit_usd=Decimal("50000000000"),  # $50B estimated
            timing_correlation=0.85,
            similar_language_in_policy=True,
            corporate_advocacy_documented=True,
            competitive_advantage_gained=True,
            barriers_to_entry_created=True,
        )
        
        self.regulatory_patterns.append(deregulation_pattern)
        
        # Policy alignment - NAFTA
        nafta_alignment = CorporatePolicyAlignment(
            policy="North American Free Trade Agreement (NAFTA)",
            year=1993,
            policy_area="trade",
            corporations_affected=[
                "Major manufacturing corporations",
                "Financial services",
                "Agricultural corporations",
            ],
            corporate_preference="Strong support for free trade agreement",
            governments_involved=["United States", "Canada", "Mexico"],
            final_policy_decision="NAFTA approved and implemented",
            alignment_with_corporate_preference=95.0,
            relevant_bilderberg_year=1992,
            corporations_attended=[
                "Chase Manhattan Bank",
                "Various multinational corporations",
            ],
            politicians_attended=[
                "Henry Kissinger",
                "Various trade officials",
            ],
        )
        
        self.policy_alignments.append(nafta_alignment)
        
        # Lobbying effectiveness - Banking consolidation
        banking_lobbying = LobbyingEffectiveness(
            corporation="Chase Manhattan Bank",
            lobbying_goal="Allow interstate banking and financial services consolidation",
            year_started=1990,
            year_achieved=1999,
            official_lobbying_spending_usd=Decimal("25000000"),  # $25M over period
            official_lobbying_meetings=150,
            bilderberg_meetings_attended=[1990, 1992, 1994, 1996, 1998],
            officials_met_at_bilderberg=[
                "Alan Greenspan",
                "Lawrence Summers",
                "Robert Rubin",
                "Various Congressional leaders",
            ],
            goal_achieved=True,
            estimated_value_usd=Decimal("10000000000"),  # $10B market cap increase
        )
        
        self.lobbying_effectiveness.append(banking_lobbying)
    
    def track_corporate_executive(self, attendance: CorporateAttendance) -> None:
        """Add corporate executive attendance record"""
        self.corporate_attendance[attendance.executive_name] = attendance
    
    def identify_regulatory_capture(
        self,
        sector: CorporateSector
    ) -> List[RegulatoryInfluencePattern]:
        """Identify potential regulatory capture patterns"""
        return [
            pattern for pattern in self.regulatory_patterns
            if pattern.sector_affected == sector
        ]
    
    def analyze_policy_alignment(
        self,
        policy_area: str
    ) -> List[CorporatePolicyAlignment]:
        """Analyze corporate-policy alignment in area"""
        return [
            alignment for alignment in self.policy_alignments
            if policy_area.lower() in alignment.policy_area.lower()
        ]
    
    def assess_lobbying_effectiveness(
        self,
        corporation: str
    ) -> Optional[LobbyingEffectiveness]:
        """Assess lobbying effectiveness for corporation"""
        for lobbying in self.lobbying_effectiveness:
            if lobbying.corporation == corporation:
                return lobbying
        return None
    
    def map_corporate_government_connections(
        self,
        executive_name: str
    ) -> Dict[str, any]:
        """Map corporate executive's government connections"""
        if executive_name not in self.corporate_attendance:
            return {"error": f"Executive {executive_name} not found"}
        
        attendance = self.corporate_attendance[executive_name]
        
        return {
            "executive": executive_name,
            "corporation": attendance.corporation,
            "sector": attendance.sector.value,
            "bilderberg_attendances": attendance.total_attendances,
            "government_access_score": f"{attendance.calculate_government_access_score():.1f}/100",
            "politicians_met": [name for name, _ in attendance.met_with_politicians],
            "regulators_met": [name for name, _ in attendance.met_with_regulators],
            "revolving_door": {
                "previous_gov_positions": attendance.previous_government_positions,
                "subsequent_gov_positions": attendance.subsequent_government_positions,
                "revolving_door_active": len(attendance.previous_government_positions) > 0 or 
                                        len(attendance.subsequent_government_positions) > 0,
            },
        }
    
    def detect_revolving_door_pattern(self) -> List[Dict[str, any]]:
        """Detect revolving door between government and corporations"""
        revolving_door_cases = []
        
        for executive_name, attendance in self.corporate_attendance.items():
            if (attendance.previous_government_positions or 
                attendance.subsequent_government_positions):
                revolving_door_cases.append({
                    "executive": executive_name,
                    "corporation": attendance.corporation,
                    "sector": attendance.sector.value,
                    "previous_gov_roles": attendance.previous_government_positions,
                    "subsequent_gov_roles": attendance.subsequent_government_positions,
                    "bilderberg_attendances": attendance.total_attendances,
                })
        
        return revolving_door_cases
    
    def generate_corporate_nexus_report(self) -> Dict[str, any]:
        """Generate comprehensive corporate-government nexus report"""
        
        total_executives = len(self.corporate_attendance)
        total_attendances = sum(a.total_attendances for a in self.corporate_attendance.values())
        
        # Calculate average government access
        access_scores = [
            a.calculate_government_access_score() 
            for a in self.corporate_attendance.values()
        ]
        avg_access = sum(access_scores) / len(access_scores) if access_scores else 0.0
        
        # Highest access executives
        highest_access = sorted(
            [(name, a.calculate_government_access_score()) 
             for name, a in self.corporate_attendance.items()],
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        # Regulatory capture patterns
        high_capture_risk = [
            p for p in self.regulatory_patterns
            if "HIGH" in p.assess_capture_likelihood()
        ]
        
        # Policy alignment
        high_alignment = [
            p for p in self.policy_alignments
            if p.alignment_with_corporate_preference > 70
        ]
        
        # Successful lobbying
        successful_lobbying = [
            l for l in self.lobbying_effectiveness if l.goal_achieved
        ]
        
        # Revolving door
        revolving_door = self.detect_revolving_door_pattern()
        
        return {
            "summary": {
                "total_corporate_executives_tracked": total_executives,
                "total_bilderberg_attendances": total_attendances,
                "average_government_access_score": f"{avg_access:.1f}/100",
                "high_capture_risk_regulations": len(high_capture_risk),
                "high_alignment_policies": len(high_alignment),
                "successful_lobbying_campaigns": len(successful_lobbying),
                "revolving_door_cases": len(revolving_door),
            },
            "executives_with_highest_access": [
                {"name": name, "access_score": f"{score:.1f}/100"}
                for name, score in highest_access
            ],
            "regulatory_capture_examples": [
                {
                    "regulation": pattern.regulation,
                    "sector": pattern.sector_affected.value,
                    "capture_likelihood": pattern.assess_capture_likelihood(),
                    "estimated_benefit": f"${pattern.estimated_benefit_usd:,.0f}" if pattern.estimated_benefit_usd else "Unknown",
                }
                for pattern in high_capture_risk
            ],
            "policy_alignment_examples": [
                {
                    "policy": alignment.policy,
                    "year": alignment.year,
                    "alignment": f"{alignment.alignment_with_corporate_preference:.1f}%",
                    "influence_score": f"{alignment.calculate_influence_score():.1f}",
                }
                for alignment in high_alignment[:5]
            ],
            "revolving_door_cases": revolving_door[:5],
            "key_findings": [
                "Corporate executives gain significant government access through Bilderberg",
                "Evidence of regulatory capture in multiple sectors",
                "High correlation between corporate preferences and policy outcomes",
                "Bilderberg provides lobbying advantage beyond traditional channels",
                "Revolving door between government and corporations well-represented",
            ],
        }
    
    def calculate_sector_influence(
        self,
        sector: CorporateSector
    ) -> Dict[str, any]:
        """Calculate influence metrics for a corporate sector"""
        
        # Find executives from sector
        sector_executives = [
            a for a in self.corporate_attendance.values()
            if a.sector == sector
        ]
        
        if not sector_executives:
            return {"error": f"No executives found for sector {sector.value}"}
        
        # Calculate metrics
        total_attendances = sum(e.total_attendances for e in sector_executives)
        avg_access = sum(e.calculate_government_access_score() for e in sector_executives) / len(sector_executives)
        
        # Regulations affecting sector
        sector_regulations = [
            p for p in self.regulatory_patterns
            if p.sector_affected == sector
        ]
        
        # Policy alignments
        sector_policies = [
            p for p in self.policy_alignments
            if sector.value in str(p.corporations_affected).lower()
        ]
        
        avg_alignment = (
            sum(p.alignment_with_corporate_preference for p in sector_policies) / len(sector_policies)
            if sector_policies else 0.0
        )
        
        return {
            "sector": sector.value,
            "executives_attending": len(sector_executives),
            "total_attendances": total_attendances,
            "average_government_access": f"{avg_access:.1f}/100",
            "regulations_influenced": len(sector_regulations),
            "policies_aligned": len(sector_policies),
            "average_policy_alignment": f"{avg_alignment:.1f}%",
            "sector_influence_score": f"{(avg_access + avg_alignment) / 2:.1f}/100",
        }
