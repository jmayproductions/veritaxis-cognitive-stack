#!/usr/bin/env python3
"""
ONIS v1.0 Smoke Test Suite
===========================

Validates ONIS extraction against real Epstein dataset.

Tests all 7 phases of extraction pipeline:
1. Entity & Network Extraction
2. Systems & Structures
3. Language Patterns
4. Behavioral Patterns
5. Financial Flow Analysis
6. Tactics & Mechanisms
7. System Synthesis
"""

import sys
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from layer_2_intelligence.onis import (
    ONISEngine, ONISOrchestrator,
    Entity, EntityType, EntityCategory,
    Relationship, RelationshipType,
    ConfidenceLevel,
    SystemType, TacticType
)


def test_header(test_id, description):
    """Print test header."""
    print(f"\n{'='*70}")
    print(f"TEST {test_id}: {description}")
    print('='*70)


def test_pass(test_id):
    """Print test pass."""
    print(f"✓ T{test_id:02d} PASS")


def test_fail(test_id, reason):
    """Print test failure and exit."""
    print(f"✗ T{test_id:02d} FAIL: {reason}")
    sys.exit(1)


# ============================================================================
# PHASE 0: SETUP & IMPORTS
# ============================================================================

test_header("01", "Import all ONIS modules")
try:
    from layer_2_intelligence.onis import __version__
    assert __version__ == "1.0.0"
    test_pass(1)
except Exception as e:
    test_fail(1, f"Import failed: {e}")


test_header("02", "Create ONISEngine instance")
try:
    engine = ONISEngine()
    assert engine is not None
    assert engine.next_entity_id == 1
    assert len(engine.entities) == 0
    test_pass(2)
except Exception as e:
    test_fail(2, f"Engine creation failed: {e}")


test_header("03", "Locate Epstein dataset")
try:
    data_path = Path("._epstein_data/Epstein-research-data-main")
    assert data_path.exists(), f"Dataset not found at {data_path}"
    
    # Check key files exist
    kg_entities = data_path / "knowledge_graph_entities.json"
    kg_rels = data_path / "knowledge_graph_relationships.json"
    
    assert kg_entities.exists(), "knowledge_graph_entities.json not found"
    assert kg_rels.exists(), "knowledge_graph_relationships.json not found"
    
    test_pass(3)
except AssertionError as e:
    test_fail(3, str(e))
except Exception as e:
    test_fail(3, f"Dataset check failed: {e}")


# ============================================================================
# PHASE 1: ENTITY & NETWORK EXTRACTION
# ============================================================================

test_header("04", "Load knowledge graph entities")
try:
    engine.load_dataset(data_path)
    
    assert len(engine.entities) > 0, "No entities loaded"
    assert len(engine.entities) == 606, f"Expected 606 entities, got {len(engine.entities)}"
    
    # Check entity types distribution
    persons = [e for e in engine.entities.values() if e.entity_type == EntityType.PERSON]
    orgs = [e for e in engine.entities.values() if e.entity_type == EntityType.ORGANIZATION]
    
    assert len(persons) == 571, f"Expected 571 persons, got {len(persons)}"
    assert len(orgs) == 9, f"Expected 9 organizations, got {len(orgs)}"
    
    test_pass(4)
except Exception as e:
    test_fail(4, f"Entity loading failed: {e}")


test_header("05", "Verify key entities present")
try:
    # Find Jeffrey Epstein (should be entity ID 1)
    epstein = engine.entities.get(1)
    assert epstein is not None, "Jeffrey Epstein not found"
    assert epstein.name == "Jeffrey Epstein"
    assert epstein.entity_type == EntityType.PERSON
    
    test_pass(5)
except Exception as e:
    test_fail(5, f"Key entity verification failed: {e}")


test_header("06", "Load relationships")
try:
    assert len(engine.relationships) > 0, "No relationships loaded"
    assert len(engine.relationships) == 2302, f"Expected 2302 relationships, got {len(engine.relationships)}"
    
    # Check relationship type distribution
    traveled_with = [r for r in engine.relationships if r.rel_type == RelationshipType.TRAVELED_WITH]
    assert len(traveled_with) == 1449, f"Expected 1449 traveled_with, got {len(traveled_with)}"
    
    test_pass(6)
