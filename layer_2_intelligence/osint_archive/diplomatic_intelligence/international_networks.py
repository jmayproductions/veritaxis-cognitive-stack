"""
International Networks Mapping - Diplomatic Intelligence Module

Maps international organizations and networks including:
- UN structure and power dynamics
- NATO alliance coordination
- EU diplomatic networks
- Regional organizations (ASEAN, AU, OAS, etc.)
- Voting bloc analysis

Based on SAGE Handbook of Diplomacy (8 multilateral, 2 alliance, 12 summit mentions)
"""

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Dict, Optional, Set
import json


class OrganizationType(Enum):
    """Types of international organizations"""
    GLOBAL_GOVERNANCE = "global_governance"
    MILITARY_ALLIANCE = "military_alliance"
    ECONOMIC_BLOC = "economic_bloc"
    REGIONAL_SECURITY = "regional_security"
    DEVELOPMENT = "development"
    SPECIALIZED_AGENCY = "specialized_agency"


class MembershipStatus(Enum):
    """Membership status in international organizations"""
    PERMANENT_MEMBER = "permanent_member"
    FULL_MEMBER = "full_member"
    ASSOCIATE_MEMBER = "associate_member"
    OBSERVER = "observer"
    SUSPENDED = "suspended"
    APPLICANT = "applicant"


class VotingPower(Enum):
    """Voting power levels"""
    VETO = "veto"
    WEIGHTED = "weighted"
    EQUAL = "equal"
    CONSENSUS = "consensus"


@dataclass
class NetworkNode:
    """Node in international network (country or organization)"""
    node_id: str
    node_type: str  # "country" or "organization"
    memberships: List[str] = field(default_factory=list)
    connections: List[str] = field(default_factory=list)
    influence_score: Decimal = Decimal('50.0')
    
    def calculate_centrality(self) -> Decimal:
        """Calculate network centrality based on connections"""
        membership_factor = Decimal(str(len(self.memberships))) * Decimal('10')
        connection_factor = Decimal(str(len(self.connections))) * Decimal('5')
        return membership_factor + connection_factor + self.influence_score
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'node_id': self.node_id,
            'node_type': self.node_type,
            'memberships': self.memberships,
            'connections': self.connections,
            'influence_score': float(self.influence_score),
            'centrality': float(self.calculate_centrality())
        }


@dataclass
class UNStructure:
    """UN organizational structure and power dynamics"""
    security_council_permanent: List[str]
    security_council_elected: List[str]
    general_assembly_members: List[str]
    voting_blocs: Dict[str, List[str]] = field(default_factory=dict)
    veto_count: Dict[str, int] = field(default_factory=dict)
    resolution_success_rate: Decimal = Decimal('0')
    
    def identify_power_alignment(self) -> Dict[str, str]:
        """Identify power alignments in UN"""
        alignments = {}
        for bloc_name, members in self.voting_blocs.items():
            for member in members:
                alignments[member] = bloc_name
        return alignments
    
    def calculate_p5_unity(self) -> Decimal:
        """Calculate P5 (permanent members) unity score"""
        total_vetoes = sum(self.veto_count.values())
        if total_vetoes == 0:
            return Decimal('100.0')
        
        # Lower veto count = higher unity
        unity = Decimal('100') - (Decimal(str(total_vetoes)) * Decimal('2'))
        return max(Decimal('0'), min(Decimal('100'), unity))
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'security_council_permanent': self.security_council_permanent,
            'security_council_elected': self.security_council_elected,
            'general_assembly_members': len(self.general_assembly_members),
            'voting_blocs': self.voting_blocs,
            'veto_count': self.veto_count,
            'resolution_success_rate': float(self.resolution_success_rate),
            'p5_unity': float(self.calculate_p5_unity())
        }


