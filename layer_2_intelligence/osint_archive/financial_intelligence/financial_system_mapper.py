"""
Financial System Mapper
========================
Wansleben L. "The Rise of Central Banks" (2023)

Maps institutional relationships, regulatory networks, and power structures
in the financial system. Visualizes central bank → commercial bank → 
shadow bank hierarchies.

Integrates with:
- modules/data_visualization (network visualization)
- modules/osint/social_network_analysis (graph metrics)
- central_bank_intelligence (institutional data)
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Tuple
import logging

logger = logging.getLogger(__name__)


class InstitutionType(Enum):
    """Types of financial institutions"""
    CENTRAL_BANK = "central_bank"
    COMMERCIAL_BANK = "commercial_bank"
    INVESTMENT_BANK = "investment_bank"
    SHADOW_BANK = "shadow_bank"                  # Non-bank financial intermediaries
    INSURANCE_COMPANY = "insurance"
    PENSION_FUND = "pension_fund"
    HEDGE_FUND = "hedge_fund"
    PRIVATE_EQUITY = "private_equity"
    ASSET_MANAGER = "asset_manager"
    MONEY_MARKET_FUND = "money_market_fund"
    GSIB = "globally_systemically_important_bank"
    REGIONAL_BANK = "regional_bank"
    FINTECH = "fintech"
    PAYMENT_PROCESSOR = "payment_processor"


class RelationshipType(Enum):
    """Types of institutional relationships"""
    REGULATORY_SUPERVISION = "regulatory_supervision"        # CB supervises bank
    MONETARY_POLICY_CHANNEL = "monetary_policy_channel"     # CB policy affects institution
    EMERGENCY_LENDING = "emergency_lending"                  # Discount window access
    SWAP_LINE = "swap_line"                                  # Currency swap agreement
    INTERBANK_LENDING = "interbank_lending"                 # Bank-to-bank lending
    CORRESPONDENT_BANKING = "correspondent_banking"          # Banking services
    OWNERSHIP_STAKE = "ownership"                            # Equity ownership
    CLEARING_SETTLEMENT = "clearing_settlement"             # Payment system participation
    REPO_MARKET = "repo_market"                             # Repurchase agreement market
    DERIVATIVE_EXPOSURE = "derivative_exposure"             # Derivative counterparty
    CREDIT_FACILITY = "credit_facility"                     # Credit line
    REGULATORY_REPORTING = "regulatory_reporting"            # Compliance reporting
    BAILOUT_RECIPIENT = "bailout"                           # Crisis support


@dataclass
class InstitutionNode:
    """Financial institution node in system map"""
    institution_id: str
    name: str
    institution_type: InstitutionType
    country: str
    
    # Size metrics
    total_assets_bn: float = 0.0
    market_cap_bn: Optional[float] = None
    employees: Optional[int] = None
    
    # Systemic importance
    systemically_important: bool = False
    gsib_score: Optional[float] = None                # G-SIB assessment score
    too_big_to_fail: bool = False
    
    # Regulatory status
    primary_regulator: str = ""
    regulatory_tier: str = ""                         # Tier 1, Tier 2, etc.
    stress_test_required: bool = False
    
    # Risk metrics
    leverage_ratio: Optional[float] = None
    liquidity_coverage_ratio: Optional[float] = None
    capital_adequacy_ratio: Optional[float] = None
    
    # Network centrality (calculated)
    in_degree: int = 0                                # Incoming relationships
    out_degree: int = 0                               # Outgoing relationships
    betweenness_centrality: float = 0.0               # Bridge position
    eigenvector_centrality: float = 0.0               # Connected to important nodes
    
    timestamp: datetime = field(default_factory=datetime.now)
    
    def systemic_risk_score(self) -> float:
        """
        Calculate systemic risk score
        
        Wansleben: Systemically important institutions have privileged
        access to central bank liquidity and implicit government backing.
        """
        score = 0.0
        
        # Size
        if self.total_assets_bn > 2000:
            score += 30.0
        elif self.total_assets_bn > 1000:
            score += 20.0
        elif self.total_assets_bn > 500:
            score += 10.0
        
        # Designation
        if self.systemically_important or self.too_big_to_fail:
            score += 25.0
        
        # G-SIB score
        if self.gsib_score:
            score += min(15.0, self.gsib_score * 3)
        
        # Network centrality
        if self.betweenness_centrality > 0.1:
            score += 15.0
        elif self.betweenness_centrality > 0.05:
            score += 10.0
        
        if self.eigenvector_centrality > 0.1:
            score += 15.0
        elif self.eigenvector_centrality > 0.05:
            score += 10.0
        
        return min(100.0, score)


@dataclass
class InstitutionalRelationship:
    """Relationship edge between institutions"""
    source_id: str
    target_id: str
    relationship_type: RelationshipType
    
    # Relationship strength
    exposure_amount_bn: Optional[float] = None        # Financial exposure
    transaction_volume_bn: Optional[float] = None     # Annual volume
    
    # Temporal
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    active: bool = True
    
    # Crisis relevance
    crisis_activated: bool = False                    # Relationship activated during crisis
    crisis_name: Optional[str] = None
    
    # Directionality
    bidirectional: bool = False
    
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class SystemTopology:
    """Overall financial system network topology"""
    topology_date: datetime
    
    # Network statistics
    total_nodes: int = 0
    total_edges: int = 0
    network_density: float = 0.0                      # Actual edges / possible edges
    average_clustering: float = 0.0                   # Network clustering coefficient
    average_path_length: float = 0.0                  # Average shortest path
    
    # Hierarchical structure
    hierarchical_layers: Dict[str, List[str]] = field(default_factory=dict)
    
    # Core-periphery
    core_institutions: List[str] = field(default_factory=list)
    periphery_institutions: List[str] = field(default_factory=list)
    
    # Fragility indicators
    single_point_failures: List[str] = field(default_factory=list)  # Critical nodes
    contagion_risk_score: float = 0.0
    interconnectedness_score: float = 0.0


class FinancialSystemMapper:
    """
    Financial system network mapper
    
    Maps institutional relationships and power structures to identify:
    - Regulatory hierarchies
    - Systemic risk concentrations
    - Contagion pathways
    - Crisis intervention points
    """
    
    def __init__(self):
        self.institutions: Dict[str, InstitutionNode] = {}
        self.relationships: List[InstitutionalRelationship] = []
        self.logger = logging.getLogger(__name__)
        
        self._initialize_system()
    
    def _initialize_system(self):
        """Initialize major financial institutions"""
        
        # Federal Reserve
        self.add_institution(InstitutionNode(
            institution_id="fed",
            name="Federal Reserve System",
            institution_type=InstitutionType.CENTRAL_BANK,
            country="United States",
            total_assets_bn=8500.0,
            systemically_important=True,
            too_big_to_fail=True,
            primary_regulator="None (independent)",
        ))
        
        # JPMorgan Chase
        self.add_institution(InstitutionNode(
            institution_id="jpm",
            name="JPMorgan Chase",
            institution_type=InstitutionType.GSIB,
            country="United States",
            total_assets_bn=3800.0,
            market_cap_bn=550.0,
            systemically_important=True,
            gsib_score=4.5,
            too_big_to_fail=True,
            primary_regulator="Federal Reserve",
            stress_test_required=True,
        ))
        
        # Bank of America
        self.add_institution(InstitutionNode(
            institution_id="bac",
            name="Bank of America",
            institution_type=InstitutionType.GSIB,
            country="United States",
            total_assets_bn=3100.0,
            market_cap_bn=320.0,
            systemically_important=True,
            gsib_score=3.0,
            too_big_to_fail=True,
            primary_regulator="Federal Reserve",
            stress_test_required=True,
        ))
        
        # BlackRock (Asset Manager)
        self.add_institution(InstitutionNode(
            institution_id="blk",
            name="BlackRock",
            institution_type=InstitutionType.ASSET_MANAGER,
            country="United States",
            total_assets_bn=10000.0,  # Assets under management
            market_cap_bn=110.0,
            systemically_important=True,
            primary_regulator="SEC",
        ))
        
        # Add regulatory relationships
        self.add_relationship(InstitutionalRelationship(
            source_id="fed",
            target_id="jpm",
            relationship_type=RelationshipType.REGULATORY_SUPERVISION,
            active=True,
        ))
        
        self.add_relationship(InstitutionalRelationship(
            source_id="fed",
            target_id="bac",
            relationship_type=RelationshipType.REGULATORY_SUPERVISION,
            active=True,
        ))
        
        # Emergency lending access
        self.add_relationship(InstitutionalRelationship(
            source_id="fed",
            target_id="jpm",
            relationship_type=RelationshipType.EMERGENCY_LENDING,
            active=True,
        ))
        
        # Interbank lending
        self.add_relationship(InstitutionalRelationship(
            source_id="jpm",
            target_id="bac",
            relationship_type=RelationshipType.INTERBANK_LENDING,
            bidirectional=True,
            transaction_volume_bn=500.0,
        ))
    
    def add_institution(self, institution: InstitutionNode):
        """Add institution to system map"""
        self.institutions[institution.institution_id] = institution
        self.logger.info(f"Added institution: {institution.name}")
    
    def add_relationship(self, relationship: InstitutionalRelationship):
        """Add institutional relationship"""
        self.relationships.append(relationship)
        
        # Update node degrees
        if relationship.source_id in self.institutions:
            self.institutions[relationship.source_id].out_degree += 1
        if relationship.target_id in self.institutions:
            self.institutions[relationship.target_id].in_degree += 1
        
        self.logger.info(
            f"Added relationship: {relationship.source_id} -> "
            f"{relationship.target_id} ({relationship.relationship_type.value})"
        )
    
    def get_regulatory_hierarchy(self) -> Dict[str, List[str]]:
        """
        Build regulatory hierarchy map
        
        Wansleben: Central banks sit atop regulatory hierarchy,
        supervising commercial banks which in turn affect shadow banks.
        """
        hierarchy = {
            "central_banks": [],
            "supervised_banks": [],
            "shadow_banking": [],
            "other": [],
        }
        
        for inst_id, inst in self.institutions.items():
            if inst.institution_type == InstitutionType.CENTRAL_BANK:
                hierarchy["central_banks"].append(inst_id)
            elif inst.institution_type in [InstitutionType.COMMERCIAL_BANK, 
                                          InstitutionType.GSIB,
                                          InstitutionType.INVESTMENT_BANK]:
                hierarchy["supervised_banks"].append(inst_id)
            elif inst.institution_type == InstitutionType.SHADOW_BANK:
                hierarchy["shadow_banking"].append(inst_id)
            else:
                hierarchy["other"].append(inst_id)
        
        return hierarchy
    
    def identify_systemic_institutions(self, threshold: float = 70.0) -> List[Tuple[str, float]]:
        """Identify systemically important institutions"""
        systemic = []
        
        for inst_id, inst in self.institutions.items():
            risk_score = inst.systemic_risk_score()
            if risk_score >= threshold:
                systemic.append((inst_id, risk_score))
        
        # Sort by risk score descending
        systemic.sort(key=lambda x: x[1], reverse=True)
        return systemic
    
    def map_contagion_pathways(self, source_institution: str) -> Dict[str, Any]:
        """
        Map potential contagion pathways from institution failure
        
        Critical for crisis forensics: identify which institutions
        could trigger cascading failures.
        """
        if source_institution not in self.institutions:
            return {"error": "Institution not found"}
        
        # Find all institutions connected to source
        directly_exposed = []
        for rel in self.relationships:
            if rel.source_id == source_institution or rel.target_id == source_institution:
                if rel.relationship_type in [
                    RelationshipType.INTERBANK_LENDING,
                    RelationshipType.DERIVATIVE_EXPOSURE,
                    RelationshipType.CLEARING_SETTLEMENT,
                ]:
                    other_id = rel.target_id if rel.source_id == source_institution else rel.source_id
                    if other_id not in [source_institution]:
                        directly_exposed.append({
                            "institution": other_id,
                            "exposure_type": rel.relationship_type.value,
                            "exposure_bn": rel.exposure_amount_bn or 0.0,
                        })
        
        # Calculate second-order effects
        second_order_exposed = []
        for first_order in directly_exposed:
            for rel in self.relationships:
                if rel.source_id == first_order["institution"] or rel.target_id == first_order["institution"]:
                    if rel.relationship_type in [
                        RelationshipType.INTERBANK_LENDING,
                        RelationshipType.DERIVATIVE_EXPOSURE,
                    ]:
                        other_id = rel.target_id if rel.source_id == first_order["institution"] else rel.source_id
                        if other_id not in [source_institution, first_order["institution"]]:
                            second_order_exposed.append(other_id)
        
        second_order_exposed = list(set(second_order_exposed))
        
        return {
            "source_institution": source_institution,
            "source_assets_bn": self.institutions[source_institution].total_assets_bn,
            "direct_exposure_count": len(directly_exposed),
            "directly_exposed_institutions": directly_exposed,
            "second_order_count": len(second_order_exposed),
            "second_order_institutions": second_order_exposed,
            "contagion_risk": "HIGH" if len(directly_exposed) >= 5 else "MODERATE" if len(directly_exposed) >= 2 else "LOW",
        }
    
    def crisis_intervention_analysis(self, crisis_type: str) -> Dict[str, Any]:
        """
        Identify key intervention points for crisis management
        
        Wansleben: Central banks intervene at critical network nodes
        to prevent systemic collapse.
        """
        # Find institutions by systemic importance
        systemic_institutions = self.identify_systemic_institutions(threshold=70.0)
        
        # Find institutions with high betweenness (bridge positions)
        bridge_institutions = []
        for inst_id, inst in self.institutions.items():
            if inst.betweenness_centrality > 0.05:
                bridge_institutions.append((inst_id, inst.betweenness_centrality))
        
        bridge_institutions.sort(key=lambda x: x[1], reverse=True)
        
        # Identify central bank intervention capabilities
        central_banks = [
            inst_id for inst_id, inst in self.institutions.items()
            if inst.institution_type == InstitutionType.CENTRAL_BANK
        ]
        
        # Map emergency lending access
        emergency_access = []
        for rel in self.relationships:
            if rel.relationship_type == RelationshipType.EMERGENCY_LENDING and rel.active:
                emergency_access.append({
                    "central_bank": rel.source_id,
                    "institution": rel.target_id,
                })
        
        return {
            "crisis_type": crisis_type,
            
            "priority_intervention_targets": [
                {
                    "institution": inst_id,
                    "systemic_risk_score": score,
                    "name": self.institutions[inst_id].name,
                    "assets_bn": self.institutions[inst_id].total_assets_bn,
                }
                for inst_id, score in systemic_institutions[:5]
            ],
            
            "bridge_institutions": [
                {
                    "institution": inst_id,
                    "betweenness": score,
                    "name": self.institutions[inst_id].name,
                }
                for inst_id, score in bridge_institutions[:5]
            ],
            
            "central_bank_capabilities": central_banks,
            "emergency_lending_network": emergency_access,
            
            "recommendation": self._generate_intervention_recommendation(systemic_institutions, central_banks),
        }
    
    def _generate_intervention_recommendation(
        self, 
        systemic_institutions: List[Tuple[str, float]],
        central_banks: List[str]
    ) -> str:
        """Generate intervention recommendation"""
        if not systemic_institutions:
            return "No high-risk institutions identified - minimal intervention needed"
        
        if len(systemic_institutions) >= 3:
            return "SYSTEMIC CRISIS RISK: Multiple critical institutions at risk - activate maximum central bank facilities (emergency lending, asset purchases, swap lines)"
        elif len(systemic_institutions) >= 1:
            return "TARGETED INTERVENTION: Focus emergency lending on identified systemic institutions"
        else:
            return "STANDARD SUPERVISION: Continue monitoring with existing regulatory framework"
    
    def export_network_graph(self) -> Dict[str, Any]:
        """
        Export network for visualization
        
        Integrates with modules/data_visualization for network graphs
        """
        nodes = []
        for inst_id, inst in self.institutions.items():
            nodes.append({
                "id": inst_id,
                "label": inst.name,
                "type": inst.institution_type.value,
                "size": inst.total_assets_bn,
                "systemic_risk": inst.systemic_risk_score(),
                "in_degree": inst.in_degree,
                "out_degree": inst.out_degree,
            })
        
        edges = []
        for rel in self.relationships:
            edges.append({
                "source": rel.source_id,
                "target": rel.target_id,
                "type": rel.relationship_type.value,
                "weight": rel.exposure_amount_bn or 1.0,
                "active": rel.active,
            })
        
        return {
            "nodes": nodes,
            "edges": edges,
            "metadata": {
                "total_nodes": len(nodes),
                "total_edges": len(edges),
                "timestamp": datetime.now().isoformat(),
            }
        }


# Demonstration
if __name__ == "__main__":
    mapper = FinancialSystemMapper()
    
    print("=" * 80)
    print("FINANCIAL SYSTEM MAPPER")
    print("Based on Wansleben L. 'The Rise of Central Banks' (2023)")
    print("=" * 80)
    
    # Regulatory hierarchy
    print("\n" + "=" * 80)
    print("REGULATORY HIERARCHY")
    print("=" * 80)
    hierarchy = mapper.get_regulatory_hierarchy()
    for level, institutions in hierarchy.items():
        print(f"\n{level.upper()}:")
        for inst_id in institutions:
            inst = mapper.institutions[inst_id]
            print(f"  - {inst.name} (${inst.total_assets_bn}B assets)")
    
    # Systemic institutions
    print("\n" + "=" * 80)
    print("SYSTEMICALLY IMPORTANT INSTITUTIONS")
    print("=" * 80)
    systemic = mapper.identify_systemic_institutions()
    for inst_id, risk_score in systemic:
        inst = mapper.institutions[inst_id]
        print(f"{inst.name}: Risk Score = {risk_score:.1f}/100")
        print(f"  Assets: ${inst.total_assets_bn}B")
        print(f"  Type: {inst.institution_type.value}")
        print(f"  TBTF: {inst.too_big_to_fail}")
        print()
    
    # Contagion analysis
    print("=" * 80)
    print("CONTAGION PATHWAY ANALYSIS: JPMorgan Chase Failure")
    print("=" * 80)
    contagion = mapper.map_contagion_pathways("jpm")
    for key, value in contagion.items():
        if isinstance(value, list) and value and isinstance(value[0], dict):
            print(f"\n{key.upper()}:")
            for item in value:
                print(f"  {item}")
        elif isinstance(value, list):
            print(f"\n{key.upper()}: {', '.join(value)}")
        else:
            print(f"{key}: {value}")
    
    # Crisis intervention
    print("\n" + "=" * 80)
    print("CRISIS INTERVENTION ANALYSIS")
    print("=" * 80)
    intervention = mapper.crisis_intervention_analysis("systemic_banking_crisis")
    for key, value in intervention.items():
        if isinstance(value, list) and value and isinstance(value[0], dict):
            print(f"\n{key.upper()}:")
            for item in value:
                print(f"  {item}")
        elif isinstance(value, list):
            print(f"\n{key.upper()}: {', '.join(value)}")
        else:
            print(f"{key}: {value}")