except Exception as e:
    test_fail(6, f"Relationship loading failed: {e}")


test_header("07", "Extract network clusters")
try:
    network_data = engine.extract_network_clusters()
    
    assert "clusters" in network_data
    assert "central_nodes" in network_data
    assert "peripheral_nodes" in network_data
    assert "degree_centrality" in network_data
    
    assert len(network_data["clusters"]) > 0, "No clusters found"
    assert len(network_data["central_nodes"]) > 0, "No central nodes identified"
    
    test_pass(7)
except Exception as e:
    test_fail(7, f"Network clustering failed: {e}")


test_header("08", "Verify network centrality calculation")
try:
    degree_centrality = network_data["degree_centrality"]
    
    # Jeffrey Epstein should be highly central
    epstein_degree = degree_centrality.get(1, 0)
    assert epstein_degree > 100, f"Epstein centrality too low: {epstein_degree}"
    
    # Find top central node
    top_node = max(degree_centrality.items(), key=lambda x: x[1])
    assert top_node[1] > 50, "Top node has insufficient connections"
    
    test_pass(8)
except Exception as e:
    test_fail(8, f"Centrality calculation failed: {e}")


# ============================================================================
# PHASE 2: SYSTEMS & STRUCTURES
# ============================================================================

test_header("09", "Identify operational systems")
try:
    systems = engine.identify_systems()
    
    assert len(systems) > 0, "No systems identified"
    
    # Should find at least a financial routing system (shell companies present)
    system_types = [s.system_type for s in systems]
    
    # Check for specific system types
    has_financial = SystemType.FINANCIAL_ROUTING in system_types
    has_social = SystemType.SOCIAL_ACCESS_NETWORK in system_types
    
    assert has_financial or has_social, "No expected systems found"
    
    test_pass(9)
except Exception as e:
    test_fail(9, f"System identification failed: {e}")


test_header("10", "Verify system structure completeness")
try:
    for system in systems:
        assert system.system_id, "System missing ID"
        assert system.name, "System missing name"
        assert system.description, "System missing description"
        assert len(system.components) > 0, f"System {system.name} has no components"
        assert len(system.inputs) > 0, f"System {system.name} has no inputs"
        assert len(system.outputs) > 0, f"System {system.name} has no outputs"
    
    test_pass(10)
except Exception as e:
    test_fail(10, f"System structure validation failed: {e}")


# ============================================================================
# PHASE 3: LANGUAGE PATTERNS (placeholder check)
# ============================================================================

test_header("11", "Extract language patterns (placeholder)")
try:
    language_patterns = engine.extract_language_patterns()
    
    # Expected to be empty placeholder for now
    assert isinstance(language_patterns, list)
    # No assertion on length since this requires full-text corpus
    
    test_pass(11)
except Exception as e:
    test_fail(11, f"Language pattern extraction failed: {e}")


# ============================================================================
# PHASE 4: BEHAVIORAL PATTERNS
# ============================================================================

test_header("12", "Identify behavioral patterns")
try:
    behaviors = engine.identify_behavioral_patterns()
    
    assert len(behaviors) > 0, "No behavioral patterns identified"
    
    # Should have travel patterns (many traveled_with relationships)
    from layer_2_intelligence.onis import PatternType
    travel_patterns = [b for b in behaviors if b.pattern_type == PatternType.TRAVEL]
    
    assert len(travel_patterns) > 0, "No travel patterns identified"
    
    test_pass(12)
except Exception as e:
    test_fail(12, f"Behavioral pattern identification failed: {e}")


test_header("13", "Verify behavioral pattern attributes")
try:
    for pattern in behaviors[:5]:
        assert pattern.pattern_id, "Pattern missing ID"
        assert pattern.name, "Pattern missing name"
        assert pattern.description, "Pattern missing description"
        assert pattern.repeatability > 0, "Pattern has zero repeatability"
        assert pattern.confidence in [ConfidenceLevel.LOW, ConfidenceLevel.MEDIUM, ConfidenceLevel.HIGH]
    
    test_pass(13)
