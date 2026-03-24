"""
Test suite for THINKING_MODULE

Run with: python test_modules.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from THINKING_MODULE import (
    QuantumThinkingModule,
    CriticalThinkingModule,
    LateralThinkingModule,
    SystemsThinkingModule,
    ProbabilisticThinkingModule,
    BinaryThinkingModule,
    RecursiveThinkingModule,
    DialecticalThinkingModule,
    AbductiveThinkingModule,
    AnalogicalThinkingModule,
    ThinkingMeshEngine,
    create_thinking_mesh,
    quick_think
)


def test_quantum_thinking():
    """Test quantum thinking module."""
    print("\n🔬 Testing Quantum Thinking Module...")
    
    quantum = QuantumThinkingModule()
    
    # Test ingestion
    claims = ["AI is beneficial", "AI is dangerous"]
    quantum.ingest(claims)
    assert len(quantum.quantum_beliefs) == 2, "Should have 2 quantum beliefs"
    
    # Test reasoning
    result = quantum.reason()
    assert result.module_name == "QuantumThinking"
    assert len(result.belief_updates) > 0, "Should have belief updates"
    assert len(result.insights) > 0, "Should have insights"
    
    print("   ✅ Quantum thinking tests passed")


def test_critical_thinking():
    """Test critical thinking module."""
    print("\n🔍 Testing Critical Thinking Module...")
    
    critical = CriticalThinkingModule()
    
    # Test with evidence
    input_data = {
        "claims": [{
            "claim": "Test claim",
            "evidence": ["evidence 1", "evidence 2"],
            "source": "peer-reviewed"
        }]
    }
    
    critical.ingest(input_data)
    assert len(critical.evidence_store) > 0, "Should have evidence"
    
    result = critical.reason()
    assert result.module_name == "CriticalThinking"
    assert len(result.belief_updates) > 0, "Should have belief updates"
    
    print("   ✅ Critical thinking tests passed")


def test_lateral_thinking():
    """Test lateral thinking module."""
    print("\n🎨 Testing Lateral Thinking Module...")
    
    lateral = LateralThinkingModule()
    
    problem = "How to solve X?"
    lateral.ingest(problem)
    
    result = lateral.reason()
    assert result.module_name == "LateralThinking"
    assert len(result.insights) > 0, "Should generate creative insights"
    
    print("   ✅ Lateral thinking tests passed")


def test_systems_thinking():
    """Test systems thinking module."""
    print("\n🌐 Testing Systems Thinking Module...")
    
    systems = SystemsThinkingModule()
    
    system_data = {
        "elements": ["A", "B", "C"],
        "connections": [
            {"from": "A", "to": "B", "strength": 0.8},
            {"from": "B", "to": "C", "strength": 0.6}
        ]
    }
    
    systems.ingest(system_data)
    assert len(systems.beliefs) == 3, "Should have 3 system elements"
    assert len(systems.connections) == 2, "Should have 2 connections"
    
    result = systems.reason()
    assert result.module_name == "SystemsThinking"
    
    print("   ✅ Systems thinking tests passed")


def test_probabilistic_thinking():
    """Test probabilistic thinking module."""
    print("\n📊 Testing Probabilistic Thinking Module...")
    
    prob = ProbabilisticThinkingModule()
    
    hypotheses = {
        "Hypothesis A": {"prior": 0.6},
        "Hypothesis B": {"prior": 0.4}
    }
    
    prob.ingest(hypotheses)
    assert len(prob.priors) == 2, "Should have 2 priors"
    
    result = prob.reason()
    assert result.module_name == "ProbabilisticThinking"
    assert len(result.belief_updates) == 2, "Should have posterior updates"
    
    print("   ✅ Probabilistic thinking tests passed")


def test_mesh_engine():
    """Test thinking mesh engine."""
    print("\n🔀 Testing Mesh Engine...")
    
    # Test creation
    mesh = create_thinking_mesh("quantum", "critical")
    assert len(mesh.modules) == 2, "Should have 2 modules"
    
    # Test ingestion
    mesh.ingest_all("Test input")
    
    # Test parallel execution
    result = mesh.reason_mesh(execution_mode="parallel")
    assert result.module_name == "MeshEngine"
    assert len(result.belief_updates) >= 0, "Should have fused beliefs"
    
    # Test sequential execution
    result_seq = mesh.reason_mesh(execution_mode="sequential")
    assert result_seq.metadata["execution_mode"] == "sequential"
    
    # Test statistics
    stats = mesh.get_statistics()
    assert stats["total_executions"] >= 2, "Should have execution history"
    
    print("   ✅ Mesh engine tests passed")


def test_fusion_strategies():
    """Test different fusion strategies."""
    print("\n⚖️  Testing Fusion Strategies...")
    
    strategies = ["weighted_average", "max_confidence", "min_confidence", "consensus"]
    
    for strategy in strategies:
        mesh = create_thinking_mesh("quantum", "critical", fusion_strategy=strategy)
        mesh.ingest_all("Test")
        result = mesh.reason_mesh()
        assert result.metadata["fusion_strategy"] == strategy
    
    print("   ✅ Fusion strategy tests passed")


def test_quick_think():
    """Test quick_think helper function."""
    print("\n⚡ Testing Quick Think Helper...")
    
    result = quick_think("Test input", "quantum")
    assert isinstance(result, dict), "Should return dictionary"
    assert "belief_updates" in result, "Should have belief updates"
    assert "insights" in result, "Should have insights"
    
    print("   ✅ Quick think tests passed")


def test_belief_updates():
    """Test belief update mechanism."""
    print("\n📊 Testing Belief Updates...")
    
    quantum = QuantumThinkingModule()
    
    # Test adding belief
    quantum.update_belief("Test claim", 0.5, ["evidence"])
    assert "Test claim" in quantum.beliefs
    assert quantum.beliefs["Test claim"].confidence == 0.5
    
    # Test updating belief
    quantum.update_belief("Test claim", 0.2, ["more evidence"])
    assert quantum.beliefs["Test claim"].confidence == 0.7
    assert len(quantum.beliefs["Test claim"].evidence) == 2
    
    print("   ✅ Belief update tests passed")


def test_export_import():
    """Test module state export."""
    print("\n💾 Testing Export/Import...")
    
    quantum = QuantumThinkingModule()
    quantum.ingest(["Claim A", "Claim B"])
    quantum.reason()
    
    # Export state
    state = quantum.export()
    assert "name" in state
    assert "beliefs" in state
    assert "parameters" in state
    assert "quantum_states" in state
    
    print("   ✅ Export tests passed")


def test_contradiction_detection():
    """Test contradiction detection."""
    print("\n⚠️  Testing Contradiction Detection...")
    
    critical = CriticalThinkingModule()
    
    input_data = {
        "claims": [
            {
                "claim": "The sky is blue",
                "evidence": ["observation"],
                "source": "verified"
            },
            {
                "claim": "The sky is not blue",
                "evidence": ["claim"],
                "source": "unverified"
            }
        ]
    }
    
    critical.ingest(input_data)
    result = critical.reason()
    
    # Should detect contradiction
    assert len(result.contradictions) > 0 or len(result.insights) > 0
    
    print("   ✅ Contradiction detection tests passed")


def test_mesh_weight_adjustment():
    """Test mesh weight adjustment."""
    print("\n⚖️  Testing Mesh Weight Adjustment...")
    
    mesh = create_thinking_mesh("quantum", "critical")
    
    # Get initial weights
    initial_weights = mesh.module_weights.copy()
    
    # Adjust weights based on feedback
    mesh.adjust_weights_by_performance({
        "QuantumThinking": 0.8,  # High performance
        "CriticalThinking": 0.4   # Lower performance
    })
    
    # Check weights changed
    assert mesh.module_weights["QuantumThinking"] > mesh.module_weights["CriticalThinking"]
    
    print("   ✅ Weight adjustment tests passed")


def test_binary_thinking():
    """Test binary thinking module."""
    print("\n⚫ Testing Binary Thinking Module...")
    
    binary = BinaryThinkingModule()
    
    # Test classification
    binary.ingest({"claims": [{"claim": "2 + 2 = 4", "confidence": 0.99}]})
    result = binary.reason()
    assert len(result.belief_updates) > 0
    assert any(v > 0.5 for v in result.belief_updates.values())  # At least one true value
    
    # Test logic operations
    binary.ingest({"claims": [
        {"claim": "A is true", "confidence": 0.9},
        {"claim": "B is false", "confidence": 0.1}
    ]})
    result = binary.reason()
    assert len(result.insights) > 0
    
    print("   ✅ Binary thinking tests passed")


def test_recursive_thinking():
    """Test recursive thinking module."""
    print("\n🔄 Testing Recursive Thinking Module...")
    
    recursive = RecursiveThinkingModule()
    
    recursive.ingest("What is the nature of self-reference?")
    result = recursive.reason()
    assert result.module_name == "RecursiveThinking"
    assert len(result.insights) > 0
    
    print("   ✅ Recursive thinking tests passed")


def test_dialectical_thinking():
    """Test dialectical thinking module."""
    print("\n⚖️ Testing Dialectical Thinking Module...")
    
    dialectical = DialecticalThinkingModule()
    
    dialectical.ingest("Freedom vs Security")
    result = dialectical.reason()
    assert result.module_name == "DialecticalThinking"
    assert len(result.contradictions) >= 0  # May or may not have contradictions
    assert len(result.insights) > 0
    
    print("   ✅ Dialectical thinking tests passed")


def test_abductive_thinking():
    """Test abductive thinking module."""
    print("\n🔎 Testing Abductive Thinking Module...")
    
    abductive = AbductiveThinkingModule()
    
    abductive.ingest("The lights are out. What explains this?")
    result = abductive.reason()
    assert result.module_name == "AbductiveThinking"
    assert len(result.insights) > 0
    
    print("   ✅ Abductive thinking tests passed")


def test_analogical_thinking():
    """Test analogical thinking module."""
    print("\n🔗 Testing Analogical Thinking Module...")
    
    analogical = AnalogicalThinkingModule()
    
    analogical.ingest("Managing a project is like...")
    result = analogical.reason()
    assert result.module_name == "AnalogicalThinking"
    assert len(result.insights) > 0
    
    print("   ✅ Analogical thinking tests passed")


def run_all_tests():
    """Run all test suites."""
    print("\n" + "=" * 80)
    print("THINKING MODULE - TEST SUITE")
    print("=" * 80)
    
    try:
        # Original 5 thinking types
        test_quantum_thinking()
        test_critical_thinking()
        test_lateral_thinking()
        test_systems_thinking()
        test_probabilistic_thinking()
        
        # Extended 5 thinking types
        test_binary_thinking()
        test_recursive_thinking()
        test_dialectical_thinking()
        test_abductive_thinking()
        test_analogical_thinking()
        
        # Mesh engine and utilities
        test_mesh_engine()
        test_fusion_strategies()
        test_quick_think()
        test_belief_updates()
        test_export_import()
        test_contradiction_detection()
        test_mesh_weight_adjustment()
        
        print("\n" + "=" * 80)
        print("✅ ALL TESTS PASSED! (17 test suites)")
        print("=" * 80)
        return True
        
    except AssertionError as e:
        print("\n" + "=" * 80)
        print(f"❌ TEST FAILED: {str(e)}")
        print("=" * 80)
        return False
    except Exception as e:
        print("\n" + "=" * 80)
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        print("=" * 80)
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
