"""
WARTRAD-X v1.0 SMOKE TEST SUITE
================================

Comprehensive validation of warfare profiling system.

COVERAGE:
- T01-T03: Module imports and version info
- T04-T06: Engine initialization and data loading
- T07-T09: GPI calculation algorithms (importance, defense, offense)
- T10-T12: Trauma intensity calculation
- T13-T15: Profile component building (identity, doctrine, psychology)
- T16-T18: Pressure points and alliances
- T19-T21: War outlook scoring
- T22-T24: Agent swarm (5 specialists)
- T25-T27: Orchestrator and full analysis
- T28-T30: Helper functions and exports

PASS CRITERIA: All 30 tests pass with valid data structures
"""

import sys
from pathlib import Path

# Add parent directory to path for imports
module_dir = Path(__file__).parent
sys.path.insert(0, str(module_dir.parent.parent))

from layer_2_intelligence.wartrad import (
    # Version
    __version__,
    
    # Enums
    CivilizationalRoot, ReligionType, CulturalAxis, TraumaType,
    HistoricalWarfareStyle, ModernDoctrine, TacticalBias, TerrainType,
    
    # Models
    IdentityLayer, TraumaEvent, GenerationalTrauma, WarfareDoctrine,
    PsychologicalProfile, GeographicPowerIndex, PressurePoint,
    StrategicPressurePoints, AllianceMatrix, WarOutlook, WARTRADProfile,
    
    # Engine
    WARTRADEngine,
    
    # Agents
    HistoryAgent, CultureAgent, GeoAgent, DoctrineAgent, SynthesisAgent,
    WARTRADOrchestrator,
    
    # Helpers
    quick_profile, quick_summary, quick_gpi, version_info, print_info
)


def test_result(test_num: int, description: str, passed: bool, details: str = ""):
    """Print test result."""
    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"T{test_num:02d} {status}: {description}")
    if details:
        print(f"     {details}")
    return passed


# ============================================================================
# T01-T03: IMPORTS AND VERSION
# ============================================================================

def test_imports():
    """T01-T03: Verify module imports and version."""
    results = []
    
    # T01: Module imports successfully
    try:
        from layer_2_intelligence import wartrad
        results.append(test_result(1, "Module imports", True))
    except Exception as e:
        results.append(test_result(1, "Module imports", False, str(e)))
    
    # T02: Version is set
    version_valid = __version__ == "1.0.0"
    results.append(test_result(2, "Version is 1.0.0", version_valid, f"Got: {__version__}"))
    
    # T03: version_info() works
    try:
        info = version_info()
        valid = info["version"] == "1.0.0" and info["components"] == 8 and info["agents"] == 5
        results.append(test_result(3, "version_info() returns correct data", valid, 
                                   f"Components: {info['components']}, Agents: {info['agents']}"))
    except Exception as e:
        results.append(test_result(3, "version_info() returns correct data", False, str(e)))
    
    return results


# ============================================================================
# T04-T06: ENGINE INITIALIZATION
# ============================================================================

def test_engine_creation():
    """T04-T06: Engine creation and data loading."""
    results = []
    
    # T04: Create engine
    try:
        engine = WARTRADEngine()
        results.append(test_result(4, "WARTRADEngine creates successfully", True))
    except Exception as e:
        results.append(test_result(4, "WARTRADEngine creates successfully", False, str(e)))
        return results
    
    # T05: Engine has correct attributes
    has_attrs = hasattr(engine, 'nation_profiles') and hasattr(engine, 'scips_data')
    results.append(test_result(5, "Engine has required attributes", has_attrs))
    
    # T06: Data loading methods exist
    has_methods = (hasattr(engine, 'load_scips_data') and 
                  hasattr(engine, 'load_unps_data') and
                  hasattr(engine, 'load_tpins_data'))
    results.append(test_result(6, "Engine has data loading methods", has_methods))
    
    return results


# ============================================================================
# T07-T09: GPI CALCULATION ALGORITHMS
# ============================================================================

