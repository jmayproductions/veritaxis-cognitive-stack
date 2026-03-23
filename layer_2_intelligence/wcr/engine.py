"""
WCR-100 v1.0 — Confidence Rating Engine
========================================

WCREngine calculates warfare confidence ratings by:
1. Integrating with WARTRAD-X (doctrine, psychology, GPI)
2. Integrating with UNPS (nation profiles)
3. Integrating with GECSP (pressure points)
4. Calculating 7 component scores (NI, AS, PR, RC, ML, EI, GI)
5. Applying failsafe modifiers
6. Producing final WCR rating (0-100)

COMPONENT ALGORITHMS:
- NI (Narrative): myth strength + media control + victory framing + morale
- AS (Ally Shield): alliances + treaties + nuclear umbrella + reliability
- PR (Proxy): militia groups + influence ops + intelligence + destabilization
- RC (Resources): energy + food + materials + war economy sustainment
- ML (Logistics): supply chains + deployment + maintenance + tech
- EI (Economic): sanction resistance + currency + trade redundancy
- GI (Geographic): natural protection + distance + border exposure

MODIFIERS:
- Overconfidence: If NI > ML by 30+, subtract 10-20
- Isolation: If AS < 30, cap WCR at 65
- Multi-Front: If surrounded by threats, subtract 5-15
"""

from typing import Dict, Optional, List
from pathlib import Path
import json

from .models import (
    WCRComponents, WCRModifiers, WCRRating, ConfidenceTier,
    NarrativeProfile, AllyShield, ProxyNetwork
)


