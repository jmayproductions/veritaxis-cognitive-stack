"""
Event System for Geopolitical Simulation
=========================================

Models discrete events (actions) and their cascading consequences.

Event types:
- Economic: Sanctions, tariffs, embargoes, currency manipulation
- Military: Invasions, blockades, cyberattacks, nuclear tests
- Diplomatic: Alliance formation/withdrawal, embassy closures
- Internal: Coups, elections, regime changes
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from enum import Enum


class EventType(Enum):
    """Categories of geopolitical events"""
    
    # Economic Events
    TRADE_EMBARGO = "trade_embargo"
    SANCTIONS = "sanctions"
    TARIFFS = "tariffs"
    CURRENCY_DEVALUATION = "currency_devaluation"
    DEBT_DEFAULT = "debt_default"
    RESOURCE_CUTOFF = "resource_cutoff"  # Cut off oil/gas/chips
    SEIZE_ASSETS = "seize_assets"
    
    # Military Events
    MILITARY_BUILDUP = "military_buildup"
    BORDER_INCURSION = "border_incursion"
    AIRSPACE_VIOLATION = "airspace_violation"
    NAVAL_BLOCKADE = "naval_blockade"
    CHOKEPOINT_BLOCKADE = "chokepoint_blockade"  # Block Strait of Hormuz, Suez Canal, etc.
    INVASION = "invasion"
    NUCLEAR_TEST = "nuclear_test"
    PROXY_WAR_SUPPORT = "proxy_war_support"
    
    # Cyber Events
    CYBER_ATTACK = "cyber_attack"
    INFRASTRUCTURE_SABOTAGE = "infrastructure_sabotage"
    DISINFORMATION_CAMPAIGN = "disinformation_campaign"
    SUPPLY_CHAIN_ATTACK = "supply_chain_attack"
    
    # Diplomatic Events
    EMBASSY_CLOSURE = "embassy_closure"
    DIPLOMATIC_EXPULSION = "diplomatic_expulsion"
    ALLIANCE_FORMATION = "alliance_formation"
    ALLIANCE_WITHDRAWAL = "alliance_withdrawal"
    SUMMIT_MEETING = "summit_meeting"
    TREATY_SIGNING = "treaty_signing"
    TREATY_VIOLATION = "treaty_violation"
    
    # Internal Events
    REGIME_CHANGE = "regime_change"
    COUP = "coup"
    ELECTION = "election"
    CIVIL_WAR = "civil_war"
    MASS_PROTEST = "mass_protest"
    ECONOMIC_COLLAPSE = "economic_collapse"
    
    # Hybrid/Special
    HOSTAGE_SITUATION = "hostage_situation"
    ASSASSINATION = "assassination"
    TERRORIST_ATTACK = "terrorist_attack"


@dataclass
class EventProbability:
    """
    Probability distribution for event occurrence.
    
    Used in Monte Carlo simulations to model uncertainty.
    """
    base_probability: float  # 0-1: Base chance of event
    conditional_probabilities: Dict[str, float] = field(default_factory=dict)  # condition -> probability modifier
    
    def __post_init__(self):
        assert 0 <= self.base_probability <= 1, "Base probability must be 0-1"
    
    def calculate(self, conditions: List[str]) -> float:
        """
        Calculate actual probability given current conditions.
        
        Args:
            conditions: List of active conditions (e.g., ["tension_high", "alliance_triggered"])
        
        Returns:
            Adjusted probability (0-1)
        """
        prob = self.base_probability
        
        for condition in conditions:
            if condition in self.conditional_probabilities:
                prob *= self.conditional_probabilities[condition]
        
        return min(prob, 1.0)  # Cap at 1.0


@dataclass
class GeopoliticalEvent:
    """
    Discrete geopolitical event (action taken by an entity).
    
    Events trigger consequences that cascade through the world state.
    """
    event_id: str
    event_type: EventType
    timestamp: datetime
    initiator: str  # Nation name
    target: Optional[str] = None  # Target nation (if applicable)
    
    # Event-specific parameters
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    probability: Optional[EventProbability] = None
    triggered_by: Optional[str] = None  # Event ID that caused this
    
    # Description
    description: str = ""
    
    def __post_init__(self):
        if not self.description:
            self.description = self._generate_description()
    
    def _generate_description(self) -> str:
        """Auto-generate human-readable description"""
        if self.target:
            return f"{self.initiator} performs {self.event_type.value} against {self.target}"
        else:
            return f"{self.initiator} performs {self.event_type.value}"
    
    def to_dict(self) -> Dict:
        return {
            "event_id": self.event_id,
            "event_type": self.event_type.value,
            "timestamp": self.timestamp.isoformat(),
            "initiator": self.initiator,
            "target": self.target,
            "parameters": self.parameters,
            "description": self.description,
        }


@dataclass
class EventConsequence:
    """
    Consequences of a geopolitical event.
    
    Tracks impacts across economic, military, and diplomatic dimensions.
    """
    event: GeopoliticalEvent
    
    # Affected nations
    affected_nations: List[str] = field(default_factory=list)
    
    # Economic impacts (nation -> GDP % change)
    economic_impact: Dict[str, float] = field(default_factory=dict)
    
    # Military impacts (nation -> readiness/capability change)
    military_impact: Dict[str, float] = field(default_factory=dict)
    
    # Diplomatic impacts (relationship change between pairs)
    diplomatic_impact: Dict[Tuple[str, str], float] = field(default_factory=dict)
    
    # Cascade effects
    cascade_events: List[GeopoliticalEvent] = field(default_factory=list)
    cascade_probability: float = 0.0  # Chance of cascading
    
    # Duration
    duration_days: int = 30  # How long effects last
    
    # Casualties (if applicable)
    casualties: Dict[str, int] = field(default_factory=dict)  # nation -> casualty count
    
    def get_total_economic_impact(self) -> float:
        """Sum of all economic impacts (absolute value)"""
        return sum(abs(impact) for impact in self.economic_impact.values())
    
    def get_total_casualties(self) -> int:
        """Sum of all casualties"""
        return sum(self.casualties.values())
    
    def to_dict(self) -> Dict:
        return {
            "event": self.event.to_dict(),
            "affected_nations": self.affected_nations,
            "economic_impact": self.economic_impact,
            "military_impact": self.military_impact,
            "cascade_probability": self.cascade_probability,
            "duration_days": self.duration_days,
            "total_casualties": self.get_total_casualties(),
            "total_economic_impact": self.get_total_economic_impact(),
        }


# Event consequence calculators
class ConsequenceCalculator:
    """
    Calculates consequences of events based on world state.
    
    Uses relationship data to model cascade effects.
    """
    
    @staticmethod
    def calculate_trade_embargo(
        event: GeopoliticalEvent,
        trade_network: Dict[Tuple[str, str], Any]
    ) -> EventConsequence:
        """
        Calculate impact of trade embargo.
        
        Example: USA embargoes China
        - China loses exports → GDP impact
        - USA loses imports → substitution costs
        - Alternative suppliers gain → Taiwan/Vietnam benefit
        """
        initiator = event.initiator
        target = event.target
        
        consequence = EventConsequence(event=event)
        
        if not target:
            return consequence
        
        # Find trade relationships
        key = (target, initiator)  # Target exports to initiator
        if key in trade_network:
            trade = trade_network[key]
            
            # Target loses export revenue
            # Simplified: 1% GDP loss per $100B lost trade
            target_gdp_loss = -(trade.annual_volume_usd / 100_000_000_000) * 0.01
            consequence.economic_impact[target] = target_gdp_loss
            
            # Initiator pays substitution premium (10% higher cost)
            initiator_cost = -(trade.annual_volume_usd * 0.10) / 100_000_000_000 * 0.01
            consequence.economic_impact[initiator] = initiator_cost
            
            consequence.affected_nations = [initiator, target]
        
        # Diplomatic impact: relationship deteriorates
        consequence.diplomatic_impact[(initiator, target)] = -0.3
        
        consequence.duration_days = 365  # Embargo lasts ~1 year
        
        return consequence
    
    @staticmethod
    def calculate_invasion(
        event: GeopoliticalEvent,
        alliances: Dict[str, Any],
        military_balance: Dict[str, float]
    ) -> EventConsequence:
        """
        Calculate impact of military invasion.
        
        Example: Russia invades Ukraine
        - Casualties based on military balance
        - Alliance activation (NATO response)
        - Economic sanctions cascade
        """
        aggressor = event.initiator
        defender = event.target
        
        consequence = EventConsequence(event=event)
        
        if not defender:
            return consequence
        
        # Check alliance activation
        activated_alliances = []
        for alliance_name, alliance in alliances.items():
            if hasattr(alliance, 'would_activate'):
                if alliance.would_activate(defender, "armed_attack"):
                    activated_alliances.append(alliance)
                    consequence.affected_nations.extend(alliance.members)
        
        # Economic impact: war destroys GDP
        consequence.economic_impact[aggressor] = -0.02  # -2% GDP for aggressor
        consequence.economic_impact[defender] = -0.15   # -15% GDP for defender
        
        # Casualties (simplified model)
        aggressor_strength = military_balance.get(aggressor, 100)
        defender_strength = military_balance.get(defender, 100)
        
        # Estimate casualties based on strength ratio
        total_casualties = int(min(aggressor_strength, defender_strength) * 100)
        consequence.casualties[aggressor] = total_casualties // 3
        consequence.casualties[defender] = (total_casualties * 2) // 3
        
        # Cascade: Allies impose sanctions
        if activated_alliances:
            consequence.cascade_probability = 0.9
            
            for alliance in activated_alliances:
                # Create sanction events
                for member in alliance.members:
                    sanction_event = GeopoliticalEvent(
                        event_id=f"{event.event_id}_sanction_{member}",
                        event_type=EventType.SANCTIONS,
                        timestamp=event.timestamp,
                        initiator=member,
                        target=aggressor,
                        triggered_by=event.event_id,
                    )
                    consequence.cascade_events.append(sanction_event)
        
        consequence.duration_days = 180  # War lasts ~6 months minimum
        consequence.affected_nations = list(set(consequence.affected_nations))
        
        return consequence
    
    @staticmethod
    def calculate_sanctions(
        event: GeopoliticalEvent,
        trade_network: Dict[Tuple[str, str], Any]
    ) -> EventConsequence:
        """Calculate economic sanctions impact"""
        initiator = event.initiator
        target = event.target
        
        consequence = EventConsequence(event=event)
        
        if not target:
            return consequence
        
        # Sanctions reduce trade by ~30%
        total_trade_loss = 0.0
        
        for (exporter, importer), trade in trade_network.items():
            if exporter == target and importer == initiator:
                total_trade_loss += trade.annual_volume_usd * 0.3
            elif exporter == initiator and importer == target:
                total_trade_loss += trade.annual_volume_usd * 0.3
        
        # Convert to GDP impact
        target_impact = -(total_trade_loss / 1_000_000_000_000) * 0.02  # Simplified
        initiator_impact = -(total_trade_loss / 2_000_000_000_000) * 0.01  # Initiator feels less pain
        
        consequence.economic_impact[target] = target_impact
        consequence.economic_impact[initiator] = initiator_impact
        consequence.affected_nations = [initiator, target]
        consequence.diplomatic_impact[(initiator, target)] = -0.4
        consequence.duration_days = 365
        
        return consequence
