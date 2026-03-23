"""
Scent Theory & Search Planning
===============================

Advanced scent cone theory and forensic search planning based on
environmental factors and postmortem processes.

Based on: "Cadaver Dog Handbook" Chapter 2 (Dog Basics & Scent Theory)
          and Chapter 8 (The Search)

Key Concepts:
- Primary and secondary scent pools
- Scent cone formation and distortion
- Environmental barriers (terrain, vegetation, water)
- Temperature and wind effects
- Search type selection
- Terrain adaptation strategies

Real-World Factors:
- Decomposition creates volatile organic compounds (VOCs)
- Wind carries scent molecules horizontally
- Terrain/vegetation creates flow barriers
- Water (surface, groundwater, currents) disperses scent
- Temperature affects decomposition rate and scent volatility
- Multi-directional winds create cone distortion
"""

from __future__ import annotations
import math
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Optional, List, Dict, Tuple
import json


class SearchType(Enum):
    """Types of cadaver searches (Chapter 8)."""
    RECOVERY_EXPANSION = "recovery_expansion"  # Known location, expand search
    FOCUSED_SPECULATIVE = "focused_speculative"  # Specific area, intelligence-based
    NON_FOCUSED_SPECULATIVE = "non_focused_speculative"  # Large area, minimal info


class ForensicContext(Enum):
    """Forensic investigation contexts (Chapter 8)."""
    UNPREMEDITATED_HOMICIDE = "unpremeditated_homicide"  # Scene nearby, limited concealment
    PREMEDITATED_HOMICIDE = "premeditated_homicide"  # Remote, deliberate concealment
    SERIAL_MURDER = "serial_murder"  # Multiple sites, pattern
    SUICIDE = "suicide"  # Secluded, accessible terrain
    DEMENTIA_WANDERING = "dementia_wandering"  # Elderly, wandering pattern
    ACCIDENT = "accident"  # Unintentional death
    DISASTER = "disaster"  # Natural disaster, mass casualty


class TerrainType(Enum):
    """Terrain types affecting scent distribution."""
    FLAT_OPEN = "flat_open"
    HILLY_FORESTED = "hilly_forested"
    MOUNTAINOUS = "mountainous"
    SWAMP_WETLAND = "swamp_wetland"
    URBAN = "urban"
    ROADSIDE = "roadside"
    WATER_LAKE = "water_lake"
    WATER_RIVER = "water_river"
    LANDFILL = "landfill"
    WILDERNESS = "wilderness"


class WindCondition(Enum):
    """Wind conditions affecting scent cone."""
    CALM = "calm"  # < 5 mph
    LIGHT = "light"  # 5-10 mph
    MODERATE = "moderate"  # 10-20 mph
    STRONG = "strong"  # 20-30 mph
    VARIABLE = "variable"  # Changing direction
    GUSTY = "gusty"  # Intermittent


class BarrierType(Enum):
    """Physical barriers creating secondary scent pools."""
    HILLSIDE = "hillside"
    CLIFF = "cliff"
    BUILDING = "building"
    DENSE_VEGETATION = "dense_vegetation"
    TREELINE = "treeline"
    WALL_FENCE = "wall_fence"
    WATER_BODY = "water_body"