@dataclass
class NATOAlliance:
    """NATO alliance structure and coordination"""
    member_states: List[str]
    defense_spending: Dict[str, Decimal]  # Country -> % of GDP
    article_5_invocations: int
    joint_operations: List[Dict] = field(default_factory=list)
    enlargement_candidates: List[str] = field(default_factory=list)
    interoperability_score: Decimal = Decimal('85.0')
    
    def assess_burden_sharing(self) -> Dict[str, str]:
        """Assess defense burden sharing among members"""
        target = Decimal('2.0')  # 2% GDP target
        burden_assessment = {}
        
        for country, spending in self.defense_spending.items():
            if spending >= target:
                burden_assessment[country] = "Meeting commitment"
            elif spending >= target * Decimal('0.75'):
                burden_assessment[country] = "Partial commitment"
            else:
                burden_assessment[country] = "Below target"
        
        return burden_assessment
    
    def calculate_alliance_cohesion(self) -> Decimal:
        """Calculate overall alliance cohesion"""
        # Simplified cohesion metric
        meeting_target = sum(1 for spending in self.defense_spending.values() if spending >= Decimal('2.0'))
        total_members = len(self.defense_spending)
        
        if total_members == 0:
            return Decimal('0')
        
        compliance_rate = Decimal(str(meeting_target)) / Decimal(str(total_members)) * Decimal('100')
        
        # Combine with interoperability
        cohesion = (compliance_rate + self.interoperability_score) / Decimal('2')
        return cohesion
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'member_states': self.member_states,
            'defense_spending': {k: float(v) for k, v in self.defense_spending.items()},
            'article_5_invocations': self.article_5_invocations,
            'joint_operations': self.joint_operations,
            'enlargement_candidates': self.enlargement_candidates,
            'interoperability_score': float(self.interoperability_score),
            'alliance_cohesion': float(self.calculate_alliance_cohesion()),
            'burden_sharing_assessment': self.assess_burden_sharing()
        }


@dataclass
class EUDiplomacy:
    """European Union diplomatic coordination"""
    member_states: List[str]
    common_foreign_policy_areas: List[str]
    unanimous_decisions: int
    qualified_majority_decisions: int
    diplomatic_missions: Dict[str, int]  # Location -> number of EU delegations
    external_action_budget: Decimal
    policy_coherence_score: Decimal = Decimal('70.0')
    
    def assess_decision_making_efficiency(self) -> Decimal:
        """Assess EU decision-making efficiency"""
        total_decisions = self.unanimous_decisions + self.qualified_majority_decisions
        if total_decisions == 0:
            return Decimal('0')
        
        # QMV is more efficient than unanimity
        qmv_weight = Decimal('0.8')
        unanimity_weight = Decimal('0.3')
        
        efficiency = (
            (Decimal(str(self.qualified_majority_decisions)) * qmv_weight) +
            (Decimal(str(self.unanimous_decisions)) * unanimity_weight)
        ) / Decimal(str(total_decisions)) * Decimal('100')
        
        return efficiency
    
    def calculate_diplomatic_coverage(self) -> int:
        """Calculate total diplomatic coverage"""
        return sum(self.diplomatic_missions.values())
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'member_states': self.member_states,
            'common_foreign_policy_areas': self.common_foreign_policy_areas,
            'unanimous_decisions': self.unanimous_decisions,
            'qualified_majority_decisions': self.qualified_majority_decisions,
            'diplomatic_missions': self.diplomatic_missions,
            'external_action_budget': float(self.external_action_budget),
            'policy_coherence_score': float(self.policy_coherence_score),
            'decision_making_efficiency': float(self.assess_decision_making_efficiency()),
            'diplomatic_coverage': self.calculate_diplomatic_coverage()
        }


