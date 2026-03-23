"""
Foreign Policy Analysis - Diplomatic Intelligence Module

Analyzes foreign policy frameworks including:
- Policy framework identification and classification
- Strategic interests mapping
- Bilateral and multilateral relations
- Alliance network analysis
- Policy coherence and consistency tracking

Based on SAGE Handbook of Diplomacy (46 foreign policy mentions, 66 international relations)
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Set
import json


class PolicyType(Enum):
    """Types of foreign policies"""
    ECONOMIC = "economic"
    SECURITY = "security"
    HUMANITARIAN = "humanitarian"
    TRADE = "trade"
    DEFENSE = "defense"
    CULTURAL = "cultural"
    ENERGY = "energy"
    CLIMATE = "climate"
    HUMAN_RIGHTS = "human_rights"


class InterestCategory(Enum):
    """Categories of strategic interests"""
    VITAL = "vital"
    IMPORTANT = "important"
    PERIPHERAL = "peripheral"
    ASPIRATIONAL = "aspirational"


class RelationType(Enum):
    """Types of international relations"""
    ALLIANCE = "alliance"
    PARTNERSHIP = "partnership"
    NEUTRAL = "neutral"
    RIVALRY = "rivalry"
    HOSTILE = "hostile"


class AllianceStrength(Enum):
    """Strength of alliance relationships"""
    TREATY_BOUND = "treaty_bound"
    STRONG = "strong"
    MODERATE = "moderate"
    WEAK = "weak"
    DORMANT = "dormant"


@dataclass
class StrategicInterest:
    """Strategic interest in foreign policy"""
    interest_id: str
    category: InterestCategory
    description: str
    geographic_scope: List[str]
    policy_areas: List[PolicyType]
    priority: Decimal  # 0-100
    threats: List[str] = field(default_factory=list)
    opportunities: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'interest_id': self.interest_id,
            'category': self.category.value,
            'description': self.description,
            'geographic_scope': self.geographic_scope,
            'policy_areas': [p.value for p in self.policy_areas],
            'priority': float(self.priority),
            'threats': self.threats,
            'opportunities': self.opportunities
        }


@dataclass
class BilateralRelation:
    """Bilateral diplomatic relationship"""
    country_a: str
    country_b: str
    relation_type: RelationType
    established_date: datetime
    key_agreements: List[str]
    trade_volume: Optional[Decimal] = None
    diplomatic_incidents: List[Dict] = field(default_factory=list)
    cooperation_areas: List[str] = field(default_factory=list)
    friction_points: List[str] = field(default_factory=list)
    relationship_trajectory: str = "stable"
    
    def assess_relationship_health(self) -> Decimal:
        """Assess overall health of bilateral relationship"""
        base_score = {
            RelationType.ALLIANCE: Decimal('90'),
            RelationType.PARTNERSHIP: Decimal('70'),
            RelationType.NEUTRAL: Decimal('50'),
            RelationType.RIVALRY: Decimal('30'),
            RelationType.HOSTILE: Decimal('10')
        }[self.relation_type]
        
        # Adjust for incidents and cooperation
        incident_penalty = len(self.diplomatic_incidents) * Decimal('5')
        cooperation_bonus = len(self.cooperation_areas) * Decimal('3')
        
        score = base_score - incident_penalty + cooperation_bonus
        return max(Decimal('0'), min(Decimal('100'), score))
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'country_a': self.country_a,
            'country_b': self.country_b,
            'relation_type': self.relation_type.value,
            'established_date': self.established_date.isoformat(),
            'key_agreements': self.key_agreements,
            'trade_volume': float(self.trade_volume) if self.trade_volume else None,
            'diplomatic_incidents': self.diplomatic_incidents,
            'cooperation_areas': self.cooperation_areas,
            'friction_points': self.friction_points,
            'relationship_trajectory': self.relationship_trajectory,
            'health_score': float(self.assess_relationship_health())
        }


@dataclass
class MultilateralRelation:
    """Multilateral diplomatic relationship or forum"""
    forum_name: str
    member_states: List[str]
    established_date: datetime
    purpose: str
    decision_making: str
    key_achievements: List[str] = field(default_factory=list)
    current_issues: List[str] = field(default_factory=list)
    internal_divisions: Dict[str, List[str]] = field(default_factory=dict)
    effectiveness_score: Decimal = Decimal('70.0')
    
    def identify_voting_blocs(self) -> Dict[str, List[str]]:
        """Identify voting blocs within multilateral forum"""
        # Simplified bloc identification
        return self.internal_divisions
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'forum_name': self.forum_name,
            'member_states': self.member_states,
            'established_date': self.established_date.isoformat(),
            'purpose': self.purpose,
            'decision_making': self.decision_making,
            'key_achievements': self.key_achievements,
            'current_issues': self.current_issues,
            'internal_divisions': self.internal_divisions,
            'effectiveness_score': float(self.effectiveness_score)
        }


@dataclass
class AllianceNetwork:
    """Network of alliance relationships"""
    alliance_name: str
    alliance_type: PolicyType
    core_members: List[str]
    associate_members: List[str]
    strength: AllianceStrength
    treaty_text: Optional[str]
    mutual_obligations: List[str] = field(default_factory=list)
    joint_operations: List[Dict] = field(default_factory=list)
    cohesion_score: Decimal = Decimal('80.0')
    
    def calculate_network_centrality(self) -> Dict[str, Decimal]:
        """Calculate centrality of each member in alliance network"""
        # Simplified centrality calculation
        centrality = {}
        for member in self.core_members:
            centrality[member] = Decimal('90.0')
        for member in self.associate_members:
            centrality[member] = Decimal('50.0')
        return centrality
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'alliance_name': self.alliance_name,
            'alliance_type': self.alliance_type.value,
            'core_members': self.core_members,
            'associate_members': self.associate_members,
            'strength': self.strength.value,
            'treaty_text': self.treaty_text,
            'mutual_obligations': self.mutual_obligations,
            'joint_operations': self.joint_operations,
            'cohesion_score': float(self.cohesion_score)
        }


@dataclass
class PolicyFramework:
    """Complete foreign policy framework"""
    country: str
    policy_document: str
    adoption_date: datetime
    strategic_interests: List[StrategicInterest] = field(default_factory=list)
    bilateral_relations: List[BilateralRelation] = field(default_factory=list)
    multilateral_memberships: List[MultilateralRelation] = field(default_factory=list)
    alliances: List[AllianceNetwork] = field(default_factory=list)
    policy_principles: List[str] = field(default_factory=list)
    
    def get_highest_priority_interests(self, top_n: int = 3) -> List[StrategicInterest]:
        """Get highest priority strategic interests"""
        sorted_interests = sorted(self.strategic_interests, key=lambda x: x.priority, reverse=True)
        return sorted_interests[:top_n]
    
    def assess_policy_coherence(self) -> Decimal:
        """Assess coherence of foreign policy framework"""
        # Check for conflicting interests
        vital_interests = [i for i in self.strategic_interests if i.category == InterestCategory.VITAL]
        
        # Simple coherence metric
        if len(vital_interests) > 5:
            return Decimal('60.0')  # Too many vital interests = incoherent
        elif len(vital_interests) == 0:
            return Decimal('40.0')  # No clear priorities
        else:
            return Decimal('85.0')  # Focused and coherent
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'country': self.country,
            'policy_document': self.policy_document,
            'adoption_date': self.adoption_date.isoformat(),
            'strategic_interests': [i.to_dict() for i in self.strategic_interests],
            'bilateral_relations': [r.to_dict() for r in self.bilateral_relations],
            'multilateral_memberships': [m.to_dict() for m in self.multilateral_memberships],
            'alliances': [a.to_dict() for a in self.alliances],
            'policy_principles': self.policy_principles,
            'coherence_score': float(self.assess_policy_coherence())
        }


class ForeignPolicyAnalyzer:
    """
    Analyzes foreign policy frameworks and strategic relationships
    
    Capabilities:
    - Map strategic interests and priorities
    - Track bilateral relationships
    - Analyze multilateral forum participation
    - Assess alliance networks
    - Evaluate policy coherence
    """
    
    def __init__(self):
        """Initialize foreign policy analyzer"""
        self.policy_frameworks: Dict[str, PolicyFramework] = {}
    
    def analyze_foreign_policy(
        self,
        country: str,
        policy_document: str,
        principles: Optional[List[str]] = None
    ) -> PolicyFramework:
        """
        Analyze country's foreign policy framework
        
        Args:
            country: Country name
            policy_document: Name of policy document
            principles: Optional list of policy principles
        
        Returns:
            PolicyFramework with analysis
        """
        framework = PolicyFramework(
            country=country,
            policy_document=policy_document,
            adoption_date=datetime.now(),
            policy_principles=principles or []
        )
        
        self.policy_frameworks[country] = framework
        return framework
    
    def add_strategic_interest(
        self,
        country: str,
        interest_id: str,
        category: InterestCategory,
        description: str,
        geographic_scope: List[str],
        policy_areas: List[PolicyType],
        priority: Decimal
    ):
        """Add strategic interest to country's foreign policy"""
        if country not in self.policy_frameworks:
            return
        
        interest = StrategicInterest(
            interest_id=interest_id,
            category=category,
            description=description,
            geographic_scope=geographic_scope,
            policy_areas=policy_areas,
            priority=priority
        )
        
        self.policy_frameworks[country].strategic_interests.append(interest)
    
    def track_bilateral_relation(
        self,
        country_a: str,
        country_b: str,
        relation_type: RelationType,
        key_agreements: Optional[List[str]] = None
    ) -> BilateralRelation:
        """Track bilateral relationship between two countries"""
        relation = BilateralRelation(
            country_a=country_a,
            country_b=country_b,
            relation_type=relation_type,
            established_date=datetime.now(),
            key_agreements=key_agreements or []
        )
        
        # Add to both countries' frameworks if they exist
        for country in [country_a, country_b]:
            if country in self.policy_frameworks:
                self.policy_frameworks[country].bilateral_relations.append(relation)
        
        return relation
    
    def add_multilateral_membership(
        self,
        country: str,
        forum_name: str,
        member_states: List[str],
        purpose: str,
        decision_making: str
    ):
        """Add multilateral forum membership"""
        if country not in self.policy_frameworks:
            return
        
        multilateral = MultilateralRelation(
            forum_name=forum_name,
            member_states=member_states,
            established_date=datetime.now(),
            purpose=purpose,
            decision_making=decision_making
        )
        
        self.policy_frameworks[country].multilateral_memberships.append(multilateral)
    
    def create_alliance_network(
        self,
        alliance_name: str,
        alliance_type: PolicyType,
        core_members: List[str],
        strength: AllianceStrength,
        mutual_obligations: Optional[List[str]] = None
    ) -> AllianceNetwork:
        """Create alliance network"""
        alliance = AllianceNetwork(
            alliance_name=alliance_name,
            alliance_type=alliance_type,
            core_members=core_members,
            associate_members=[],
            strength=strength,
            treaty_text=None,
            mutual_obligations=mutual_obligations or []
        )
        
        # Add to all core members' frameworks
        for member in core_members:
            if member in self.policy_frameworks:
                self.policy_frameworks[member].alliances.append(alliance)
        
        return alliance
    
    def compare_foreign_policies(self, countries: List[str]) -> Dict:
        """Compare foreign policies of multiple countries"""
        frameworks = [self.policy_frameworks[c] for c in countries if c in self.policy_frameworks]
        
        if not frameworks:
            return {}
        
        return {
            'countries': countries,
            'total_bilateral_relations': sum(len(f.bilateral_relations) for f in frameworks),
            'total_multilateral_memberships': sum(len(f.multilateral_memberships) for f in frameworks),
            'total_alliances': sum(len(f.alliances) for f in frameworks),
            'average_coherence': float(sum(f.assess_policy_coherence() for f in frameworks) / len(frameworks)),
            'common_interests': self._identify_common_interests(frameworks)
        }
    
    def _identify_common_interests(self, frameworks: List[PolicyFramework]) -> List[str]:
        """Identify common strategic interests across countries"""
        all_interests = {}
        for framework in frameworks:
            for interest in framework.strategic_interests:
                for area in interest.policy_areas:
                    area_name = area.value
                    all_interests[area_name] = all_interests.get(area_name, 0) + 1
        
        # Return interests shared by multiple countries
        return [area for area, count in all_interests.items() if count > 1]
    
    def to_json(self, country: str) -> str:
        """Export foreign policy analysis to JSON"""
        if country not in self.policy_frameworks:
            return "{}"
        
        return json.dumps(self.policy_frameworks[country].to_dict(), indent=2)