@dataclass
class EnvironmentalConditions:
    """Environmental factors affecting scent detection."""
    temperature_f: float
    wind_speed_mph: float
    wind_direction_degrees: int  # 0-359, 0=North
    wind_condition: WindCondition
    humidity_percent: float
    precipitation: str  # "none", "rain", "snow"
    ground_condition: str  # "dry", "wet", "frozen", "snow_covered"
    vegetation_density: str  # "sparse", "moderate", "dense"
    
    def is_favorable_for_search(self) -> bool:
        """Determine if conditions favor scent detection."""
        # Temperature: above freezing, below 90°F optimal
        temp_ok = 32 < self.temperature_f < 90
        
        # Wind: Light to moderate is best
        wind_ok = self.wind_condition in [WindCondition.LIGHT, WindCondition.MODERATE]
        
        # Not actively raining/snowing heavily
        precip_ok = self.precipitation in ["none", "light"]
        
        # Ground not frozen solid
        ground_ok = self.ground_condition != "frozen"
        
        return temp_ok and wind_ok and precip_ok and ground_ok
    
    def get_limitations(self) -> List[str]:
        """Get list of environmental limitations."""
        limitations = []
        
        if self.temperature_f <= 32:
            limitations.append("Temperature at/below freezing - decomposition halted")
        elif self.temperature_f >= 90:
            limitations.append("High temperature - scent volatility very high, rapid dissipation")
        
        if self.wind_condition == WindCondition.CALM:
            limitations.append("Calm winds - minimal scent dispersion, small cone")
        elif self.wind_condition in [WindCondition.STRONG, WindCondition.GUSTY]:
            limitations.append("Strong/gusty winds - rapid scent dissipation, cone distortion")
        elif self.wind_condition == WindCondition.VARIABLE:
            limitations.append("Variable winds - multi-directional scent dispersion, broken cone")
        
        if self.precipitation in ["heavy_rain", "snow"]:
            limitations.append("Precipitation - scent suppression, ground saturation")
        
        if self.ground_condition == "frozen":
            limitations.append("Frozen ground - scent trapped, minimal release")
        elif self.ground_condition == "snow_covered":
            limitations.append("Snow cover - scent insulation, delayed release")
        
        if self.vegetation_density == "dense":
            limitations.append("Dense vegetation - multiple barrier effects, secondary cones")
        
        return limitations


@dataclass
class ScentCone:
    """
    Scent cone characteristics and geometry.
    
    Wind carries decomposition scent away from body, forming a cone.
    Apex (narrow end) is at the body, cone widens downwind.
    """
    source_location: Tuple[float, float]  # (latitude, longitude) or (x, y)
    source_elevation_ft: float
    wind_direction_degrees: int  # Direction wind is GOING TO (0=North)
    wind_speed_mph: float
    cone_length_ft: float  # Distance scent travels downwind
    cone_width_ft: float  # Width at base of cone
    cone_height_ft: float  # Vertical extent of cone
    
    def is_location_in_cone(
        self,
        test_location: Tuple[float, float],
        test_elevation_ft: float
    ) -> bool:
        """Determine if a location is within the scent cone."""
        # Simplified geometry check
        # Real implementation would use proper trigonometry and 3D geometry
        
        # Calculate distance from source
        dx = test_location[0] - self.source_location[0]
        dy = test_location[1] - self.source_location[1]
        distance = math.sqrt(dx**2 + dy**2)
        
        # Check if within cone length
        if distance > self.cone_length_ft:
            return False
        
        # Check elevation (simplified)
        elevation_diff = abs(test_elevation_ft - self.source_elevation_ft)
        if elevation_diff > self.cone_height_ft:
            return False
        
        # Check lateral position (simplified)
        # Cone widens linearly from apex
        cone_width_at_distance = (distance / self.cone_length_ft) * self.cone_width_ft
        
        # Calculate perpendicular distance from cone centerline
        # (Simplified - would need actual wind direction vector)
        lateral_distance = abs(dx)  # Simplified
        
        return lateral_distance <= cone_width_at_distance / 2


@dataclass
class ScentPool:
    """
    Primary or secondary scent pool location.
    
    Primary pool: At body location
    Secondary pool: Created by barriers (hillside, vegetation, etc.)
    """
    location: Tuple[float, float]
    elevation_ft: float
    pool_type: str  # "primary", "secondary"
    pool_radius_ft: float
    cause: str  # "decomposition", "barrier_hillside", "barrier_vegetation", "water_drainage"
    intensity: str  # "strong", "moderate", "weak", "trace"
    
    def is_location_in_pool(self, test_location: Tuple[float, float]) -> bool:
        """Check if location is within scent pool."""
        dx = test_location[0] - self.location[0]
        dy = test_location[1] - self.location[1]
        distance = math.sqrt(dx**2 + dy**2)
        return distance <= self.pool_radius_ft


@dataclass
class SearchArea:
    """Defined search area with boundaries and characteristics."""
    area_id: str
    center_location: Tuple[float, float]
    radius_ft: float  # Or could be polygon boundaries
    terrain_type: TerrainType
    elevation_range_ft: Tuple[float, float]  # (min, max)
    drainage_pattern: str  # "downhill_north", "toward_stream", "flat"
    barriers: List[BarrierType] = field(default_factory=list)
    water_features: List[str] = field(default_factory=list)
    access_points: List[Tuple[float, float]] = field(default_factory=list)
    hazards: List[str] = field(default_factory=list)