@dataclass
class RegionalOrganization:
    """Regional international organization"""
    organization_name: str
    organization_type: OrganizationType
    member_states: List[str]
    established_date: datetime
    headquarters: str
    key_objectives: List[str] = field(default_factory=list)
    major_achievements: List[str] = field(default_factory=list)
    internal_tensions: List[str] = field(default_factory=list)
    effectiveness_score: Decimal = Decimal('60.0')
    
    def assess_regional_influence(self) -> Decimal:
        """Assess organization's regional influence"""
        member_factor = Decimal(str(len(self.member_states))) * Decimal('5')
        achievement_factor = Decimal(str(len(self.major_achievements))) * Decimal('10')
        tension_penalty = Decimal(str(len(self.internal_tensions))) * Decimal('3')
        
        influence = member_factor + achievement_factor + self.effectiveness_score - tension_penalty
        return max(Decimal('0'), min(Decimal('100'), influence))
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            'organization_name': self.organization_name,
            'organization_type': self.organization_type.value,
            'member_states': self.member_states,
            'established_date': self.established_date.isoformat(),
            'headquarters': self.headquarters,
            'key_objectives': self.key_objectives,
            'major_achievements': self.major_achievements,
            'internal_tensions': self.internal_tensions,
            'effectiveness_score': float(self.effectiveness_score),
            'regional_influence': float(self.assess_regional_influence())
        }


class InternationalNetworkMapper:
    """
    Maps international organizations and diplomatic networks
    
    Capabilities:
    - Model UN power structure
    - Analyze NATO alliance dynamics
    - Track EU diplomatic coordination
    - Map regional organizations
    - Identify voting blocs and alignments
    """
    
    def __init__(self):
        """Initialize international network mapper"""
        self.un_structure: Optional[UNStructure] = None
        self.nato_alliance: Optional[NATOAlliance] = None
        self.eu_diplomacy: Optional[EUDiplomacy] = None
        self.regional_organizations: Dict[str, RegionalOrganization] = {}
        self.network_nodes: Dict[str, NetworkNode] = {}
    
    def model_un_structure(
        self,
        p5_members: List[str],
        elected_members: List[str],
        ga_members: List[str]
    ) -> UNStructure:
        """
        Model UN organizational structure
        
        Args:
            p5_members: Permanent Security Council members
            elected_members: Elected Security Council members
            ga_members: General Assembly members
        
        Returns:
            UNStructure with analysis
        """
        self.un_structure = UNStructure(
            security_council_permanent=p5_members,
            security_council_elected=elected_members,
            general_assembly_members=ga_members
        )
        
        return self.un_structure
    
    def analyze_nato(
        self,
        member_states: List[str],
        defense_spending: Dict[str, Decimal]
    ) -> NATOAlliance:
        """Analyze NATO alliance structure"""
        self.nato_alliance = NATOAlliance(
            member_states=member_states,
            defense_spending=defense_spending,
            article_5_invocations=1  # Post-9/11
        )
        
        return self.nato_alliance
    
    def track_eu_diplomacy(
        self,
        member_states: List[str],
        common_policy_areas: List[str],
        external_action_budget: Decimal
    ) -> EUDiplomacy:
        """Track EU diplomatic coordination"""
        self.eu_diplomacy = EUDiplomacy(
            member_states=member_states,
            common_foreign_policy_areas=common_policy_areas,
            unanimous_decisions=0,
            qualified_majority_decisions=0,
            diplomatic_missions={},
            external_action_budget=external_action_budget
        )
        
        return self.eu_diplomacy
    
    def map_regional_organization(
        self,
        organization_name: str,
        organization_type: OrganizationType,
        member_states: List[str],
        headquarters: str,
        objectives: List[str]
    ) -> RegionalOrganization:
        """Map regional international organization"""
        organization = RegionalOrganization(
            organization_name=organization_name,
            organization_type=organization_type,
            member_states=member_states,
            established_date=datetime.now(),
            headquarters=headquarters,
            key_objectives=objectives
        )
        
        self.regional_organizations[organization_name] = organization
        return organization
    
    def create_network_node(
        self,
        node_id: str,
        node_type: str,
        memberships: List[str],
        influence_score: Decimal = Decimal('50.0')
    ) -> NetworkNode:
        """Create network node for country or organization"""
        node = NetworkNode(
            node_id=node_id,
            node_type=node_type,
            memberships=memberships,
            influence_score=influence_score
        )
        
        self.network_nodes[node_id] = node
        return node
    
    def identify_voting_blocs(self) -> Dict[str, List[str]]:
        """Identify voting blocs across international organizations"""
        blocs = {}
        
        if self.un_structure:
            blocs.update(self.un_structure.voting_blocs)
        
        return blocs
    
    def compare_organizational_effectiveness(self) -> Dict:
        """Compare effectiveness of international organizations"""
        organizations = []
        
        if self.un_structure:
            organizations.append({
                'name': 'United Nations',
                'type': 'global_governance',
                'effectiveness': float(self.un_structure.resolution_success_rate)
            })
        
        if self.nato_alliance:
            organizations.append({
                'name': 'NATO',
                'type': 'military_alliance',
                'effectiveness': float(self.nato_alliance.calculate_alliance_cohesion())
            })
        
        if self.eu_diplomacy:
            organizations.append({
                'name': 'European Union',
                'type': 'economic_bloc',
                'effectiveness': float(self.eu_diplomacy.policy_coherence_score)
            })
        
        for org in self.regional_organizations.values():
            organizations.append({
                'name': org.organization_name,
                'type': org.organization_type.value,
                'effectiveness': float(org.effectiveness_score)
            })
        
        return {
            'total_organizations': len(organizations),
            'organizations': organizations,
            'average_effectiveness': sum(o['effectiveness'] for o in organizations) / len(organizations) if organizations else 0
        }
    
    def to_json(self, data_type: str, data_id: Optional[str] = None) -> str:
        """Export international network data to JSON"""
        if data_type == 'un' and self.un_structure:
            return json.dumps(self.un_structure.to_dict(), indent=2)
        elif data_type == 'nato' and self.nato_alliance:
            return json.dumps(self.nato_alliance.to_dict(), indent=2)
        elif data_type == 'eu' and self.eu_diplomacy:
            return json.dumps(self.eu_diplomacy.to_dict(), indent=2)
        elif data_type == 'regional' and data_id and data_id in self.regional_organizations:
            return json.dumps(self.regional_organizations[data_id].to_dict(), indent=2)
        elif data_type == 'node' and data_id and data_id in self.network_nodes:
            return json.dumps(self.network_nodes[data_id].to_dict(), indent=2)
        
        return "{}"