# Demo function
def demonstrate_foreign_policy_analysis():
    """Demonstrate foreign policy analysis capabilities"""
    print("="*80)
    print("FOREIGN POLICY ANALYSIS DEMONSTRATION")
    print("="*80)
    
    analyzer = ForeignPolicyAnalyzer()
    
    # Analyze US foreign policy
    us_framework = analyzer.analyze_foreign_policy(
        country="United States",
        policy_document="National Security Strategy 2025",
        principles=["Democratic values", "Free trade", "Military superiority", "Alliance leadership"]
    )
    
    print(f"\nCountry: {us_framework.country}")
    print(f"Policy Document: {us_framework.policy_document}")
    print(f"Principles: {len(us_framework.policy_principles)}")
    
    # Add strategic interests
    analyzer.add_strategic_interest(
        "United States",
        "INDO_PACIFIC",
        InterestCategory.VITAL,
        "Indo-Pacific strategic dominance",
        ["East Asia", "South China Sea", "Pacific Islands"],
        [PolicyType.SECURITY, PolicyType.ECONOMIC, PolicyType.DEFENSE],
        Decimal('95.0')
    )
    
    analyzer.add_strategic_interest(
        "United States",
        "EUROPEAN_SECURITY",
        InterestCategory.IMPORTANT,
        "European security architecture",
        ["Europe", "Baltic States", "Black Sea"],
        [PolicyType.SECURITY, PolicyType.DEFENSE],
        Decimal('85.0')
    )
    
    print(f"\nStrategic Interests: {len(us_framework.strategic_interests)}")
    for interest in us_framework.strategic_interests:
        print(f"  - {interest.interest_id}: {interest.category.value} (Priority: {interest.priority}%)")
        print(f"    Scope: {', '.join(interest.geographic_scope)}")
    
    # Track bilateral relations
    relation = analyzer.track_bilateral_relation(
        "United States",
        "United Kingdom",
        RelationType.ALLIANCE,
        ["Special Relationship", "Intelligence sharing", "AUKUS"]
    )
    
    print(f"\nBilateral Relations: {len(us_framework.bilateral_relations)}")
    print(f"  - {relation.country_a} <-> {relation.country_b}")
    print(f"    Type: {relation.relation_type.value}")
    print(f"    Health Score: {relation.assess_relationship_health()}%")
    print(f"    Key Agreements: {', '.join(relation.key_agreements)}")
    
    # Add multilateral membership
    analyzer.add_multilateral_membership(
        "United States",
        "United Nations Security Council",
        ["United States", "United Kingdom", "France", "Russia", "China"],
        "International peace and security",
        "Veto power for permanent members"
    )
    
    print(f"\nMultilateral Memberships: {len(us_framework.multilateral_memberships)}")
    for membership in us_framework.multilateral_memberships:
        print(f"  - {membership.forum_name}")
        print(f"    Members: {len(membership.member_states)}")
        print(f"    Purpose: {membership.purpose}")
    
    # Create alliance network
    nato = analyzer.create_alliance_network(
        "North Atlantic Treaty Organization",
        PolicyType.DEFENSE,
        ["United States", "United Kingdom", "France", "Germany"],
        AllianceStrength.TREATY_BOUND,
        ["Collective defense (Article 5)", "Military interoperability", "Joint exercises"]
    )
    
    print(f"\nAlliances: {len(us_framework.alliances)}")
    print(f"  - {nato.alliance_name}")
    print(f"    Type: {nato.alliance_type.value}")
    print(f"    Strength: {nato.strength.value}")
    print(f"    Core Members: {len(nato.core_members)}")
    print(f"    Cohesion Score: {nato.cohesion_score}%")
    
    # Assess policy coherence
    coherence = us_framework.assess_policy_coherence()
    print(f"\nPolicy Coherence: {coherence}%")
    
    top_interests = us_framework.get_highest_priority_interests(2)
    print(f"\nTop Priority Interests:")
    for interest in top_interests:
        print(f"  - {interest.description}: {interest.priority}%")
    
    print("\n" + "="*80)
    print("Foreign policy analysis operational - strategic frameworks mapped")
    print("="*80)


if __name__ == "__main__":
    demonstrate_foreign_policy_analysis()
