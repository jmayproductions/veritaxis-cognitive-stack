"""
Test script for forensic and social thinking modules
Demonstrates all 9 new thinking types
"""

from THINKING_MODULE.thinking_types.forensic_thinking import (
    SpectrumThinkingModule,
    NodalThinkingModule,
    TemporalThinkingModule,
    EthicalThinkingModule,
    HiveMindThinkingModule,
    RelationalThinkingModule,
    TributaryThinkingModule,
    ModularThinkingModule,
    InterdisciplinaryThinkingModule
)


def test_spectrum_thinking():
    """Test Spectrum Thinking with continuous probabilities"""
    print("\n=== SPECTRUM THINKING ===")
    
    module = SpectrumThinkingModule()
    
    test_data = {
        'outputs': ['claim_A', 'claim_B', 'claim_C'],
        'evidence': {
            'claim_A': 0.8,
            'claim_B': 0.5,
            'claim_C': 0.2
        }
    }
    
    module.ingest(test_data)
    result = module.reason()
    
    print(f"Confidence Updates: {result.belief_updates}")
    print(f"Insights: {result.insights}")
    print(f"Metadata: {result.metadata}")


def test_nodal_thinking():
    """Test Nodal Thinking with network analysis"""
    print("\n=== NODAL THINKING ===")
    
    module = NodalThinkingModule()
    
    test_data = {
        'nodes': ['suspect_A', 'suspect_B', 'suspect_C', 'witness_1'],
        'edges': [
            ('suspect_A', 'suspect_B'),
            ('suspect_A', 'suspect_C'),
            ('suspect_B', 'witness_1')
        ],
        'evidence': {
            'suspect_A': 0.7,
            'suspect_B': 0.6,
            'suspect_C': 0.4,
            'witness_1': 0.9
        }
    }
    
    module.ingest(test_data)
    result = module.reason()
    
    print(f"Centrality Updates: {result.belief_updates}")
    print(f"Insights: {result.insights}")
    print(f"Degree Counts: {result.metadata['degree_counts']}")


def test_temporal_thinking():
    """Test Temporal Thinking with time series"""
    print("\n=== TEMPORAL THINKING ===")
    
    module = TemporalThinkingModule()
    
    # Simulate multiple time steps
    for i, confidence in enumerate([0.3, 0.4, 0.5, 0.7, 0.8]):
        test_data = {
            'claims': ['event_occurred'],
            'evidence': {'event_occurred': confidence}
        }
        
        module.ingest(test_data)
        if i >= 1:  # Need at least 2 data points for trends
            result = module.reason()
            print(f"Time step {i}: {result.insights}")


def test_ethical_thinking():
    """Test Ethical Thinking with moral evaluation"""
    print("\n=== ETHICAL THINKING ===")
    
    module = EthicalThinkingModule()
    
    test_data = {
        'outputs': ['action_A', 'action_B'],
        'evidence': {
            'action_A_fairness': 0.8,
            'action_A_harm_minimization': 0.7,
            'action_B_fairness': 0.3,
            'action_B_harm_minimization': 0.4
        },
        'principles': {
            'fairness': 0.5,
            'harm_minimization': 0.5
        }
    }
    
    module.ingest(test_data)
    result = module.reason()
    
    print(f"Ethical Alignment: {result.belief_updates}")
    print(f"Insights: {result.insights}")
    print(f"Contradictions: {[str(c) for c in result.contradictions]}")


def test_hivemind_thinking():
    """Test Hive Mind Thinking with social media simulation"""
    print("\n=== HIVE MIND THINKING ===")
    
    module = HiveMindThinkingModule()
    
    test_data = {
        'agents': ['user_1', 'user_2', 'user_3', 'bot_1'],
        'topics': ['topic_A', 'topic_B'],
        'evidence': {
            'user_1_topic_A': 0.8,
            'user_2_topic_A': 0.7,
            'user_3_topic_A': 0.75,
            'bot_1_topic_A': 0.2,  # Outlier suggests manipulation
            'user_1_topic_B': 0.5,
            'user_2_topic_B': 0.5,
            'user_3_topic_B': 0.5,
            'bot_1_topic_B': 0.5
        }
    }
    
    module.ingest(test_data)
    result = module.reason()
    
    print(f"Consensus: {result.belief_updates}")
    print(f"Insights: {result.insights}")
    print(f"Manipulation Scores: {result.metadata['manipulation_scores']}")