except Exception as e:
    test_fail(13, f"Pattern attribute validation failed: {e}")


# ============================================================================
# PHASE 5: FINANCIAL FLOW ANALYSIS
# ============================================================================

test_header("14", "Analyze financial flows")
try:
    financial_flows = engine.analyze_financial_flows()
    
    # May be empty if no paid_by/funds relationships, but should execute
    assert isinstance(financial_flows, list)
    
    test_pass(14)
except Exception as e:
    test_fail(14, f"Financial flow analysis failed: {e}")


test_header("15", "Verify financial flow structure")
try:
    if financial_flows:
        for flow in financial_flows[:5]:
            assert flow.flow_id, "Flow missing ID"
            assert flow.source_id > 0, "Flow missing source"
            assert flow.target_id > 0, "Flow missing target"
            assert flow.confidence in [ConfidenceLevel.LOW, ConfidenceLevel.MEDIUM, ConfidenceLevel.HIGH]
    
    test_pass(15)
except Exception as e:
    test_fail(15, f"Flow structure validation failed: {e}")


# ============================================================================
# PHASE 6: TACTICS & MECHANISMS
# ============================================================================

test_header("16", "Identify tactical mechanisms")
try:
    tactics = engine.identify_tactics()
    
    assert len(tactics) > 0, "No tactics identified"
    
    # Should have access brokering (high centrality nodes)
    access_tactics = [t for t in tactics if t.tactic_type == TacticType.ACCESS_BROKERING]
    
    assert len(access_tactics) > 0, "No access brokering tactics identified"
    
    test_pass(16)
except Exception as e:
    test_fail(16, f"Tactic identification failed: {e}")


test_header("17", "Verify tactic attributes")
try:
    for tactic in tactics[:5]:
        assert tactic.tactic_id, "Tactic missing ID"
        assert tactic.name, "Tactic missing name"
        assert tactic.description, "Tactic missing description"
        assert tactic.how_it_works, "Tactic missing 'how_it_works'"
        assert 0 <= tactic.effectiveness_score <= 100, "Invalid effectiveness score"
    
    test_pass(17)
except Exception as e:
    test_fail(17, f"Tactic attribute validation failed: {e}")


# ============================================================================
# PHASE 7: SYSTEM SYNTHESIS
# ============================================================================

test_header("18", "Generate system synthesis")
try:
    synthesis = engine.synthesize_system_architecture(
        network_data, systems, tactics, financial_flows
    )
    
    assert "network_architecture" in synthesis
    assert "operational_systems" in synthesis
    assert "financial_architecture" in synthesis
    assert "tactical_mechanisms" in synthesis
    assert "interaction_map" in synthesis
    
    test_pass(18)
except Exception as e:
    test_fail(18, f"System synthesis failed: {e}")


test_header("19", "Verify synthesis completeness")
try:
    net_arch = synthesis["network_architecture"]
    assert net_arch["total_entities"] == 606
    assert net_arch["total_relationships"] == 2302
    
    op_sys = synthesis["operational_systems"]
    assert op_sys["count"] == len(systems)
    
    test_pass(19)
except Exception as e:
    test_fail(19, f"Synthesis validation failed: {e}")


# ============================================================================
# FULL PIPELINE TEST
# ============================================================================

test_header("20", "Run complete analysis pipeline")
try:
    engine2 = ONISEngine()
    result = engine2.run_full_analysis(data_path)
    
    assert result is not None
    assert len(result.entities) == 606
    assert len(result.relationships) == 2302
    assert len(result.systems) > 0
    assert len(result.behaviors) > 0
    assert len(result.tactics) > 0
    assert result.synthesis is not None
    
    test_pass(20)
except Exception as e:
    test_fail(20, f"Full pipeline failed: {e}")


test_header("21", "Validate AnalysisResult summary")
try:
    summary = result.summary()
    
    assert "Entities:" in summary
    assert "Relationships:" in summary
    assert "Systems:" in summary
    assert "Behavioral Patterns:" in summary
    assert "Tactics:" in summary
    
    test_pass(21)
