"""
Political Network Analysis Module
Based on: Urdinez F. "R for Political Data Science" Ch 11 (Advanced Political Data Management)

Analyzes political power structures, influence networks, and coalitions:
- Political actor relationship mapping
- Power structure analysis and influence scoring
- Coalition formation and stability analysis
- Lobbying network analysis
- Parliamentary voting bloc identification
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Dict, Optional, Set, Tuple
from decimal import Decimal


class ActorType(Enum):
    """Types of political actors"""
    POLITICIAN = "politician"
    PARTY = "party"
    LOBBYIST = "lobbyist"
    CORPORATION = "corporation"
    NGO = "ngo"
    LABOR_UNION = "labor_union"
    THINK_TANK = "think_tank"
    MEDIA_OUTLET = "media_outlet"


class RelationshipType(Enum):
    """Types of political relationships"""
    COALITION = "coalition"
    OPPOSITION = "opposition"
    PATRONAGE = "patronage"
    LOBBYING = "lobbying"
    FUNDING = "funding"
    ENDORSEMENT = "endorsement"
    FAMILY = "family"
    BUSINESS = "business"
    IDEOLOGICAL = "ideological"


@dataclass
class PoliticalActor:
    """Political actor in the network"""
    actor_id: str
    name: str
    actor_type: ActorType
    country: str
    
    # Influence metrics
    formal_power: int = 0  # 0-100 scale (e.g., votes controlled, budget authority)
    informal_influence: int = 0  # 0-100 scale (soft power, network position)
    public_approval: float = 0.0  # approval rating percentage
    
    # Network position
    connections: List[str] = field(default_factory=list)  # List of actor_ids
    coalition_memberships: List[str] = field(default_factory=list)
    
    # Additional metadata
    ideology_score: float = 0.0  # -100 (far left) to +100 (far right)
    policy_priorities: List[str] = field(default_factory=list)
    
    def total_influence_score(self) -> float:
        """Calculate composite influence score"""
        # Weighted average of formal power and informal influence
        return (self.formal_power * 0.6) + (self.informal_influence * 0.4)


@dataclass
class PoliticalRelationship:
    """Relationship between political actors"""
    source_actor_id: str
    target_actor_id: str
    relationship_type: RelationshipType
    strength: float  # 0-1 scale
    
    # Context
    established_date: Optional[datetime] = None
    description: str = ""
    
    # Evidence/intelligence
    financial_flows: Decimal = Decimal('0')  # money flowing source -> target
    interaction_frequency: int = 0  # meetings, votes together, etc.
    public_visibility: bool = False  # publicly known relationship
    
    # Risk flags
    conflict_of_interest: bool = False
    ethical_concerns: List[str] = field(default_factory=list)


@dataclass
class InfluenceScore:
    """Detailed influence scoring for an actor"""
    actor_id: str
    
    # Component scores (0-100 each)
    positional_power: float = 0.0  # formal position/rank
    network_centrality: float = 0.0  # network analysis metrics
    resource_control: float = 0.0  # budget, staff, assets
    public_support: float = 0.0  # polling, approval ratings
    media_presence: float = 0.0  # media mentions, visibility
    
    # Composite score
    overall_influence: float = 0.0
    
    # Trend
    influence_trajectory: str = "stable"  # rising, falling, stable
    
    def calculate_overall(self) -> float:
        """Calculate weighted overall influence score"""
        weights = {
            'positional_power': 0.25,
            'network_centrality': 0.20,
            'resource_control': 0.20,
            'public_support': 0.20,
            'media_presence': 0.15
        }
        
        self.overall_influence = (
            self.positional_power * weights['positional_power'] +
            self.network_centrality * weights['network_centrality'] +
            self.resource_control * weights['resource_control'] +
            self.public_support * weights['public_support'] +
            self.media_presence * weights['media_presence']
        )
        
        return self.overall_influence


@dataclass
class CoalitionAnalysis:
    """Analysis of political coalition"""
    coalition_id: str
    name: str
    members: List[str]  # actor_ids
    formed_date: datetime
    
    # Cohesion metrics
    ideological_coherence: float = 0.0  # 0-1, how aligned ideologically
    voting_cohesion: float = 0.0  # 0-1, how often vote together
    stability_score: float = 0.0  # 0-1, likelihood to persist
    
    # Power metrics
    combined_seats: int = 0
    combined_votes: int = 0
    government_participation: bool = False
    
    # Fragmentation risks
    internal_factions: List[str] = field(default_factory=list)
    defection_risks: List[str] = field(default_factory=list)
    
    def is_majority(self, total_seats: int) -> bool:
        """Check if coalition has majority"""
        return self.combined_seats > (total_seats / 2)
    
    def predict_stability(self) -> str:
        """Predict coalition stability"""
        if self.stability_score > 0.75:
            return "Highly Stable"
        elif self.stability_score > 0.5:
            return "Moderately Stable"
        elif self.stability_score > 0.25:
            return "Unstable"
        return "Highly Unstable"


@dataclass
class LobbyingNetwork:
    """Lobbying and influence network analysis"""
    network_id: str
    industry_sector: str
    
    # Actors involved
    lobbyists: List[str] = field(default_factory=list)  # actor_ids
    target_politicians: List[str] = field(default_factory=list)
    client_corporations: List[str] = field(default_factory=list)
    
    # Financial flows
    total_lobbying_spend: Decimal = Decimal('0')
    disclosed_amount: Decimal = Decimal('0')
    dark_money_estimate: Decimal = Decimal('0')
    
    # Influence outcomes
    legislation_influenced: List[str] = field(default_factory=list)
    regulatory_captures: List[str] = field(default_factory=list)
    
    # Transparency metrics
    disclosure_completeness: float = 0.0  # 0-1
    foreign_influence_present: bool = False
    
    def calculate_dark_money_pct(self) -> float:
        """Calculate percentage of dark money"""
        if self.total_lobbying_spend > 0:
            return float((self.dark_money_estimate / self.total_lobbying_spend) * 100)
        return 0.0


@dataclass
class PowerStructureAnalysis:
    """Analysis of overall power structure in a political system"""
    system_id: str
    country: str
    analysis_date: datetime
    
    # Power distribution
    power_concentration_index: float = 0.0  # 0-1, Gini-like coefficient
    ruling_coalition: Optional[str] = None
    opposition_strength: float = 0.0  # 0-100
    
    # Key power brokers
    most_influential_actors: List[Tuple[str, float]] = field(default_factory=list)  # (actor_id, score)
    kingmakers: List[str] = field(default_factory=list)  # Swing actors
    
    # Institutional balance
    executive_power: float = 0.0  # 0-100
    legislative_power: float = 0.0
    judicial_independence: float = 0.0
    
    # Stability assessment
    regime_stability: float = 0.0  # 0-100
    coup_risk_score: float = 0.0  # 0-100
    democratic_health: float = 0.0  # 0-100
    
    def power_balance_type(self) -> str:
        """Classify type of power balance"""
        if self.power_concentration_index > 0.7:
            return "Highly Concentrated (Authoritarian tendency)"
        elif self.power_concentration_index > 0.5:
            return "Concentrated (Dominant party/leader)"
        elif self.power_concentration_index > 0.3:
            return "Moderately Distributed"
        return "Highly Distributed (Fragmented)"


class PoliticalNetworkMapper:
    """
    Main analyzer for political network intelligence
    Based on Urdinez Ch 11 (Advanced Political Data Management)
    """
    
    def __init__(self):
        self.actors: Dict[str, PoliticalActor] = {}
        self.relationships: List[PoliticalRelationship] = {}
        self.coalitions: Dict[str, CoalitionAnalysis] = {}
        self.lobbying_networks: Dict[str, LobbyingNetwork] = {}
        self.influence_scores: Dict[str, InfluenceScore] = {}
    
    def add_actor(self, actor: PoliticalActor):
        """Add political actor to network"""
        self.actors[actor.actor_id] = actor
    
    def add_relationship(self, relationship: PoliticalRelationship):
        """Add relationship to network"""
        rel_key = f"{relationship.source_actor_id}_{relationship.target_actor_id}"
        self.relationships[rel_key] = relationship
        
        # Update actor connections
        if relationship.source_actor_id in self.actors:
            if relationship.target_actor_id not in self.actors[relationship.source_actor_id].connections:
                self.actors[relationship.source_actor_id].connections.append(relationship.target_actor_id)
    
    def calculate_network_centrality(self, actor_id: str) -> float:
        """
        Calculate network centrality score for an actor
        Uses simplified degree centrality (connections / total_actors)
        """
        actor = self.actors.get(actor_id)
        if not actor or not self.actors:
            return 0.0
        
        # Degree centrality
        degree = len(actor.connections)
        max_possible_connections = len(self.actors) - 1
        
        if max_possible_connections > 0:
            centrality = (degree / max_possible_connections) * 100
            return min(centrality, 100.0)
        
        return 0.0
    
    def identify_power_brokers(self, top_n: int = 10) -> List[Tuple[str, float]]:
        """
        Identify top power brokers in the network
        Returns list of (actor_id, influence_score) tuples
        """
        power_rankings = []
        
        for actor_id, actor in self.actors.items():
            # Calculate composite score
            centrality = self.calculate_network_centrality(actor_id)
            influence = actor.total_influence_score()
            
            composite_score = (centrality * 0.4) + (influence * 0.6)
            power_rankings.append((actor_id, composite_score))
        
        # Sort by score descending
        power_rankings.sort(key=lambda x: x[1], reverse=True)
        
        return power_rankings[:top_n]
    
    def detect_coalition_patterns(self) -> List[List[str]]:
        """
        Detect natural coalition patterns based on relationships
        Uses simple clustering based on relationship strength
        """
        # Find groups of actors with strong mutual relationships
        coalitions = []
        processed = set()
        
        for actor_id in self.actors.keys():
            if actor_id in processed:
                continue
            
            # Find closely connected actors
            coalition = self._find_connected_group(actor_id, processed)
            
            if len(coalition) >= 2:  # Minimum 2 actors for a coalition
                coalitions.append(coalition)
            
            processed.update(coalition)
        
        return coalitions
    
    def _find_connected_group(self, start_actor_id: str, processed: Set[str], 
                             min_strength: float = 0.5) -> List[str]:
        """Helper function to find strongly connected actors"""
        group = [start_actor_id]
        to_check = [start_actor_id]
        checked = set()
        
        while to_check:
            current = to_check.pop(0)
            if current in checked:
                continue
            checked.add(current)
            
            # Find strong relationships
            for rel_key, rel in self.relationships.items():
                if rel.strength >= min_strength:
                    if rel.source_actor_id == current and rel.target_actor_id not in group:
                        group.append(rel.target_actor_id)
                        to_check.append(rel.target_actor_id)
                    elif rel.target_actor_id == current and rel.source_actor_id not in group:
                        group.append(rel.source_actor_id)
                        to_check.append(rel.source_actor_id)
        
        return group
    
    def analyze_lobbying_influence(self, industry: str) -> Dict[str, any]:
        """
        Analyze lobbying influence for a specific industry
        Returns influence metrics and key targets
        """
        relevant_networks = [
            net for net in self.lobbying_networks.values()
            if net.industry_sector == industry
        ]
        
        if not relevant_networks:
            return {}
        
        # Aggregate metrics
        total_spend = sum(net.total_lobbying_spend for net in relevant_networks)
        all_targets = []
        for net in relevant_networks:
            all_targets.extend(net.target_politicians)
        
        # Count targeting frequency
        target_frequency = {}
        for target in all_targets:
            target_frequency[target] = target_frequency.get(target, 0) + 1
        
        # Get most targeted politicians
        top_targets = sorted(target_frequency.items(), key=lambda x: x[1], reverse=True)[:10]
        
        analysis = {
            'industry': industry,
            'total_lobbying_spend': str(total_spend),
            'active_networks': len(relevant_networks),
            'unique_targets': len(set(all_targets)),
            'top_targets': [
                {'actor_id': actor_id, 'lobbying_frequency': freq}
                for actor_id, freq in top_targets
            ],
            'foreign_influence_detected': any(net.foreign_influence_present for net in relevant_networks),
            'average_transparency': sum(net.disclosure_completeness for net in relevant_networks) / len(relevant_networks)
        }
        
        return analysis
    
    def map_patronage_networks(self) -> Dict[str, List[str]]:
        """
        Map patronage relationships (patron -> clients)
        Key for understanding power distribution
        """
        patronage_map = {}
        
        for rel_key, rel in self.relationships.items():
            if rel.relationship_type == RelationshipType.PATRONAGE:
                patron = rel.source_actor_id
                client = rel.target_actor_id
                
                if patron not in patronage_map:
                    patronage_map[patron] = []
                patronage_map[patron].append(client)
        
        return patronage_map
    
    def assess_coalition_stability(self, coalition_id: str) -> Dict[str, any]:
        """
        Assess stability and cohesion of a political coalition
        """
        coalition = self.coalitions.get(coalition_id)
        if not coalition:
            return {}
        
        # Calculate ideological spread
        ideologies = []
        for member_id in coalition.members:
            actor = self.actors.get(member_id)
            if actor:
                ideologies.append(actor.ideology_score)
        
        ideological_spread = max(ideologies) - min(ideologies) if ideologies else 0
        
        # Assess internal relationship strength
        internal_strength = []
        for i, member1 in enumerate(coalition.members):
            for member2 in coalition.members[i+1:]:
                rel_key1 = f"{member1}_{member2}"
                rel_key2 = f"{member2}_{member1}"
                
                rel = self.relationships.get(rel_key1) or self.relationships.get(rel_key2)
                if rel:
                    internal_strength.append(rel.strength)
        
        avg_internal_strength = sum(internal_strength) / len(internal_strength) if internal_strength else 0
        
        assessment = {
            'coalition_id': coalition_id,
            'member_count': len(coalition.members),
            'ideological_spread': ideological_spread,
            'avg_relationship_strength': avg_internal_strength,
            'voting_cohesion': coalition.voting_cohesion,
            'stability_prediction': coalition.predict_stability(),
            'defection_risks': coalition.defection_risks,
            'fragmentation_risk': 'HIGH' if ideological_spread > 50 else 'MEDIUM' if ideological_spread > 25 else 'LOW'
        }
        
        return assessment
    
    def generate_power_structure_report(self, country: str) -> PowerStructureAnalysis:
        """
        Generate comprehensive power structure analysis for a country
        """
        country_actors = {
            aid: actor for aid, actor in self.actors.items()
            if actor.country == country
        }
        
        if not country_actors:
            return PowerStructureAnalysis(
                system_id=f"{country}_power_structure",
                country=country,
                analysis_date=datetime.now()
            )
        
        # Calculate power concentration (Gini-like coefficient)
        influence_scores = [actor.total_influence_score() for actor in country_actors.values()]
        power_concentration = self._calculate_gini(influence_scores)
        
        # Identify most influential
        top_influential = self.identify_power_brokers(top_n=10)
        top_influential = [(aid, score) for aid, score in top_influential 
                          if aid in country_actors]
        
        # Assess institutional balance (placeholder - would need real data)
        analysis = PowerStructureAnalysis(
            system_id=f"{country}_power_structure",
            country=country,
            analysis_date=datetime.now(),
            power_concentration_index=power_concentration,
            most_influential_actors=top_influential,
            executive_power=60.0,  # Placeholder
            legislative_power=30.0,
            judicial_independence=70.0,
            regime_stability=75.0,
            democratic_health=68.0
        )
        
        return analysis
    
    def _calculate_gini(self, values: List[float]) -> float:
        """Calculate Gini coefficient for power concentration"""
        if not values:
            return 0.0
        
        sorted_values = sorted(values)
        n = len(sorted_values)
        cumsum = sum(sorted_values)
        
        if cumsum == 0:
            return 0.0
        
        # Simplified Gini calculation
        gini_sum = sum((2 * i - n - 1) * val for i, val in enumerate(sorted_values, 1))
        gini = gini_sum / (n * cumsum)
        
        return abs(gini)


# Sample data for demonstration
def create_sample_political_network() -> PoliticalNetworkMapper:
    """Create sample political network for testing"""
    mapper = PoliticalNetworkMapper()
    
    # Create political actors
    president = PoliticalActor(
        actor_id="POTUS",
        name="President Smith",
        actor_type=ActorType.POLITICIAN,
        country="USA",
        formal_power=95,
        informal_influence=85,
        public_approval=52.3,
        ideology_score=15.0,  # Center-right
        policy_priorities=["Economy", "Defense", "Healthcare"]
    )
    
    speaker = PoliticalActor(
        actor_id="SPEAKER",
        name="Speaker Johnson",
        actor_type=ActorType.POLITICIAN,
        country="USA",
        formal_power=85,
        informal_influence=80,
        public_approval=45.1,
        ideology_score=-20.0,  # Center-left
        policy_priorities=["Healthcare", "Education", "Climate"]
    )
    
    senator_1 = PoliticalActor(
        actor_id="SEN_001",
        name="Senator Williams",
        actor_type=ActorType.POLITICIAN,
        country="USA",
        formal_power=60,
        informal_influence=70,
        public_approval=58.7,
        ideology_score=25.0,  # Right
        policy_priorities=["Tax Reform", "Deregulation"]
    )
    
    lobby_tech = PoliticalActor(
        actor_id="LOBBY_TECH",
        name="Tech Industry Alliance",
        actor_type=ActorType.LOBBYIST,
        country="USA",
        formal_power=0,
        informal_influence=75,
        ideology_score=0.0,
        policy_priorities=["Tech Regulation", "Immigration", "Trade"]
    )
    
    # Add actors to network
    mapper.add_actor(president)
    mapper.add_actor(speaker)
    mapper.add_actor(senator_1)
    mapper.add_actor(lobby_tech)
    
    # Create relationships
    rel_1 = PoliticalRelationship(
        source_actor_id="POTUS",
        target_actor_id="SEN_001",
        relationship_type=RelationshipType.COALITION,
        strength=0.8,
        established_date=datetime(2024, 1, 1),
        description="Strong partisan alliance",
        interaction_frequency=52,  # Weekly meetings
        public_visibility=True
    )
    
    rel_2 = PoliticalRelationship(
        source_actor_id="LOBBY_TECH",
        target_actor_id="SPEAKER",
        relationship_type=RelationshipType.LOBBYING,
        strength=0.65,
        financial_flows=Decimal('2500000'),
        interaction_frequency=24,
        public_visibility=True
    )
    
    rel_3 = PoliticalRelationship(
        source_actor_id="LOBBY_TECH",
        target_actor_id="SEN_001",
        relationship_type=RelationshipType.LOBBYING,
        strength=0.55,
        financial_flows=Decimal('1800000'),
        interaction_frequency=18
    )
    
    mapper.add_relationship(rel_1)
    mapper.add_relationship(rel_2)
    mapper.add_relationship(rel_3)
    
    # Create coalition
    coalition = CoalitionAnalysis(
        coalition_id="RULING_COALITION",
        name="Executive-Senate Alliance",
        members=["POTUS", "SEN_001"],
        formed_date=datetime(2024, 1, 20),
        ideological_coherence=0.85,
        voting_cohesion=0.92,
        stability_score=0.78,
        combined_seats=52,
        government_participation=True
    )
    
    mapper.coalitions[coalition.coalition_id] = coalition
    
    # Create lobbying network
    lobby_network = LobbyingNetwork(
        network_id="TECH_LOBBY_NET",
        industry_sector="Technology",
        lobbyists=["LOBBY_TECH"],
        target_politicians=["SPEAKER", "SEN_001"],
        total_lobbying_spend=Decimal('15000000'),
        disclosed_amount=Decimal('12000000'),
        dark_money_estimate=Decimal('3000000'),
        legislation_influenced=["Data Privacy Act", "AI Regulation Bill"],
        disclosure_completeness=0.80
    )
    
    mapper.lobbying_networks[lobby_network.network_id] = lobby_network
    
    return mapper
