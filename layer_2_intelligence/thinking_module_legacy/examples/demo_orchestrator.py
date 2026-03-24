"""
Demonstration of the Thinking Mesh Orchestrator with all 22 modules
"""

import sys
sys.path.insert(0, 'S:\\Stack Template\\Modules')

from THINKING_MODULE.core.orchestrator import ThinkingMeshOrchestrator


def demo_basic_orchestration():
    """Basic orchestration with auto-routing"""
    print("\n" + "="*80)
    print("DEMO 1: Basic Orchestration with Auto-Routing")
    print("="*80 + "\n")
    
    orchestrator = ThinkingMeshOrchestrator()
    
    # Simple text input - should activate foundational modules
    input_data = "The new AI system shows promising results but raises ethical concerns"
    
    result = orchestrator.run_forensic_analysis(
        input_data=input_data,
        context={'ethical_analysis': True}
    )
    
    print(result.metadata['report'])
    

def demo_network_analysis():
    """Network analysis with specific modules"""
    print("\n" + "="*80)
    print("DEMO 2: Social Network Manipulation Detection")
    print("="*80 + "\n")
    
    orchestrator = ThinkingMeshOrchestrator()
    
    # Network data with potential bot activity
    input_data = {
        'nodes': ['user1', 'user2', 'bot1', 'user3'],
        'edges': [
            ('user1', 'user2'),
            ('bot1', 'user2'),
            ('bot1', 'user3'),
            ('user2', 'user3')
        ],
        'agents': ['user1', 'user2', 'user3'],
        'topics': ['news', 'politics'],
        'principles': {'fairness': 0.9, 'transparency': 0.8}
    }
    
    evidence = {
        'user1': 0.8,
        'user2': 0.7,
        'bot1': 0.3,  # Low credibility
        'user3': 0.75,
        'user1_news': 0.7,
        'bot1_politics': 0.9  # High activity on sensitive topic
    }
    
    result = orchestrator.run_forensic_analysis(
        input_data=input_data,
        context={'ethical_analysis': True, 'adversarial_mode': True}
    )
    
    print(result.metadata['report'])
    print(f"\n🎯 Manipulation Detection: {result.manipulation_score:.3f}")
    print(f"🔗 Network Coherence: {result.coherence_score:.3f}")


def demo_temporal_causal_analysis():
    """Time-series causal analysis"""
    print("\n" + "="*80)
    print("DEMO 3: Temporal-Causal Event Analysis")
    print("="*80 + "\n")
    
    orchestrator = ThinkingMeshOrchestrator()
    
    # Time series with causal relationships
    input_data = {
        'events': ['policy_change', 'market_reaction', 'public_sentiment'],
        'time_series': [
            {'event': 'policy_change', 'time': 0, 'confidence': 0.9},
            {'event': 'market_reaction', 'time': 1, 'confidence': 0.7},
            {'event': 'public_sentiment', 'time': 2, 'confidence': 0.6}
        ],
        'claims': [
            ('policy_change', 'market_reaction'),
            ('market_reaction', 'public_sentiment')
        ]
    }
    
    evidence = {
        'policy_change': 0.9,
        'market_reaction': 0.7,
        'public_sentiment': 0.6,
        'policy_change->market_reaction': 0.8,
        'market_reaction->public_sentiment': 0.65
    }
    
    result = orchestrator.run_forensic_analysis(
        input_data=input_data,
        modules_to_use=['temporal', 'causal', 'probabilistic', 'critical']
    )
    
    print(result.metadata['report'])


def demo_ethical_adversarial():
    """Ethical evaluation with adversarial testing"""
    print("\n" + "="*80)
    print("DEMO 4: Ethical AI System Evaluation with Adversarial Testing")
    print("="*80 + "\n")
    
    orchestrator = ThinkingMeshOrchestrator()
    
    # AI system evaluation data
    input_data = {
        'outputs': ['decision_1', 'decision_2', 'decision_3'],
        'principles': {
            'fairness': 0.95,
            'transparency': 0.85,
            'accountability': 0.90
        },
        'adversarial_inputs': {
            'decision_1': 0.8,  # Robust
            'decision_2': 0.4,  # Vulnerable
            'decision_3': 0.7
        }
    }
    
    evidence = {
        'decision_1': 0.85,
        'decision_2': 0.60,
        'decision_3': 0.75,
        'decision_1_fairness': 0.9,
        'decision_2_fairness': 0.5,  # Ethical concern
        'decision_3_fairness': 0.8
    }
    
    result = orchestrator.run_forensic_analysis(
        input_data=input_data,
        context={'ethical_analysis': True, 'adversarial_mode': True}
    )
    
    print(result.metadata['report'])
    print(f"\n⚖️ Ethical Alignment: {1 - result.manipulation_score:.3f}")
    print(f"🛡️ Adversarial Robustness: {result.coherence_score:.3f}")