def test_gpi_calculation():
    """T07-T09: Geographic Power Index calculations."""
    results = []
    
    engine = WARTRADEngine()
    
    # Mock USA data for testing
    usa_data = {
        "trade_routes": ["panama", "atlantic", "pacific"],
        "resources": ["oil", "gas", "rare earth"],
        "land_area_km2": 9_833_000,
        "borders": ["canada", "mexico"],
        "terrain_types": ["flat plains", "mountainous", "coastal"],
        "coastline_km": 19_924,
        "major_ports": ["new york", "los angeles", "houston"],
        "naval_bases": ["norfolk", "san diego", "pearl harbor"],
        "gdp_billions_usd": 25_000,
        "military_bases_abroad": 750,
        "aircraft_carriers": 11
    }
    
    # T07: Calculate importance score
    try:
        importance = engine.calculate_importance_score(usa_data)
        valid = 0 <= importance <= 100
        results.append(test_result(7, "Importance score in valid range (0-100)", valid,
                                   f"Got: {importance:.1f}"))
    except Exception as e:
        results.append(test_result(7, "Importance score in valid range (0-100)", False, str(e)))
    
    # T08: Calculate defensive strength
    try:
        defense = engine.calculate_defensive_strength(usa_data)
        valid = 0 <= defense <= 100
        results.append(test_result(8, "Defense score in valid range (0-100)", valid,
                                   f"Got: {defense:.1f}"))
    except Exception as e:
        results.append(test_result(8, "Defense score in valid range (0-100)", False, str(e)))
    
    # T09: Calculate offensive projection
    try:
        offense = engine.calculate_offensive_projection(usa_data)
        valid = 0 <= offense <= 100
        # USA should score high on offense
        high_enough = offense >= 70.0
        results.append(test_result(9, "Offense score is valid and high for USA", 
                                   valid and high_enough, f"Got: {offense:.1f}"))
    except Exception as e:
        results.append(test_result(9, "Offense score is valid and high for USA", False, str(e)))
    
    return results


# ============================================================================
# T10-T12: TRAUMA INTENSITY CALCULATION
# ============================================================================

def test_trauma_calculation():
    """T10-T12: Generational trauma intensity."""
    results = []
    
    engine = WARTRADEngine()
    
    # Mock historical data
    historical_data = {
        "major_wars": [
            {
                "name": "World War II",
                "year": 1945,
                "casualties": 450_000,
                "outcome": "victory",
                "description": "Allied victory",
                "mythologized": True
            },
            {
                "name": "Vietnam War",
                "year": 1975,
                "casualties": 58_000,
                "outcome": "withdrawal",
                "description": "Controversial conflict",
                "mythologized": True
            }
        ],
        "invasions": [],
        "mythologized_narratives": ["Greatest Generation", "Never forget Pearl Harbor"]
    }
    
    # T10: Calculate trauma
    try:
        trauma = engine.calculate_trauma_intensity(historical_data)
        results.append(test_result(10, "Trauma calculation returns GenerationalTrauma", 
                                   isinstance(trauma, GenerationalTrauma)))
    except Exception as e:
        results.append(test_result(10, "Trauma calculation returns GenerationalTrauma", False, str(e)))
        return results
    
    # T11: Trauma has events categorized
    has_modern = len(trauma.modern_trauma) >= 2
    results.append(test_result(11, "Trauma has modern events categorized", has_modern,
                               f"Modern events: {len(trauma.modern_trauma)}"))
    
    # T12: Trauma intensity is calculated
    intensity_valid = 0 <= trauma.trauma_intensity_score <= 100
    results.append(test_result(12, "Trauma intensity score in valid range", intensity_valid,
                               f"Intensity: {trauma.trauma_intensity_score:.1f}/100"))
    
    return results


# ============================================================================
# T13-T15: PROFILE COMPONENT BUILDING
# ============================================================================