@dataclass
class SearchPlan:
    """Complete search plan with strategy and logistics."""
    search_id: str
    case_number: str
    search_date: datetime
    search_type: SearchType
    forensic_context: ForensicContext
    
    # Intelligence
    subject_name: str
    last_seen_location: Optional[Tuple[float, float]]
    last_seen_date: Optional[datetime]
    postmortem_interval_days: Optional[float]  # Estimated time since death
    
    # Search parameters
    search_area: SearchArea
    environmental_conditions: EnvironmentalConditions
    
    # Strategy
    search_pattern: str  # "grid", "hasty", "contour", "drainage"
    grid_spacing_ft: Optional[float]
    team_assignments: List[str] = field(default_factory=list)
    
    # Expected challenges
    predicted_scent_cones: List[ScentCone] = field(default_factory=list)
    predicted_scent_pools: List[ScentPool] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)


class SearchPlanner:
    """
    Forensic search planning engine.
    
    Uses scent theory, environmental factors, and forensic context to
    develop optimal search strategies.
    
    Based on Rebmann/David/Sorg methodology.
    """
    
    def __init__(self, verbose: bool = True):
        self.verbose = verbose
        self.search_plans: List[SearchPlan] = []
        
    def analyze_scent_distribution(
        self,
        source_location: Tuple[float, float],
        source_elevation_ft: float,
        environmental: EnvironmentalConditions,
        terrain: TerrainType,
        barriers: List[BarrierType]
    ) -> Dict[str, List]:
        """
        Analyze predicted scent cone and secondary pool formation.
        
        Based on Chapter 2 scent cone theory.
        
        Returns:
            Dictionary with 'scent_cones' and 'scent_pools' lists
        """
        if self.verbose:
            print(f"\n🌬️  Analyzing Scent Distribution")
            print(f"   Source: {source_location}")
            print(f"   Elevation: {source_elevation_ft} ft")
            print(f"   Wind: {environmental.wind_speed_mph} mph from {environmental.wind_direction_degrees}°")
            print(f"   Temperature: {environmental.temperature_f}°F")
            print(f"   Terrain: {terrain.value}")
        
        scent_cones = []
        scent_pools = []
        
        # Primary scent pool at source
        primary_pool = ScentPool(
            location=source_location,
            elevation_ft=source_elevation_ft,
            pool_type="primary",
            pool_radius_ft=10.0,  # Typical primary pool radius
            cause="decomposition",
            intensity="strong"
        )
        scent_pools.append(primary_pool)
        
        # Primary scent cone (downwind from source)
        if environmental.wind_speed_mph > 1:  # Need some wind for cone formation
            # Cone length depends on wind speed
            if environmental.wind_speed_mph < 5:
                cone_length = 50
            elif environmental.wind_speed_mph < 10:
                cone_length = 150
            elif environmental.wind_speed_mph < 20:
                cone_length = 300
            else:
                cone_length = 500
            
            # Cone width increases with distance
            cone_width = cone_length * 0.4  # Typical 40% of length
            
            primary_cone = ScentCone(
                source_location=source_location,
                source_elevation_ft=source_elevation_ft,
                wind_direction_degrees=environmental.wind_direction_degrees,
                wind_speed_mph=environmental.wind_speed_mph,
                cone_length_ft=cone_length,
                cone_width_ft=cone_width,
                cone_height_ft=10.0  # Typical near-ground cone height
            )
            scent_cones.append(primary_cone)
            
            if self.verbose:
                print(f"\n   Primary Scent Cone:")
                print(f"   - Length: {cone_length} ft")
                print(f"   - Width: {cone_width} ft")
                print(f"   - Direction: {environmental.wind_direction_degrees}° (wind TO)")
        
        # Secondary pools from barriers
        if barriers:
            if self.verbose:
                print(f"\n   Barriers Detected: {len(barriers)}")
            
            for barrier in barriers:
                if barrier in [BarrierType.HILLSIDE, BarrierType.CLIFF]:
                    # Scent pools at base of terrain barriers
                    secondary_pool = ScentPool(
                        location=(source_location[0] + 50, source_location[1]),  # Offset downwind
                        elevation_ft=source_elevation_ft - 20,  # Lower elevation
                        pool_type="secondary",
                        pool_radius_ft=15.0,
                        cause=f"barrier_{barrier.value}",
                        intensity="moderate"
                    )
                    scent_pools.append(secondary_pool)
                    
                    if self.verbose:
                        print(f"   - {barrier.value}: Secondary pool predicted at base")
                
                elif barrier in [BarrierType.DENSE_VEGETATION, BarrierType.TREELINE]:
                    # Vegetation can trap and redirect scent
                    secondary_pool = ScentPool(
                        location=(source_location[0] + 30, source_location[1] + 20),
                        elevation_ft=source_elevation_ft,
                        pool_type="secondary",
                        pool_radius_ft=12.0,
                        cause=f"barrier_{barrier.value}",
                        intensity="weak"
                    )
                    scent_pools.append(secondary_pool)
                    
                    if self.verbose:
                        print(f"   - {barrier.value}: Scent trapping/redirection possible")
        
        # Scent voids (Chapter 2)
        if self.verbose:
            print(f"\n   ⚠️  Potential Scent Voids:")
            if source_elevation_ft > 10:  # Elevated source
                print(f"   - Elevated source: Void directly underneath (dog nose 2 ft from ground)")
            if environmental.wind_condition == WindCondition.VARIABLE:
                print(f"   - Variable winds: Multiple small voids, broken cone")
        
        return {
            'scent_cones': scent_cones,
            'scent_pools': scent_pools
        }
    
    def select_search_type(
        self,
        intelligence_quality: str,  # "high", "moderate", "low"
        area_size_acres: float,
        last_known_location: Optional[Tuple[float, float]],
        postmortem_interval_days: Optional[float]
    ) -> SearchType:
        """
        Select appropriate search type based on available intelligence.
        
        Based on Chapter 8 search type definitions.
        """
        if self.verbose:
            print(f"\n📋 Selecting Search Type")
            print(f"   Intelligence quality: {intelligence_quality}")
            print(f"   Area size: {area_size_acres:.1f} acres")
            print(f"   Last known location: {last_known_location is not None}")
            print(f"   PMI estimate: {postmortem_interval_days} days" if postmortem_interval_days else "   PMI: Unknown")
        
        if last_known_location and intelligence_quality == "high":
            # Have specific location - recovery expansion
            search_type = SearchType.RECOVERY_EXPANSION
            if self.verbose:
                print(f"\n   ✅ Selected: Recovery Expansion Search")
                print(f"   Rationale: Known/suspected location, expand to find all remains")
        
        elif intelligence_quality in ["moderate", "high"] and area_size_acres < 100:
            # Focused area with some intelligence
            search_type = SearchType.FOCUSED_SPECULATIVE
            if self.verbose:
                print(f"\n   ✅ Selected: Focused Speculative Search")
                print(f"   Rationale: Specific area identified, intelligence-based")
        
        else:
            # Large area or minimal intelligence
            search_type = SearchType.NON_FOCUSED_SPECULATIVE
            if self.verbose:
                print(f"\n   ✅ Selected: Non-Focused Speculative Search")
                print(f"   Rationale: Large area or minimal intelligence")
        
        return search_type
    
    def determine_search_pattern(
        self,
        search_type: SearchType,
        terrain: TerrainType,
        area_size_acres: float,
        environmental: EnvironmentalConditions
    ) -> Tuple[str, Optional[float]]:
        """
        Determine optimal search pattern and grid spacing.
        
        Based on Chapter 11 search strategies.
        
        Returns:
            (pattern_type, grid_spacing_ft) tuple
        """
        if self.verbose:
            print(f"\n🗺️  Determining Search Pattern")
            print(f"   Search type: {search_type.value}")
            print(f"   Terrain: {terrain.value}")
            print(f"   Area: {area_size_acres:.1f} acres")
        
        # Hasty search for initial rapid coverage
        if area_size_acres > 200 and search_type == SearchType.NON_FOCUSED_SPECULATIVE:
            pattern = "hasty"
            spacing = None
            if self.verbose:
                print(f"\n   Pattern: HASTY SEARCH (rapid coverage)")
                print(f"   - Check obvious locations, trails, hazards")
                print(f"   - Quick preliminary sweep")
        
        # Grid search for systematic coverage
        elif terrain in [TerrainType.FLAT_OPEN, TerrainType.URBAN]:
            pattern = "grid"
            spacing = 50.0 if area_size_acres < 50 else 100.0
            if self.verbose:
                print(f"\n   Pattern: GRID SEARCH")
                print(f"   - Spacing: {spacing} ft")
                print(f"   - Systematic parallel lanes")
        
        # Contour search for hilly terrain
        elif terrain in [TerrainType.HILLY_FORESTED, TerrainType.MOUNTAINOUS]:
            pattern = "contour"
            spacing = 75.0
            if self.verbose:
                print(f"\n   Pattern: CONTOUR SEARCH")
                print(f"   - Follow elevation contours")
                print(f"   - Spacing: {spacing} ft vertical intervals")
        
        # Drainage pattern for areas with water flow
        elif terrain in [TerrainType.SWAMP_WETLAND] or "stream" in str(environmental):
            pattern = "drainage"
            spacing = None
            if self.verbose:
                print(f"\n   Pattern: DRAINAGE SEARCH")
                print(f"   - Follow water flow patterns")
                print(f"   - Check collection points")
        
        else:
            # Default grid
            pattern = "grid"
            spacing = 75.0
            if self.verbose:
                print(f"\n   Pattern: GRID SEARCH (default)")
                print(f"   - Spacing: {spacing} ft")
        
        return (pattern, spacing)
    
    def create_search_plan(
        self,
        case_number: str,
        subject_name: str,
        forensic_context: ForensicContext,
        search_area: SearchArea,
        environmental: EnvironmentalConditions,
        last_known_location: Optional[Tuple[float, float]] = None,
        last_seen_date: Optional[datetime] = None,
        intelligence_quality: str = "moderate"
    ) -> SearchPlan:
        """
        Create comprehensive search plan.
        
        Integrates all factors: scent theory, environment, terrain, context.
        """
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"FORENSIC SEARCH PLANNING")
            print(f"{'='*80}")
            print(f"\nCase: {case_number}")
            print(f"Subject: {subject_name}")
            print(f"Context: {forensic_context.value}")
            print(f"Area: {search_area.area_id}")
            print(f"Date: {datetime.now().strftime('%Y-%m-%d')}")
        
        # Calculate PMI if last seen date available
        pmi_days = None
        if last_seen_date:
            pmi_days = (datetime.now() - last_seen_date).total_seconds() / 86400
            if self.verbose:
                print(f"Postmortem Interval (estimated): {pmi_days:.1f} days")
        
        # Check environmental conditions
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"ENVIRONMENTAL ASSESSMENT")
            print(f"{'='*80}")
            favorable = environmental.is_favorable_for_search()
            print(f"Conditions favorable: {'✅ YES' if favorable else '⚠️  MARGINAL'}")
        
        limitations = environmental.get_limitations()
        if limitations and self.verbose:
            print(f"\n⚠️  Environmental Limitations:")
            for lim in limitations:
                print(f"   - {lim}")
        
        # Analyze scent distribution
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"SCENT DISTRIBUTION ANALYSIS")
            print(f"{'='*80}")
        
        source_loc = last_known_location if last_known_location else search_area.center_location
        scent_analysis = self.analyze_scent_distribution(
            source_location=source_loc,
            source_elevation_ft=search_area.elevation_range_ft[0],
            environmental=environmental,
            terrain=search_area.terrain_type,
            barriers=search_area.barriers
        )
        
        # Select search type
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"SEARCH STRATEGY")
            print(f"{'='*80}")
        
        area_acres = (search_area.radius_ft ** 2) * 3.14159 / 43560
        search_type = self.select_search_type(
            intelligence_quality=intelligence_quality,
            area_size_acres=area_acres,
            last_known_location=last_known_location,
            postmortem_interval_days=pmi_days
        )
        
        # Determine search pattern
        pattern, spacing = self.determine_search_pattern(
            search_type=search_type,
            terrain=search_area.terrain_type,
            area_size_acres=area_acres,
            environmental=environmental
        )
        
        # Create plan
        plan = SearchPlan(
            search_id=f"SEARCH-{case_number}-{datetime.now().strftime('%Y%m%d')}",
            case_number=case_number,
            search_date=datetime.now(),
            search_type=search_type,
            forensic_context=forensic_context,
            subject_name=subject_name,
            last_seen_location=last_known_location,
            last_seen_date=last_seen_date,
            postmortem_interval_days=pmi_days,
            search_area=search_area,
            environmental_conditions=environmental,
            search_pattern=pattern,
            grid_spacing_ft=spacing,
            predicted_scent_cones=scent_analysis['scent_cones'],
            predicted_scent_pools=scent_analysis['scent_pools'],
            limitations=limitations
        )
        
        if self.verbose:
            print(f"\n{'='*80}")
            print(f"SEARCH PLAN SUMMARY")
            print(f"{'='*80}")
            print(f"\nSearch ID: {plan.search_id}")
            print(f"Type: {search_type.value}")
            print(f"Pattern: {pattern}")
            if spacing:
                print(f"Grid spacing: {spacing} ft")
            print(f"Predicted scent cones: {len(plan.predicted_scent_cones)}")
            print(f"Predicted scent pools: {len(plan.predicted_scent_pools)}")
            print(f"Limitations: {len(plan.limitations)}")
        
        self.search_plans.append(plan)
        return plan


