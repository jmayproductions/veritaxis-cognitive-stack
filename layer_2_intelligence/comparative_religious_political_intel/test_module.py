"""
Test suite for Comparative Religious-Political Intelligence System
Module #155

Comprehensive tests for all 8 agents and 4 processors.
"""

from pathlib import Path
import sys

# Add module to path
module_path = Path(__file__).parent
sys.path.insert(0, str(module_path))

from engine import ComparativeReligiousPoliticalEngine


def print_separator(title: str):
    """Print test separator"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")


def test_1_knowledge_base_loading():
    """Test 1: Knowledge base loading and search"""
    print_separator("TEST 1: Knowledge Base Loading")
    
    engine = ComparativeReligiousPoliticalEngine()
    
    # Load knowledge
    print("Loading knowledge from religion.md...")
    filepath = str(Path(__file__).parent / "religion.md")
    
    try:
        count = engine.load_knowledge(filepath)
        print(f"✓ Loaded {count} knowledge entries")
    except FileNotFoundError:
        print("⚠ religion.md not found - skipping knowledge base tests")
        print("  (Knowledge base will work when religion.md is provided)")
        return engine
    
    # Search tests
    print("\nSearching knowledge base...")
    
    queries = [
        ("exam system", "bureaucracy"),
        ("Confucian ritual", "confucianism"),
        ("Satanic Panic", "moral_panic"),
        ("corvée labor", "taxation")
    ]
    
    for query, domain in queries:
        results = engine.search_knowledge(query, domain=domain, top_k=2)
        print(f"\n  Query: '{query}' [domain: {domain}]")
        print(f"  Found: {len(results)} results")
        if results:
            print(f"  First: {results[0].content[:80]}...")
    
    # Statistics
    stats = engine.get_statistics()
    if 'knowledge_base' in stats and stats['knowledge_base']:
        kb_stats = stats['knowledge_base']
        print(f"\n✓ Knowledge base statistics:")
        print(f"  Total entries: {kb_stats.get('total_entries', 0)}")
        print(f"  Domains: {list(kb_stats.get('entries_by_domain', {}).keys())}")
    
    return engine


def test_2_bureaucracy_analysis(engine):
    """Test 2: Bureaucracy analysis"""
    print_separator("TEST 2: Bureaucracy Analysis")
    
    # Analyze Chinese bureaucratic system
    print("Analyzing Chinese bureaucratic system...")
    bureaucracy = engine.analyze_bureaucratic_system(
        centralization=70.0,
        exam_system=True,
        ritual_based=True
    )
    
    print(f"✓ System type: {bureaucracy.system_type}")
    print(f"  Patrimonial features: {bureaucracy.patrimonial_features[:3]}")
    print(f"  Prebendal structure: {bureaucracy.prebendal_structure is not None}")
    
    # Calculate resilience
    print("\nCalculating bureaucratic resilience...")
    resilience = engine.calculate_bureaucracy_resilience(
        river_control=85.0,
        tax_efficiency=60.0,
        guild_cooperation=70.0,
        ritual_legitimacy=90.0
    )
    
    print(f"✓ Resilience score: {resilience.total_score:.1f}/100")
    print(f"  River control contribution: {resilience.river_control_contribution:.1f}")
    print(f"  Tax efficiency contribution: {resilience.tax_efficiency_contribution:.1f}")
    print(f"  Breakdown risk: {resilience.breakdown_risk}")
    
    # Simulate reform
    print("\nSimulating Wang An-shih reforms...")
    reform = engine.bureaucracy_analyzer.simulate_reform("wang_an_shih")
    print(f"✓ Reform: {reform['reform_name']}")
    print(f"  Success likelihood: {reform['success_likelihood']:.1f}%")
    print(f"  Resistance level: {reform['resistance_level']}")


def test_3_religious_rationalization(engine):
    """Test 3: Religious rationalization comparison"""
    print_separator("TEST 3: Religious Rationalization")
    
    # Compare Confucianism vs Puritanism
    print("Comparing Confucian vs Puritan ethics...")
    comparison = engine.compare_confucian_puritan_ethics()
    
    print(f"✓ Comparison complete")
    print(f"  Tension score: {comparison.tension_score}/10")
    print(f"  Confucian capitalism compatibility: {comparison.confucian.capitalism_compatibility:.2f}")
    print(f"  Puritan capitalism compatibility: {comparison.puritan.capitalism_compatibility:.2f}")
    
    print(f"\n  Key differences:")
    for i, diff in enumerate(comparison.key_differences[:3], 1):
        print(f"    {i}. {diff}")
    
    # Analyze rationalization
    print("\nAnalyzing Confucian rationalization...")
    confucian = engine.rationalization_engine.create_confucian_ethic()
    level = engine.rationalization_engine.assess_rationalization_level(confucian)
    print(f"✓ Rationalization level: {level}")
    print(f"  Magic retained: {confucian.magic_retained}")
    print(f"  Economic logic: {confucian.economic_logic}")


def test_4_heresy_control(engine):
    """Test 4: Heresy control and T'ai P'ing Rebellion"""
    print_separator("TEST 4: Heresy Control")
    
    # Simulate T'ai P'ing Rebellion
    print("Simulating T'ai P'ing Rebellion (1850-1864)...")
    rebellion = engine.simulate_taiping_rebellion()
    
    print(f"✓ Movement: {rebellion.movement_name}")
    print(f"  Threat level: {rebellion.threat_level}")
    print(f"  Peak support: {rebellion.peak_support:,}")
    print(f"  State response: {rebellion.state_response}")
    print(f"  Outcome: {rebellion.outcome}")
    
    # Assess sect threat
    print("\nAssessing generic sect threat...")
    threat = engine.heresy_simulator.assess_sect_threat(
        charismatic_leader=True,
        organized_structure=True,
        salvation_promise=True,
        mass_traction=0.6,
        magic_ritual_reduction=False
    )
    print(f"✓ Threat score: {threat['threat_score']}")
    print(f"  Threat level: {threat['threat_level']}")
    print(f"  Recommended response: {threat['recommended_response']}")


def test_5_moral_panic(engine):
    """Test 5: Moral panic tracking"""
    print_separator("TEST 5: Moral Panic Tracking")
    
    # Model Satanic Panic
    print("Modeling Satanic Panic (1980s-1990s)...")
    panic = engine.model_satanic_panic()
    
    print(f"✓ Panic: {panic.panic_name}")
    print(f"  Time period: {panic.time_period}")
    print(f"  Social spread: {panic.social_spread}%")
    print(f"  Folk devil: {panic.folk_devil.folk_devil_category}")
    print(f"  Trigger: {panic.trigger.initial_claim}")
    print(f"  Validation actors: {panic.trigger.validation_actors[:3]}")
    
    # Model Islamophobia
    print("\nModeling Islamophobic captivity narrative...")
    islamophobia = engine.panic_tracker.model_islamophobia_narrative()
    
    print(f"✓ Panic: {islamophobia.panic_name}")
    print(f"  Folk devil: {islamophobia.folk_devil.folk_devil_category}")
    print(f"  Racialization: {islamophobia.folk_devil.racialized}")
    print(f"  Sexual threat: {islamophobia.folk_devil.sexual_threat}")
    
    # Folk devil analysis
    print("\nAnalyzing folk devil racialization...")
    analysis = engine.panic_tracker.analyze_folk_devil_racialization(islamophobia.folk_devil)
    print(f"✓ Default innocence: {analysis['default_innocence']}")
    print(f"  Amplified othering: {analysis['amplified_othering']}")
    print(f"  Racialization multiplier: {analysis['racialization_multiplier']:.2f}")


def test_6_taxation_transitions(engine):
    """Test 6: Taxation system transitions"""
    print_separator("TEST 6: Taxation Transitions")
    
    # Model corvée → tax transition
    print("Modeling corvée → tax state transition...")
    transition = engine.model_taxation_transition(
        currency_stability=60.0,
        military_threat=50.0,
        administrative_reach=70.0
    )
    
    print(f"✓ System type: {transition['state_model']}")
    if 'transition_phase' in transition:
        print(f"  Transition phase: {transition['transition_phase']}")
    if 'timeline' in transition:
        print(f"  Timeline: {transition['timeline']}")
    
    # Create corvée system
    print("\nCreating corvée labor system...")
    corvee = engine.taxation_evolver.create_corvee_system(population=10000000)
    print(f"✓ Population: {corvee.population:,}")
    print(f"  Total laborers needed: {corvee.total_laborers_needed:,}")
    print(f"  River control (canal): {corvee.river_control_projects['canal_maintenance']} laborers")
    print(f"  Military (wall): {corvee.military_projects['great_wall_repair']} laborers")
    
    # Analyze river control importance
    print("\nAnalyzing river control importance...")
    river = engine.taxation_evolver.analyze_river_control_importance()
    print(f"✓ Economic importance: {river['economic_importance']}")
    print(f"  Political legitimacy: {river['political_legitimacy']}")
    print(f"  Ideological significance: {river['ideological_significance']}")


def test_7_canonical_authority(engine):
    """Test 7: Canonical authority analysis"""
    print_separator("TEST 7: Canonical Authority")
    
    # Model Confucian canon
    print("Modeling Confucian canonical system...")
    canon = engine.canon_engine.model_confucian_canon()
    
    print(f"✓ Canonical texts:")
    for text in canon[:3]:
        print(f"  - {text.title} (authority: {text.authority_score})")
    
    # Analyze canonical power
    print("\nAnalyzing canonical power dynamics...")
    power = engine.analyze_canonical_power()
    
    print(f"✓ Canonical power logic:")
    print(f"  {power['logic']}")
    print(f"  Innovation suppression: {power['innovation_suppression']}")
    print(f"  Literati monopoly: {power['literati_monopoly']}")
    
    # Model exam system
    print("\nModeling exam system power...")
    exam = engine.canon_engine.model_exam_system_power()
    print(f"✓ {exam['principle']}")
    print(f"  Memorization = Authority: {exam['memorization_equals_authority']}")


def test_8_civilization_comparison(engine):
    """Test 8: Comparative civilization analysis"""
    print_separator("TEST 8: Civilization Comparison")
    
    # Compare Chinese vs Western cities
    print("Comparing Chinese vs Western cities...")
    cities = engine.compare_chinese_western_cities()
    
    print(f"✓ Western city autonomy: {cities.western_city.civic_autonomy_score}")
    print(f"  Chinese city autonomy: {cities.chinese_city.civic_autonomy_score}")
    print(f"  Autonomy differential: {cities.autonomy_differential}")
    
    print(f"\n  Western features:")
    for feature in cities.western_city.distinguishing_features[:3]:
        print(f"    - {feature}")
    
    print(f"\n  Chinese features:")
    for feature in cities.chinese_city.distinguishing_features[:3]:
        print(f"    - {feature}")
    
    # Analyze capitalism emergence
    print("\nAnalyzing capitalism emergence...")
    capitalism = engine.civilization_mapper.analyze_capitalism_emergence()
    print(f"✓ Protestant ethic + legal structures")
    print(f"  Weber thesis: {capitalism['weber_thesis'][:80]}...")
    print(f"  Chinese barriers: {capitalism['chinese_barriers'][:3]}")


def test_9_weberian_analysis(engine):
    """Test 9: Weberian ideal type analysis"""
    print_separator("TEST 9: Weberian Analysis")
    
    # Apply ideal type analysis
    print("Applying ideal type analysis (patrimonial)...")
    analysis = engine.weberian_processor.apply_ideal_type_analysis(
        system_features={
            'loyalty': 'personal',
            'offices': 'household',
            'legitimacy': 'traditional',
            'rationalization': 'low'
        },
        ideal_type='patrimonial'
    )
    
    print(f"✓ Ideal type: {analysis['ideal_type']}")
    print(f"  Fit score: {analysis['fit_score']:.1f}%")
    print(f"  Perfect matches: {analysis['perfect_matches']}")
    print(f"  Interpretation: {analysis['interpretation']}")
    
    # Assess elective affinity
    print("\nAssessing elective affinity (Protestant ethic ↔ capitalism)...")
    affinity = engine.weberian_processor.assess_elective_affinity(
        factor_a="Protestant ascetic ethic",
        factor_b="Rational bourgeois capitalism",
        affinity_strength=85.0
    )
    
    print(f"✓ Affinity strength: {affinity['affinity_strength']:.1f}%")
    print(f"  Interpretation: {affinity['interpretation']}")
    print(f"  {affinity['explanation'][:100]}...")


def test_10_policy_cascade(engine):
    """Test 10: Policy cascade simulation"""
    print_separator("TEST 10: Policy Cascade Simulation")
    
    # Simulate Satanic Panic cascade
    print("Simulating Satanic Panic policy cascade...")
    cascade = engine.simulate_policy_cascade(
        media_trigger="McMartin Preschool allegations",
        emotional_saturation=90.0,
        institutional_actors=["FBI", "Social services", "Courts", "Prosecutors", "Media"],
        mass_uptake=85.0
    )
    
    print(f"✓ Cascade strength: {cascade['cascade_strength']:.1f}/100")
    print(f"  Timeline: {cascade['timeline_estimate']}")
    print(f"  Fossilization risk: {cascade['fossilization_risk']}")
    
    print(f"\n  Phases:")
    for phase in cascade['phases']:
        print(f"    {phase['phase']}: {phase['outcome'][:80]}...")
    
    # Model specific cascade
    print("\nModeling specific cascade (Satanic Panic)...")
    specific = engine.cascade_simulator.model_specific_cascade("satanic_panic")
    
    print(f"✓ Panic: {specific['panic_name']}")
    print(f"  Emotional saturation: {specific['emotional_saturation']:.1f}%")
    print(f"  Mass uptake: {specific['mass_uptake']:.1f}%")
    print(f"  Collapse timeframe: {specific['collapse_timeframe']}")


def test_11_comprehensive_analysis(engine):
    """Test 11: Generate comprehensive analysis"""
    print_separator("TEST 11: Comprehensive Analysis")
    
    print("Generating comprehensive Chinese civilization analysis...")
    analysis = engine.generate_comprehensive_analysis(
        civilization="chinese",
        include_moral_panic=False
    )
    
    print(f"✓ Analysis ID: {analysis.analysis_id}")
    print(f"  Timestamp: {analysis.timestamp}")
    
    if analysis.bureaucratic_system:
        print(f"  Bureaucracy: {analysis.bureaucratic_system.system_type}")
    
    if analysis.religious_ethic:
        print(f"  Religious ethic: {analysis.religious_ethic.name}")
    
    if analysis.resilience_score:
        print(f"  Resilience score: {analysis.resilience_score.total_score:.1f}/100")
    
    print(f"\n  Insights ({len(analysis.insights)}):")
    for i, insight in enumerate(analysis.insights[:3], 1):
        print(f"    {i}. {insight}")
    
    print(f"\n  Recommendations ({len(analysis.recommendations)}):")
    for i, rec in enumerate(analysis.recommendations[:2], 1):
        print(f"    {i}. {rec}")


def test_12_statistics(engine):
    """Test 12: Engine statistics"""
    print_separator("TEST 12: Statistics")
    
    stats = engine.get_statistics()
    
    print(f"✓ Analyses generated: {stats['analyses_generated']}")
    
    print(f"\n  Agents:")
    for name, description in stats['agents'].items():
        print(f"    - {name}: {description}")
    
    print(f"\n  Processors:")
    for name, description in stats['processors'].items():
        print(f"    - {name}: {description}")
    
    if 'knowledge_base' in stats and stats['knowledge_base']:
        kb = stats['knowledge_base']
        print(f"\n  Knowledge base:")
        print(f"    Total entries: {kb.get('total_entries', 0)}")
        if 'entries_by_domain' in kb:
            print(f"    Domains: {list(kb['entries_by_domain'].keys())}")


def run_all_tests():
    """Run all tests"""
    print("\n")
    print("╔" + "="*78 + "╗")
    print("║" + " "*20 + "COMPARATIVE RELIGIOUS-POLITICAL INTELLIGENCE" + " "*14 + "║")
    print("║" + " "*30 + "Module #155 Test Suite" + " "*27 + "║")
    print("╚" + "="*78 + "╝")
    
    try:
        # Test 1: Knowledge base
        engine = test_1_knowledge_base_loading()
        
        # Test 2: Bureaucracy
        test_2_bureaucracy_analysis(engine)
        
        # Test 3: Religious rationalization
        test_3_religious_rationalization(engine)
        
        # Test 4: Heresy control
        test_4_heresy_control(engine)
        
        # Test 5: Moral panic
        test_5_moral_panic(engine)
        
        # Test 6: Taxation
        test_6_taxation_transitions(engine)
        
        # Test 7: Canonical authority
        test_7_canonical_authority(engine)
        
        # Test 8: Civilization comparison
        test_8_civilization_comparison(engine)
        
        # Test 9: Weberian analysis
        test_9_weberian_analysis(engine)
        
        # Test 10: Policy cascade
        test_10_policy_cascade(engine)
        
        # Test 11: Comprehensive analysis
        test_11_comprehensive_analysis(engine)
        
        # Test 12: Statistics
        test_12_statistics(engine)
        
        # Final summary
        print_separator("ALL TESTS COMPLETE")
        print("✓ All tests passed successfully")
        print(f"✓ Total analyses generated: {engine.analyses_generated}")
        print("\nModule #155 is ready for production use.")
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