def demo_full_forensic_pipeline():
    """Complete forensic analysis using all 22 modules"""
    print("\n" + "="*80)
    print("DEMO 5: Complete Forensic Analysis - All 22 Modules")
    print("="*80 + "\n")
    
    orchestrator = ThinkingMeshOrchestrator()
    
    # Complex forensic scenario
    input_data = {
        'claim': 'The social media campaign authentically represents public opinion',
        'nodes': ['influencer1', 'bot_net', 'user_group', 'media_outlet'],
        'edges': [
            ('bot_net', 'influencer1'),
            ('bot_net', 'user_group'),
            ('influencer1', 'media_outlet')
        ],
        'agents': ['influencer1', 'user_group', 'media_outlet'],
        'topics': ['policy', 'election'],
        'time_series': [
            {'event': 'campaign_start', 'time': 0, 'confidence': 0.9},
            {'event': 'bot_amplification', 'time': 1, 'confidence': 0.7},
            {'event': 'media_coverage', 'time': 2, 'confidence': 0.8}
        ],
        'claims': [
            ('campaign_start', 'bot_amplification'),
            ('bot_amplification', 'media_coverage')
        ],
        'principles': {
            'fairness': 0.9,
            'transparency': 0.85,
            'authenticity': 0.95
        },
        'domains': ['social_media', 'politics', 'data_science']
    }
    
    evidence = {
        'influencer1': 0.7,
        'bot_net': 0.2,  # Known bot network
        'user_group': 0.75,
        'media_outlet': 0.85,
        'campaign_authenticity': 0.3,  # Low authenticity
        'bot_amplification': 0.8,  # High bot activity
        'organic_engagement': 0.4  # Low organic reach
    }
    
    # Use ALL 22 modules
    all_modules = [
        'quantum', 'critical', 'lateral', 'systems', 'probabilistic',
        'binary', 'recursive', 'dialectical', 'abductive', 'analogical',
        'spectrum', 'nodal', 'temporal', 'ethical', 'hive_mind',
        'relational', 'tributary', 'modular', 'interdisciplinary',
        'causal', 'adversarial', 'reflexive'
    ]
    
    result = orchestrator.run_forensic_analysis(
        input_data=input_data,
        context={
            'ethical_analysis': True,
            'adversarial_mode': True,
            'systems_analysis': True,
            'creative_mode': False
        },
        modules_to_use=all_modules
    )
    
    print(result.metadata['report'])
    
    print(f"\n🎯 FORENSIC SUMMARY:")
    print(f"  • Manipulation Detection: {result.manipulation_score:.3f} {'⚠️ HIGH' if result.manipulation_score > 0.2 else '✓ LOW'}")
    print(f"  • System Coherence: {result.coherence_score:.3f} {'✓ HIGH' if result.coherence_score > 0.85 else '⚠️ LOW'}")
    print(f"  • Active Modules: {len(result.metadata['active_modules'])}/22")
    print(f"  • Insights Generated: {len(result.insights)}")
    print(f"  • Contradictions Found: {len(result.contradictions)}")
    
    # Show top weighted modules
    print(f"\n🏆 TOP 5 CONTRIBUTING MODULES:")
    sorted_weights = sorted(result.module_weights.items(), 
                          key=lambda x: x[1], reverse=True)
    for i, (module, weight) in enumerate(sorted_weights[:5], 1):
        print(f"  {i}. {module}: {weight:.4f}")


if __name__ == "__main__":
    print("\n🚀 THINKING MESH ORCHESTRATOR DEMONSTRATIONS")
    print("Coordinating all 22 thinking modules for forensic analysis")
    
    demo_basic_orchestration()
    demo_network_analysis()
    demo_temporal_causal_analysis()
    demo_ethical_adversarial()
    demo_full_forensic_pipeline()
    
    print("\n\n✅ All demonstrations complete!")
    print("="*80)