class WCREngine:
    """
    WCR-100 confidence rating calculation engine.
    
    Integrates with existing intelligence modules and generates
    warfare confidence ratings for nations.
    """
    
    def __init__(self, data_dir: Optional[Path] = None):
        """
        Initialize WCR engine.
        
        Args:
            data_dir: Directory containing UNPS/WARTRAD/GECSP data.
                     If None, uses ../../geo_pol/ relative path.
        """
        if data_dir is None:
            # Default to geo_pol directory
            module_dir = Path(__file__).parent
            self.data_dir = module_dir.parent / "geo_pol"
        else:
            self.data_dir = Path(data_dir)
        
        # Storage
        self.wcr_ratings: Dict[str, WCRRating] = {}
        self.unps_data: Dict = {}
        self.wartrad_data: Dict = {}  # From WARTRAD profiles
        self.gecsp_data: Dict = {}
    
    # ========================================================================
    # DATA LOADING
    # ========================================================================
    
    def load_unps_data(self) -> Dict:
        """Load UNPS nation profiles."""
        unps_file = self.data_dir / "unps_registry.json"
        if not unps_file.exists():
            return {}
        
        with open(unps_file, 'r', encoding='utf-8') as f:
            self.unps_data = json.load(f)
        
        return self.unps_data
    
    def load_wartrad_profiles(self) -> Dict:
        """Load WARTRAD-X warfare profiles (if available)."""
        # WARTRAD profiles would be in wartrad directory
        wartrad_dir = self.data_dir.parent / "wartrad"
        profile_file = wartrad_dir / "profiles_cache.json"
        
        if not profile_file.exists():
            return {}
        
        with open(profile_file, 'r', encoding='utf-8') as f:
            self.wartrad_data = json.load(f)
        
        return self.wartrad_data
    
    def load_gecsp_data(self) -> Dict:
        """Load GECSP pressure point data."""
        gecsp_file = self.data_dir / "gecsp_registry.json"
        if not gecsp_file.exists():
            return {}
        
        with open(gecsp_file, 'r', encoding='utf-8') as f:
            self.gecsp_data = json.load(f)
        
        return self.gecsp_data
    
    # ========================================================================
    # COMPONENT 1: NARRATIVE INVINCIBILITY (NI)
    # ========================================================================
    
    def calculate_narrative_invincibility(self, country_data: Dict) -> float:
        """
        Calculate Narrative Invincibility score (0-100).
        
        Factors:
        - National myth of superiority (30%)
        - Media narrative control (25%)
        - Historical victory framing (25%)
        - Public morale resilience (20%)
        
        Scoring tiers:
        0-30   → Fractured identity
        30-60  → Cautious confidence
        60-85  → Strong national myth
        85-100 → Near-untouchable belief system
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            NI score (0-100)
        """
        score = 0.0
        
        # National myth strength (30 points max)
        founding_narrative = country_data.get("founding_narrative", "")
        victory_tradition = country_data.get("victory_tradition", [])
        
        if "divine" in founding_narrative.lower() or "chosen" in founding_narrative.lower():
            score += 25.0  # Divine mission narrative
        elif "never defeated" in founding_narrative.lower():
            score += 20.0  # Invincibility narrative
        elif founding_narrative:
            score += 15.0  # Some national myth
        
        if len(victory_tradition) > 5:
            score += 5.0  # Rich military tradition
        
        # Media control (25 points max)
        media_freedom = country_data.get("media_freedom_score", 50.0)  # 0-100 (inverted)
        media_control = 100.0 - media_freedom
        score += media_control * 0.25
        
        # Historical victory framing (25 points max)
        major_victories = country_data.get("major_victories", [])
        mythologized_events = country_data.get("mythologized_narratives", [])
        
        score += min(15.0, len(major_victories) * 3.0)
        score += min(10.0, len(mythologized_events) * 5.0)
        
        # Public morale resilience (20 points max)
        unity_score = country_data.get("national_unity", 50.0)  # 0-100
        score += unity_score * 0.20
        
        return min(100.0, score)
    
    # ========================================================================
    # COMPONENT 2: ALLY SHIELD (AS)
    # ========================================================================
    
    def calculate_ally_shield(self, country_data: Dict) -> float:
        """
        Calculate Ally Shield Strength score (0-100).
        
        Factors:
        - Formal military alliances (NATO = huge boost)
        - Defense treaties
        - Nuclear umbrella access
        - Alliance reliability
        
        Scoring tiers:
        0   → Isolated
        50  → Loose alliances
        80+ → Strong defense bloc
        100 → Global alliance backbone
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            AS score (0-100)
        """
        score = 0.0
        
        # Formal alliances (40 points max)
        alliances = country_data.get("alliances", [])
        
        if "NATO" in alliances or "nato" in str(alliances).lower():
            score += 40.0  # NATO membership = max alliance protection
        elif "AUKUS" in alliances or "Five Eyes" in alliances:
            score += 35.0  # Elite intelligence/defense alliance
        elif "EU" in alliances:
            score += 25.0  # EU mutual defense clause
        elif alliances:
            score += 15.0  # Some alliances
        
        # Defense treaties (20 points max)
        defense_treaties = country_data.get("defense_treaties", [])
        score += min(20.0, len(defense_treaties) * 5.0)
        
        # Nuclear umbrella (20 points)
        nuclear_umbrella = country_data.get("nuclear_umbrella", False)
        has_nukes = country_data.get("nuclear_weapons", False)
        
        if nuclear_umbrella or has_nukes:
            score += 20.0
        
        # Alliance reliability (20 points max)
        core_allies = country_data.get("core_allies", [])
        if len(core_allies) >= 5:
            score += 20.0
        elif len(core_allies) >= 3:
            score += 15.0
        elif len(core_allies) >= 1:
            score += 10.0
        
        return min(100.0, score)
    
    # ========================================================================
    # COMPONENT 3: PROXY NETWORK (PR)
    # ========================================================================
    
    def calculate_proxy_network(self, country_data: Dict) -> float:
        """
        Calculate Proxy Network Reach score (0-100).
        
        Factors:
        - Militia groups controlled
        - Foreign influence operations
        - Intelligence reach
        - Ability to destabilize others indirectly
        
        Scoring tiers:
        0   → None
        50  → Regional proxies
        80+ → Global proxy capability
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            PR score (0-100)
        """
        score = 0.0
        
        # Militia groups (30 points max)
        proxy_groups = country_data.get("proxy_groups", [])
        score += min(30.0, len(proxy_groups) * 10.0)
        
        # Foreign influence operations (25 points max)
        influence_ops = country_data.get("foreign_influence_operations", 0)
        score += min(25.0, influence_ops * 5.0)
        
        # Intelligence reach (25 points max)
        intelligence_agencies = country_data.get("intelligence_agencies", [])
        intelligence_budget = country_data.get("intelligence_budget_billions", 0.0)
        
        if intelligence_budget > 50:
            score += 20.0  # Massive intelligence apparatus (USA, China)
        elif intelligence_budget > 20:
            score += 15.0
        elif intelligence_budget > 5:
            score += 10.0
        
        # Handle intelligence_agencies as either int (count) or list (actual agencies)
        agency_count = intelligence_agencies if isinstance(intelligence_agencies, int) else len(intelligence_agencies)
        if agency_count >= 5:
            score += 5.0  # Multiple agencies
        
        # Destabilization capability (20 points max)
        cyber_capabilities = country_data.get("cyber_warfare_capability", 0.0)  # 0-100
        score += cyber_capabilities * 0.20
        
        return min(100.0, score)
    
    # ========================================================================
    # COMPONENT 4: RESOURCE CONTROL (RC)
    # ========================================================================
    
    def calculate_resource_control(self, country_data: Dict) -> float:
        """
        Calculate Resource Control score (0-100).
        
        Factors:
        - Energy independence
        - Food security
        - Rare materials access
        - War economy sustainment capacity
        
        Scoring tiers:
        0   → Fully dependent
        50  → Partial independence
        80+ → Self-sustaining war economy
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            RC score (0-100)
        """
        score = 0.0
        
        # Energy independence (30 points max)
        oil_production = country_data.get("oil_production_barrels_day", 0)
        gas_reserves = country_data.get("natural_gas_reserves", 0)
        
        if oil_production > 10_000_000:
            score += 20.0  # Massive energy producer
        elif oil_production > 5_000_000:
            score += 15.0
        elif oil_production > 1_000_000:
            score += 10.0
        elif oil_production > 0:
            score += 5.0
        
        if gas_reserves > 0 or country_data.get("energy_independent", False):
            score += 10.0
        
        # Food security (25 points max)
        arable_land = country_data.get("arable_land_percent", 0.0)
        food_self_sufficiency = country_data.get("food_self_sufficiency", 50.0)  # 0-100
        
        score += min(15.0, arable_land * 0.5)  # Land fertility
        score += food_self_sufficiency * 0.10
        
        # Strategic materials (25 points max)
        resources = country_data.get("strategic_resources", [])
        critical_resources = ["rare earth", "lithium", "uranium", "titanium", "cobalt"]
        
        critical_count = len([r for r in resources if any(cr in r.lower() for cr in critical_resources)])
        score += min(25.0, critical_count * 8.0)
        
        # War economy capacity (20 points max)
        industrial_capacity = country_data.get("industrial_capacity_score", 50.0)  # 0-100
        score += industrial_capacity * 0.20
        
        return min(100.0, score)
    
    # ========================================================================
    # COMPONENT 5: MILITARY LOGISTICS (ML)
    # ========================================================================
    
    def calculate_military_logistics(self, country_data: Dict) -> float:
        """
        Calculate Military Logistics score (0-100).
        
        Factors:
        - Supply chain efficiency
        - Deployment speed
        - Maintenance + sustainment capability
        - Technology integration
        
        Reality check: If logistics fail, caps entire rating.
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            ML score (0-100)
        """
        score = 0.0
        
        # Supply chain efficiency (30 points max)
        infrastructure_quality = country_data.get("infrastructure_quality", 50.0)  # 0-100
        score += infrastructure_quality * 0.30
        
        # Deployment speed (25 points max)
        military_bases_count = country_data.get("military_bases_abroad", 0)
        airlift_capacity = country_data.get("airlift_capability", 0.0)  # 0-100
        
        score += min(15.0, military_bases_count * 0.3)
        score += airlift_capacity * 0.10
        
        # Maintenance capability (25 points max)
        defense_budget = country_data.get("defense_budget_billions", 0.0)
        
        if defense_budget > 500:
            score += 25.0  # USA-level sustainment
        elif defense_budget > 200:
            score += 20.0
        elif defense_budget > 50:
            score += 15.0
        elif defense_budget > 10:
            score += 10.0
        else:
            score += 5.0
        
        # Technology integration (20 points max)
        tech_level = country_data.get("military_tech_level", 50.0)  # 0-100
        score += tech_level * 0.20
        
        # Reality check: Poor logistics caps everything
        if score < 30.0:
            # Low logistics is a critical vulnerability
            pass  # Will be handled by overconfidence modifier
        
        return min(100.0, score)
    
    # ========================================================================
    # COMPONENT 6: ECONOMIC INSULATION (EI)
    # ========================================================================
    
    def calculate_economic_insulation(self, country_data: Dict) -> float:
        """
        Calculate Economic Insulation score (0-100).
        
        Factors:
        - Sanction resistance
        - Currency dominance
        - Trade network redundancy
        - Economic self-sufficiency
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            EI score (0-100)
        """
        score = 0.0
        
        # Sanction resistance (30 points max)
        sanction_resilience = country_data.get("sanction_resilience", 50.0)  # 0-100
        score += sanction_resilience * 0.30
        
        # Currency dominance (30 points max)
        reserve_currency = country_data.get("reserve_currency", False)
        currency_stability = country_data.get("currency_stability", 50.0)  # 0-100
        
        if reserve_currency:
            score += 25.0  # USD, EUR, etc
        else:
            score += currency_stability * 0.10
        
        # Trade network redundancy (20 points max)
        trade_partners_count = country_data.get("trade_partners", [])
        if len(trade_partners_count) > 50:
            score += 20.0  # Highly diversified
        elif len(trade_partners_count) > 30:
            score += 15.0
        elif len(trade_partners_count) > 10:
            score += 10.0
        else:
            score += 5.0
        
        # Economic self-sufficiency (20 points max)
        gdp_size = country_data.get("gdp_billions_usd", 0.0)
        
        if gdp_size > 10_000:
            score += 20.0  # Economic superpower
        elif gdp_size > 5_000:
            score += 15.0
        elif gdp_size > 2_000:
            score += 10.0
        elif gdp_size > 500:
            score += 5.0
        
        return min(100.0, score)
    
    # ========================================================================
    # COMPONENT 7: GEOGRAPHIC INSULATION (GI)
    # ========================================================================
    
    def calculate_geographic_insulation(self, country_data: Dict) -> float:
        """
        Calculate Geographic Insulation score (0-100).
        
        Factors:
        - Natural protection (mountains, water, deserts)
        - Distance from enemies
        - Border exposure
        - Strategic depth
        
        Args:
            country_data: Nation data from UNPS
        
        Returns:
            GI score (0-100)
        """
        score = 0.0
        
        # Natural protection (30 points max)
        terrain = country_data.get("terrain_types", [])
        protective_terrain = {
            "mountainous": 15,
            "island": 20,
            "arctic": 10,
            "desert": 10,
            "jungle": 10
        }
        
        for t_type, points in protective_terrain.items():
            if any(t_type in t.lower() for t in terrain):
                score += points
        
        score = min(30.0, score)  # Cap terrain contribution
        
        # Distance from enemies (25 points max)
        enemy_borders = country_data.get("hostile_borders", 0)
        total_borders = len(country_data.get("borders", []))
        
        if enemy_borders == 0:
            score += 25.0  # No hostile neighbors
        elif total_borders > 0:
            hostility_ratio = enemy_borders / total_borders
            score += 25.0 * (1.0 - hostility_ratio)
        
        # Border exposure (25 points max, inverted)
        border_vulnerability = country_data.get("border_vulnerability_score", 50.0)  # 0-100
        score += (100.0 - border_vulnerability) * 0.25
        
        # Strategic depth (20 points max)
        land_area = country_data.get("land_area_km2", 0)
        
        if land_area > 5_000_000:
            score += 20.0  # Massive strategic depth
        elif land_area > 1_000_000:
            score += 15.0
        elif land_area > 500_000:
            score += 10.0
        elif land_area > 100_000:
            score += 5.0
        
        return min(100.0, score)
    
    # ========================================================================
    # MODIFIER APPLICATION
    # ========================================================================
    
    def calculate_modifiers(self, country_data: Dict, components: WCRComponents) -> WCRModifiers:
        """
        Calculate failsafe modifiers.
        
        Args:
            country_data: Nation data from UNPS
            components: WCR component scores
        
        Returns:
            WCRModifiers object
        """
        modifiers = WCRModifiers()
        
        # 1. Overconfidence penalty
        ni_ml_gap = components.ni - components.ml
        if ni_ml_gap >= 30.0:
            # Narrative far exceeds logistics = overconfidence
            modifiers.overconfidence_penalty = min(20.0, 10.0 + (ni_ml_gap - 30.0) * 0.5)
            modifiers.overconfidence_reason = f"NI ({components.ni:.0f}) > ML ({components.ml:.0f}) by {ni_ml_gap:.0f}"
        
        # 2. Isolation penalty
        if components.as_score < 30.0:
            modifiers.isolation_penalty = True
            modifiers.isolation_reason = f"Ally Shield too low ({components.as_score:.0f} < 30)"
        
        # 3. Multi-front risk
        hostile_borders = country_data.get("hostile_borders", 0)
        total_borders = len(country_data.get("borders", []))
        
        if hostile_borders >= 3:
            modifiers.multifront_risk_penalty = min(15.0, hostile_borders * 3.0)
            modifiers.multifront_reason = f"Surrounded by {hostile_borders} hostile neighbors"
        elif hostile_borders >= 2:
            modifiers.multifront_risk_penalty = 5.0
            modifiers.multifront_reason = f"{hostile_borders} hostile borders"
        
        return modifiers
    
    # ========================================================================
    # MAIN WCR CALCULATION
    # ========================================================================
    
    def calculate_wcr(self, country_name: str) -> Optional[WCRRating]:
        """
        Calculate complete WCR rating for a nation.
        
        Args:
            country_name: Nation name (matches UNPS registry key)
        
        Returns:
            WCRRating or None if data insufficient
        """
        # Load data if not already loaded
        if not self.unps_data:
            self.load_unps_data()
        
        # Get country data
        country_key = country_name.lower()
        if country_key not in self.unps_data:
            return None
        
        country_data = self.unps_data[country_key]
        
        # Calculate all 7 components
        components = WCRComponents(
            ni=self.calculate_narrative_invincibility(country_data),
            as_score=self.calculate_ally_shield(country_data),
            pr=self.calculate_proxy_network(country_data),
            rc=self.calculate_resource_control(country_data),
            ml=self.calculate_military_logistics(country_data),
            ei=self.calculate_economic_insulation(country_data),
            gi=self.calculate_geographic_insulation(country_data)
        )
        
        # Calculate modifiers
        modifiers = self.calculate_modifiers(country_data, components)
        
        # Build rating
        rating = WCRRating(
            country_name=country_name,
            iso_code=country_data.get("iso_code", "XXX"),
            components=components,
            modifiers=modifiers,
            confidence_level=self._calculate_data_confidence(country_data)
        )
        
        # Store
        self.wcr_ratings[country_key] = rating
        
        return rating
    
    def _calculate_data_confidence(self, country_data: Dict) -> float:
        """Calculate data quality confidence score."""
        required_fields = [
            "founding_narrative", "alliances", "defense_budget_billions",
            "gdp_billions_usd", "land_area_km2", "borders"
        ]
        
        present = sum(1 for f in required_fields if f in country_data and country_data[f])
        return (present / len(required_fields)) * 100.0
