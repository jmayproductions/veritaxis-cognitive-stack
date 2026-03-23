"""
WARTRAD-X v1.0 — Profile Generation Engine
============================================

WARTRADEngine generates comprehensive warfare profiles by:
1. Integrating with SCIPS (power scores), UNPS (nation profiles), TPINS (relationships)
2. Calculating Geographic Power Index (GPI) from terrain/location data
3. Computing trauma intensity from historical war/invasion data
4. Scoring psychological profiles from behavior patterns
5. Identifying pressure points from economic/border data
6. Synthesizing complete WARTRAD-X profile

SCORING ALGORITHMS:
- GPI importance: trade routes + resources + regional influence + proximity to rivals
- GPI defense: mountains/barriers + climate harshness + territory depth
- GPI offense: sea lanes + border reach + logistics + air/naval mobility
- Trauma intensity: event severity × recency weight × mythologization boost
- Psychological risk: behavioral evidence of risk-taking
"""

from typing import List, Dict, Optional, Set, Tuple
from datetime import datetime
import json
from pathlib import Path

from .models import (
    WARTRADProfile, IdentityLayer, GenerationalTrauma, WarfareDoctrine,
    PsychologicalProfile, GeographicPowerIndex, StrategicPressurePoints,
    AllianceMatrix, WarOutlook, TraumaEvent, PressurePoint,
    CivilizationalRoot, EmpireLineage, ReligionType, CulturalAxis,
    TraumaType, HistoricalWarfareStyle, ModernDoctrine, TacticalBias, TerrainType
)


