"""
Asset Tracing Module
===================

Follow the money through complex transactions, identify beneficial ownership,
and trace asset flows for fraud investigations and recovery.

Author: Veritaxis Framework
Date: November 2, 2025
"""

from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Set, Any, Tuple


class AssetType(Enum):
    """Types of assets to trace"""
    CASH = "cash"
    BANK_ACCOUNT = "bank_account"
    REAL_ESTATE = "real_estate"
    VEHICLE = "vehicle"
    SECURITIES = "securities"
    CRYPTOCURRENCY = "cryptocurrency"
    BUSINESS_INTEREST = "business_interest"
    INTELLECTUAL_PROPERTY = "intellectual_property"


@dataclass
class Asset:
    """Traced asset"""
    asset_id: str
    asset_type: AssetType
    description: str
    current_value: float
    current_owner: str
    acquisition_date: Optional[datetime] = None
    acquisition_value: float = 0.0
    location: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FlowEdge:
    """Asset flow between entities"""
    from_entity: str
    to_entity: str
    amount: float
    date: datetime
    transaction_type: str
    asset_type: AssetType = AssetType.CASH
    reference: str = ""


class EntityResolver:
    """Resolve entity relationships and aliases"""
    
    def __init__(self):
        self.entity_aliases: Dict[str, Set[str]] = defaultdict(set)
        self.entity_relationships: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
    def add_alias(self, entity_id: str, alias: str) -> None:
        """Add alias for entity"""
        self.entity_aliases[entity_id].add(alias)
        
    def add_relationship(
        self,
        entity1: str,
        entity2: str,
        relationship_type: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Add relationship between entities"""
        rel = {
            'related_entity': entity2,
            'type': relationship_type,
            'metadata': metadata or {}
        }
        self.entity_relationships[entity1].append(rel)
        
    def resolve_entity(self, entity_identifier: str) -> Optional[str]:
        """Resolve entity from alias"""
        for entity_id, aliases in self.entity_aliases.items():
            if entity_identifier in aliases or entity_identifier == entity_id:
                return entity_id
        return entity_identifier
    
    def get_related_entities(
        self,
        entity_id: str,
        relationship_types: Optional[List[str]] = None
    ) -> List[str]:
        """Get entities related to this entity"""
        relationships = self.entity_relationships.get(entity_id, [])
        
        if relationship_types:
            relationships = [r for r in relationships if r['type'] in relationship_types]
        
        return [r['related_entity'] for r in relationships]


class BeneficialOwnershipAnalyzer:
    """Identify ultimate beneficial owners"""
    
    def __init__(self):
        self.ownership_chains: Dict[str, List[Dict[str, Any]]] = {}
        
    def add_ownership(
        self,
        entity: str,
        owner: str,
        ownership_pct: float,
        is_direct: bool = True
    ) -> None:
        """Add ownership relationship"""
        if entity not in self.ownership_chains:
            self.ownership_chains[entity] = []
        
        self.ownership_chains[entity].append({
            'owner': owner,
            'ownership_pct': ownership_pct,
            'is_direct': is_direct,
            'level': 1 if is_direct else 2
        })
    
    def find_ultimate_beneficial_owners(
        self,
        entity: str,
        threshold: float = 25.0
    ) -> List[Dict[str, Any]]:
        """
        Find ultimate beneficial owners (UBOs) with >= threshold ownership
        
        Args:
            entity: Entity to analyze
            threshold: Minimum ownership percentage to be considered UBO
        """
        ubos = []
        visited = set()
        
        def traverse(current_entity: str, accumulated_pct: float, chain: List[str]):
            if current_entity in visited:
                return
            visited.add(current_entity)
            
            owners = self.ownership_chains.get(current_entity, [])
            
            if not owners:
                # Ultimate owner found
                if accumulated_pct >= threshold:
                    ubos.append({
                        'ubo': current_entity,
                        'ownership_pct': accumulated_pct,
                        'chain': chain + [current_entity],
                        'chain_length': len(chain) + 1
                    })
            else:
                # Continue traversing
                for owner_info in owners:
                    owner = owner_info['owner']
                    owner_pct = owner_info['ownership_pct']
                    effective_pct = accumulated_pct * (owner_pct / 100.0)
                    
                    if effective_pct >= threshold:
                        traverse(owner, effective_pct, chain + [current_entity])
        
        traverse(entity, 100.0, [])
        return ubos


class FlowAnalyzer:
    """Analyze asset flows between entities"""
    
    def __init__(self):
        self.flows: List[FlowEdge] = []
        self.entity_balances: Dict[str, float] = defaultdict(float)
        
    def add_flow(self, flow: FlowEdge) -> None:
        """Add asset flow"""
        self.flows.append(flow)
        self.entity_balances[flow.from_entity] -= flow.amount
        self.entity_balances[flow.to_entity] += flow.amount
    
    def trace_path(
        self,
        start_entity: str,
        end_entity: str,
        min_amount: float = 0.0
    ) -> List[List[FlowEdge]]:
        """Find all paths from start to end entity"""
        paths = []
        
        # Build adjacency list
        graph = defaultdict(list)
        for flow in self.flows:
            if flow.amount >= min_amount:
                graph[flow.from_entity].append(flow)
        
        # BFS to find all paths
        queue = deque([(start_entity, [start_entity], [])])
        
        while queue:
            current, path_entities, path_flows = queue.popleft()
            
            if current == end_entity:
                paths.append(path_flows)
                continue
            
            if len(path_entities) > 10:  # Prevent infinite loops
                continue
            
            for flow in graph[current]:
                if flow.to_entity not in path_entities:
                    queue.append((
                        flow.to_entity,
                        path_entities + [flow.to_entity],
                        path_flows + [flow]
                    ))
        
        return paths
    
    def identify_circular_flows(self) -> List[List[FlowEdge]]:
        """Identify circular money flows (potential laundering)"""
        circular = []
        
        for entity in set(f.from_entity for f in self.flows):
            paths = self.trace_path(entity, entity)
            circular.extend(paths)
        
        return circular
    
    def calculate_net_position(self, entity: str) -> Dict[str, Any]:
        """Calculate net position for entity"""
        inflows = sum(f.amount for f in self.flows if f.to_entity == entity)
        outflows = sum(f.amount for f in self.flows if f.from_entity == entity)
        
        return {
            'entity': entity,
            'total_inflows': inflows,
            'total_outflows': outflows,
            'net_position': inflows - outflows,
            'current_balance': self.entity_balances[entity]
        }


class AssetRegistry:
    """Registry of traced assets"""
    
    def __init__(self):
        self.assets: Dict[str, Asset] = {}
        self.asset_history: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
    def register_asset(self, asset: Asset) -> None:
        """Register asset"""
        self.assets[asset.asset_id] = asset
        self._record_history(asset.asset_id, 'registered', asset.current_owner)
    
    def transfer_asset(
        self,
        asset_id: str,
        new_owner: str,
        transfer_date: datetime,
        transfer_value: Optional[float] = None
    ) -> bool:
        """Transfer asset to new owner"""
        if asset_id not in self.assets:
            return False
        
        asset = self.assets[asset_id]
        old_owner = asset.current_owner
        asset.current_owner = new_owner
        
        if transfer_value:
            asset.current_value = transfer_value
        
        self._record_history(
            asset_id,
            'transferred',
            new_owner,
            {'from': old_owner, 'value': transfer_value, 'date': transfer_date}
        )
        
        return True
    
    def _record_history(
        self,
        asset_id: str,
        action: str,
        actor: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """Record asset history"""
        self.asset_history[asset_id].append({
            'timestamp': datetime.now(),
            'action': action,
            'actor': actor,
            'metadata': metadata or {}
        })
    
    def get_ownership_history(self, asset_id: str) -> List[Dict[str, Any]]:
        """Get complete ownership history"""
        return self.asset_history.get(asset_id, [])
    
    def find_assets_by_owner(self, owner: str) -> List[Asset]:
        """Find all assets owned by entity"""
        return [asset for asset in self.assets.values() if asset.current_owner == owner]


class RecoveryCalculator:
    """Calculate potential asset recovery"""
    
    def __init__(self):
        self.recovery_scenarios: List[Dict[str, Any]] = []
        
    def calculate_recovery(
        self,
        stolen_amount: float,
        traced_assets: List[Asset],
        recovery_costs_pct: float = 0.20
    ) -> Dict[str, Any]:
        """
        Calculate potential recovery from traced assets
        
        Args:
            stolen_amount: Amount stolen/lost
            traced_assets: Assets that have been traced
            recovery_costs_pct: Estimated costs as % of recovery
        """
        total_asset_value = sum(asset.current_value for asset in traced_assets)
        
        # Estimate recoverable amount (some assets may be encumbered, sold, etc.)
        liquid_assets = [a for a in traced_assets if a.asset_type in [
            AssetType.CASH, AssetType.BANK_ACCOUNT, AssetType.SECURITIES
        ]]
        illiquid_assets = [a for a in traced_assets if a not in liquid_assets]
        
        liquid_value = sum(a.current_value for a in liquid_assets)
        illiquid_value = sum(a.current_value for a in illiquid_assets)
        
        # Liquid assets: 90% recoverable, Illiquid: 60% recoverable
        estimated_recoverable = (liquid_value * 0.90) + (illiquid_value * 0.60)
        
        # Subtract recovery costs
        net_recoverable = estimated_recoverable * (1 - recovery_costs_pct)
        
        recovery_rate = (net_recoverable / stolen_amount * 100) if stolen_amount > 0 else 0
        
        scenario = {
            'stolen_amount': stolen_amount,
            'total_asset_value': total_asset_value,
            'liquid_assets': {
                'count': len(liquid_assets),
                'value': liquid_value
            },
            'illiquid_assets': {
                'count': len(illiquid_assets),
                'value': illiquid_value
            },
            'estimated_recoverable': estimated_recoverable,
            'recovery_costs': estimated_recoverable * recovery_costs_pct,
            'net_recoverable': net_recoverable,
            'recovery_rate_pct': recovery_rate,
            'recovery_shortfall': max(0, stolen_amount - net_recoverable)
        }
        
        self.recovery_scenarios.append(scenario)
        return scenario


class AssetTracer:
    """Main asset tracing orchestrator"""
    
    def __init__(self):
        self.entity_resolver = EntityResolver()
        self.beneficial_ownership = BeneficialOwnershipAnalyzer()
        self.flow_analyzer = FlowAnalyzer()
        self.asset_registry = AssetRegistry()
        self.recovery_calculator = RecoveryCalculator()
        
    async def trace_investigation(
        self,
        suspect_entity: str,
        stolen_amount: float,
        transactions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Comprehensive asset tracing investigation
        
        Args:
            suspect_entity: Primary suspect entity
            stolen_amount: Amount to trace
            transactions: Transaction data
        """
        results = {
            'suspect_entity': suspect_entity,
            'stolen_amount': stolen_amount,
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        # Build flow graph
        for trans in transactions:
            flow = FlowEdge(
                from_entity=trans['from'],
                to_entity=trans['to'],
                amount=trans['amount'],
                date=trans['date'],
                transaction_type=trans.get('type', 'transfer')
            )
            self.flow_analyzer.add_flow(flow)
        
        # Trace flows from suspect
        all_entities = set()
        for trans in transactions:
            all_entities.add(trans['from'])
            all_entities.add(trans['to'])
        
        traced_paths = {}
        for entity in all_entities:
            if entity != suspect_entity:
                paths = self.flow_analyzer.trace_path(suspect_entity, entity)
                if paths:
                    traced_paths[entity] = paths
        
        results['traced_paths'] = {
            'destination_count': len(traced_paths),
            'total_paths': sum(len(paths) for paths in traced_paths.values())
        }
        
        # Identify circular flows
        circular = self.flow_analyzer.identify_circular_flows()
        results['circular_flows'] = {
            'count': len(circular),
            'suspicious_layering': len(circular) > 0
        }
        
        # Calculate net positions
        positions = {}
        for entity in all_entities:
            positions[entity] = self.flow_analyzer.calculate_net_position(entity)
        
        # Find entities with positive net positions (potential asset holders)
        asset_holders = [
            entity for entity, pos in positions.items()
            if pos['net_position'] > 0
        ]
        
        results['potential_asset_holders'] = asset_holders
        results['positions'] = positions
        
        # Mock asset discovery (in real implementation, would integrate with asset databases)
        traced_assets = []
        for holder in asset_holders[:5]:  # Top 5
            traced_assets.append(Asset(
                asset_id=f"ASSET-{holder}",
                asset_type=AssetType.BANK_ACCOUNT,
                description=f"Bank account held by {holder}",
                current_value=positions[holder]['net_position'],
                current_owner=holder
            ))
        
        # Calculate recovery potential
        recovery = self.recovery_calculator.calculate_recovery(
            stolen_amount,
            traced_assets
        )
        results['recovery_analysis'] = recovery
        
        return results