def test_component_building():
    """T13-T15: Building profile components."""
    results = []
    
    engine = WARTRADEngine()
    
    # Mock country data
    country_data = {
        "civilization": "western",
        "dominant_religion": "protestant",
        "individualist": True,
        "honor_culture": False,
        "expansionist": True,
        "centralized": True,
        "founding_narrative": "Democratic republic founded on liberty",
        "military_tradition": ["conventional army", "naval dominance"],
        "military_capabilities": ["precision warfare", "nuclear deterrence"],
        "aggressive_doctrine": False,
        "defensive_doctrine": False,
        "casualty_tolerance": 40.0,
        "tech_reliance": 95.0,
        "risk_tolerance": 50.0,
        "authoritarian": False,
        "state_media_control": False,
        "escalation_prone": 45.0,
        "strategic_patience": 60.0,
        "psychological_profile": "High-tech, risk-aware, patient strategist"
    }
    
    # T13: Build identity layer
    try:
        identity = engine._build_identity_layer(country_data)
        valid = (isinstance(identity, IdentityLayer) and
                identity.civilizational_root == CivilizationalRoot.WESTERN and
                identity.dominant_religion == ReligionType.CHRISTIAN_PROTESTANT)
        results.append(test_result(13, "Identity layer builds correctly", valid,
                                   f"Civ: {identity.civilizational_root.value}, Religion: {identity.dominant_religion.value}"))
    except Exception as e:
        results.append(test_result(13, "Identity layer builds correctly", False, str(e)))
    
    # T14: Build doctrine
    try:
        doctrine = engine._build_doctrine(country_data)
        has_styles = len(doctrine.historical_styles) > 0
        has_modern = len(doctrine.modern_doctrines) > 0
        results.append(test_result(14, "Doctrine builds with historical and modern styles", 
                                   has_styles and has_modern,
                                   f"Historical: {len(doctrine.historical_styles)}, Modern: {len(doctrine.modern_doctrines)}"))
    except Exception as e:
        results.append(test_result(14, "Doctrine builds with historical and modern styles", False, str(e)))
    
    # T15: Build psychology
    try:
        trauma_mock = GenerationalTrauma()
        trauma_mock.trauma_intensity_score = 50.0
        psychology = engine._build_psychology(country_data, trauma_mock)
        valid = (isinstance(psychology, PsychologicalProfile) and
                0 <= psychology.risk_tolerance <= 100 and
                0 <= psychology.escalation_willingness <= 100)
        results.append(test_result(15, "Psychology profile builds with valid scores", valid,
                                   f"Risk: {psychology.risk_tolerance:.1f}, Escalation: {psychology.escalation_willingness:.1f}"))
    except Exception as e:
        results.append(test_result(15, "Psychology profile builds with valid scores", False, str(e)))
    
    return results


# ============================================================================
# T16-T18: PRESSURE POINTS AND ALLIANCES
# ============================================================================

def test_pressure_points_alliances():
    """T16-T18: Pressure points and alliance matrix."""
    results = []
    
    engine = WARTRADEngine()
    
    # Mock data
    country_data = {
        "internal_divisions": [
            {"name": "Rural-Urban divide", "severity": 60.0, "exploitability": 50.0, "description": "Geographic polarization"}
        ],
        "economic_vulnerabilities": [
            {"name": "Oil dependency", "severity": 40.0, "exploitability": 60.0, "description": "Energy imports"}
        ],
        "dependencies": [],
        "core_allies": ["United Kingdom", "Canada", "Australia", "France", "Germany"],
        "historical_enemies": []
    }
    
    # T16: Build pressure points
    try:
        pressure_points = engine._build_pressure_points(country_data)
        has_internal = len(pressure_points.internal_divisions) > 0
        has_economic = len(pressure_points.economic_choke_points) > 0
        results.append(test_result(16, "Pressure points build from data", has_internal and has_economic,
                                   f"Internal: {len(pressure_points.internal_divisions)}, Economic: {len(pressure_points.economic_choke_points)}"))
    except Exception as e:
        results.append(test_result(16, "Pressure points build from data", False, str(e)))
    
    # T17: Vulnerability score calculation
    try:
        vuln_score = pressure_points.overall_vulnerability_score()
        valid = 0 <= vuln_score <= 100
        results.append(test_result(17, "Vulnerability score calculates correctly", valid,
                                   f"Score: {vuln_score:.1f}/100"))
    except Exception as e:
        results.append(test_result(17, "Vulnerability score calculates correctly", False, str(e)))
    
    # T18: Build alliance matrix
    try:
        alliances = engine._build_alliances("united states", country_data)
        has_allies = len(alliances.core_allies) >= 5
        reliability_valid = 0 <= alliances.alliance_reliability_score <= 100
        results.append(test_result(18, "Alliance matrix builds with allies and reliability", 
                                   has_allies and reliability_valid,
                                   f"Allies: {len(alliances.core_allies)}, Reliability: {alliances.alliance_reliability_score:.1f}"))
    except Exception as e:
        results.append(test_result(18, "Alliance matrix builds with allies and reliability", False, str(e)))
    
    return results


# ============================================================================
# T19-T21: WAR OUTLOOK SCORING
# ============================================================================

