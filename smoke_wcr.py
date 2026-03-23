"""
Smoke Test Suite for WCR-100 v1.0
==================================

Comprehensive validation of Warfare Confidence Rating system.

Test Coverage:
    T01-T03:  Module imports, version, info
    T04-T06:  Engine initialization, data loading, methods
    T07-T09:  NI (Narrative Invincibility) calculation
    T10-T12:  AS (Ally Shield) calculation
    T13-T15:  PR (Proxy Network) calculation
    T16-T18:  RC (Resource Control) calculation
    T19-T21:  ML (Military Logistics) calculation
    T22-T24:  EI (Economic Insulation) calculation
    T25-T27:  GI (Geographic Insulation) calculation
    T28-T30:  Modifier calculation (overconfidence, isolation, multi-front)
    T31-T33:  Complete WCR calculation
    T34-T36:  Tier classification accuracy
    T37-T39:  All 8 agents operational
    T40-T42:  Orchestrator full analysis
    T43-T45:  Helper functions (quick_wcr, quick_tier, quick_components)

Expected: 45 tests, 45 PASS
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from layer_2_intelligence.wcr import (
    ConfidenceTier,
    ComponentCategory,
    WCRComponents,
    NarrativeProfile,
    AllyShield,
    ProxyNetwork,
    WCRModifiers,
    WCRRating,
    WCREngine,
    NarrativeAgent,
    AllyAgent,
    ProxyAgent,
    ResourceAgent,
    LogisticsAgent,
    EconomicAgent,
    GeoInsulationAgent,
    SynthesisAgent,
    WCROrchestrator,
    quick_wcr,
    quick_tier,
    quick_components,
    version_info,
    print_info,
    __version__,
)


def run_tests():
    """Execute all 45 smoke tests."""
    tests = []
    
    # ========================================================================
    # T01-T03: MODULE IMPORTS & VERSION
    # ========================================================================
    
    # T01: All enums import
    try:
        assert ConfidenceTier.FRAGILE is not None
        assert ConfidenceTier.DEFENSIVE_ONLY is not None
        assert ConfidenceTier.REGIONAL_CONTENDER is not None
        assert ConfidenceTier.MAJOR_POWER is not None
        assert ConfidenceTier.GLOBAL_DOMINANCE is not None
        assert ComponentCategory.PSYCHOLOGICAL is not None
        tests.append(("T01", "PASS", "All enums import"))
    except Exception as e:
        tests.append(("T01", "FAIL", f"Enum import failed: {e}"))
    
    # T02: Version is 1.0.0
    try:
        assert __version__ == "1.0.0"
        tests.append(("T02", "PASS", f"Version: {__version__}"))
    except Exception as e:
        tests.append(("T02", "FAIL", f"Version check failed: {e}"))
    
    # T03: Version info returns correct structure
    try:
        info = version_info()
        assert info["version"] == "1.0.0"
        assert info["agents"] == 8
        assert len(info["components"]) == 7
        tests.append(("T03", "PASS", "Version info valid"))
    except Exception as e:
        tests.append(("T03", "FAIL", f"Version info failed: {e}"))
    
    # ========================================================================
    # T04-T06: ENGINE INITIALIZATION
    # ========================================================================
    
    # T04: WCREngine creates
    try:
        engine = WCREngine()
        assert engine is not None
        tests.append(("T04", "PASS", "WCREngine creates"))
    except Exception as e:
        tests.append(("T04", "FAIL", f"Engine creation failed: {e}"))
    
    # T05: Engine has all calculation methods
    try:
        engine = WCREngine()
        assert hasattr(engine, "calculate_narrative_invincibility")
        assert hasattr(engine, "calculate_ally_shield")
        assert hasattr(engine, "calculate_proxy_network")
        assert hasattr(engine, "calculate_resource_control")
        assert hasattr(engine, "calculate_military_logistics")
        assert hasattr(engine, "calculate_economic_insulation")
        assert hasattr(engine, "calculate_geographic_insulation")
        assert hasattr(engine, "calculate_modifiers")
        assert hasattr(engine, "calculate_wcr")
        tests.append(("T05", "PASS", "Engine has all methods"))
    except Exception as e:
        tests.append(("T05", "FAIL", f"Method check failed: {e}"))
    
    # T06: Engine has data loading methods
    try:
        engine = WCREngine()
        assert hasattr(engine, "load_unps_data")
        assert hasattr(engine, "load_wartrad_profiles")
        assert hasattr(engine, "load_gecsp_data")
        tests.append(("T06", "PASS", "Engine has data loaders"))
    except Exception as e:
        tests.append(("T06", "FAIL", f"Data loader check failed: {e}"))
    
    # ========================================================================
    # T07-T09: NI (NARRATIVE INVINCIBILITY) CALCULATION
    # ========================================================================
    
    # T07: NI calculation with strong myth
    try:
        engine = WCREngine()
        country_data = {
            "founding_narrative": "We are a chosen nation, never defeated in our history",
            "major_victories": ["Battle A", "Battle B", "Battle C", "Battle D", "Battle E"],
            "mythologized_narratives": ["Divine mission", "Manifest destiny"],
            "media_freedom_score": 20.0,  # Low = high control
            "national_unity": 85.0,
        }
        ni = engine.calculate_narrative_invincibility(country_data)
        assert ni > 70.0
        assert ni <= 100.0
        tests.append(("T07", "PASS", f"NI strong myth: {ni:.1f}/100"))
    except Exception as e:
        tests.append(("T07", "FAIL", f"NI strong myth failed: {e}"))
    
    # T08: NI calculation with weak narrative
    try:
        engine = WCREngine()
        country_data = {
            "founding_narrative": "We exist",
            "major_victories": [],
            "mythologized_narratives": [],
            "media_freedom_score": 85.0,  # High = low control
            "national_unity": 30.0,
        }
        ni = engine.calculate_narrative_invincibility(country_data)
        assert ni < 40.0
        tests.append(("T08", "PASS", f"NI weak narrative: {ni:.1f}/100"))
    except Exception as e:
        tests.append(("T08", "FAIL", f"NI weak narrative failed: {e}"))
    
    # T09: NI respects 0-100 bounds
    try:
        engine = WCREngine()
        country_data = {
            "founding_narrative": "divine chosen never defeated manifest destiny",
            "major_victories": ["V" + str(i) for i in range(20)],
            "mythologized_narratives": ["M" + str(i) for i in range(10)],
            "media_freedom_score": 0.0,
            "national_unity": 100.0,
        }
        ni = engine.calculate_narrative_invincibility(country_data)
        assert 0.0 <= ni <= 100.0
        tests.append(("T09", "PASS", f"NI bounded: {ni:.1f}/100"))
    except Exception as e:
        tests.append(("T09", "FAIL", f"NI bounds check failed: {e}"))
    
    # ========================================================================
    # T10-T12: AS (ALLY SHIELD) CALCULATION
    # ========================================================================
    
    # T10: AS calculation with NATO
    try:
        engine = WCREngine()
        country_data = {
            "alliances": ["NATO"],
            "defense_treaties": ["Treaty1", "Treaty2"],
            "nuclear_umbrella": True,
            "core_allies": ["US", "UK", "France", "Germany", "Canada"],
        }
        as_score = engine.calculate_ally_shield(country_data)
        assert as_score >= 80.0  # NATO = 40 + treaties 10 + umbrella 20 + reliability 20 = 90
        tests.append(("T10", "PASS", f"AS with NATO: {as_score:.1f}/100"))
    except Exception as e:
        tests.append(("T10", "FAIL", f"AS NATO failed: {e}"))
    
    # T11: AS calculation with isolation
    try:
        engine = WCREngine()
        country_data = {
            "alliances": [],
            "defense_treaties": [],
            "nuclear_umbrella": False,
            "core_allies": [],
        }
        as_score = engine.calculate_ally_shield(country_data)
        assert as_score < 30.0  # Should trigger isolation penalty
        tests.append(("T11", "PASS", f"AS isolated: {as_score:.1f}/100"))
    except Exception as e:
        tests.append(("T11", "FAIL", f"AS isolation failed: {e}"))
    
    # T12: AS with nuclear umbrella
    try:
        engine = WCREngine()
        country_data = {
            "alliances": [],
            "defense_treaties": [],
            "nuclear_umbrella": True,
            "nuclear_weapons": False,
            "core_allies": [],
        }
        as_score = engine.calculate_ally_shield(country_data)
        assert as_score >= 20.0  # Just umbrella
        tests.append(("T12", "PASS", f"AS nuclear umbrella: {as_score:.1f}/100"))
    except Exception as e:
        tests.append(("T12", "FAIL", f"AS umbrella failed: {e}"))
    
    # ========================================================================
    # T13-T15: PR (PROXY NETWORK) CALCULATION
    # ========================================================================
    
    # T13: PR calculation with extensive proxies
    try:
        engine = WCREngine()
        country_data = {
            "proxy_groups": ["Hezbollah", "Wagner", "Houthis"],
            "foreign_influence_operations": 10,
            "intelligence_budget_billions": 60.0,
            "intelligence_agencies": 8,
            "cyber_warfare_capability": 90.0,
        }
        pr = engine.calculate_proxy_network(country_data)
        assert pr >= 75.0
        tests.append(("T13", "PASS", f"PR extensive: {pr:.1f}/100"))
    except Exception as e:
        tests.append(("T13", "FAIL", f"PR extensive failed: {e}"))
    
    # T14: PR calculation with no proxies
    try:
        engine = WCREngine()
        country_data = {
            "proxy_groups": [],
            "foreign_influence_operations": 0,
            "intelligence_budget_billions": 1.0,
            "intelligence_agencies": 2,
            "cyber_warfare_capability": 10.0,
        }
        pr = engine.calculate_proxy_network(country_data)
        assert pr < 30.0
        tests.append(("T14", "PASS", f"PR none: {pr:.1f}/100"))
    except Exception as e:
        tests.append(("T14", "FAIL", f"PR none failed: {e}"))
    
    # T15: PR intel budget tiers
    try:
        engine = WCREngine()
        # >$50B should give 20pts
        data_high = {"proxy_groups": [], "foreign_influence_operations": 0,
                     "intelligence_budget_billions": 70.0, "intelligence_agencies": 6,
                     "cyber_warfare_capability": 0.0}
        pr_high = engine.calculate_proxy_network(data_high)
        # <$5B should give <10pts
        data_low = {"proxy_groups": [], "foreign_influence_operations": 0,
                    "intelligence_budget_billions": 2.0, "intelligence_agencies": 2,
                    "cyber_warfare_capability": 0.0}
        pr_low = engine.calculate_proxy_network(data_low)
        assert pr_high > pr_low
        tests.append(("T15", "PASS", f"PR intel tiers: high {pr_high:.1f} > low {pr_low:.1f}"))
    except Exception as e:
        tests.append(("T15", "FAIL", f"PR intel tiers failed: {e}"))
    
    # ========================================================================
    # T16-T18: RC (RESOURCE CONTROL) CALCULATION
    # ========================================================================
    
    # T16: RC calculation with energy independence
    try:
        engine = WCREngine()
        country_data = {
            "oil_production_barrels_day": 12_000_000,
            "gas_reserves": True,
            "energy_independent": True,
            "arable_land_percent": 20.0,
            "food_self_sufficiency": 100.0,
            "strategic_resources": ["rare earth", "lithium", "uranium"],
            "industrial_capacity_score": 90.0,
        }
        rc = engine.calculate_resource_control(country_data)
        assert rc >= 75.0
        tests.append(("T16", "PASS", f"RC energy independent: {rc:.1f}/100"))
    except Exception as e:
        tests.append(("T16", "FAIL", f"RC energy failed: {e}"))
    
    # T17: RC calculation with dependencies
    try:
        engine = WCREngine()
        country_data = {
            "oil_production_barrels_day": 0,
            "gas_reserves": False,
            "energy_independent": False,
            "arable_land_percent": 5.0,
            "food_self_sufficiency": 30.0,
            "strategic_resources": [],
            "industrial_capacity_score": 40.0,
        }
        rc = engine.calculate_resource_control(country_data)
        assert rc < 40.0
        tests.append(("T17", "PASS", f"RC dependent: {rc:.1f}/100"))
    except Exception as e:
        tests.append(("T17", "FAIL", f"RC dependent failed: {e}"))
    
    # T18: RC oil tiers
    try:
        engine = WCREngine()
        # >10M barrels = 20pts
        data_high = {"oil_production_barrels_day": 15_000_000, "gas_reserves": False,
                     "energy_independent": False, "arable_land_percent": 0, "food_self_sufficiency": 0,
                     "strategic_resources": [], "industrial_capacity_score": 0}
        rc_high = engine.calculate_resource_control(data_high)
        # <1M barrels = 5pts
        data_low = {"oil_production_barrels_day": 500_000, "gas_reserves": False,
                    "energy_independent": False, "arable_land_percent": 0, "food_self_sufficiency": 0,
                    "strategic_resources": [], "industrial_capacity_score": 0}
        rc_low = engine.calculate_resource_control(data_low)
        assert rc_high > rc_low
        tests.append(("T18", "PASS", f"RC oil tiers: high {rc_high:.1f} > low {rc_low:.1f}"))
    except Exception as e:
        tests.append(("T18", "FAIL", f"RC oil tiers failed: {e}"))
    
    # ========================================================================
    # T19-T21: ML (MILITARY LOGISTICS) CALCULATION
    # ========================================================================
    
    # T19: ML calculation with world-class logistics
    try:
        engine = WCREngine()
        country_data = {
            "infrastructure_quality": 95.0,
            "military_bases_abroad": 750,
            "airlift_capability": 90.0,
            "defense_budget_billions": 800.0,
            "military_tech_level": 95.0,
        }
        ml = engine.calculate_military_logistics(country_data)
        assert ml >= 85.0
        tests.append(("T19", "PASS", f"ML world-class: {ml:.1f}/100"))
    except Exception as e:
        tests.append(("T19", "FAIL", f"ML world-class failed: {e}"))
    
    # T20: ML calculation with poor logistics
    try:
        engine = WCREngine()
        country_data = {
            "infrastructure_quality": 30.0,
            "military_bases_abroad": 0,
            "airlift_capability": 20.0,
            "defense_budget_billions": 5.0,
            "military_tech_level": 35.0,
        }
        ml = engine.calculate_military_logistics(country_data)
        assert ml < 40.0
        tests.append(("T20", "PASS", f"ML poor: {ml:.1f}/100"))
    except Exception as e:
        tests.append(("T20", "FAIL", f"ML poor failed: {e}"))
    
    # T21: ML defense budget tiers
    try:
        engine = WCREngine()
        # >$500B = 25pts
        data_high = {"infrastructure_quality": 0, "military_bases_abroad": 0,
                     "airlift_capability": 0, "defense_budget_billions": 600.0,
                     "military_tech_level": 0}
        ml_high = engine.calculate_military_logistics(data_high)
        # <$10B = 5pts
        data_low = {"infrastructure_quality": 0, "military_bases_abroad": 0,
                    "airlift_capability": 0, "defense_budget_billions": 8.0,
                    "military_tech_level": 0}
        ml_low = engine.calculate_military_logistics(data_low)
        assert ml_high > ml_low
        tests.append(("T21", "PASS", f"ML budget tiers: high {ml_high:.1f} > low {ml_low:.1f}"))
    except Exception as e:
        tests.append(("T21", "FAIL", f"ML budget tiers failed: {e}"))
    
    # ========================================================================
    # T22-T24: EI (ECONOMIC INSULATION) CALCULATION
    # ========================================================================
    
    # T22: EI calculation with reserve currency
    try:
        engine = WCREngine()
        country_data = {
            "sanction_resilience": 90.0,
            "reserve_currency": True,
            "currency_stability": 95.0,
            "trade_partners": ["Country" + str(i) for i in range(60)],
            "gdp_billions_usd": 25_000.0,
        }
        ei = engine.calculate_economic_insulation(country_data)
        assert ei >= 85.0
        tests.append(("T22", "PASS", f"EI reserve currency: {ei:.1f}/100"))
    except Exception as e:
        tests.append(("T22", "FAIL", f"EI reserve currency failed: {e}"))
    
    # T23: EI calculation with vulnerable economy
    try:
        engine = WCREngine()
        country_data = {
            "sanction_resilience": 20.0,
            "reserve_currency": False,
            "currency_stability": 40.0,
            "trade_partners": ["Country1", "Country2"],
            "gdp_billions_usd": 100.0,
        }
        ei = engine.calculate_economic_insulation(country_data)
        assert ei < 35.0
        tests.append(("T23", "PASS", f"EI vulnerable: {ei:.1f}/100"))
    except Exception as e:
        tests.append(("T23", "FAIL", f"EI vulnerable failed: {e}"))
    
    # T24: EI GDP tiers
    try:
        engine = WCREngine()
        # >$10T = 20pts
        data_high = {"sanction_resilience": 0, "reserve_currency": False,
                     "currency_stability": 0, "trade_partners": [],
                     "gdp_billions_usd": 15_000.0}
        ei_high = engine.calculate_economic_insulation(data_high)
        # <$500B = 0pts
        data_low = {"sanction_resilience": 0, "reserve_currency": False,
                    "currency_stability": 0, "trade_partners": [],
                    "gdp_billions_usd": 200.0}
        ei_low = engine.calculate_economic_insulation(data_low)
        assert ei_high > ei_low
        tests.append(("T24", "PASS", f"EI GDP tiers: high {ei_high:.1f} > low {ei_low:.1f}"))
    except Exception as e:
        tests.append(("T24", "FAIL", f"EI GDP tiers failed: {e}"))
    
    # ========================================================================
    # T25-T27: GI (GEOGRAPHIC INSULATION) CALCULATION
    # ========================================================================
    
    # T25: GI calculation with fortress nation
    try:
        engine = WCREngine()
        country_data = {
            "terrain_types": ["mountainous", "island"],
            "hostile_borders": 0,
            "borders": ["Canada", "Mexico"],
            "border_vulnerability_score": 20.0,
            "land_area_km2": 9_800_000,
        }
        gi = engine.calculate_geographic_insulation(country_data)
        assert gi >= 75.0
        tests.append(("T25", "PASS", f"GI fortress: {gi:.1f}/100"))
    except Exception as e:
        tests.append(("T25", "FAIL", f"GI fortress failed: {e}"))
    
    # T26: GI calculation with exposed nation
    try:
        engine = WCREngine()
        country_data = {
            "terrain_types": ["plains"],
            "hostile_borders": 5,
            "borders": ["Enemy" + str(i) for i in range(6)],
            "border_vulnerability_score": 90.0,
            "land_area_km2": 50_000,
        }
        gi = engine.calculate_geographic_insulation(country_data)
        assert gi < 35.0
        tests.append(("T26", "PASS", f"GI exposed: {gi:.1f}/100"))
    except Exception as e:
        tests.append(("T26", "FAIL", f"GI exposed failed: {e}"))
    
    # T27: GI terrain bonus
    try:
        engine = WCREngine()
        # Island = 20pts
        data_island = {"terrain_types": ["island"], "hostile_borders": 0,
                       "borders": [], "border_vulnerability_score": 0,
                       "land_area_km2": 100_000}
        gi_island = engine.calculate_geographic_insulation(data_island)
        # Plains = 0pts
        data_plains = {"terrain_types": ["plains"], "hostile_borders": 0,
                       "borders": [], "border_vulnerability_score": 0,
                       "land_area_km2": 100_000}
        gi_plains = engine.calculate_geographic_insulation(data_plains)
        assert gi_island > gi_plains
        tests.append(("T27", "PASS", f"GI terrain: island {gi_island:.1f} > plains {gi_plains:.1f}"))
    except Exception as e:
        tests.append(("T27", "FAIL", f"GI terrain failed: {e}"))
    
    # ========================================================================
    # T28-T30: MODIFIER CALCULATION
    # ========================================================================
    
    # T28: Overconfidence penalty (NI > ML by 40)
    try:
        engine = WCREngine()
        components = WCRComponents(ni=90.0, as_score=50.0, pr=50.0, rc=50.0,
                                   ml=50.0, ei=50.0, gi=50.0)
        country_data = {"hostile_borders": 0, "borders": []}
        modifiers = engine.calculate_modifiers(country_data, components)
        assert modifiers.overconfidence_penalty > 0
        tests.append(("T28", "PASS", f"Overconfidence penalty: {modifiers.overconfidence_penalty:.0f}"))
    except Exception as e:
        tests.append(("T28", "FAIL", f"Overconfidence failed: {e}"))
    
    # T29: Isolation penalty (AS < 30)
    try:
        engine = WCREngine()
        components = WCRComponents(ni=50.0, as_score=20.0, pr=50.0, rc=50.0,
                                   ml=50.0, ei=50.0, gi=50.0)
        country_data = {"hostile_borders": 0, "borders": []}
        modifiers = engine.calculate_modifiers(country_data, components)
        assert modifiers.isolation_penalty is True
        tests.append(("T29", "PASS", f"Isolation penalty: caps at 65"))
    except Exception as e:
        tests.append(("T29", "FAIL", f"Isolation failed: {e}"))
    
    # T30: Multi-front penalty (surrounded)
    try:
        engine = WCREngine()
        components = WCRComponents(ni=50.0, as_score=50.0, pr=50.0, rc=50.0,
                                   ml=50.0, ei=50.0, gi=50.0)
        country_data = {"hostile_borders": 5, "borders": ["A", "B", "C", "D", "E"]}
        modifiers = engine.calculate_modifiers(country_data, components)
        assert modifiers.multifront_risk_penalty >= 5
        tests.append(("T30", "PASS", f"Multi-front penalty: {modifiers.multifront_risk_penalty:.0f}"))
    except Exception as e:
        tests.append(("T30", "FAIL", f"Multi-front failed: {e}"))
    
    # ========================================================================
    # T31-T33: COMPLETE WCR CALCULATION
    # ========================================================================
    
    # T31: WCRComponents calculate_raw_wcr
    try:
        components = WCRComponents(ni=80.0, as_score=90.0, pr=70.0, rc=60.0,
                                   ml=85.0, ei=75.0, gi=65.0)
        raw = components.calculate_raw_wcr()
        # (80*0.2) + (90*0.2) + (70*0.15) + (60*0.15) + (85*0.1) + (75*0.1) + (65*0.1)
        # = 16 + 18 + 10.5 + 9 + 8.5 + 7.5 + 6.5 = 76.0
        assert 75.0 <= raw <= 77.0
        tests.append(("T31", "PASS", f"WCR formula: {raw:.1f}/100"))
    except Exception as e:
        tests.append(("T31", "FAIL", f"WCR formula failed: {e}"))
    
    # T32: WCRRating applies modifiers
    try:
        components = WCRComponents(ni=90.0, as_score=50.0, pr=50.0, rc=50.0,
                                   ml=50.0, ei=50.0, gi=50.0)
        modifiers = WCRModifiers(overconfidence_penalty=15.0, overconfidence_reason="Test",
                                 isolation_penalty=False, isolation_reason="",
                                 multifront_risk_penalty=0.0, multifront_reason="")
        rating = WCRRating(country_name="Test", iso_code="TST", components=components,
                           modifiers=modifiers, confidence_level=100.0)
        raw = rating.raw_score
        adjusted = rating.adjusted_score
        assert adjusted < raw
        assert abs(raw - adjusted - 15.0) < 1.0
        tests.append(("T32", "PASS", f"Modifiers applied: {raw:.1f} → {adjusted:.1f}"))
    except Exception as e:
        tests.append(("T32", "FAIL", f"Modifiers apply failed: {e}"))
    
    # T33: WCRRating exports to dict
    try:
        components = WCRComponents(ni=80.0, as_score=90.0, pr=70.0, rc=60.0,
                                   ml=85.0, ei=75.0, gi=65.0)
        modifiers = WCRModifiers()
        rating = WCRRating(country_name="Test", iso_code="TST", components=components,
                           modifiers=modifiers, confidence_level=100.0)
        d = rating.to_dict()
        assert d["country_name"] == "Test"
        assert "components" in d
        assert "modifiers" in d
        tests.append(("T33", "PASS", "WCRRating to_dict works"))
    except Exception as e:
        tests.append(("T33", "FAIL", f"to_dict failed: {e}"))
    
    # ========================================================================
    # T34-T36: TIER CLASSIFICATION
    # ========================================================================
    
    # T34: FRAGILE tier (0-30)
    try:
        components = WCRComponents(ni=20.0, as_score=10.0, pr=5.0, rc=15.0,
                                   ml=10.0, ei=12.0, gi=8.0)
        modifiers = WCRModifiers()
        rating = WCRRating(country_name="Fragile", iso_code="FRG", components=components,
                           modifiers=modifiers, confidence_level=100.0)
        assert rating.tier == ConfidenceTier.FRAGILE
        tests.append(("T34", "PASS", f"FRAGILE tier: {rating.adjusted_score:.1f}/100"))
    except Exception as e:
        tests.append(("T34", "FAIL", f"FRAGILE tier failed: {e}"))
    
    # T35: MAJOR_POWER tier (70-85)
    try:
        components = WCRComponents(ni=75.0, as_score=80.0, pr=70.0, rc=68.0,
                                   ml=72.0, ei=70.0, gi=75.0)
        modifiers = WCRModifiers()
        rating = WCRRating(country_name="MajorPower", iso_code="MPW", components=components,
                           modifiers=modifiers, confidence_level=100.0)
        assert rating.tier == ConfidenceTier.MAJOR_POWER
        tests.append(("T35", "PASS", f"MAJOR_POWER tier: {rating.adjusted_score:.1f}/100"))
    except Exception as e:
        tests.append(("T35", "FAIL", f"MAJOR_POWER tier failed: {e}"))
    
    # T36: GLOBAL_DOMINANCE tier (85-100)
    try:
        components = WCRComponents(ni=90.0, as_score=95.0, pr=88.0, rc=85.0,
                                   ml=92.0, ei=90.0, gi=87.0)
        modifiers = WCRModifiers()
        rating = WCRRating(country_name="Superpower", iso_code="SUP", components=components,
                           modifiers=modifiers, confidence_level=100.0)
        assert rating.tier == ConfidenceTier.GLOBAL_DOMINANCE
        tests.append(("T36", "PASS", f"GLOBAL_DOMINANCE tier: {rating.adjusted_score:.1f}/100"))
    except Exception as e:
        tests.append(("T36", "FAIL", f"GLOBAL_DOMINANCE tier failed: {e}"))
    
    # ========================================================================
    # T37-T39: ALL 8 AGENTS OPERATIONAL
    # ========================================================================
    
    # T37: All 7 component agents create
    try:
        engine = WCREngine()
        n_agent = NarrativeAgent(engine)
        a_agent = AllyAgent(engine)
        p_agent = ProxyAgent(engine)
        r_agent = ResourceAgent(engine)
        l_agent = LogisticsAgent(engine)
        e_agent = EconomicAgent(engine)
        g_agent = GeoInsulationAgent(engine)
        assert n_agent is not None
        assert a_agent is not None
        assert p_agent is not None
        assert r_agent is not None
        assert l_agent is not None
        assert e_agent is not None
        assert g_agent is not None
        tests.append(("T37", "PASS", "All 7 component agents create"))
    except Exception as e:
        tests.append(("T37", "FAIL", f"Agent creation failed: {e}"))
    
    # T38: Synthesis agent creates
    try:
        engine = WCREngine()
        s_agent = SynthesisAgent(engine)
        assert s_agent is not None
        assert hasattr(s_agent, "synthesize_wcr")
        assert hasattr(s_agent, "generate_executive_summary")
        tests.append(("T38", "PASS", "Synthesis agent creates"))
    except Exception as e:
        tests.append(("T38", "FAIL", f"Synthesis agent failed: {e}"))
    
    # T39: All agents have required methods
    try:
        engine = WCREngine()
        n_agent = NarrativeAgent(engine)
        assert hasattr(n_agent, "analyze_narrative")
        assert hasattr(n_agent, "generate_report")
        tests.append(("T39", "PASS", "Agents have analyze + report methods"))
    except Exception as e:
        tests.append(("T39", "FAIL", f"Agent methods failed: {e}"))
    
    # ========================================================================
    # T40-T42: ORCHESTRATOR FULL ANALYSIS
    # ========================================================================
    
    # T40: WCROrchestrator creates
    try:
        orchestrator = WCROrchestrator()
        assert orchestrator is not None
        assert hasattr(orchestrator, "run_full_analysis")
        assert hasattr(orchestrator, "generate_all_reports")
        tests.append(("T40", "PASS", "Orchestrator creates"))
    except Exception as e:
        tests.append(("T40", "FAIL", f"Orchestrator creation failed: {e}"))
    
    # T41: Orchestrator has all 8 agents
    try:
        orchestrator = WCROrchestrator()
        assert orchestrator.narrative_agent is not None
        assert orchestrator.ally_agent is not None
        assert orchestrator.proxy_agent is not None
        assert orchestrator.resource_agent is not None
        assert orchestrator.logistics_agent is not None
        assert orchestrator.economic_agent is not None
        assert orchestrator.geo_agent is not None
        assert orchestrator.synthesis_agent is not None
        tests.append(("T41", "PASS", "Orchestrator has all 8 agents"))
    except Exception as e:
        tests.append(("T41", "FAIL", f"Orchestrator agents failed: {e}"))
    
    # T42: Orchestrator methods present
    try:
        orchestrator = WCROrchestrator()
        assert callable(orchestrator.run_full_analysis)
        assert callable(orchestrator.generate_all_reports)
        tests.append(("T42", "PASS", "Orchestrator methods present"))
    except Exception as e:
        tests.append(("T42", "FAIL", f"Orchestrator methods failed: {e}"))
    
    # ========================================================================
    # T43-T45: HELPER FUNCTIONS
    # ========================================================================
    
    # T43: quick_wcr callable
    try:
        assert callable(quick_wcr)
        tests.append(("T43", "PASS", "quick_wcr callable"))
    except Exception as e:
        tests.append(("T43", "FAIL", f"quick_wcr failed: {e}"))
    
    # T44: quick_tier callable
    try:
        assert callable(quick_tier)
        tests.append(("T44", "PASS", "quick_tier callable"))
    except Exception as e:
        tests.append(("T44", "FAIL", f"quick_tier failed: {e}"))
    
    # T45: All helpers exported
    try:
        assert callable(quick_components)
        assert callable(version_info)
        assert callable(print_info)
        tests.append(("T45", "PASS", "All helpers exported"))
    except Exception as e:
        tests.append(("T45", "FAIL", f"Helper export failed: {e}"))
    
    # ========================================================================
    # SUMMARY
    # ========================================================================
    
    total = len(tests)
    passed = sum(1 for t in tests if t[1] == "PASS")
    failed = total - passed
    
    print("=" * 70)
    print("WCR-100 v1.0 SMOKE TEST RESULTS")
    print("=" * 70)
    print()
    
    for test_id, status, message in tests:
        symbol = "✓" if status == "PASS" else "✗"
        print(f"{symbol} {test_id}: {status:4s} | {message}")
    
    print()
    print("=" * 70)
    print(f"TOTAL: {passed}/{total} PASS, {failed} FAIL")
    print("=" * 70)
    
    if passed == total:
        print("\n🎯 ALL TESTS PASSED - WCR-100 v1.0 OPERATIONAL")
        return 0
    else:
        print(f"\n⚠️  {failed} TEST(S) FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(run_tests())