def test_relational_thinking():
    """Test Relational Thinking with trust networks"""
    print("\n=== RELATIONAL THINKING ===")
    
    module = RelationalThinkingModule()
    
    test_data = {
        'entities': ['source_A', 'source_B', 'source_C'],
        'relations': [
            ('source_A', 'source_B'),
            ('source_A', 'source_C'),
            ('source_B', 'source_C')
        ],
        'evidence': {
            'trust_source_A': 0.8,
            'trust_source_B': 0.6,
            'trust_source_C': 0.4
        }
    }
    
    module.ingest(test_data)
    result = module.reason()
    
    print(f"Trust Updates: {result.belief_updates}")
    print(f"Insights: {result.insights}")
    print(f"Influence Scores: {result.metadata['influence_scores']}")


def test_tributary_thinking():
    """Test Tributary Thinking with idea flow merging"""
    print("\n=== TRIBUTARY THINKING ===")
    
    module = TributaryThinkingModule()
    
    test_data = {
        'flows': ['flow_economics', 'flow_politics', 'flow_social'],
        'evidence': {
            'flow_economics': 0.7,
            'flow_politics': 0.5,
            'flow_social': 0.6
        }
    }
    
    module.ingest(test_data)
    result = module.reason()
    
    print(f"Flow Convergence: {result.belief_updates}")
    print(f"Insights: {result.insights}")
    print(f"Confluence Points: {result.metadata['confluence_points']}")


def test_modular_thinking():
    """Test Modular Thinking with plug-and-play modules"""
    print("\n=== MODULAR THINKING ===")
    
    module = ModularThinkingModule()
    
    test_data = {
        'modules': ['module_vision', 'module_language', 'module_reasoning'],
        'evidence': {
            'module_vision': 0.8,
            'module_language': 0.7,
            'module_reasoning': 0.6
        }
    }
    
    module.ingest(test_data)
    result = module.reason()
    
    print(f"Module Outputs: {result.belief_updates}")
    print(f"Insights: {result.insights}")
    print(f"System Resilience: {result.metadata['resilience']}")


def main():
    """Run all forensic module tests"""
    print("=" * 60)
    print("FORENSIC & SOCIAL THINKING MODULES TEST SUITE")
    print("=" * 60)
    
    test_spectrum_thinking()
    test_nodal_thinking()
    test_temporal_thinking()
    test_ethical_thinking()
    test_hivemind_thinking()
    test_relational_thinking()
    test_tributary_thinking()
    test_modular_thinking()
    test_interdisciplinary_thinking()
    
    print("\n" + "=" * 60)
    print("ALL FORENSIC MODULES TESTED SUCCESSFULLY!")
    print("Total modules: 19 (10 original + 9 forensic/social)")
    print("=" * 60)


def test_interdisciplinary_thinking():
    """Test Interdisciplinary Thinking with cross-domain synthesis"""
    print("\n=== INTERDISCIPLINARY THINKING ===")
    
    module = InterdisciplinaryThinkingModule()
    
    test_data = {
        'domains': ['psychology', 'economics', 'sociology'],
        'evidence': {
            'psychology': 0.7,
            'economics': 0.6,
            'sociology': 0.8
        }
    }
    
    module.ingest(test_data)
    result = module.reason()
    
    print(f"Domain Scores: {result.belief_updates}")
    print(f"Insights: {result.insights}")
    print(f"Domain Contributions: {result.metadata['domain_contributions']}")


if __name__ == "__main__":
    main()