class WARTRADEngine:
    """
    WARTRAD-X profile generation engine.
    
    Integrates with existing intelligence modules and generates
    comprehensive warfare profiles for nations.
    """
    
    def __init__(self, data_dir: Optional[Path] = None):
        """
        Initialize WARTRAD engine.
        
        Args:
            data_dir: Directory containing SCIPS/UNPS/TPINS data.
                     If None, uses ../../geo_pol/ relative path.
        """
        if data_dir is None:
            # Default to geo_pol directory
            module_dir = Path(__file__).parent
            self.data_dir = module_dir.parent / "geo_pol"
        else:
            self.data_dir = Path(data_dir)
        
        # Storage
        self.nation_profiles: Dict[str, WARTRADProfile] = {}
        self.scips_data: Dict = {}
        self.unps_data: Dict = {}
        self.tpins_data: Dict = {}
    
    # ========================================================================
    # DATA LOADING
    # ========================================================================
    
    def load_scips_data(self) -> Dict:
        """Load SCIPS power scores."""
        scips_file = self.data_dir / "scips_registry.json"
        if not scips_file.exists():
            return {}
        
        with open(scips_file, 'r', encoding='utf-8') as f:
            self.scips_data = json.load(f)
        
        return self.scips_data
    
    def load_unps_data(self) -> Dict:
        """Load UNPS nation profiles."""
        unps_file = self.data_dir / "unps_registry.json"
        if not unps_file.exists():
            return {}
        
        with open(unps_file, 'r', encoding='utf-8') as f:
            self.unps_data = json.load(f)
        
        return self.unps_data
    
    def load_tpins_data(self) -> Dict:
        """Load TPINS tension/relationship graph."""
        tpins_file = self.data_dir / "tpins_registry.json"
        if not tpins_file.exists():
            return {}
        
        with open(tpins_file, 'r', encoding='utf-8') as f:
            self.tpins_data = json.load(f)
        
        return self.tpins_data
    
    # ========================================================================
    # GEOGRAPHIC POWER INDEX (GPI) CALCULATION
    # ========================================================================
    
    def calculate_importance_score(self, country_data: Dict) -> float:
        """
        Calculate geographic importance (0-100).
        
        Factors:
        - Trade routes controlled (sea lanes, straits)
        - Strategic resources (oil, rare earths, water)
        - Regional influence (land mass, population position)
        - Proximity to major rivals
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            Importance score (0-100)
        """
        score = 0.0
        
        # Trade routes (40 points max)
        trade_routes = country_data.get("trade_routes", [])
        major_routes = ["suez", "malacca", "panama", "hormuz", "gibraltar", "bosporus"]
        controlled_major = len([r for r in trade_routes if any(m in r.lower() for m in major_routes)])
        score += min(40.0, controlled_major * 15.0)  # 15 pts per major route
        
        # Resources (30 points max)
        resources = country_data.get("resources", [])
        strategic_resources = ["oil", "gas", "uranium", "rare earth", "lithium", "water"]
        strategic_count = len([r for r in resources if any(sr in r.lower() for sr in strategic_resources)])
        score += min(30.0, strategic_count * 10.0)  # 10 pts per strategic resource
        
        # Regional influence (20 points max)
        land_area = country_data.get("land_area_km2", 0)
        if land_area > 5_000_000:
            score += 20.0  # Huge (Russia, USA, China, Brazil, etc)
        elif land_area > 1_000_000:
            score += 15.0  # Large
        elif land_area > 500_000:
            score += 10.0  # Medium-large
        elif land_area > 100_000:
            score += 5.0   # Medium
        
        # Proximity to rivals (10 points max)
        borders = country_data.get("borders", [])
        major_powers = ["china", "russia", "united states", "india"]
        rivals_bordering = len([b for b in borders if any(mp in b.lower() for mp in major_powers)])
        score += min(10.0, rivals_bordering * 5.0)  # 5 pts per major power border
        
        return min(100.0, score)
    
    def calculate_defensive_strength(self, country_data: Dict) -> float:
        """
        Calculate defensive strength (0-100).
        
        Factors:
        - Mountains/natural barriers
        - Climate harshness
        - Territory depth (distance from border to capital)
        - Island/peninsula advantage
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            Defense score (0-100)
        """
        score = 0.0
        
        # Terrain barriers (40 points max)
        terrain = country_data.get("terrain_types", [])
        defensive_terrain = {
            "mountainous": 20,
            "jungle": 15,
            "desert": 10,
            "arctic": 15,
            "island": 25
        }
        for t_type, points in defensive_terrain.items():
            if any(t_type in t.lower() for t in terrain):
                score += points
        score = min(40.0, score)  # Cap terrain contribution
        
        # Climate harshness (20 points max)
        climate = country_data.get("climate", "").lower()
        if "arctic" in climate or "subarctic" in climate:
            score += 20.0
        elif "extreme" in climate or "harsh" in climate:
            score += 15.0
        elif "desert" in climate or "arid" in climate:
            score += 10.0
        
        # Territory depth (30 points max)
        land_area = country_data.get("land_area_km2", 0)
        if land_area > 10_000_000:
            score += 30.0  # Massive depth (Russia, Canada, USA, China)
        elif land_area > 5_000_000:
            score += 25.0
        elif land_area > 1_000_000:
            score += 20.0
        elif land_area > 500_000:
            score += 15.0
        elif land_area > 100_000:
            score += 10.0
        
        # Island/peninsula bonus (10 points max)
        if "island" in terrain or country_data.get("is_island", False):
            score += 10.0
        elif country_data.get("is_peninsula", False):
            score += 5.0
        
        return min(100.0, score)
    
    def calculate_offensive_projection(self, country_data: Dict) -> float:
        """
        Calculate offensive projection capability (0-100).
        
        Factors:
        - Sea lanes (naval access)
        - Border reach (number of neighbors)
        - Logistics capability (infrastructure)
        - Air/naval mobility (bases, carriers)
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            Offense projection score (0-100)
        """
        score = 0.0
        
        # Naval access (30 points max)
        ports = country_data.get("major_ports", [])
        naval_bases = country_data.get("naval_bases", [])
        coastline_km = country_data.get("coastline_km", 0)
        
        if coastline_km > 50_000:
            score += 15.0  # Massive coastline (USA, Russia, Indonesia)
        elif coastline_km > 20_000:
            score += 12.0
        elif coastline_km > 10_000:
            score += 10.0
        elif coastline_km > 5_000:
            score += 7.0
        elif coastline_km > 0:
            score += 5.0
        
        score += min(15.0, len(ports) * 2.0 + len(naval_bases) * 3.0)
        
        # Border reach (20 points max)
        borders = country_data.get("borders", [])
        score += min(20.0, len(borders) * 2.5)  # 2.5 pts per neighbor
        
        # Infrastructure/logistics (30 points max)
        gdp = country_data.get("gdp_billions_usd", 0)
        if gdp > 10_000:
            score += 30.0  # Superpower logistics
        elif gdp > 5_000:
            score += 25.0
        elif gdp > 2_000:
            score += 20.0
        elif gdp > 1_000:
            score += 15.0
        elif gdp > 500:
            score += 10.0
        
        # Air/naval power projection (20 points max)
        military_bases_abroad = country_data.get("military_bases_abroad", 0)
        aircraft_carriers = country_data.get("aircraft_carriers", 0)
        score += min(20.0, military_bases_abroad * 2.0 + aircraft_carriers * 10.0)
        
        return min(100.0, score)
    
    def calculate_gpi(self, country_data: Dict) -> GeographicPowerIndex:
        """
        Calculate complete Geographic Power Index.
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            GeographicPowerIndex object
        """
        importance = self.calculate_importance_score(country_data)
        defense = self.calculate_defensive_strength(country_data)
        offense = self.calculate_offensive_projection(country_data)
        
        # Terrain types
        terrain_map = {
            "flat": TerrainType.FLAT_PLAINS,
            "mountain": TerrainType.MOUNTAINOUS,
            "jungle": TerrainType.JUNGLE,
            "desert": TerrainType.DESERT,
            "urban": TerrainType.URBAN_DENSE,
            "coastal": TerrainType.COASTAL,
            "arctic": TerrainType.ARCTIC_TUNDRA,
            "island": TerrainType.ISLAND
        }
        
        terrain_types = []
        for terrain_str in country_data.get("terrain_types", []):
            for key, enum_val in terrain_map.items():
                if key in terrain_str.lower():
                    terrain_types.append(enum_val)
                    break
        
        # Choke points
        choke_points = country_data.get("trade_routes", [])
        
        # Resource access
        resource_count = len(country_data.get("resources", []))
        resource_access = min(100.0, resource_count * 10.0)
        
        # Border vulnerability (inverse of border security)
        borders = country_data.get("borders", [])
        hostile_borders = country_data.get("hostile_borders", 0)
        border_vulnerability = min(100.0, (hostile_borders / max(1, len(borders))) * 100.0) if borders else 0.0
        
        # Territory depth
        land_area = country_data.get("land_area_km2", 0)
        if land_area > 5_000_000:
            depth = 90.0
        elif land_area > 1_000_000:
            depth = 75.0
        elif land_area > 500_000:
            depth = 60.0
        elif land_area > 100_000:
            depth = 45.0
        else:
            depth = 30.0
        
        return GeographicPowerIndex(
            importance_score=importance,
            defensive_strength=defense,
            offensive_projection=offense,
            terrain_types=terrain_types,
            choke_points_controlled=choke_points,
            resource_access_score=resource_access,
            border_vulnerability_score=border_vulnerability,
            depth_of_territory=depth
        )
    
    # ========================================================================
    # TRAUMA INTENSITY CALCULATION
    # ========================================================================
    
    def calculate_trauma_intensity(self, historical_data: Dict) -> GenerationalTrauma:
        """
        Calculate generational trauma from historical wars and invasions.
        
        Args:
            historical_data: War/invasion history from UNPS
        
        Returns:
            GenerationalTrauma object
        """
        foundational = []
        modern = []
        
        # Extract war events
        wars = historical_data.get("major_wars", [])
        invasions = historical_data.get("invasions", [])
        
        for war in wars:
            year = war.get("year", 0)
            name = war.get("name", "Unknown War")
            casualties = war.get("casualties", 0)
            outcome = war.get("outcome", "").lower()
            
            # Intensity based on casualties and outcome
            intensity = 50.0  # Base
            if casualties > 1_000_000:
                intensity = 90.0
            elif casualties > 500_000:
                intensity = 80.0
            elif casualties > 100_000:
                intensity = 70.0
            elif casualties > 50_000:
                intensity = 60.0
            
            # Defeat amplifies trauma
            if "defeat" in outcome or "loss" in outcome:
                intensity = min(100.0, intensity * 1.2)
            
            # Determine trauma type
            trauma_type = TraumaType.SURVIVAL_DRIVEN
            if "invasion" in name.lower() or "occupied" in outcome:
                trauma_type = TraumaType.OCCUPATION_DRIVEN
            elif "independence" in name.lower() or "liberation" in name.lower():
                trauma_type = TraumaType.IDENTITY_DRIVEN
            elif "defeat" in outcome:
                trauma_type = TraumaType.HUMILIATION_DRIVEN
            
            event = TraumaEvent(
                name=name,
                year=year,
                description=war.get("description", ""),
                trauma_type=trauma_type,
                intensity=intensity,
                still_mythologized=war.get("mythologized", year >= 1900)
            )
            
            # Categorize by era
            if year >= 1900:
                modern.append(event)
            else:
                foundational.append(event)
        
        # Process invasions
        for invasion in invasions:
            year = invasion.get("year", 0)
            invader = invasion.get("invader", "Unknown")
            event = TraumaEvent(
                name=f"Invasion by {invader}",
                year=year,
                description=invasion.get("description", ""),
                trauma_type=TraumaType.OCCUPATION_DRIVEN,
                intensity=85.0,  # Invasions are always high trauma
                still_mythologized=invasion.get("mythologized", year >= 1800)
            )
            
            if year >= 1900:
                modern.append(event)
            else:
                foundational.append(event)
        
        # Create trauma object
        trauma = GenerationalTrauma(
            foundational_trauma=foundational,
            modern_trauma=modern,
            mythologized_narratives=historical_data.get("mythologized_narratives", [])
        )
        
        # Calculate intensity
        trauma.trauma_intensity_score = trauma.calculate_intensity()
        
        # Determine primary trauma type
        all_events = foundational + modern
        if all_events:
            # Most severe recent event defines primary type
            recent_events = [e for e in all_events if e.year >= 1900]
            if recent_events:
                primary_event = max(recent_events, key=lambda e: e.intensity)
                trauma.primary_trauma_type = primary_event.trauma_type
            else:
                primary_event = max(all_events, key=lambda e: e.intensity)
                trauma.primary_trauma_type = primary_event.trauma_type
        
        return trauma
    
    # ========================================================================
    # PROFILE GENERATION
    # ========================================================================
    
    def generate_profile(self, country_name: str) -> Optional[WARTRADProfile]:
        """
        Generate complete WARTRAD-X profile for a nation.
        
        Args:
            country_name: Nation name (matches UNPS registry key)
        
        Returns:
            WARTRADProfile or None if data insufficient
        """
        # Load data if not already loaded
        if not self.unps_data:
            self.load_unps_data()
        if not self.scips_data:
            self.load_scips_data()
        if not self.tpins_data:
            self.load_tpins_data()
        
        # Get country data
        country_key = country_name.lower()
        if country_key not in self.unps_data:
            return None
        
        country_data = self.unps_data[country_key]
        
        # Build identity layer
        identity = self._build_identity_layer(country_data)
        
        # Build trauma stack
        trauma = self.calculate_trauma_intensity(country_data.get("history", {}))
        
        # Build doctrine
        doctrine = self._build_doctrine(country_data)
        
        # Build psychology
        psychology = self._build_psychology(country_data, trauma)
        
        # Build GPI
        geography = self.calculate_gpi(country_data)
        
        # Build pressure points
        pressure_points = self._build_pressure_points(country_data)
        
        # Build alliance matrix
        alliances = self._build_alliances(country_key, country_data)
        
        # Build war outlook
        war_outlook = self._build_war_outlook(country_data, trauma, psychology, geography)
        
        # Create profile
        profile = WARTRADProfile(
            country_name=country_name,
            iso_code=country_data.get("iso_code", "XXX"),
            identity=identity,
            trauma=trauma,
            doctrine=doctrine,
            psychology=psychology,
            geography=geography,
            pressure_points=pressure_points,
            alliances=alliances,
            war_outlook=war_outlook,
            confidence_score=self._calculate_confidence(country_data)
        )
        
        # Store
        self.nation_profiles[country_key] = profile
        
        return profile
    
    def _build_identity_layer(self, country_data: Dict) -> IdentityLayer:
        """Build identity layer from country data."""
        # Map civilization
        civ_map = {
            "western": CivilizationalRoot.WESTERN,
            "eastern": CivilizationalRoot.EASTERN,
            "islamic": CivilizationalRoot.ISLAMIC,
            "indic": CivilizationalRoot.INDIC,
            "african": CivilizationalRoot.AFRICAN,
            "latin": CivilizationalRoot.LATIN_AMERICAN
        }
        civ_str = country_data.get("civilization", "western").lower()
        civ = civ_map.get(civ_str, CivilizationalRoot.WESTERN)
        
        # Map religion
        religion_map = {
            "catholic": ReligionType.CHRISTIAN_CATHOLIC,
            "protestant": ReligionType.CHRISTIAN_PROTESTANT,
            "orthodox": ReligionType.CHRISTIAN_ORTHODOX,
            "sunni": ReligionType.ISLAM_SUNNI,
            "shia": ReligionType.ISLAM_SHIA,
            "secular": ReligionType.SECULAR_ATHEIST,
            "confucian": ReligionType.CONFUCIAN,
            "hindu": ReligionType.HINDU,
            "buddhist": ReligionType.BUDDHIST
        }
        religion_str = country_data.get("dominant_religion", "secular").lower()
        religion = religion_map.get(religion_str, ReligionType.SECULAR_ATHEIST)
        
        # Cultural axes
        axes = []
        if country_data.get("individualist", False):
            axes.append(CulturalAxis.INDIVIDUALIST)
        else:
            axes.append(CulturalAxis.COLLECTIVIST)
        
        if country_data.get("honor_culture", False):
            axes.append(CulturalAxis.HONOR_BASED)
        else:
            axes.append(CulturalAxis.LAW_BASED)
        
        if country_data.get("expansionist", False):
            axes.append(CulturalAxis.EXPANSIONIST)
        else:
            axes.append(CulturalAxis.DEFENSIVE)
        
        if country_data.get("centralized", True):
            axes.append(CulturalAxis.CENTRALIZED)
        else:
            axes.append(CulturalAxis.FRAGMENTED)
        
        return IdentityLayer(
            civilizational_root=civ,
            dominant_religion=religion,
            cultural_axes=axes,
            founding_narrative=country_data.get("founding_narrative", "")
        )
    
    def _build_doctrine(self, country_data: Dict) -> WarfareDoctrine:
        """Build warfare doctrine from military data."""
        doctrine = WarfareDoctrine()
        
        # Historical styles (from history)
        military_tradition = country_data.get("military_tradition", [])
        style_map = {
            "guerrilla": HistoricalWarfareStyle.GUERRILLA_INSURGENCY,
            "conventional": HistoricalWarfareStyle.CONVENTIONAL_ARMY,
            "naval": HistoricalWarfareStyle.NAVAL_DOMINANCE,
            "hybrid": HistoricalWarfareStyle.HYBRID_WARFARE
        }
        for tradition_str in military_tradition:
            for key, enum_val in style_map.items():
                if key in tradition_str.lower():
                    doctrine.historical_styles.append(enum_val)
        
        # Modern doctrines
        modern_capabilities = country_data.get("military_capabilities", [])
        modern_map = {
            "precision": ModernDoctrine.NATO_PRECISION,
            "asymmetric": ModernDoctrine.ASYMMETRIC_WARFARE,
            "cyber": ModernDoctrine.CYBER_INFORMATION,
            "nuclear": ModernDoctrine.NUCLEAR_DETERRENCE,
            "mass": ModernDoctrine.MASS_MOBILIZATION
        }
        for cap_str in modern_capabilities:
            for key, enum_val in modern_map.items():
                if key in cap_str.lower():
                    doctrine.modern_doctrines.append(enum_val)
        
        # Tactical bias
        if country_data.get("aggressive_doctrine", False):
            doctrine.tactical_bias = TacticalBias.AGGRESSIVE
        elif country_data.get("defensive_doctrine", False):
            doctrine.tactical_bias = TacticalBias.DEFENSIVE
        else:
            doctrine.tactical_bias = TacticalBias.OPPORTUNISTIC
        
        # Scores
        doctrine.casualty_tolerance = country_data.get("casualty_tolerance", 50.0)
        doctrine.technology_reliance = country_data.get("tech_reliance", 50.0)
        
        return doctrine
    
    def _build_psychology(self, country_data: Dict, trauma: GenerationalTrauma) -> PsychologicalProfile:
        """Build psychological profile."""
        psychology = PsychologicalProfile()
        
        # Risk tolerance (trauma increases risk-taking for revenge)
        base_risk = country_data.get("risk_tolerance", 50.0)
        if trauma.trauma_intensity_score > 70.0:
            psychology.risk_tolerance = min(100.0, base_risk * 1.3)
        else:
            psychology.risk_tolerance = base_risk
        
        # Time horizon (authoritarian = longer)
        if country_data.get("authoritarian", False):
            psychology.time_horizon = 75.0
        else:
            psychology.time_horizon = 50.0
        
        # Narrative control
        if country_data.get("state_media_control", False):
            psychology.narrative_control_importance = 85.0
        else:
            psychology.narrative_control_importance = 40.0
        
        # Escalation willingness
        psychology.escalation_willingness = country_data.get("escalation_prone", 50.0)
        
        # Patience
        psychology.patience_level = country_data.get("strategic_patience", 50.0)
        
        psychology.style_description = country_data.get("psychological_profile", "")
        
        return psychology
    
    def _build_pressure_points(self, country_data: Dict) -> StrategicPressurePoints:
        """Build strategic pressure points."""
        pressure_points = StrategicPressurePoints()
        
        # Internal divisions
        for division in country_data.get("internal_divisions", []):
            pressure_points.internal_divisions.append(
                PressurePoint(
                    name=division["name"],
                    category="internal",
                    severity=division.get("severity", 50.0),
                    description=division.get("description", ""),
                    exploitability=division.get("exploitability", 50.0)
                )
            )
        
        # Economic choke points
        for choke in country_data.get("economic_vulnerabilities", []):
            pressure_points.economic_choke_points.append(
                PressurePoint(
                    name=choke["name"],
                    category="economic",
                    severity=choke.get("severity", 50.0),
                    description=choke.get("description", ""),
                    exploitability=choke.get("exploitability", 50.0)
                )
            )
        
        # Dependencies
        for dep in country_data.get("dependencies", []):
            pressure_points.supply_chain_dependencies.append(
                PressurePoint(
                    name=dep["name"],
                    category="supply_chain",
                    severity=dep.get("severity", 50.0),
                    description=dep.get("description", ""),
                    exploitability=dep.get("exploitability", 50.0)
                )
            )
        
        return pressure_points
    
    def _build_alliances(self, country_key: str, country_data: Dict) -> AllianceMatrix:
        """Build alliance and enemy matrix."""
        alliances = AllianceMatrix()
        
        # Core allies
        alliances.core_allies = country_data.get("core_allies", [])
        
        # Enemies
        alliances.historical_enemies = country_data.get("historical_enemies", [])
        
        # Reliability
        alliance_count = len(alliances.core_allies)
        if alliance_count >= 5:
            alliances.alliance_reliability_score = 80.0
        elif alliance_count >= 3:
            alliances.alliance_reliability_score = 65.0
        elif alliance_count >= 1:
            alliances.alliance_reliability_score = 50.0
        else:
            alliances.alliance_reliability_score = 20.0
        
        return alliances
    
    def _build_war_outlook(self, country_data: Dict, trauma: GenerationalTrauma, 
                          psychology: PsychologicalProfile, geography: GeographicPowerIndex) -> WarOutlook:
        """Build modern war outlook scorecard."""
        outlook = WarOutlook()
        
        # War likelihood (trauma + expansionism + offensive capability)
        likelihood_factors = [
            trauma.trauma_intensity_score * 0.3,
            (100.0 if country_data.get("expansionist", False) else 30.0) * 0.3,
            geography.offensive_projection * 0.4
        ]
        outlook.war_likelihood_index = sum(likelihood_factors)
        
        # Escalation probability (psychology + doctrine)
        outlook.escalation_probability = (psychology.escalation_willingness + psychology.risk_tolerance) / 2.0
        
        # Defensive resilience (GPI defense + depth)
        outlook.defensive_resilience = (geography.defensive_strength + geography.depth_of_territory) / 2.0
        
        # Expansion potential (GPI offense + resources)
        outlook.expansion_potential = (geography.offensive_projection + geography.resource_access_score) / 2.0
        
        # Nuclear threshold
        if "nuclear" in str(country_data.get("military_capabilities", [])).lower():
            # High escalation willingness = faster to nuclear
            outlook.nuclear_threshold = psychology.escalation_willingness
        else:
            outlook.nuclear_threshold = 0.0  # No nuclear capability
        
        return outlook
    
    def _calculate_confidence(self, country_data: Dict) -> float:
        """Calculate data quality confidence score."""
        fields = [
            "civilization", "dominant_religion", "history", "military_tradition",
            "land_area_km2", "borders", "terrain_types"
        ]
        
        present = sum(1 for f in fields if f in country_data and country_data[f])
        return (present / len(fields)) * 100.0