def demo_search_planning():
    """Demonstrate forensic search planning workflow."""
    print("=" * 80)
    print("FORENSIC SEARCH PLANNING DEMONSTRATION")
    print("=" * 80)
    print("\nScenario: Missing person - suspected homicide")
    print("          Hilly forested terrain, moderate wind conditions")
    print("\nBased on: 'Cadaver Dog Handbook' by Rebmann, David, Sorg")
    print()
    
    # Create environmental conditions
    env = EnvironmentalConditions(
        temperature_f=62.0,
        wind_speed_mph=8.0,
        wind_direction_degrees=270,  # From West
        wind_condition=WindCondition.LIGHT,
        humidity_percent=65.0,
        precipitation="none",
        ground_condition="damp",
        vegetation_density="moderate"
    )
    
    # Define search area
    area = SearchArea(
        area_id="WOODED-AREA-01",
        center_location=(43.6615, -70.2553),  # Example coordinates
        radius_ft=1000.0,
        terrain_type=TerrainType.HILLY_FORESTED,
        elevation_range_ft=(100.0, 250.0),
        drainage_pattern="downhill_east_to_stream",
        barriers=[BarrierType.HILLSIDE, BarrierType.DENSE_VEGETATION],
        water_features=["stream_east_boundary"],
        hazards=["steep_ravine_north", "dense_brush_southwest"]
    )
    
    # Create planner
    planner = SearchPlanner(verbose=True)
    
    # Create search plan
    plan = planner.create_search_plan(
        case_number="2024-HOMICIDE-0042",
        subject_name="John Doe",
        forensic_context=ForensicContext.PREMEDITATED_HOMICIDE,
        search_area=area,
        environmental=env,
        last_known_location=(43.6620, -70.2560),
        last_seen_date=datetime.now() - timedelta(days=14),
        intelligence_quality="moderate"
    )
    
    # Summary
    print(f"\n{'='*80}")
    print(f"SEARCH PLAN APPROVED")
    print(f"{'='*80}")
    print(f"\nReady for field deployment")
    print(f"Expected challenges: {len(plan.limitations)}")
    print(f"Team briefing complete")
    print("=" * 80)


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("SCENT THEORY & SEARCH PLANNING MODULE")
    print("Cadaver Dog Handbook - Chapters 2 & 8 Implementation")
    print("=" * 80)
    print("\n⚠️  FOR AUTHORIZED FORENSIC INVESTIGATIONS ONLY")
    print("⚠️  Law enforcement and medical examiner coordination required\n")
    
    demo_search_planning()
    
    print("\n" + "=" * 80)
    print("FORENSIC SEARCH PLANNING DEMONSTRATION COMPLETE")
    print("=" * 80)