def test_war_outlook():
    """T19-T21: Modern war outlook scorecard."""
    results = []
    
    engine = WARTRADEngine()
    
    # Mock components
    country_data = {
        "expansionist": False,
        "military_capabilities": []
    }
    
    trauma = GenerationalTrauma()
    trauma.trauma_intensity_score = 30.0
    
    psychology = PsychologicalProfile()
    psychology.escalation_willingness = 45.0
    psychology.risk_tolerance = 50.0
    
    geography = GeographicPowerIndex()
    geography.offensive_projection = 90.0
    geography.defensive_strength = 75.0
    geography.depth_of_territory = 80.0
    geography.resource_access_score = 85.0
    
    # T19: Build war outlook
    try:
        outlook = engine._build_war_outlook(country_data, trauma, psychology, geography)
        results.append(test_result(19, "War outlook builds successfully", 
                                   isinstance(outlook, WarOutlook)))
    except Exception as e:
        results.append(test_result(19, "War outlook builds successfully", False, str(e)))
        return results
    
    # T20: All scores in valid range
    scores_valid = (0 <= outlook.war_likelihood_index <= 100 and
                   0 <= outlook.escalation_probability <= 100 and
                   0 <= outlook.defensive_resilience <= 100 and
                   0 <= outlook.expansion_potential <= 100)
    results.append(test_result(20, "All war outlook scores in 0-100 range", scores_valid,
                               f"Likelihood: {outlook.war_likelihood_index:.1f}, Escalation: {outlook.escalation_probability:.1f}"))
    
    # T21: Threat level categorization
    threat = outlook.overall_threat_level()
    valid_threats = ["MINIMAL", "LOW", "MODERATE", "HIGH", "EXTREME"]
    valid = threat in valid_threats
    results.append(test_result(21, "Threat level categorization works", valid,
                               f"Threat: {threat}"))
    
    return results


# ============================================================================
# T22-T24: AGENT SWARM
# ============================================================================

def test_agent_swarm():
    """T22-T24: 5-agent swarm creation and operation."""
    results = []
    
    engine = WARTRADEngine()
    
    # T22: Create all 5 agents
    try:
        history_agent = HistoryAgent(engine)
        culture_agent = CultureAgent(engine)
        geo_agent = GeoAgent(engine)
        doctrine_agent = DoctrineAgent(engine)
        synthesis_agent = SynthesisAgent(engine)
        
        all_created = all([
            isinstance(history_agent, HistoryAgent),
            isinstance(culture_agent, CultureAgent),
            isinstance(geo_agent, GeoAgent),
            isinstance(doctrine_agent, DoctrineAgent),
            isinstance(synthesis_agent, SynthesisAgent)
        ])
        results.append(test_result(22, "All 5 agents create successfully", all_created))
    except Exception as e:
        results.append(test_result(22, "All 5 agents create successfully", False, str(e)))
        return results
    
    # T23: Agents have analyze methods
    has_methods = (hasattr(history_agent, 'analyze_trauma') and
                  hasattr(culture_agent, 'analyze_identity') and
                  hasattr(geo_agent, 'analyze_geography') and
                  hasattr(doctrine_agent, 'analyze_doctrine') and
                  hasattr(synthesis_agent, 'synthesize_profile'))
    results.append(test_result(23, "All agents have analyze methods", has_methods))
    
    # T24: Agents have report generation
    has_reports = (hasattr(history_agent, 'generate_report') and
                  hasattr(culture_agent, 'generate_report') and
                  hasattr(geo_agent, 'generate_report') and
                  hasattr(doctrine_agent, 'generate_report') and
                  hasattr(synthesis_agent, 'generate_executive_summary'))
    results.append(test_result(24, "All agents have report generation methods", has_reports))
    
    return results


# ============================================================================
# T25-T27: ORCHESTRATOR AND FULL ANALYSIS
# ============================================================================

