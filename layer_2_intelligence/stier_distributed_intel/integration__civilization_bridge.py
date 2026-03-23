# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_DISTRIBUTED_INTELLIGENCE - Civilization Bridge
# ═══════════════════════════════════════════════════════════════════════════════

"""
Civilization bridge.

Integrates with S_TIER_AGENT_CIVILIZATION.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class CivilizationComponent(Enum):
    """Civilization components."""
    CULTURE = "culture"
    ECONOMY = "economy"
    GOVERNANCE = "governance"
    DIPLOMACY = "diplomacy"
    INFRASTRUCTURE = "infrastructure"


class CivilizationEvent(Enum):
    """Civilization events."""
    CULTURAL_EXCHANGE = "cultural_exchange"
    TRADE = "trade"
    TREATY = "treaty"
    CONFLICT = "conflict"
    COOPERATION = "cooperation"


@dataclass
class CivilizationMessage:
    """Civilization message."""
    id: str
    event: CivilizationEvent
    source_civilization: str
    target_civilization: str
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


class CivilizationBridge:
    """
    Civilization bridge.
    
    Connects to agent civilization systems.
    """
    
    def __init__(self, node_id: str, civilization_id: str):
        self._node_id = node_id
        self._civilization_id = civilization_id
        self._messages: List[CivilizationMessage] = []
        
        # Civilization state
        self._relations: Dict[str, float] = {}  # -1 to 1
        self._treaties: Dict[str, Dict[str, Any]] = {}
        self._trade_routes: Dict[str, List[str]] = {}
        
        # Statistics
        self._stats = {
            "messages_sent": 0,
            "treaties_formed": 0,
            "trades_completed": 0,
        }
    
    def initiate_cultural_exchange(
        self,
        target_civilization: str,
        cultural_assets: List[str],
    ) -> CivilizationMessage:
        """Initiate cultural exchange."""
        message = CivilizationMessage(
            id=f"civ-{len(self._messages):06d}",
            event=CivilizationEvent.CULTURAL_EXCHANGE,
            source_civilization=self._civilization_id,
            target_civilization=target_civilization,
            data={"assets": cultural_assets},
        )
        
        self._messages.append(message)
        self._stats["messages_sent"] += 1
        
        # Improve relations
        current = self._relations.get(target_civilization, 0.0)
        self._relations[target_civilization] = min(1.0, current + 0.1)
        
        return message
    
    def propose_trade(
        self,
        target_civilization: str,
        offer: Dict[str, Any],
        request: Dict[str, Any],
    ) -> CivilizationMessage:
        """Propose trade with civilization."""
        message = CivilizationMessage(
            id=f"civ-{len(self._messages):06d}",
            event=CivilizationEvent.TRADE,
            source_civilization=self._civilization_id,
            target_civilization=target_civilization,
            data={
                "offer": offer,
                "request": request,
            },
        )
        
        self._messages.append(message)
        self._stats["messages_sent"] += 1
        
        return message
    
    def accept_trade(
        self,
        trade_id: str,
        target_civilization: str,
    ) -> Dict[str, Any]:
        """Accept trade proposal."""
        self._stats["trades_completed"] += 1
        
        # Establish trade route
        if target_civilization not in self._trade_routes:
            self._trade_routes[target_civilization] = []
        self._trade_routes[target_civilization].append(trade_id)
        
        return {
            "accepted": True,
            "trade_id": trade_id,
        }
    
    def propose_treaty(
        self,
        target_civilization: str,
        treaty_type: str,
        terms: Dict[str, Any],
    ) -> CivilizationMessage:
        """Propose treaty."""
        message = CivilizationMessage(
            id=f"civ-{len(self._messages):06d}",
            event=CivilizationEvent.TREATY,
            source_civilization=self._civilization_id,
            target_civilization=target_civilization,
            data={
                "treaty_type": treaty_type,
                "terms": terms,
            },
        )
        
        self._messages.append(message)
        self._stats["messages_sent"] += 1
        
        return message
    
    def ratify_treaty(
        self,
        treaty_id: str,
        target_civilization: str,
        terms: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Ratify treaty."""
        self._treaties[treaty_id] = {
            "with": target_civilization,
            "terms": terms,
            "ratified_at": datetime.now().isoformat(),
        }
        
        self._stats["treaties_formed"] += 1
        
        # Improve relations
        current = self._relations.get(target_civilization, 0.0)
        self._relations[target_civilization] = min(1.0, current + 0.3)
        
        return {
            "ratified": True,
            "treaty_id": treaty_id,
        }
    
    def request_cooperation(
        self,
        target_civilization: str,
        project: str,
        resources_needed: Dict[str, int],
    ) -> CivilizationMessage:
        """Request cooperation on project."""
        message = CivilizationMessage(
            id=f"civ-{len(self._messages):06d}",
            event=CivilizationEvent.COOPERATION,
            source_civilization=self._civilization_id,
            target_civilization=target_civilization,
            data={
                "project": project,
                "resources_needed": resources_needed,
            },
        )
        
        self._messages.append(message)
        self._stats["messages_sent"] += 1
        
        return message
    
    def receive_civilization_event(
        self,
        event_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Receive civilization event."""
        event = CivilizationEvent(event_data.get("event", "cooperation"))
        
        message = CivilizationMessage(
            id=event_data.get("id", f"civ-{len(self._messages):06d}"),
            event=event,
            source_civilization=event_data.get("source", "unknown"),
            target_civilization=self._civilization_id,
            data=event_data.get("data", {}),
        )
        
        self._messages.append(message)
        
        return {
            "received": True,
            "event": event.value,
        }
    
    def get_relation(
        self,
        civilization_id: str,
    ) -> float:
        """Get relation score with civilization."""
        return self._relations.get(civilization_id, 0.0)
    
    def get_treaties(
        self,
        with_civilization: Optional[str] = None,
    ) -> Dict[str, Dict[str, Any]]:
        """Get active treaties."""
        if with_civilization:
            return {
                k: v for k, v in self._treaties.items()
                if v.get("with") == with_civilization
            }
        return self._treaties.copy()
    
    def get_trade_routes(
        self,
        to_civilization: Optional[str] = None,
    ) -> Dict[str, List[str]]:
        """Get trade routes."""
        if to_civilization:
            return {to_civilization: self._trade_routes.get(to_civilization, [])}
        return self._trade_routes.copy()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        return {
            "node_id": self._node_id,
            "civilization_id": self._civilization_id,
            "relations": len(self._relations),
            "treaties": len(self._treaties),
            "trade_routes": sum(len(r) for r in self._trade_routes.values()),
            **self._stats,
        }
