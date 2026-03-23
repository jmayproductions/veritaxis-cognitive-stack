"""
Statecraft Analysis - Diplomatic Intelligence Module

Analyzes statecraft methods including:
- Soft power assessment and projection
- Influence operations tracking
- Public diplomacy campaigns
- Cultural diplomacy initiatives
- Information warfare and strategic communication

Based on SAGE Handbook of Diplomacy (2 soft power mentions, 21 statecraft, 6 influence)
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Set
import json


class SoftPowerDimension(Enum):
    """Dimensions of soft power"""
    CULTURAL = "cultural"
    POLITICAL = "political"
    ECONOMIC = "economic"
    EDUCATIONAL = "educational"
    TECHNOLOGICAL = "technological"
    HUMANITARIAN = "humanitarian"


class InfluenceMethod(Enum):
    """Methods of influence operations"""
    CULTURAL_EXCHANGE = "cultural_exchange"
    EDUCATIONAL_PROGRAMS = "educational_programs"
    MEDIA_CAMPAIGNS = "media_campaigns"
    DEVELOPMENT_AID = "development_aid"
    STRATEGIC_COMMUNICATION = "strategic_communication"
    INFORMATION_WARFARE = "information_warfare"


class DiplomacyChannel(Enum):
    """Public diplomacy channels"""
    STATE_MEDIA = "state_media"
    CULTURAL_INSTITUTES = "cultural_institutes"
    EDUCATIONAL_EXCHANGE = "educational_exchange"
    DEVELOPMENT_AGENCIES = "development_agencies"
    SOCIAL_MEDIA = "social_media"
    BROADCASTING = "broadcasting"


class CulturalAsset(Enum):
    """Types of cultural assets for diplomacy"""
    LANGUAGE = "language"
    ARTS = "arts"
    CINEMA = "cinema"
    MUSIC = "music"
    CUISINE = "cuisine"
    SPORTS = "sports"
    EDUCATION = "education"
    TECHNOLOGY = "technology"


@dataclass
class SoftPowerAssessment:
    """Soft power capability assessment"""
    country: str
    assessment_date: datetime
    dimensions: Dict[SoftPowerDimension, Decimal]  # Dimension -> score (0-100)
    cultural_assets: List[CulturalAsset]
    international_appeal: Decimal  # 0-100
    perception_scores: Dict[str, Decimal] = field(default_factory=dict)  # Country -> perception score
    global_influence_rank: Optional[int] = None
    
    def calculate_overall_soft_power(self) -> Decimal:
        """Calculate overall soft power score"""
        if not self.dimensions:
            return Decimal('0')
        
        total = sum(self.dimensions.values())
        return total / Decimal(str(len(self.dimensions)))
    
    def identify_strongest_dimensions(self, top_n: int = 3) -> List[SoftPowerDimension]:
        """Identify strongest soft power dimensions"""
        sorted_dimensions = sorted(self.dimensions.items(), key=lambda x: x[1], reverse=True)
        return [dim for dim, _ in sorted_dimensions[:top_n]]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'country': self.country,
            'assessment_date': self.assessment_date.isoformat(),
            'dimensions': {k.value: float(v) for k, v in self.dimensions.items()},
            'cultural_assets': [a.value for a in self.cultural_assets],
            'international_appeal': float(self.international_appeal),
            'perception_scores': {k: float(v) for k, v in self.perception_scores.items()},
            'global_influence_rank': self.global_influence_rank,
            'overall_soft_power': float(self.calculate_overall_soft_power())
        }


@dataclass
class InfluenceOperation:
    """Influence operation tracking"""
    operation_id: str
    country: str
    target_region: str
    method: InfluenceMethod
    start_date: datetime
    end_date: Optional[datetime]
    budget: Optional[Decimal] = None
    objectives: List[str] = field(default_factory=list)
    activities: List[Dict] = field(default_factory=list)
    success_metrics: Dict[str, Decimal] = field(default_factory=dict)
    effectiveness: Decimal = Decimal('0')
    
    def add_activity(self, activity_date: datetime, description: str, impact: Decimal):
        """Add activity to influence operation"""
        self.activities.append({
            'date': activity_date.isoformat(),
            'description': description,
            'impact': float(impact)
        })
    
    def assess_effectiveness(self) -> Decimal:
        """Assess overall operation effectiveness"""
        if not self.success_metrics:
            return Decimal('0')
        
        total = sum(self.success_metrics.values())
        return total / Decimal(str(len(self.success_metrics)))
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'operation_id': self.operation_id,
            'country': self.country,
            'target_region': self.target_region,
            'method': self.method.value,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'budget': float(self.budget) if self.budget else None,
            'objectives': self.objectives,
            'activities': self.activities,
            'success_metrics': {k: float(v) for k, v in self.success_metrics.items()},
            'effectiveness': float(self.assess_effectiveness())
        }


@dataclass
class PublicDiplomacy:
    """Public diplomacy campaign"""
    campaign_id: str
    country: str
    target_audience: str
    channels: List[DiplomacyChannel]
    messaging_themes: List[str]
    launch_date: datetime
    duration_days: int
    reach_metrics: Dict[str, int] = field(default_factory=dict)  # Channel -> reach
    engagement_score: Decimal = Decimal('0')
    perception_change: Optional[Decimal] = None  # Before/after perception shift
    
    def calculate_total_reach(self) -> int:
        """Calculate total campaign reach"""
        return sum(self.reach_metrics.values())
    
    def assess_campaign_performance(self) -> str:
        """Assess overall campaign performance"""
        if self.engagement_score > Decimal('80'):
            return "Highly successful"
        elif self.engagement_score > Decimal('60'):
            return "Successful"
        elif self.engagement_score > Decimal('40'):
            return "Moderate success"
        else:
            return "Limited success"
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'campaign_id': self.campaign_id,
            'country': self.country,
            'target_audience': self.target_audience,
            'channels': [c.value for c in self.channels],
            'messaging_themes': self.messaging_themes,
            'launch_date': self.launch_date.isoformat(),
            'duration_days': self.duration_days,
            'reach_metrics': self.reach_metrics,
            'total_reach': self.calculate_total_reach(),
            'engagement_score': float(self.engagement_score),
            'perception_change': float(self.perception_change) if self.perception_change else None,
            'performance_assessment': self.assess_campaign_performance()
        }


@dataclass
class CulturalDiplomacy:
    """Cultural diplomacy initiative"""
    initiative_id: str
    country: str
    cultural_assets: List[CulturalAsset]
    partner_countries: List[str]
    programs: List[str]
    start_date: datetime
    participants: int = 0
    cultural_centers: int = 0
    exchange_students: int = 0
    impact_score: Decimal = Decimal('0')
    
    def calculate_cultural_reach(self) -> Decimal:
        """Calculate cultural diplomacy reach"""
        reach = Decimal(str(self.participants)) + (Decimal(str(self.cultural_centers)) * Decimal('100'))
        reach += Decimal(str(self.exchange_students)) * Decimal('50')
        return reach
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'initiative_id': self.initiative_id,
            'country': self.country,
            'cultural_assets': [a.value for a in self.cultural_assets],
            'partner_countries': self.partner_countries,
            'programs': self.programs,
            'start_date': self.start_date.isoformat(),
            'participants': self.participants,
            'cultural_centers': self.cultural_centers,
            'exchange_students': self.exchange_students,
            'impact_score': float(self.impact_score),
            'cultural_reach': float(self.calculate_cultural_reach())
        }


class StatecraftAnalyzer:
    """
    Analyzes statecraft methods and soft power projection
    
    Capabilities:
    - Assess soft power capabilities
    - Track influence operations
    - Monitor public diplomacy campaigns
    - Analyze cultural diplomacy initiatives
    - Measure perception changes
    """
    
    def __init__(self):
        """Initialize statecraft analyzer"""
        self.soft_power_assessments: Dict[str, SoftPowerAssessment] = {}
        self.influence_operations: Dict[str, InfluenceOperation] = {}
        self.public_diplomacy_campaigns: Dict[str, PublicDiplomacy] = {}
        self.cultural_initiatives: Dict[str, CulturalDiplomacy] = {}
    
    def assess_soft_power(
        self,
        country: str,
        dimensions: Dict[SoftPowerDimension, Decimal],
        cultural_assets: List[CulturalAsset],
        international_appeal: Decimal
    ) -> SoftPowerAssessment:
        """
        Assess country's soft power capabilities
        
        Args:
            country: Country name
            dimensions: Soft power dimension scores
            cultural_assets: Available cultural assets
            international_appeal: Overall international appeal score
        
        Returns:
            SoftPowerAssessment with analysis
        """
        assessment = SoftPowerAssessment(
            country=country,
            assessment_date=datetime.now(),
            dimensions=dimensions,
            cultural_assets=cultural_assets,
            international_appeal=international_appeal
        )
        
        self.soft_power_assessments[country] = assessment
        return assessment
    
    def track_influence_operation(
        self,
        operation_id: str,
        country: str,
        target_region: str,
        method: InfluenceMethod,
        objectives: List[str]
    ) -> InfluenceOperation:
        """Track influence operation"""
        operation = InfluenceOperation(
            operation_id=operation_id,
            country=country,
            target_region=target_region,
            method=method,
            start_date=datetime.now(),
            end_date=None,
            objectives=objectives
        )
        
        self.influence_operations[operation_id] = operation
        return operation
    
    def launch_public_diplomacy_campaign(
        self,
        campaign_id: str,
        country: str,
        target_audience: str,
        channels: List[DiplomacyChannel],
        messaging_themes: List[str],
        duration_days: int
    ) -> PublicDiplomacy:
        """Launch public diplomacy campaign"""
        campaign = PublicDiplomacy(
            campaign_id=campaign_id,
            country=country,
            target_audience=target_audience,
            channels=channels,
            messaging_themes=messaging_themes,
            launch_date=datetime.now(),
            duration_days=duration_days
        )
        
        self.public_diplomacy_campaigns[campaign_id] = campaign
        return campaign
    
    def create_cultural_initiative(
        self,
        initiative_id: str,
        country: str,
        cultural_assets: List[CulturalAsset],
        partner_countries: List[str],
        programs: List[str]
    ) -> CulturalDiplomacy:
        """Create cultural diplomacy initiative"""
        initiative = CulturalDiplomacy(
            initiative_id=initiative_id,
            country=country,
            cultural_assets=cultural_assets,
            partner_countries=partner_countries,
            programs=programs,
            start_date=datetime.now()
        )
        
        self.cultural_initiatives[initiative_id] = initiative
        return initiative
    
    def compare_soft_power(self, countries: List[str]) -> Dict:
        """Compare soft power of multiple countries"""
        assessments = [self.soft_power_assessments[c] for c in countries if c in self.soft_power_assessments]
        
        if not assessments:
            return {}
        
        rankings = sorted(assessments, key=lambda a: a.calculate_overall_soft_power(), reverse=True)
        
        return {
            'countries': countries,
            'rankings': [{'country': a.country, 'score': float(a.calculate_overall_soft_power())} for a in rankings],
            'strongest_overall': rankings[0].country if rankings else None,
            'average_soft_power': float(sum(a.calculate_overall_soft_power() for a in assessments) / len(assessments))
        }
    
    def to_json(self, data_type: str, data_id: str) -> str:
        """Export statecraft data to JSON"""
        data_map = {
            'soft_power': self.soft_power_assessments,
            'influence': self.influence_operations,
            'public_diplomacy': self.public_diplomacy_campaigns,
            'cultural': self.cultural_initiatives
        }
        
        if data_type not in data_map or data_id not in data_map[data_type]:
            return "{}"
        
        return json.dumps(data_map[data_type][data_id].to_dict(), indent=2)


# Demo function
def demonstrate_statecraft_analysis():
    """Demonstrate statecraft analysis capabilities"""
    print("="*80)
    print("STATECRAFT ANALYSIS DEMONSTRATION")
    print("="*80)
    
    analyzer = StatecraftAnalyzer()
    
    # Assess US soft power
    us_assessment = analyzer.assess_soft_power(
        country="United States",
        dimensions={
            SoftPowerDimension.CULTURAL: Decimal('85.0'),
            SoftPowerDimension.POLITICAL: Decimal('75.0'),
            SoftPowerDimension.ECONOMIC: Decimal('90.0'),
            SoftPowerDimension.EDUCATIONAL: Decimal('95.0'),
            SoftPowerDimension.TECHNOLOGICAL: Decimal('95.0'),
        },
        cultural_assets=[
            CulturalAsset.CINEMA,
            CulturalAsset.MUSIC,
            CulturalAsset.TECHNOLOGY,
            CulturalAsset.EDUCATION
        ],
        international_appeal=Decimal('80.0')
    )
    
    us_assessment.perception_scores = {
        "Europe": Decimal('75.0'),
        "Asia": Decimal('70.0'),
        "Latin America": Decimal('65.0')
    }
    us_assessment.global_influence_rank = 1
    
    print(f"\nSoft Power Assessment: {us_assessment.country}")
    print(f"Overall Score: {us_assessment.calculate_overall_soft_power()}%")
    print(f"International Appeal: {us_assessment.international_appeal}%")
    print(f"Global Influence Rank: #{us_assessment.global_influence_rank}")
    print(f"\nStrongest Dimensions:")
    for dim in us_assessment.identify_strongest_dimensions(3):
        print(f"  - {dim.value}: {us_assessment.dimensions[dim]}%")
    print(f"\nCultural Assets: {', '.join([a.value for a in us_assessment.cultural_assets])}")
    
    # Track influence operation
    operation = analyzer.track_influence_operation(
        operation_id="EDUCATIONAL_PARTNERSHIP_AFRICA",
        country="United States",
        target_region="Sub-Saharan Africa",
        method=InfluenceMethod.EDUCATIONAL_PROGRAMS,
        objectives=["Increase US favorability", "Build educational partnerships", "Counter competing influence"]
    )
    
    operation.budget = Decimal('50000000')  # $50M
    operation.add_activity(datetime.now(), "Scholarship program launch", Decimal('75.0'))
    operation.add_activity(datetime.now(), "University partnerships established", Decimal('80.0'))
    operation.success_metrics = {
        "Scholarships awarded": Decimal('85.0'),
        "Universities partnered": Decimal('70.0'),
        "Student satisfaction": Decimal('90.0')
    }
    
    print(f"\nInfluence Operation: {operation.operation_id}")
    print(f"Country: {operation.country}")
    print(f"Target: {operation.target_region}")
    print(f"Method: {operation.method.value}")
    print(f"Budget: ${operation.budget:,.0f}")
    print(f"Objectives: {len(operation.objectives)}")
    print(f"Activities: {len(operation.activities)}")
    print(f"Effectiveness: {operation.assess_effectiveness()}%")
    
    # Launch public diplomacy campaign
    campaign = analyzer.launch_public_diplomacy_campaign(
        campaign_id="DEMOCRACY_VALUES_2025",
        country="United States",
        target_audience="Global youth",
        channels=[
            DiplomacyChannel.SOCIAL_MEDIA,
            DiplomacyChannel.BROADCASTING,
            DiplomacyChannel.CULTURAL_INSTITUTES
        ],
        messaging_themes=["Democratic values", "Human rights", "Innovation", "Freedom"],
        duration_days=180
    )
    
    campaign.reach_metrics = {
        "Social media impressions": 50000000,
        "Broadcast viewers": 15000000,
        "Cultural event attendees": 500000
    }
    campaign.engagement_score = Decimal('75.0')
    campaign.perception_change = Decimal('12.0')  # +12% favorability
    
    print(f"\nPublic Diplomacy Campaign: {campaign.campaign_id}")
    print(f"Country: {campaign.country}")
    print(f"Target Audience: {campaign.target_audience}")
    print(f"Channels: {', '.join([c.value for c in campaign.channels])}")
    print(f"Duration: {campaign.duration_days} days")
    print(f"Total Reach: {campaign.calculate_total_reach():,}")
    print(f"Engagement Score: {campaign.engagement_score}%")
    print(f"Perception Change: +{campaign.perception_change}%")
    print(f"Performance: {campaign.assess_campaign_performance()}")
    
    # Create cultural initiative
    initiative = analyzer.create_cultural_initiative(
        initiative_id="CULTURAL_CENTERS_ASIA",
        country="United States",
        cultural_assets=[CulturalAsset.LANGUAGE, CulturalAsset.ARTS, CulturalAsset.EDUCATION],
        partner_countries=["Japan", "South Korea", "India", "Vietnam"],
        programs=["English language teaching", "American culture courses", "Student exchange"]
    )
    
    initiative.cultural_centers = 12
    initiative.exchange_students = 5000
    initiative.participants = 25000
    initiative.impact_score = Decimal('82.0')
    
    print(f"\nCultural Diplomacy Initiative: {initiative.initiative_id}")
    print(f"Country: {initiative.country}")
    print(f"Partner Countries: {', '.join(initiative.partner_countries)}")
    print(f"Cultural Centers: {initiative.cultural_centers}")
    print(f"Exchange Students: {initiative.exchange_students:,}")
    print(f"Total Participants: {initiative.participants:,}")
    print(f"Cultural Reach Score: {initiative.calculate_cultural_reach():,.0f}")
    print(f"Impact Score: {initiative.impact_score}%")
    
    print("\n" + "="*80)
    print("Statecraft analysis operational - soft power and influence tracked")
    print("="*80)


if __name__ == "__main__":
    demonstrate_statecraft_analysis()