def test_orchestrator():
    """T25-T27: Orchestrator coordination."""
    results = []
    
    # T25: Create orchestrator
    try:
        orchestrator = WARTRADOrchestrator()
        results.append(test_result(25, "WARTRADOrchestrator creates successfully", True))
    except Exception as e:
        results.append(test_result(25, "WARTRADOrchestrator creates successfully", False, str(e)))
        return results
    
    # T26: Orchestrator has all 5 agents
    has_all_agents = (hasattr(orchestrator, 'history_agent') and
                     hasattr(orchestrator, 'culture_agent') and
                     hasattr(orchestrator, 'geo_agent') and
                     hasattr(orchestrator, 'doctrine_agent') and
                     hasattr(orchestrator, 'synthesis_agent'))
    results.append(test_result(26, "Orchestrator initializes all 5 agents", has_all_agents))
    
    # T27: Orchestrator has orchestration methods
    has_methods = (hasattr(orchestrator, 'run_full_analysis') and
                  hasattr(orchestrator, 'generate_all_reports'))
    results.append(test_result(27, "Orchestrator has orchestration methods", has_methods))
    
    return results


# ============================================================================
# T28-T30: HELPER FUNCTIONS
# ============================================================================

def test_helpers():
    """T28-T30: Helper function exports."""
    results = []
    
    # T28: Helper functions exist
    helpers_exist = all([
        callable(quick_profile),
        callable(quick_summary),
        callable(quick_gpi),
        callable(print_info)
    ])
    results.append(test_result(28, "All helper functions exported", helpers_exist))
    
    # T29: print_info() works
    try:
        print("\n" + "="*60)
        print_info()
        print("="*60 + "\n")
        results.append(test_result(29, "print_info() executes without error", True))
    except Exception as e:
        results.append(test_result(29, "print_info() executes without error", False, str(e)))
    
    # T30: Model classes have required methods
    profile_mock = WARTRADProfile(
        country_name="Test",
        iso_code="TST",
        identity=IdentityLayer(civilizational_root=CivilizationalRoot.WESTERN),
        trauma=GenerationalTrauma(),
        doctrine=WarfareDoctrine(),
        psychology=PsychologicalProfile(),
        geography=GeographicPowerIndex(),
        pressure_points=StrategicPressurePoints(),
        alliances=AllianceMatrix(),
        war_outlook=WarOutlook()
    )
    
    has_methods = (hasattr(profile_mock, 'summary') and
                  hasattr(profile_mock, 'to_dict') and
                  callable(profile_mock.summary) and
                  callable(profile_mock.to_dict))
    results.append(test_result(30, "WARTRADProfile has summary() and to_dict()", has_methods))
    
    return results


# ============================================================================
# MAIN TEST RUNNER
# ============================================================================

def run_all_tests():
    """Run complete test suite."""
    print("\n" + "="*60)
    print("WARTRAD-X v1.0 SMOKE TEST SUITE")
    print("="*60 + "\n")
    
    all_results = []
    
    # Run test groups
    print("MODULE IMPORTS AND VERSION (T01-T03)")
    print("-" * 60)
    all_results.extend(test_imports())
    
    print("\nENGINE INITIALIZATION (T04-T06)")
    print("-" * 60)
    all_results.extend(test_engine_creation())
    
    print("\nGPI CALCULATION ALGORITHMS (T07-T09)")
    print("-" * 60)
    all_results.extend(test_gpi_calculation())
    
    print("\nTRAUMA INTENSITY CALCULATION (T10-T12)")
    print("-" * 60)
    all_results.extend(test_trauma_calculation())
    
    print("\nPROFILE COMPONENT BUILDING (T13-T15)")
    print("-" * 60)
    all_results.extend(test_component_building())
    
    print("\nPRESSURE POINTS AND ALLIANCES (T16-T18)")
    print("-" * 60)
    all_results.extend(test_pressure_points_alliances())
    
    print("\nWAR OUTLOOK SCORING (T19-T21)")
    print("-" * 60)
    all_results.extend(test_war_outlook())
    
    print("\nAGENT SWARM (T22-T24)")
    print("-" * 60)
    all_results.extend(test_agent_swarm())
    
    print("\nORCHESTRATOR (T25-T27)")
    print("-" * 60)
    all_results.extend(test_orchestrator())
    
    print("\nHELPER FUNCTIONS (T28-T30)")
    print("-" * 60)
    all_results.extend(test_helpers())
    
    # Summary
    total = len(all_results)
    passed = sum(all_results)
    failed = total - passed
    
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Total Tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed/total)*100:.1f}%")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! WARTRAD-X v1.0 OPERATIONAL")
    else:
        print(f"\n⚠️  {failed} test(s) failed. Review output above.")
    
    print("="*60 + "\n")
    
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