except Exception as e:
    test_fail(21, f"Summary generation failed: {e}")


test_header("22", "Extract high-confidence findings")
try:
    high_conf = result.get_high_confidence_findings()
    
    assert "relationships" in high_conf
    assert "behaviors" in high_conf
    assert "financial_flows" in high_conf
    assert "tactics" in high_conf
    assert "systems" in high_conf
    
    # Should have at least some high-confidence findings
    total_high_conf = sum(len(v) for v in high_conf.values())
    assert total_high_conf > 0, "No high-confidence findings"
    
    test_pass(22)
except Exception as e:
    test_fail(22, f"High-confidence extraction failed: {e}")


# ============================================================================
# AGENT TESTS
# ============================================================================

test_header("23", "Initialize ONISOrchestrator")
try:
    from layer_2_intelligence.onis import ONISOrchestrator
    
    orch = ONISOrchestrator()
    assert orch.engine is not None
    assert orch.entity_agent is not None
    assert orch.network_agent is not None
    assert orch.systems_agent is not None
    assert orch.language_agent is not None
    assert orch.behavior_agent is not None
    assert orch.financial_agent is not None
    assert orch.tactics_agent is not None
    assert orch.synthesis_agent is not None
    
    test_pass(23)
except Exception as e:
    test_fail(23, f"Orchestrator initialization failed: {e}")


test_header("24", "Run orchestrated analysis")
try:
    orch_result = orch.run_full_analysis(data_path)
    
    assert orch_result is not None
    assert len(orch_result.entities) == 606
    assert len(orch_result.relationships) == 2302
    
    test_pass(24)
except Exception as e:
    test_fail(24, f"Orchestrated analysis failed: {e}")


test_header("25", "Generate all agent reports")
try:
    reports = orch.generate_all_reports(orch_result)
    
    assert "entity_summary" in reports
    assert "network_analysis" in reports
    assert "systems_analysis" in reports
    assert "language_analysis" in reports
    assert "behavioral_analysis" in reports
    assert "financial_analysis" in reports
    assert "tactical_analysis" in reports
    assert "executive_summary" in reports
    
    # All reports should be non-empty strings
    for report_name, report_text in reports.items():
        assert isinstance(report_text, str), f"{report_name} is not a string"
        assert len(report_text) > 0, f"{report_name} is empty"
    
    test_pass(25)
except Exception as e:
    test_fail(25, f"Report generation failed: {e}")


# ============================================================================
# FINAL VALIDATION
# ============================================================================

test_header("26", "Verify executive summary format")
try:
    exec_summary = reports["executive_summary"]
    
    assert "ONIS EXECUTIVE SUMMARY" in exec_summary
    assert "NETWORK ARCHITECTURE" in exec_summary
    assert "OPERATIONAL SYSTEMS" in exec_summary
    assert "FINANCIAL ARCHITECTURE" in exec_summary
    assert "TACTICAL MECHANISMS" in exec_summary
    assert "ASSESSMENT" in exec_summary
    
    test_pass(26)
except Exception as e:
    test_fail(26, f"Executive summary validation failed: {e}")


# ============================================================================
# SUCCESS
# ============================================================================

print("\n" + "="*70)
print("ALL TESTS PASSED (26/26)")
print("="*70)
print(f"\nONIS v1.0 — OSINT Network Intelligence System")
print(f"Dataset: {len(result.entities)} entities, {len(result.relationships)} relationships")
print(f"Systems: {len(result.systems)}")
print(f"Behaviors: {len(result.behaviors)}")
print(f"Financial Flows: {len(result.financial_flows)}")
print(f"Tactics: {len(result.tactics)}")
print(f"\nHigh-Confidence Findings: {sum(len(v) for v in result.get_high_confidence_findings().values())}")
print(f"Confidence Gaps: {len(result.confidence_gaps)}")
print("\n" + "-"*70)
print("Executive Summary Preview:")
print("-"*70)
print(exec_summary[:500] + "...\n")
