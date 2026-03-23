"""
Covert Communications
=====================

Clandestine communication methods for agent-handler contact:
- Dead drops (physical information exchange)
- Brush passes (quick physical handoff)
- Signal sites (visual/digital signals)
- Safe houses (secure meeting locations)
- Covert channels (digital/technical communication)

Based on CIA/KGB/MI6 tradecraft manuals.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
from uuid import uuid4
import random


class CommunicationMethod(Enum):
    """Types of covert communication"""
    DEAD_DROP = "dead_drop"
    BRUSH_PASS = "brush_pass"
    SIGNAL_SITE = "signal_site"
    SAFE_HOUSE = "safe_house"
    ACCOMMODATION_ADDRESS = "accommodation_address"  # Mail drop
    DIGITAL_COVERT = "digital_covert"  # Steganography, encrypted channels
    ONE_WAY_VOICE_LINK = "one_way_voice_link"  # Numbers stations, etc.


class SignalType(Enum):
    """Types of signals"""
    READY_TO_LOAD = "ready_to_load"  # Agent has material for dead drop
    LOADED = "loaded"  # Dead drop has been filled
    CLEARED = "cleared"  # Dead drop has been retrieved
    DANGER = "danger"  # Security compromise
    EMERGENCY = "emergency"  # Urgent contact needed
    ALL_CLEAR = "all_clear"  # Safe to proceed
    ABORT = "abort"  # Cancel operation


class LocationType(Enum):
    """Types of covert locations"""
    URBAN = "urban"
    SUBURBAN = "suburban"
    RURAL = "rural"
    PARK = "park"
    TRANSIT = "transit"  # Trains, buses, airports
    COMMERCIAL = "commercial"  # Shops, malls
    PUBLIC_BUILDING = "public_building"  # Libraries, museums


@dataclass
class DeadDrop:
    """Dead drop site for covert material exchange"""
    drop_id: str = field(default_factory=lambda: str(uuid4()))
    cryptonym: str = ""  # Code name for the drop site
    
    # Location
    location_type: LocationType = LocationType.URBAN
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    address: str = ""
    description: str = ""  # "Hollow tree in Central Park, 50m from statue"
    landmarks: List[str] = field(default_factory=list)
    
    # Access
    access_route: str = ""  # How to approach
    surveillance_concerns: List[str] = field(default_factory=list)
    foot_traffic_level: str = "moderate"  # low, moderate, high
    visibility: str = "low"  # low, moderate, high
    
    # Physical characteristics
    container_type: str = ""  # "Magnetic key holder", "fake rock", etc.
    capacity: str = "small"  # small, medium, large
    weatherproof: bool = True
    
    # Security
    compromise_indicators: List[str] = field(default_factory=list)
    last_security_check: Optional[datetime] = None
    compromised: bool = False
    
    # Usage
    assigned_to: List[str] = field(default_factory=list)  # Agent IDs
    load_signal: str = ""  # How agent signals drop is loaded
    clear_signal: str = ""  # How handler signals drop is cleared
    
    # Status
    status: str = "empty"  # empty, loaded, cleared, compromised
    last_loaded: Optional[datetime] = None
    last_cleared: Optional[datetime] = None
    
    # Operational notes
    best_loading_times: List[str] = field(default_factory=list)
    best_clearing_times: List[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class SignalSite:
    """Visual signal site for communication"""
    site_id: str = field(default_factory=lambda: str(uuid4()))
    cryptonym: str = ""
    
    # Location
    location_type: LocationType = LocationType.URBAN
    address: str = ""
    description: str = ""  # "Chalk mark on lamppost #47, Baker St"
    
    # Signal method
    signal_method: str = ""  # "Chalk mark", "flower pot position", "window blind"
    signal_meanings: Dict[str, str] = field(default_factory=dict)
    
    # Examples:
    # "X in chalk" -> "Ready to load dead drop"
    # "Horizontal chalk line" -> "Danger, do not proceed"
    # "Flower pot on left side" -> "Safe to meet"
    
    # Visibility
    visible_from: List[str] = field(default_factory=list)  # Viewing positions
    viewing_distance: str = ""  # "20 meters", "visible from street"
    
    # Security
    surveillance_risk: str = "low"  # low, moderate, high
    foot_traffic: str = "moderate"
    
    # Usage
    assigned_to: List[str] = field(default_factory=list)
    check_frequency: str = ""  # "Daily at 18:00", "Every Tuesday"
    
    # Status
    last_signal: Optional[datetime] = None
    last_signal_type: Optional[SignalType] = None
    active: bool = True


@dataclass
class BrushPass:
    """Brush pass (quick physical exchange)"""
    pass_id: str = field(default_factory=lambda: str(uuid4()))
    
    # Participants
    agent_id: str = ""
    handler_id: str = ""
    
    # Location
    location: str = ""  # "Northwest corner of 5th and Main"
    location_type: LocationType = LocationType.URBAN
    description: str = ""  # Detailed choreography
    
    # Timing
    planned_time: Optional[datetime] = None
    time_window: int = 5  # Minutes window
    fallback_time: Optional[datetime] = None
    
    # Execution
    approach_vector_agent: str = ""  # "From north, walking south"
    approach_vector_handler: str = ""  # "From south, walking north"
    recognition_signal: str = ""  # "Agent carrying newspaper in left hand"
    pass_method: str = ""  # "Hand to hand", "drop in bag", "pocket bump"
    
    # Security
    surveillance_detection_route: str = ""  # SDR before pass
    abort_signal: str = ""  # "Handler touches hat brim"
    backup_plan: str = ""
    
    # Material
    material_exchanged: str = ""  # Description (not actual material)
    
    # Status
    executed: bool = False
    execution_time: Optional[datetime] = None
    successful: bool = False
    security_concerns: List[str] = field(default_factory=list)


@dataclass
class SafeHouse:
    """Secure meeting location"""
    house_id: str = field(default_factory=lambda: str(uuid4()))
    cryptonym: str = ""
    
    # Location
    address: str = ""
    location_type: LocationType = LocationType.SUBURBAN
    cover_story: str = ""  # "Vacation rental", "business office"
    
    # Physical security
    entry_points: int = 2
    exit_routes: List[str] = field(default_factory=list)
    sight_lines: List[str] = field(default_factory=list)
    surveillance_detection: str = ""  # How to detect surveillance
    
    # Security measures
    counter_surveillance: List[str] = field(default_factory=list)
    technical_security: List[str] = field(default_factory=list)  # Swept for bugs
    physical_security: List[str] = field(default_factory=list)  # Locks, alarms
    
    # Operational
    capacity: int = 4  # Number of people
    amenities: List[str] = field(default_factory=list)
    duration_limit: str = "4 hours"  # Max meeting duration
    
    # Access
    access_protocol: str = ""  # How to enter safely
    cover_for_action: str = ""  # Excuse for being there
    
    # Status
    active: bool = True
    compromised: bool = False
    last_used: Optional[datetime] = None
    last_security_sweep: Optional[datetime] = None


@dataclass
class CovertChannel:
    """Digital/technical covert communication channel"""
    channel_id: str = field(default_factory=lambda: str(uuid4()))
    
    # Type
    channel_type: str = ""  # "Steganography", "Encrypted email", "Numbers station"
    description: str = ""
    
    # Technical details
    encryption_method: str = ""
    steganography_method: str = ""  # If applicable
    
    # Access
    endpoint_agent: str = ""  # How agent accesses
    endpoint_handler: str = ""  # How handler accesses
    
    # Security
    detection_risk: str = "low"
    compromise_indicators: List[str] = field(default_factory=list)
    
    # Usage
    message_frequency: str = ""  # "Weekly on Tuesdays"
    last_message: Optional[datetime] = None
    active: bool = True


class CovertCommsManager:
    """Manage covert communication infrastructure"""
    
    def __init__(self, operational_area: str):
        self.operational_area = operational_area
        self.dead_drops: Dict[str, DeadDrop] = {}
        self.signal_sites: Dict[str, SignalSite] = {}
        self.brush_passes: List[BrushPass] = []
        self.safe_houses: Dict[str, SafeHouse] = {}
        self.covert_channels: Dict[str, CovertChannel] = {}
    
    def establish_dead_drop(
        self,
        cryptonym: str,
        location_type: LocationType,
        description: str,
        container_type: str
    ) -> DeadDrop:
        """Establish new dead drop site"""
        drop = DeadDrop(
            cryptonym=cryptonym,
            location_type=location_type,
            description=description,
            container_type=container_type,
            last_security_check=datetime.now()
        )
        
        # Set operational parameters based on location type
        if location_type == LocationType.PARK:
            drop.best_loading_times = ["Early morning (6-7am)", "Dusk (7-8pm)"]
            drop.surveillance_concerns = ["Dog walkers", "Joggers", "Park rangers"]
            drop.visibility = "moderate"
        elif location_type == LocationType.URBAN:
            drop.best_loading_times = ["Lunch hours (12-1pm)", "Evening rush (5-7pm)"]
            drop.surveillance_concerns = ["Foot traffic", "CCTV cameras", "Street vendors"]
            drop.visibility = "high"
        elif location_type == LocationType.RURAL:
            drop.best_loading_times = ["Any time with good cover story"]
            drop.surveillance_concerns = ["Limited foot traffic (unusual presence)", "Locals notice strangers"]
            drop.visibility = "low"
        
        self.dead_drops[drop.drop_id] = drop
        return drop
    
    def create_signal_protocol(
        self,
        drop_id: str,
        load_signal: str,
        clear_signal: str
    ) -> None:
        """Create signal protocol for dead drop"""
        if drop_id not in self.dead_drops:
            raise ValueError(f"Dead drop {drop_id} not found")
        
        drop = self.dead_drops[drop_id]
        drop.load_signal = load_signal
        drop.clear_signal = clear_signal
    
    def load_dead_drop(
        self,
        drop_id: str,
        loaded_by: str,
        material_description: str
    ) -> Dict[str, Any]:
        """Record dead drop being loaded"""
        if drop_id not in self.dead_drops:
            return {"error": "Dead drop not found"}
        
        drop = self.dead_drops[drop_id]
        
        if drop.status == "loaded":
            return {"error": "Dead drop already loaded - not cleared yet"}
        
        if drop.compromised:
            return {"error": "Dead drop compromised - do not use"}
        
        drop.status = "loaded"
        drop.last_loaded = datetime.now()
        
        return {
            "success": True,
            "drop_cryptonym": drop.cryptonym,
            "status": "loaded",
            "signal_to_use": drop.load_signal,
            "material": material_description
        }
    
    def clear_dead_drop(
        self,
        drop_id: str,
        cleared_by: str
    ) -> Dict[str, Any]:
        """Record dead drop being cleared (retrieved)"""
        if drop_id not in self.dead_drops:
            return {"error": "Dead drop not found"}
        
        drop = self.dead_drops[drop_id]
        
        if drop.status != "loaded":
            return {"error": f"Dead drop status is {drop.status}, expected loaded"}
        
        drop.status = "cleared"
        drop.last_cleared = datetime.now()
        
        # After clearing, reset to empty
        drop.status = "empty"
        
        return {
            "success": True,
            "drop_cryptonym": drop.cryptonym,
            "loaded_at": drop.last_loaded.isoformat() if drop.last_loaded else None,
            "cleared_at": drop.last_cleared.isoformat(),
            "signal_to_use": drop.clear_signal
        }
    
    def establish_signal_site(
        self,
        cryptonym: str,
        location: str,
        signal_method: str,
        signal_meanings: Dict[str, str]
    ) -> SignalSite:
        """Establish signal site for communications"""
        site = SignalSite(
            cryptonym=cryptonym,
            description=location,
            signal_method=signal_method,
            signal_meanings=signal_meanings
        )
        
        self.signal_sites[site.site_id] = site
        return site
    
    def post_signal(
        self,
        site_id: str,
        signal_type: SignalType,
        posted_by: str
    ) -> Dict[str, Any]:
        """Post signal at signal site"""
        if site_id not in self.signal_sites:
            return {"error": "Signal site not found"}
        
        site = self.signal_sites[site_id]
        
        site.last_signal = datetime.now()
        site.last_signal_type = signal_type
        
        signal_action = site.signal_meanings.get(signal_type.value, "Unknown signal")
        
        return {
            "success": True,
            "site_cryptonym": site.cryptonym,
            "signal_type": signal_type.value,
            "signal_action": signal_action,
            "posted_at": site.last_signal.isoformat()
        }
    
    def plan_brush_pass(
        self,
        agent_id: str,
        handler_id: str,
        location: str,
        planned_time: datetime
    ) -> BrushPass:
        """Plan brush pass operation"""
        brush_pass = BrushPass(
            agent_id=agent_id,
            handler_id=handler_id,
            location=location,
            planned_time=planned_time,
            fallback_time=planned_time + timedelta(hours=24)
        )
        
        # Generate choreography suggestions
        brush_pass.description = f"""
        BRUSH PASS CHOREOGRAPHY:
        
        Location: {location}
        Time: {planned_time.strftime('%H:%M')} (±{brush_pass.time_window} min window)
        
        Agent: Approach from designated vector
        Handler: Approach from opposite direction
        
        Recognition: Predefined signal/appearance
        Exchange: Brief physical contact during passing
        
        Both parties continue walking without pause
        No verbal communication
        """
        
        self.brush_passes.append(brush_pass)
        return brush_pass
    
    def execute_brush_pass(
        self,
        pass_id: str,
        successful: bool,
        security_concerns: List[str] = None
    ) -> None:
        """Record brush pass execution"""
        for bp in self.brush_passes:
            if bp.pass_id == pass_id:
                bp.executed = True
                bp.execution_time = datetime.now()
                bp.successful = successful
                bp.security_concerns = security_concerns or []
                break
    
    def establish_safe_house(
        self,
        cryptonym: str,
        address: str,
        cover_story: str
    ) -> SafeHouse:
        """Establish safe house for meetings"""
        house = SafeHouse(
            cryptonym=cryptonym,
            address=address,
            cover_story=cover_story,
            last_security_sweep=datetime.now()
        )
        
        # Default security measures
        house.counter_surveillance = [
            "Surveillance detection route (SDR) before entry",
            "Check for tail",
            "Verify no unusual activity in area"
        ]
        
        house.technical_security = [
            "Weekly sweep for electronic surveillance",
            "Secure communications only",
            "No electronic devices during sensitive meetings"
        ]
        
        house.physical_security = [
            "Secure locks on all entry points",
            "Alarm system",
            "Safe room if compromised"
        ]
        
        self.safe_houses[house.house_id] = house
        return house
    
    def assess_communications_security(self) -> Dict[str, Any]:
        """Assess security of covert communications infrastructure"""
        
        # Check dead drops
        compromised_drops = [d for d in self.dead_drops.values() if d.compromised]
        stale_drops = [
            d for d in self.dead_drops.values()
            if d.last_security_check and 
            (datetime.now() - d.last_security_check).days > 30
        ]
        
        # Check safe houses
        compromised_houses = [h for h in self.safe_houses.values() if h.compromised]
        needs_sweep = [
            h for h in self.safe_houses.values()
            if h.last_security_sweep and
            (datetime.now() - h.last_security_sweep).days > 7
        ]
        
        # Check brush passes
        failed_passes = [bp for bp in self.brush_passes if bp.executed and not bp.successful]
        
        return {
            "dead_drops": {
                "total": len(self.dead_drops),
                "active": len([d for d in self.dead_drops.values() if not d.compromised]),
                "compromised": len(compromised_drops),
                "needs_security_check": len(stale_drops)
            },
            "signal_sites": {
                "total": len(self.signal_sites),
                "active": len([s for s in self.signal_sites.values() if s.active])
            },
            "brush_passes": {
                "total": len(self.brush_passes),
                "executed": len([bp for bp in self.brush_passes if bp.executed]),
                "successful": len([bp for bp in self.brush_passes if bp.executed and bp.successful]),
                "failed": len(failed_passes)
            },
            "safe_houses": {
                "total": len(self.safe_houses),
                "active": len([h for h in self.safe_houses.values() if h.active]),
                "compromised": len(compromised_houses),
                "needs_sweep": len(needs_sweep)
            },
            "security_recommendations": self._generate_security_recommendations(
                stale_drops, needs_sweep, failed_passes
            )
        }
    
    def _generate_security_recommendations(
        self,
        stale_drops: List[DeadDrop],
        needs_sweep: List[SafeHouse],
        failed_passes: List[BrushPass]
    ) -> List[str]:
        """Generate security recommendations"""
        recommendations = []
        
        if stale_drops:
            recommendations.append(
                f"URGENT: {len(stale_drops)} dead drops need security check (>30 days)"
            )
        
        if needs_sweep:
            recommendations.append(
                f"WARNING: {len(needs_sweep)} safe houses need technical sweep (>7 days)"
            )
        
        if len(failed_passes) > 2:
            recommendations.append(
                f"ALERT: {len(failed_passes)} brush passes failed - review security procedures"
            )
        
        if not recommendations:
            recommendations.append("All covert communications infrastructure secure")
        
        return recommendations
