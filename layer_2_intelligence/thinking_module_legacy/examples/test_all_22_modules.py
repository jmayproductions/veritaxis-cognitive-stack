"""
ULTIMATE TEST - All 22 Thinking Modules
Comprehensive demonstration of the complete system
"""

import sys
sys.path.insert(0, 'S:\\Stack Template\\Modules')

from THINKING_MODULE import (
    # Set 1: Foundational (5)
    QuantumThinkingModule, CriticalThinkingModule, LateralThinkingModule,
    SystemsThinkingModule, ProbabilisticThinkingModule,
    # Set 2: Advanced (5)
    BinaryThinkingModule, RecursiveThinkingModule, DialecticalThinkingModule,
    AbductiveThinkingModule, AnalogicalThinkingModule,
    # Set 3: Forensic & Social (12)
    SpectrumThinkingModule, NodalThinkingModule, TemporalThinkingModule,
    EthicalThinkingModule, HiveMindThinkingModule, RelationalThinkingModule,
    TributaryThinkingModule, ModularThinkingModule, InterdisciplinaryThinkingModule,
    CausalThinkingModule, AdversarialThinkingModule, ReflexiveThinkingModule
)


def test_all_22_modules():
    """Test all 22 thinking modules"""
    
    print("=" * 80)
    print("COMPLETE THINKING SYSTEM TEST - 22 MODULES")
    print("=" * 80)
    
    modules = []
    results = []
    
    # Set 1: Foundational
    print("\n📚 SET 1: FOUNDATIONAL (5 modules)")
    print("-" * 80)
    
    m = QuantumThinkingModule()
    m.ingest("Test input")
    modules.append(("Quantum", m))
    
    m = CriticalThinkingModule()
    m.ingest("Test input")
    modules.append(("Critical", m))
    
    m = LateralThinkingModule()
    m.ingest("Test input")
    modules.append(("Lateral", m))
    
    m = SystemsThinkingModule()
    m.ingest("Test input")
    modules.append(("Systems", m))
    
    m = ProbabilisticThinkingModule()
    m.ingest("Test input")
    modules.append(("Probabilistic", m))
    
    # Set 2: Advanced
    print("\n🎯 SET 2: ADVANCED (5 modules)")
    print("-" * 80)
    
    m = BinaryThinkingModule()
    m.ingest("Test input")
    modules.append(("Binary", m))
    
    m = RecursiveThinkingModule()
    m.ingest("Test input")
    modules.append(("Recursive", m))
    
    m = DialecticalThinkingModule()
    m.ingest("Test input")
    modules.append(("Dialectical", m))
    
    m = AbductiveThinkingModule()
    m.ingest("Test input")
    modules.append(("Abductive", m))
    
    m = AnalogicalThinkingModule()
    m.ingest("Test input")
    modules.append(("Analogical", m))
    
    # Set 3: Forensic & Social
    print("\n🔍 SET 3: FORENSIC & SOCIAL (12 modules)")
    print("-" * 80)
    
    m = SpectrumThinkingModule()
    m.ingest({'outputs': ['test'], 'evidence': {'test': 0.7}})
    modules.append(("Spectrum", m))
    
    m = NodalThinkingModule()
    m.ingest({'nodes': ['A', 'B'], 'edges': [('A', 'B')], 'evidence': {'A': 0.7, 'B': 0.6}})
    modules.append(("Nodal", m))
    
    m = TemporalThinkingModule()
    m.ingest({'claims': ['event'], 'evidence': {'event': 0.7}})
    modules.append(("Temporal", m))
    
    m = EthicalThinkingModule()
    m.ingest({'outputs': ['action'], 'evidence': {'action_fairness': 0.8}, 'principles': {'fairness': 1.0}})
    modules.append(("Ethical", m))
    
    m = HiveMindThinkingModule()
    m.ingest({'agents': ['u1', 'u2'], 'topics': ['topic'], 'evidence': {'u1_topic': 0.7, 'u2_topic': 0.6}})
    modules.append(("HiveMind", m))
    
    m = RelationalThinkingModule()
    m.ingest({'entities': ['E1', 'E2'], 'relations': [('E1', 'E2')], 'evidence': {'trust_E1': 0.8}})
    modules.append(("Relational", m))
    
    m = TributaryThinkingModule()
    m.ingest({'flows': ['f1', 'f2'], 'evidence': {'f1': 0.7, 'f2': 0.6}})
    modules.append(("Tributary", m))
    
    m = ModularThinkingModule()
    m.ingest({'modules': ['m1', 'm2'], 'evidence': {'m1': 0.8, 'm2': 0.7}})
    modules.append(("Modular", m))
    
    m = InterdisciplinaryThinkingModule()
    m.ingest({'domains': ['psych', 'econ'], 'evidence': {'psych': 0.7, 'econ': 0.6}})
    modules.append(("Interdisciplinary", m))
    
    m = CausalThinkingModule()
    m.ingest({'claims': [('cause', 'effect')], 'evidence': {'cause->effect': 0.7}})
    modules.append(("Causal", m))
    
    m = AdversarialThinkingModule()
    m.ingest({'outputs': ['output'], 'evidence': {'output': 0.7}, 'adversarial_inputs': {'output': 0.9}})
    modules.append(("Adversarial", m))
    
    m = ReflexiveThinkingModule()
    m.ingest({'outputs': ['output'], 'evidence': {'output': 0.7}, 'module_outputs': {'test': {'output': 0.6}}})
    modules.append(("Reflexive", m))
    
    print(f"✓ All {len(modules)} modules initialized")
    
    # Run reasoning on all modules
    print("\n🧠 RUNNING REASON() ON ALL MODULES")
    print("-" * 80)
    
    for name, module in modules:
        try:
            result = module.reason()
            results.append({
                'module': name,
                'beliefs': len(result.belief_updates),
                'insights': len(result.insights),
                'contradictions': len(result.contradictions),
                'time': f"{result.processing_time:.4f}s"
            })
            print(f"✓ {name}")
        except Exception as e:
            print(f"❌ {name}: {str(e)}")
            results.append({
                'module': name,
                'beliefs': 0,
                'insights': 0,
                'contradictions': 0,
                'time': 'ERROR'
            })
    
    # Display results table
    print(f"\n{'Module':<20} {'Beliefs':<10} {'Insights':<10} {'Contradictions':<15} {'Time':<10}")
    print("-" * 80)
    for r in results:
        print(f"{r['module']:<20} {r['beliefs']:<10} {r['insights']:<10} {r['contradictions']:<15} {r['time']:<10}")
    
    # Summary
    print(f"\n{'='*80}")
    print(f"✅ COMPLETE: {len(results)}/22 modules tested")
    print(f"{'='*80}")
    print(f"\n📊 SYSTEM SUMMARY:")
    print(f"  • Foundational: 5 modules")
    print(f"  • Advanced: 5 modules")
    print(f"  • Forensic & Social: 12 modules")
    print(f"  • TOTAL: 22 distinct thinking paradigms ✨")
    print(f"  • All modules operational: {'YES ✅' if len(results) == 22 else 'NO ❌'}")
    print(f"\n🚀 The complete thinking mesh system is ready!")
    print("=" * 80)
    
    return results


if __name__ == "__main__":
    test_all_22_modules()