# Demo function
def demonstrate_international_networks():
    """Demonstrate international network mapping capabilities"""
    print("="*80)
    print("INTERNATIONAL NETWORKS MAPPING DEMONSTRATION")
    print("="*80)
    
    mapper = InternationalNetworkMapper()
    
    # Model UN structure
    un = mapper.model_un_structure(
        p5_members=["United States", "United Kingdom", "France", "Russia", "China"],
        elected_members=["Germany", "Brazil", "India", "Japan"],
        ga_members=["United States", "China", "Russia", "Germany", "France"]  # Simplified
    )
    
    un.voting_blocs = {
        "Western Group": ["United States", "United Kingdom", "France", "Germany"],
        "BRICS": ["Russia", "China", "Brazil", "India"]
    }
    un.veto_count = {"Russia": 12, "China": 8, "United States": 15}
    un.resolution_success_rate = Decimal('45.0')
    
    print(f"\nUN Security Council:")
    print(f"Permanent Members (P5): {', '.join(un.security_council_permanent)}")
    print(f"Elected Members: {', '.join(un.security_council_elected)}")
    print(f"Resolution Success Rate: {un.resolution_success_rate}%")
    print(f"P5 Unity Score: {un.calculate_p5_unity()}%")
    print(f"Voting Blocs: {len(un.voting_blocs)}")
    
    # Analyze NATO
    nato = mapper.analyze_nato(
        member_states=["United States", "United Kingdom", "France", "Germany", "Poland", "Turkey"],
        defense_spending={
            "United States": Decimal('3.5'),
            "United Kingdom": Decimal('2.3'),
            "France": Decimal('2.0'),
            "Germany": Decimal('1.5'),
            "Poland": Decimal('2.4'),
            "Turkey": Decimal('1.3')
        }
    )
    
    nato.joint_operations = [
        {"name": "Baltic Air Policing", "year": 2024},
        {"name": "Enhanced Forward Presence", "year": 2025}
    ]
    nato.enlargement_candidates = ["Ukraine", "Georgia"]
    
    print(f"\nNATO Alliance:")
    print(f"Member States: {len(nato.member_states)}")
    print(f"Article 5 Invocations: {nato.article_5_invocations}")
    print(f"Interoperability Score: {nato.interoperability_score}%")
    print(f"Alliance Cohesion: {nato.calculate_alliance_cohesion()}%")
    print(f"Enlargement Candidates: {', '.join(nato.enlargement_candidates)}")
    
    burden = nato.assess_burden_sharing()
    print(f"\nDefense Burden Sharing:")
    for country, assessment in list(burden.items())[:3]:
        spending = nato.defense_spending[country]
        print(f"  - {country}: {spending}% GDP - {assessment}")
    
    # Track EU diplomacy
    eu = mapper.track_eu_diplomacy(
        member_states=["France", "Germany", "Italy", "Spain", "Poland"],
        common_policy_areas=["Climate change", "Trade policy", "Development aid"],
        external_action_budget=Decimal('15000000000')  # €15B
    )
    
    eu.unanimous_decisions = 15
    eu.qualified_majority_decisions = 45
    eu.diplomatic_missions = {
        "Brussels": 140,
        "New York": 1,
        "Geneva": 1
    }
    
    print(f"\nEU Diplomacy:")
    print(f"Member States: {len(eu.member_states)}")
    print(f"Common Policy Areas: {', '.join(eu.common_foreign_policy_areas)}")
    print(f"External Action Budget: €{eu.external_action_budget:,.0f}")
    print(f"Decision-Making Efficiency: {eu.assess_decision_making_efficiency()}%")
    print(f"Diplomatic Coverage: {eu.calculate_diplomatic_coverage()} delegations")
    print(f"Policy Coherence: {eu.policy_coherence_score}%")
    
    # Map regional organization
    asean = mapper.map_regional_organization(
        organization_name="ASEAN",
        organization_type=OrganizationType.REGIONAL_SECURITY,
        member_states=["Indonesia", "Thailand", "Singapore", "Vietnam", "Philippines"],
        headquarters="Jakarta, Indonesia",
        objectives=["Regional stability", "Economic integration", "Cultural exchange"]
    )
    
    asean.major_achievements = ["ASEAN Free Trade Area", "Regional Comprehensive Economic Partnership"]
    asean.internal_tensions = ["South China Sea disputes"]
    asean.effectiveness_score = Decimal('72.0')
    
    print(f"\nRegional Organization: {asean.organization_name}")
    print(f"Type: {asean.organization_type.value}")
    print(f"Member States: {len(asean.member_states)}")
    print(f"Headquarters: {asean.headquarters}")
    print(f"Major Achievements: {len(asean.major_achievements)}")
    print(f"Regional Influence: {asean.assess_regional_influence()}%")
    
    # Create network node
    usa_node = mapper.create_network_node(
        node_id="United States",
        node_type="country",
        memberships=["UN_P5", "NATO", "G7", "OECD"],
        influence_score=Decimal('95.0')
    )
    
    usa_node.connections = ["United Kingdom", "France", "Germany", "Japan"]
    
    print(f"\nNetwork Node: {usa_node.node_id}")
    print(f"Memberships: {', '.join(usa_node.memberships)}")
    print(f"Connections: {len(usa_node.connections)}")
    print(f"Network Centrality: {usa_node.calculate_centrality()}")
    
    # Compare organizational effectiveness
    comparison = mapper.compare_organizational_effectiveness()
    print(f"\nOrganizational Effectiveness Comparison:")
    print(f"Total Organizations: {comparison['total_organizations']}")
    print(f"Average Effectiveness: {comparison['average_effectiveness']:.1f}%")
    for org in comparison['organizations']:
        print(f"  - {org['name']}: {org['effectiveness']:.1f}%")
    
    print("\n" + "="*80)
    print("International networks mapping operational - global structures analyzed")
    print("="*80)


if __name__ == "__main__":
    demonstrate_international_networks()
