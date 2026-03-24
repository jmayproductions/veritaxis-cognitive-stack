"""
Transit Route Analyzer

Based on techniques from "The Medici Conspiracy" investigation.

Analyzes smuggling and transit routes to detect:
- Border crossing patterns
- Free trade zone exploitation (Geneva, Luxembourg)
- Multiple reshipment routes
- False declaration of origin
- Transit document fraud
- Customs avoidance patterns
- High-risk corridor usage
- Temporal clustering (shipments)

Applications:
- Art trafficking investigation
- Drug smuggling interdiction
- Sanctions evasion detection
- Wildlife trafficking analysis
- Stolen goods recovery
- Customs fraud investigation
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Set, Tuple
from enum import Enum
from collections import defaultdict
import math


class TransportMethod(Enum):
    """Methods of transportation"""
    AIR = "air"
    SEA = "sea"
    ROAD = "road"
    RAIL = "rail"
    COURIER = "courier"
    DIPLOMATIC_POUCH = "diplomatic_pouch"  # High-risk method
    PERSONAL_CARRY = "personal_carry"
    UNKNOWN = "unknown"


class LocationType(Enum):
    """Types of locations in route"""
    ORIGIN = "origin"
    DESTINATION = "destination"
    TRANSIT_HUB = "transit_hub"
    FREE_TRADE_ZONE = "free_trade_zone"
    BORDER_CROSSING = "border_crossing"
    WAREHOUSE = "warehouse"
    AIRPORT = "airport"
    SEAPORT = "seaport"
    SAFE_HOUSE = "safe_house"


class SmugglingIndicator(Enum):
    """Smuggling pattern indicators"""
    CIRCUITOUS_ROUTE = "circuitous_route"
    FREE_TRADE_ZONE_LAYOVER = "free_trade_zone_layover"
    RAPID_RESHIPMENT = "rapid_reshipment"
    FALSE_ORIGIN = "false_origin"
    DOCUMENT_INCONSISTENCY = "document_inconsistency"
    HIGH_RISK_CORRIDOR = "high_risk_corridor"
    MULTIPLE_TRANSSHIPMENTS = "multiple_transshipments"
    CUSTOMS_AVOIDANCE = "customs_avoidance"
    TEMPORAL_CLUSTERING = "temporal_clustering"
    DIPLOMATIC_ABUSE = "diplomatic_abuse"
    SHELL_CONSIGNEE = "shell_consignee"


class RiskLevel(Enum):
    """Route risk levels"""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Location:
    """Geographic location in route"""
    location_id: str
    name: str
    country: str
    location_type: LocationType
    
    # Coordinates
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    # Risk factors
    is_free_trade_zone: bool = False
    customs_strictness: float = 0.5  # 0-1, lower = easier to smuggle
    known_smuggling_hub: bool = False
    
    # Metadata
    notes: str = ""


@dataclass
class RouteSegment:
    """Individual segment of transit route"""
    segment_id: str
    
    # Endpoints
    origin_location_id: str
    destination_location_id: str
    
    # Transport
    transport_method: TransportMethod = TransportMethod.UNKNOWN
    carrier: Optional[str] = None
    
    # Timing
    departure_time: Optional[datetime] = None
    arrival_time: Optional[datetime] = None
    transit_time_hours: float = 0.0
    
    # Distance
    distance_km: float = 0.0
    
    # Documentation
    waybill_number: Optional[str] = None
    customs_declaration: Optional[str] = None
    declared_contents: str = ""
    
    # Evidence
    evidence_strength: float = 0.5  # 0-1
    evidence_sources: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if isinstance(self.departure_time, str):
            self.departure_time = datetime.fromisoformat(self.departure_time)
        if isinstance(self.arrival_time, str):
            self.arrival_time = datetime.fromisoformat(self.arrival_time)


@dataclass
class TransitRoute:
    """Complete transit route for shipment"""
    route_id: str
    shipment_id: str
    
    # Route composition
    segments: List[RouteSegment] = field(default_factory=list)
    locations_visited: List[str] = field(default_factory=list)  # Location IDs in order
    
    # Origin and destination
    true_origin: Optional[str] = None
    declared_origin: Optional[str] = None
    final_destination: Optional[str] = None
    
    # Cargo
    cargo_description: str = ""
    declared_value: Optional[float] = None
    estimated_true_value: Optional[float] = None
    
    # Timing
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    total_transit_days: float = 0.0
    
    # Route metrics
    total_distance_km: float = 0.0
    num_transshipments: int = 0
    num_borders_crossed: int = 0
    num_free_trade_zones: int = 0
    
    # Countries
    countries_visited: Set[str] = field(default_factory=set)
    
    # Risk assessment
    risk_score: float = 0.0  # 0-1
    risk_level: RiskLevel = RiskLevel.LOW
    indicators: List[SmugglingIndicator] = field(default_factory=list)
    
    # Metadata
    notes: str = ""


@dataclass
class RoutePattern:
    """Pattern detected across multiple routes"""
    pattern_id: str
    pattern_type: str
    
    # Routes in pattern
    route_ids: List[str] = field(default_factory=list)
    
    # Common elements
    common_locations: Set[str] = field(default_factory=set)
    common_carriers: Set[str] = field(default_factory=set)
    common_transit_hubs: Set[str] = field(default_factory=set)
    
    # Temporal pattern
    frequency_days: Optional[float] = None  # Average days between shipments
    temporal_clustering: bool = False
    
    # Description
    description: str = ""
    confidence: float = 0.0  # 0-1


@dataclass
class TransitAnalysis:
    """Complete transit route analysis results"""
    analysis_id: str
    analysis_date: datetime
    
    # Routes analyzed
    total_routes: int = 0
    total_shipments: int = 0
    
    # Geographic analysis
    unique_locations: int = 0
    countries_involved: Set[str] = field(default_factory=set)
    high_risk_corridors: List[Tuple[str, str, int]] = field(default_factory=list)  # (origin, dest, count)
    
    # Hub analysis
    major_transit_hubs: List[Tuple[str, int]] = field(default_factory=list)  # (location, usage_count)
    free_trade_zones_used: Set[str] = field(default_factory=set)
    
    # Route characteristics
    average_transshipments: float = 0.0
    average_borders_crossed: float = 0.0
    circuitous_routes: List[str] = field(default_factory=list)  # Route IDs
    
    # Temporal analysis
    temporal_clusters: List[Dict[str, Any]] = field(default_factory=list)
    rapid_reshipments: List[Tuple[str, float]] = field(default_factory=list)  # (location, hours)
    
    # Fraud indicators
    false_origin_routes: List[Tuple[str, str, str]] = field(default_factory=list)  # (route_id, declared, true)
    document_inconsistencies: List[str] = field(default_factory=list)
    
    # Pattern detection
    detected_patterns: List[RoutePattern] = field(default_factory=list)
    
    # Risk assessment
    high_risk_routes: List[str] = field(default_factory=list)
    critical_risk_routes: List[str] = field(default_factory=list)
    overall_smuggling_risk: float = 0.0  # 0-1
    
    # Indicators
    indicators_detected: List[Tuple[SmugglingIndicator, str]] = field(default_factory=list)
    
    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    interdiction_targets: List[Dict[str, Any]] = field(default_factory=list)
    
    # Detailed findings
    findings: Dict[str, Any] = field(default_factory=dict)


class TransitRouteAnalyzer:
    """
    Transit Route Analyzer
    
    Implements transit analysis from Medici investigation:
    - Geneva free trade zone exploitation (Medici's storage facility)
    - Circuitous routing (Italy -> Switzerland -> US to obscure origin)
    - Rapid reshipment patterns (quick turnaround to avoid inspection)
    - False origin declarations (claiming Swiss origin for Italian artifacts)
    - Multiple transshipment detection (layering through intermediaries)
    - Temporal clustering (coordinated shipments)
    - High-risk corridor identification
    """
    
    # Known free trade zones and smuggling hubs
    FREE_TRADE_ZONES = {
        "geneva freeport", "luxembourg freeport", "singapore freeport",
        "delaware free zone", "dubai freeport", "monaco freeport",
        "hong kong free port", "panama colon free zone"
    }
    
    # High-risk smuggling corridors (simplified examples)
    HIGH_RISK_CORRIDORS = {
        ("italy", "switzerland"),  # Art trafficking
        ("afghanistan", "pakistan"),  # Antiquities
        ("syria", "turkey"),  # Looted artifacts
        ("mexico", "united states"),  # General smuggling
        ("colombia", "panama"),  # Drug/artifact routes
    }
    
    # Rapid reshipment threshold (hours)
    RAPID_RESHIPMENT_THRESHOLD = 48  # Less than 48 hours = suspicious
    
    # Circuitous route threshold (multiplier of direct distance)
    CIRCUITOUS_THRESHOLD = 1.5  # 1.5x direct distance = circuitous
    
    def __init__(self):
        self.locations: Dict[str, Location] = {}
        self.routes: Dict[str, TransitRoute] = {}
        self.analysis_count = 0
    
    def add_location(self, location: Location) -> None:
        """Add location to network"""
        # Check if free trade zone
        if location.name.lower() in self.FREE_TRADE_ZONES or "freeport" in location.name.lower():
            location.is_free_trade_zone = True
            location.location_type = LocationType.FREE_TRADE_ZONE
        
        self.locations[location.location_id] = location
    
    def add_route(self, route: TransitRoute) -> None:
        """Add transit route"""
        self.routes[route.route_id] = route
        
        # Calculate metrics
        if route.segments:
            route.total_distance_km = sum(seg.distance_km for seg in route.segments)
            route.num_transshipments = len(route.segments) - 1
            
            # Count border crossings
            prev_country = None
            for loc_id in route.locations_visited:
                if loc_id in self.locations:
                    loc = self.locations[loc_id]
                    route.countries_visited.add(loc.country)
                    
                    if prev_country and loc.country != prev_country:
                        route.num_borders_crossed += 1
                    
                    if loc.is_free_trade_zone:
                        route.num_free_trade_zones += 1
                    
                    prev_country = loc.country
    
    def analyze_routes(self, analysis_id: str = "transit_analysis_001") -> TransitAnalysis:
        """
        Perform comprehensive transit route analysis.
        
        Returns:
            TransitAnalysis with smuggling indicators and interdiction recommendations
        """
        self.analysis_count += 1
        
        # Initialize analysis
        analysis = TransitAnalysis(
            analysis_id=analysis_id,
            analysis_date=datetime.now(),
            total_routes=len(self.routes),
            total_shipments=len(set(r.shipment_id for r in self.routes.values())),
            unique_locations=len(self.locations)
        )
        
        # Collect all countries
        for route in self.routes.values():
            analysis.countries_involved.update(route.countries_visited)
        
        # Analyze transit hubs
        self._analyze_transit_hubs(analysis)
        
        # Detect circuitous routes
        self._detect_circuitous_routes(analysis)
        
        # Detect false origins
        self._detect_false_origins(analysis)
        
        # Detect rapid reshipments
        self._detect_rapid_reshipments(analysis)
        
        # Detect temporal clustering
        self._detect_temporal_clustering(analysis)
        
        # Identify high-risk corridors
        self._identify_high_risk_corridors(analysis)
        
        # Detect free trade zone exploitation
        self._detect_ftz_exploitation(analysis)
        
        # Detect route patterns
        self._detect_route_patterns(analysis)
        
        # Calculate route metrics
        self._calculate_route_metrics(analysis)
        
        # Assess overall risk
        analysis.overall_smuggling_risk = self._calculate_smuggling_risk(analysis)
        
        # Generate recommendations
        self._generate_recommendations(analysis)
        
        return analysis
    
    def _analyze_transit_hubs(self, analysis: TransitAnalysis) -> None:
        """Identify major transit hubs"""
        hub_usage = defaultdict(int)
        
        for route in self.routes.values():
            for loc_id in route.locations_visited:
                # Skip origin and destination
                if loc_id not in [route.true_origin, route.final_destination]:
                    hub_usage[loc_id] += 1
        
        # Sort by usage
        analysis.major_transit_hubs = sorted(
            [(loc_id, count) for loc_id, count in hub_usage.items()],
            key=lambda x: x[1],
            reverse=True
        )[:10]  # Top 10
        
        # Identify free trade zones
        for loc_id, _ in analysis.major_transit_hubs:
            if loc_id in self.locations and self.locations[loc_id].is_free_trade_zone:
                analysis.free_trade_zones_used.add(self.locations[loc_id].name)
    
    def _detect_circuitous_routes(self, analysis: TransitAnalysis) -> None:
        """Detect unnecessarily circuitous routes"""
        for route_id, route in self.routes.items():
            if not route.true_origin or not route.final_destination:
                continue
            
            origin_loc = self.locations.get(route.true_origin)
            dest_loc = self.locations.get(route.final_destination)
            
            if origin_loc and dest_loc and origin_loc.latitude and dest_loc.latitude:
                # Calculate direct distance (great circle)
                direct_km = self._calculate_distance(
                    origin_loc.latitude, origin_loc.longitude,
                    dest_loc.latitude, dest_loc.longitude
                )
                
                # Compare to actual route
                if route.total_distance_km > direct_km * self.CIRCUITOUS_THRESHOLD:
                    analysis.circuitous_routes.append(route_id)
                    excess_pct = ((route.total_distance_km / direct_km) - 1) * 100
                    analysis.indicators_detected.append((
                        SmugglingIndicator.CIRCUITOUS_ROUTE,
                        f"Route {route_id}: {route.total_distance_km:.0f}km vs {direct_km:.0f}km direct "
                        f"({excess_pct:.0f}% excess) - possible origin concealment"
                    ))
    
    def _detect_false_origins(self, analysis: TransitAnalysis) -> None:
        """Detect false declaration of origin"""
        for route_id, route in self.routes.items():
            if route.declared_origin and route.true_origin:
                if route.declared_origin != route.true_origin:
                    analysis.false_origin_routes.append((
                        route_id,
                        route.declared_origin,
                        route.true_origin
                    ))
                    
                    declared_loc = self.locations.get(route.declared_origin)
                    true_loc = self.locations.get(route.true_origin)
                    
                    analysis.indicators_detected.append((
                        SmugglingIndicator.FALSE_ORIGIN,
                        f"Route {route_id}: Declared origin '{declared_loc.name if declared_loc else route.declared_origin}' "
                        f"but true origin '{true_loc.name if true_loc else route.true_origin}'"
                    ))
    
    def _detect_rapid_reshipments(self, analysis: TransitAnalysis) -> None:
        """Detect rapid reshipment patterns (quick turnaround)"""
        for route in self.routes.values():
            for i in range(len(route.segments) - 1):
                seg1 = route.segments[i]
                seg2 = route.segments[i + 1]
                
                if seg1.arrival_time and seg2.departure_time:
                    turnaround = (seg2.departure_time - seg1.arrival_time).total_seconds() / 3600
                    
                    if turnaround < self.RAPID_RESHIPMENT_THRESHOLD:
                        location = self.locations.get(seg1.destination_location_id)
                        loc_name = location.name if location else seg1.destination_location_id
                        
                        analysis.rapid_reshipments.append((loc_name, turnaround))
                        analysis.indicators_detected.append((
                            SmugglingIndicator.RAPID_RESHIPMENT,
                            f"Cargo reshipped from {loc_name} in {turnaround:.1f} hours - "
                            f"insufficient time for normal inspection"
                        ))
    
    def _detect_temporal_clustering(self, analysis: TransitAnalysis) -> None:
        """Detect temporal clustering of shipments"""
        # Group shipments by common characteristics
        route_groups = defaultdict(list)
        
        for route in self.routes.values():
            # Group by common transit hub
            for loc_id in route.locations_visited:
                if loc_id not in [route.true_origin, route.final_destination]:
                    route_groups[f"hub_{loc_id}"].append(route)
        
        # Check for temporal clustering in groups
        for group_key, routes in route_groups.items():
            if len(routes) < 3:  # Need at least 3 for pattern
                continue
            
            # Sort by time
            timed_routes = [(r.start_time, r.route_id) for r in routes if r.start_time]
            timed_routes.sort()
            
            # Check for clusters (multiple shipments within short window)
            window_days = 30
            for i in range(len(timed_routes) - 2):
                start_time = timed_routes[i][0]
                cluster = [timed_routes[i]]
                
                for j in range(i + 1, len(timed_routes)):
                    if (timed_routes[j][0] - start_time).days <= window_days:
                        cluster.append(timed_routes[j])
                    else:
                        break
                
                if len(cluster) >= 3:
                    analysis.temporal_clusters.append({
                        "group": group_key,
                        "routes": [r[1] for r in cluster],
                        "count": len(cluster),
                        "window_days": (cluster[-1][0] - cluster[0][0]).days
                    })
                    
                    analysis.indicators_detected.append((
                        SmugglingIndicator.TEMPORAL_CLUSTERING,
                        f"{len(cluster)} shipments through {group_key.replace('hub_', '')} "
                        f"in {(cluster[-1][0] - cluster[0][0]).days} days - coordinated operation"
                    ))
                    break  # Don't double-count
    
    def _identify_high_risk_corridors(self, analysis: TransitAnalysis) -> None:
        """Identify high-risk smuggling corridors"""
        corridor_usage = defaultdict(int)
        
        for route in self.routes.values():
            if route.true_origin and route.final_destination:
                origin_loc = self.locations.get(route.true_origin)
                dest_loc = self.locations.get(route.final_destination)
                
                if origin_loc and dest_loc:
                    corridor = (origin_loc.country, dest_loc.country)
                    corridor_usage[corridor] += 1
                    
                    # Check if known high-risk corridor
                    if corridor in self.HIGH_RISK_CORRIDORS or tuple(reversed(corridor)) in self.HIGH_RISK_CORRIDORS:
                        analysis.indicators_detected.append((
                            SmugglingIndicator.HIGH_RISK_CORRIDOR,
                            f"Route {route.route_id}: {corridor[0]} → {corridor[1]} is known smuggling corridor"
                        ))
        
        # Sort by usage
        analysis.high_risk_corridors = sorted(
            [(c[0], c[1], count) for c, count in corridor_usage.items()],
            key=lambda x: x[2],
            reverse=True
        )[:10]
    
    def _detect_ftz_exploitation(self, analysis: TransitAnalysis) -> None:
        """Detect free trade zone exploitation"""
        for route in self.routes.values():
            if route.num_free_trade_zones > 0:
                ftz_locations = [
                    self.locations[loc_id].name
                    for loc_id in route.locations_visited
                    if loc_id in self.locations and self.locations[loc_id].is_free_trade_zone
                ]
                
                analysis.indicators_detected.append((
                    SmugglingIndicator.FREE_TRADE_ZONE_LAYOVER,
                    f"Route {route.route_id}: Passed through {route.num_free_trade_zones} "
                    f"free trade zones ({', '.join(ftz_locations)}) - customs avoidance"
                ))
    
    def _detect_route_patterns(self, analysis: TransitAnalysis) -> None:
        """Detect patterns across multiple routes"""
        # Find routes with common characteristics
        hub_patterns = defaultdict(list)
        
        for route in self.routes.values():
            # Group by common major hubs
            for loc_id in route.locations_visited:
                if loc_id not in [route.true_origin, route.final_destination]:
                    hub_patterns[loc_id].append(route.route_id)
        
        # Identify significant patterns
        for hub_id, route_ids in hub_patterns.items():
            if len(route_ids) >= 3:  # At least 3 routes
                hub_loc = self.locations.get(hub_id)
                pattern = RoutePattern(
                    pattern_id=f"pattern_{hub_id}",
                    pattern_type="common_transit_hub",
                    route_ids=route_ids,
                    description=f"{len(route_ids)} routes through {hub_loc.name if hub_loc else hub_id}",
                    confidence=min(1.0, len(route_ids) * 0.2)
                )
                analysis.detected_patterns.append(pattern)
    
    def _calculate_route_metrics(self, analysis: TransitAnalysis) -> None:
        """Calculate aggregate route metrics"""
        if not self.routes:
            return
        
        analysis.average_transshipments = sum(r.num_transshipments for r in self.routes.values()) / len(self.routes)
        analysis.average_borders_crossed = sum(r.num_borders_crossed for r in self.routes.values()) / len(self.routes)
        
        # Classify routes by risk
        for route_id, route in self.routes.items():
            # Calculate route risk
            risk = 0.0
            
            if route_id in analysis.circuitous_routes:
                risk += 0.25
            
            if any(route_id == r[0] for r in analysis.false_origin_routes):
                risk += 0.30
            
            if route.num_free_trade_zones > 0:
                risk += 0.20
            
            if route.num_transshipments > 3:
                risk += 0.15
            
            route.risk_score = min(1.0, risk)
            
            if route.risk_score >= 0.75:
                route.risk_level = RiskLevel.CRITICAL
                analysis.critical_risk_routes.append(route_id)
            elif route.risk_score >= 0.5:
                route.risk_level = RiskLevel.HIGH
                analysis.high_risk_routes.append(route_id)
            elif route.risk_score >= 0.25:
                route.risk_level = RiskLevel.MODERATE
            else:
                route.risk_level = RiskLevel.LOW
    
    def _calculate_smuggling_risk(self, analysis: TransitAnalysis) -> float:
        """Calculate overall smuggling risk score"""
        score = 0.0
        
        # Circuitous routes
        if analysis.circuitous_routes:
            score += min(0.25, len(analysis.circuitous_routes) * 0.08)
        
        # False origins
        if analysis.false_origin_routes:
            score += min(0.30, len(analysis.false_origin_routes) * 0.10)
        
        # Free trade zone usage
        if analysis.free_trade_zones_used:
            score += min(0.20, len(analysis.free_trade_zones_used) * 0.10)
        
        # Rapid reshipments
        if analysis.rapid_reshipments:
            score += min(0.15, len(analysis.rapid_reshipments) * 0.05)
        
        # Temporal clustering
        if analysis.temporal_clusters:
            score += min(0.15, len(analysis.temporal_clusters) * 0.08)
        
        return min(1.0, score)
    
    def _generate_recommendations(self, analysis: TransitAnalysis) -> None:
        """Generate actionable recommendations"""
        # Interdiction targets
        if analysis.critical_risk_routes:
            for route_id in analysis.critical_risk_routes:
                route = self.routes[route_id]
                analysis.interdiction_targets.append({
                    "route_id": route_id,
                    "shipment_id": route.shipment_id,
                    "risk_level": "CRITICAL",
                    "next_location": route.locations_visited[-1] if route.locations_visited else None
                })
            
            analysis.recommendations.append(
                f"URGENT: Interdict {len(analysis.critical_risk_routes)} critical-risk shipments in transit"
            )
        
        # Free trade zone monitoring
        if analysis.free_trade_zones_used:
            analysis.recommendations.append(
                f"Increase monitoring at {len(analysis.free_trade_zones_used)} free trade zones: "
                f"{', '.join(list(analysis.free_trade_zones_used)[:3])}"
            )
        
        # Transit hub surveillance
        if analysis.major_transit_hubs:
            top_hubs = [self.locations[loc_id].name for loc_id, _ in analysis.major_transit_hubs[:3] if loc_id in self.locations]
            analysis.recommendations.append(
                f"Deploy surveillance at major transit hubs: {', '.join(top_hubs)}"
            )
        
        # False origin investigation
        if analysis.false_origin_routes:
            analysis.recommendations.append(
                f"Investigate {len(analysis.false_origin_routes)} shipments with false origin declarations"
            )
        
        # Temporal patterns
        if analysis.temporal_clusters:
            analysis.recommendations.append(
                f"Monitor {len(analysis.temporal_clusters)} temporal clusters for coordinated operations"
            )
        
        # High-risk corridors
        if analysis.high_risk_corridors:
            top_corridor = analysis.high_risk_corridors[0]
            analysis.recommendations.append(
                f"Increase inspections on {top_corridor[0]} → {top_corridor[1]} corridor "
                f"({top_corridor[2]} shipments detected)"
            )
    
    def _calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate great circle distance between two points (Haversine formula)"""
        R = 6371  # Earth radius in km
        
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def get_location(self, location_id: str) -> Optional[Location]:
        """Get location by ID"""
        return self.locations.get(location_id)
    
    def get_route(self, route_id: str) -> Optional[TransitRoute]:
        """Get route by ID"""
        return self.routes.get(route_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get analyzer statistics"""
        return {
            "total_locations": len(self.locations),
            "total_routes": len(self.routes),
            "analyses_performed": self.analysis_count,
            "free_trade_zones": sum(1 for loc in self.locations.values() if loc.is_free_trade_zone),
            "smuggling_hubs": sum(1 for loc in self.locations.values() if loc.known_smuggling_hub)
        }


# Test and demonstration
if __name__ == "__main__":
    print("=" * 80)
    print("TRANSIT ROUTE ANALYZER - Test Case: Geneva Freeport Art Smuggling")
    print("Based on Medici Conspiracy Transit Patterns")
    print("=" * 80)
    
    analyzer = TransitRouteAnalyzer()
    
    # Add locations
    # Italy (true origin)
    analyzer.add_location(Location(
        location_id="loc_cerveteri",
        name="Cerveteri",
        country="Italy",
        location_type=LocationType.ORIGIN,
        latitude=42.0,
        longitude=12.1,
        known_smuggling_hub=True,
        notes="Etruscan necropolis - known looting site"
    ))
    
    # Geneva Freeport (transit/storage)
    analyzer.add_location(Location(
        location_id="loc_geneva_freeport",
        name="Geneva Freeport",
        country="Switzerland",
        location_type=LocationType.FREE_TRADE_ZONE,
        latitude=46.2,
        longitude=6.15,
        is_free_trade_zone=True,
        customs_strictness=0.2,  # Very lax
        notes="Major art storage - Medici's facility"
    ))
    
    # Luxembourg (secondary transit)
    analyzer.add_location(Location(
        location_id="loc_luxembourg",
        name="Luxembourg Freeport",
        country="Luxembourg",
        location_type=LocationType.FREE_TRADE_ZONE,
        latitude=49.6,
        longitude=6.13,
        is_free_trade_zone=True,
        customs_strictness=0.3
    ))
    
    # New York (destination)
    analyzer.add_location(Location(
        location_id="loc_ny",
        name="New York JFK",
        country="United States",
        location_type=LocationType.AIRPORT,
        latitude=40.64,
        longitude=-73.78,
        customs_strictness=0.7
    ))
    
    # Los Angeles (alternate destination)
    analyzer.add_location(Location(
        location_id="loc_la",
        name="Los Angeles",
        country="United States",
        location_type=LocationType.DESTINATION,
        latitude=34.05,
        longitude=-118.24,
        customs_strictness=0.7
    ))
    
    # Create smuggling route (circuitous through FTZ)
    route1 = TransitRoute(
        route_id="route_001",
        shipment_id="shipment_etruscan_001",
        cargo_description="Etruscan kylix (declared as 'ceramic fragments')",
        declared_value=5000.0,
        estimated_true_value=500000.0,
        true_origin="loc_cerveteri",
        declared_origin="loc_geneva_freeport",  # FALSE!
        final_destination="loc_ny"
    )
    
    # Segment 1: Cerveteri -> Geneva (smuggled)
    route1.segments.append(RouteSegment(
        segment_id="seg_001_1",
        origin_location_id="loc_cerveteri",
        destination_location_id="loc_geneva_freeport",
        transport_method=TransportMethod.ROAD,
        carrier="Private courier",
        departure_time=datetime(2000, 3, 10),
        arrival_time=datetime(2000, 3, 11),
        transit_time_hours=24,
        distance_km=850,
        declared_contents="personal effects"
    ))
    
    # Segment 2: Geneva -> Luxembourg (rapid reshipment)
    route1.segments.append(RouteSegment(
        segment_id="seg_001_2",
        origin_location_id="loc_geneva_freeport",
        destination_location_id="loc_luxembourg",
        transport_method=TransportMethod.AIR,
        carrier="SwissAir Cargo",
        departure_time=datetime(2000, 3, 11, 10, 0),  # 10 hours after arrival!
        arrival_time=datetime(2000, 3, 11, 12, 0),
        transit_time_hours=2,
        distance_km=350,
        waybill_number="SA-2000-001",
        declared_contents="antique ceramics"
    ))
    
    # Segment 3: Luxembourg -> New York (final leg)
    route1.segments.append(RouteSegment(
        segment_id="seg_001_3",
        origin_location_id="loc_luxembourg",
        destination_location_id="loc_ny",
        transport_method=TransportMethod.AIR,
        carrier="Lufthansa Cargo",
        departure_time=datetime(2000, 3, 12),
        arrival_time=datetime(2000, 3, 12, 18, 0),
        transit_time_hours=10,
        distance_km=6200,
        waybill_number="LH-2000-002",
        customs_declaration="SWISS ANTIQUES",
        declared_contents="18th century Swiss ceramics"
    ))
    
    route1.locations_visited = ["loc_cerveteri", "loc_geneva_freeport", "loc_luxembourg", "loc_ny"]
    route1.start_time = datetime(2000, 3, 10)
    route1.end_time = datetime(2000, 3, 12, 18, 0)
    
    analyzer.add_route(route1)
    
    # Add similar routes (temporal clustering)
    for i in range(2, 5):
        route = TransitRoute(
            route_id=f"route_00{i}",
            shipment_id=f"shipment_etruscan_00{i}",
            cargo_description=f"Etruscan artifact #{i}",
            true_origin="loc_cerveteri",
            declared_origin="loc_geneva_freeport",
            final_destination="loc_la" if i % 2 == 0 else "loc_ny"
        )
        
        route.segments.append(RouteSegment(
            segment_id=f"seg_00{i}_1",
            origin_location_id="loc_cerveteri",
            destination_location_id="loc_geneva_freeport",
            transport_method=TransportMethod.ROAD,
            departure_time=datetime(2000, 3, 10 + i),
            arrival_time=datetime(2000, 3, 11 + i),
            distance_km=850
        ))
        
        route.segments.append(RouteSegment(
            segment_id=f"seg_00{i}_2",
            origin_location_id="loc_geneva_freeport",
            destination_location_id="loc_ny" if i % 2 == 1 else "loc_la",
            transport_method=TransportMethod.AIR,
            departure_time=datetime(2000, 3, 12 + i),
            arrival_time=datetime(2000, 3, 13 + i),
            distance_km=6200 if i % 2 == 1 else 9400
        ))
        
        route.locations_visited = ["loc_cerveteri", "loc_geneva_freeport", 
                                   "loc_ny" if i % 2 == 1 else "loc_la"]
        route.start_time = datetime(2000, 3, 10 + i)
        route.end_time = datetime(2000, 3, 13 + i)
        
        analyzer.add_route(route)
    
    # Analyze
    print("\n" + "=" * 80)
    print("TRANSIT ROUTE ANALYSIS")
    print("=" * 80)
    
    analysis = analyzer.analyze_routes("medici_transit_analysis")
    
    print(f"\nNetwork Composition:")
    print(f"  Routes Analyzed: {analysis.total_routes}")
    print(f"  Unique Locations: {analysis.unique_locations}")
    print(f"  Countries Involved: {len(analysis.countries_involved)} ({', '.join(analysis.countries_involved)})")
    print(f"  Free Trade Zones Used: {len(analysis.free_trade_zones_used)}")
    for ftz in analysis.free_trade_zones_used:
        print(f"    • {ftz}")
    
    print(f"\nMajor Transit Hubs:")
    for loc_id, count in analysis.major_transit_hubs[:5]:
        loc = analyzer.get_location(loc_id)
        print(f"  • {loc.name} ({loc.country}): {count} shipments")
    
    print(f"\nRoute Characteristics:")
    print(f"  Average Transshipments: {analysis.average_transshipments:.1f}")
    print(f"  Average Borders Crossed: {analysis.average_borders_crossed:.1f}")
    print(f"  Circuitous Routes: {len(analysis.circuitous_routes)}")
    
    print(f"\nFalse Origin Detection: {len(analysis.false_origin_routes)}")
    for route_id, declared, true in analysis.false_origin_routes:
        declared_loc = analyzer.get_location(declared)
        true_loc = analyzer.get_location(true)
        print(f"  • {route_id}: Declared '{declared_loc.name}' but actually '{true_loc.name}'")
    
    print(f"\nRapid Reshipments: {len(analysis.rapid_reshipments)}")
    for location, hours in analysis.rapid_reshipments:
        print(f"  • {location}: {hours:.1f} hours turnaround")
    
    print(f"\nTemporal Clustering: {len(analysis.temporal_clusters)}")
    for cluster in analysis.temporal_clusters:
        print(f"  • {cluster['count']} shipments in {cluster['window_days']} days through {cluster['group']}")
    
    print(f"\nRisk Assessment:")
    print(f"  High-Risk Routes: {len(analysis.high_risk_routes)}")
    print(f"  Critical-Risk Routes: {len(analysis.critical_risk_routes)}")
    print(f"  Overall Smuggling Risk: {analysis.overall_smuggling_risk:.2f}/1.00")
    print(f"  Risk Level: {'CRITICAL' if analysis.overall_smuggling_risk > 0.7 else 'HIGH' if analysis.overall_smuggling_risk > 0.5 else 'MODERATE'}")
    
    print(f"\nIndicators Detected: {len(analysis.indicators_detected)}")
    for indicator, description in analysis.indicators_detected[:10]:
        print(f"  • [{indicator.value}] {description}")
    
    print(f"\nInterdiction Targets: {len(analysis.interdiction_targets)}")
    for target in analysis.interdiction_targets:
        print(f"  • {target['route_id']} ({target['risk_level']})")
    
    print(f"\nRecommendations:")
    for i, rec in enumerate(analysis.recommendations, 1):
        print(f"  {i}. {rec}")
    
    print("\n" + "=" * 80)
    print("ANALYZER STATISTICS")
    print("=" * 80)
    stats = analyzer.get_statistics()
    for key, value in stats.items():
        print(f"{key.replace('_', ' ').title()}: {value}")
    
    print("\n✅ Transit Route Analyzer: OPERATIONAL")
