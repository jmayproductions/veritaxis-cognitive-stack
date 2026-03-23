"""
World State Management
======================

Manages the global state of the simulation, including:
- Nation states and their attributes
- Relationships between nations
- Active events and their effects
- Historical snapshots for time-series analysis
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from copy import deepcopy
import json

from ..models.entity import GeopoliticalEntity
from .models import (
    TradeRelationship,
    AllianceRelationship,
    DiplomaticRelationship,
    ConflictRelationship,
    DependencyRelationship,
    RelationshipRegistry,
)
from .events import GeopoliticalEvent, EventConsequence, ConsequenceCalculator


@dataclass
class StateSnapshot:
    """
    Point-in-time snapshot of world state.
    
    Used for time-series analysis and rollback.
    """
    timestamp: datetime
    nations: Dict[str, Dict[str, Any]]  # nation_name -> state dict
    relationships: Dict[str, Any]  # Serialized relationships
    active_events: List[str]  # Event IDs
    
    def to_dict(self) -> Dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "nations": self.nations,
            "relationships": self.relationships,
            "active_events": self.active_events,
        }
    
    def save(self, path: str):
        """Save snapshot to file"""
        with open(path, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load(cls, path: str) -> 'StateSnapshot':
        """Load snapshot from file"""
        with open(path, 'r') as f:
            data = json.load(f)
        
        return cls(
            timestamp=datetime.fromisoformat(data['timestamp']),
            nations=data['nations'],
            relationships=data['relationships'],
            active_events=data['active_events'],
        )


class WorldState:
    """
    Complete state of the geopolitical world.
    
    Manages:
    - Nation entities and their dynamic attributes
    - Bilateral and multilateral relationships
    - Event application and consequence propagation
    - Historical tracking
    """
    
    def __init__(
        self,
        nations: Optional[Dict[str, GeopoliticalEntity]] = None,
        registry: Optional[RelationshipRegistry] = None,
        start_date: Optional[datetime] = None,
    ):
        """
        Initialize world state.
        
        Args:
            nations: Dictionary of nation_name -> GeopoliticalEntity
            registry: Relationship registry
            start_date: Simulation start date
        """
        self.nations = nations or {}
        self.registry = registry or RelationshipRegistry()
        self.current_time = start_date or datetime.now()
        
        # Event tracking
        self.event_history: List[GeopoliticalEvent] = []
        self.active_events: Dict[str, GeopoliticalEvent] = {}  # event_id -> event
        
        # State tracking
        self.snapshots: List[StateSnapshot] = []
        
        # Consequence calculator
        self.calculator = ConsequenceCalculator()
    
    def add_nation(self, nation: GeopoliticalEntity):
        """Add nation to world state"""
        self.nations[nation.name] = nation
    
    def get_nation(self, name: str) -> Optional[GeopoliticalEntity]:
        """Get nation by name"""
        return self.nations.get(name)
    
    def apply_event(self, event: GeopoliticalEvent) -> EventConsequence:
        """
        Apply event and calculate consequences.
        
        This is the core simulation step:
        1. Calculate immediate consequences
        2. Update world state
        3. Check for cascade events
        4. Return full consequence object
        
        Args:
            event: Event to apply
        
        Returns:
            EventConsequence with all impacts
        """
        print(f"\n[{self.current_time.strftime('%Y-%m-%d')}] Applying event: {event.description}")
        
        # Calculate consequences based on event type
        consequence = self._calculate_consequence(event)
        
        # Apply economic impacts
        for nation_name, gdp_change in consequence.economic_impact.items():
            nation = self.get_nation(nation_name)
            if nation and nation.gdp:
                new_gdp = nation.gdp * (1 + gdp_change)
                print(f"  → {nation_name} GDP: ${nation.gdp/1e12:.2f}T → ${new_gdp/1e12:.2f}T ({gdp_change:+.2%})")
                nation.gdp = new_gdp
        
        # Apply diplomatic impacts
        for (nation_a, nation_b), relationship_change in consequence.diplomatic_impact.items():
            diplo = self.registry.get_diplomatic(nation_a, nation_b)
            if diplo:
                old_score = diplo.relationship_score
                diplo.relationship_score = max(-1.0, min(1.0, old_score + relationship_change))
                print(f"  → {nation_a}-{nation_b} relations: {old_score:.2f} → {diplo.relationship_score:.2f}")
        
        # Track event
        self.event_history.append(event)
        self.active_events[event.event_id] = event
        
        # Process cascade events
        if consequence.cascade_events:
            print(f"  → Cascade: {len(consequence.cascade_events)} events triggered")
            for cascade_event in consequence.cascade_events:
                # Recursively apply cascade events
                self.apply_event(cascade_event)
        
        return consequence
    
    def _calculate_consequence(self, event: GeopoliticalEvent) -> EventConsequence:
        """Route event to appropriate consequence calculator"""
        from .events import EventType
        
        if event.event_type == EventType.TRADE_EMBARGO:
            return self.calculator.calculate_trade_embargo(
                event,
                self.registry.trade
            )
        
        elif event.event_type == EventType.INVASION:
            # Build military balance
            military_balance = {
                name: entity.active_military_personnel or 0
                for name, entity in self.nations.items()
            }
            return self.calculator.calculate_invasion(
                event,
                self.registry.alliances,
                military_balance
            )
        
        elif event.event_type == EventType.SANCTIONS:
            return self.calculator.calculate_sanctions(
                event,
                self.registry.trade
            )
        
        else:
            # Default: minimal consequence
            return EventConsequence(
                event=event,
                affected_nations=[event.initiator],
                duration_days=30,
            )
    
    def advance_time(self, days: int = 1):
        """Advance simulation time"""
        self.current_time += timedelta(days=days)
    
    def take_snapshot(self) -> StateSnapshot:
        """Create snapshot of current state"""
        nations_dict = {
            name: {
                "gdp": entity.gdp,
                "population": entity.population,
                "military_personnel": entity.active_military_personnel,
            }
            for name, entity in self.nations.items()
        }
        
        snapshot = StateSnapshot(
            timestamp=self.current_time,
            nations=nations_dict,
            relationships=self.registry.to_dict(),
            active_events=list(self.active_events.keys()),
        )
        
        self.snapshots.append(snapshot)
        return snapshot
    
    def get_global_gdp(self) -> float:
        """Calculate total global GDP"""
        return sum(
            nation.gdp or 0
            for nation in self.nations.values()
        )
    
    def get_total_casualties(self) -> int:
        """Get total casualties from all active conflicts"""
        return sum(
            conflict.casualties
            for conflict in self.registry.get_active_conflicts()
        )
    
    def get_combatants(self) -> List[str]:
        """Get all nations involved in active conflicts"""
        combatants = set()
        for conflict in self.registry.get_active_conflicts():
            combatants.update(conflict.get_all_combatants())
        return list(combatants)
    
    def get_summary(self) -> Dict:
        """Get summary statistics"""
        return {
            "current_time": self.current_time.isoformat(),
            "nations_count": len(self.nations),
            "global_gdp": self.get_global_gdp(),
            "active_conflicts": len(self.registry.get_active_conflicts()),
            "total_casualties": self.get_total_casualties(),
            "events_processed": len(self.event_history),
            "combatants": self.get_combatants(),
        }
    
    def clone(self) -> 'WorldState':
        """Create deep copy of world state for branching simulations"""
        return deepcopy(self)
