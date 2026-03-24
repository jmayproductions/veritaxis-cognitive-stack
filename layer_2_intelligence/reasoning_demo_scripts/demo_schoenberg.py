"""
Schoenberg Logic System - Interactive Demo
Demonstrates all major capabilities with real examples
"""

def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(f"  {text}")
    print("=" * 70 + "\n")


def demo_theme_development():
    """Demonstrate theme development"""
    from schoenberg_logic import develop_theme, apply_variation
    
    print_header("THEME DEVELOPMENT DEMONSTRATION")
    
    # Create a simple motif
    print("Original Motif:")
    print("  Notes: C - D - E - G")
    print("  Rhythm: ♩ ♩ ♪♪ (quarter, quarter, two eighths)")
    print()
    
    # Develop it
    print("Applying variations: rhythmic, retrograde, inversion")
    variations = develop_theme(
        notes=['C', 'D', 'E', 'G'],
        rhythm=[0.25, 0.25, 0.5, 0.5],
        variation_types=['rhythmic', 'retrograde', 'inversion']
    )
    
    print()
    for i, var in enumerate(variations):
        if i == 0:
            print(f"Original:     {var['notes']} | rhythm={var['rhythm']}")
        elif i == 1:
            print(f"Rhythmic:     {var['notes']} | rhythm={var['rhythm']}")
        elif i == 2:
            print(f"Retrograde:   {var['notes']} | rhythm={var['rhythm']}")
        elif i == 3:
            print(f"Inversion:    {var['notes']} | rhythm={var['rhythm']}")
    
    # Single variation example
    print("\n" + "-" * 70)
    print("\nSingle Variation Application:")
    motif = {'notes': ['C', 'E', 'G', 'C'], 'rhythm': [0.25, 0.25, 0.25, 0.25]}
    
    print(f"  Original:    {motif['notes']}")
    
    retrograde = apply_variation(motif, 'retrograde')
    print(f"  Retrograde:  {retrograde['notes']}")
    
    transposed = apply_variation(motif, 'transposition')
    print(f"  Transposed:  {transposed['notes']}")


def demo_harmonic_analysis():
    """Demonstrate harmonic analysis"""
    from schoenberg_logic import analyze_harmony
    from schoenberg_logic.harmonic_analysis import suggest_progression
    
    print_header("HARMONIC ANALYSIS DEMONSTRATION")
    
    # Analyze a progression
    progression = ['C', 'Am', 'F', 'G', 'C']
    print(f"Analyzing progression: {' → '.join(progression)}")
    print()
    
    analysis = analyze_harmony(progression, key='C')
    
    print("Chord Analysis:")
    for chord_analysis in analysis['chords']:
        print(f"  {chord_analysis['chord_symbol']:6s} - "
              f"{chord_analysis['quality']:15s} "
              f"({chord_analysis['function']})")
    
    print("\nProgression Transitions:")
    for trans in analysis['transitions']:
        strength = trans['strength'].upper()
        print(f"  {trans['from']:4s} → {trans['to']:4s}  [{strength}]", end="")
        if trans['comments']:
            print(f"  - {trans['comments'][0]}")
        else:
            print()
    
    print(f"\nOverall Strength: {analysis['overall_strength'].upper()}")
    print(f"Functional Harmony: {'Yes' if analysis['functional_harmony'] else 'No'}")
    
    # Progression suggestion
    print("\n" + "-" * 70)
    print("\nProgression Suggestion:")
    suggested = suggest_progression('C', length=4, key='C')
    print(f"  Starting from C: {' → '.join(suggested)}")


def demo_form_construction():
    """Demonstrate form construction"""
    from schoenberg_logic import construct_form, validate_structure
    
    print_header("FORM CONSTRUCTION DEMONSTRATION")
    
    # Ternary form
    print("Constructing Ternary Form (ABA):")
    print("  Total: 48 measures in C major")
    print()
    
    ternary = construct_form('ternary', total_measures=48, key='C')
    
    for section in ternary:
        print(f"  Section {section['label']:2s}: "
              f"{section['measures']:2d} measures in {section['key']:2s}  "
              f"({section['character']})")
    
    total = sum(s['measures'] for s in ternary)
    print(f"\n  Total: {total} measures")
    
    # Binary form
    print("\n" + "-" * 70)
    print("\nConstructing Binary Form (AB):")
    print("  Total: 32 measures in C major")
    print()
    
    binary = construct_form('binary', total_measures=32, key='C')
    
    for section in binary:
        print(f"  Section {section['label']:2s}: "
              f"{section['measures']:2d} measures in {section['key']:2s}  "
              f"({section['character']})")
    
    # Rondo form
    print("\n" + "-" * 70)
    print("\nConstructing Rondo Form (ABACA):")
    print("  Total: 64 measures in C major")
    print()
    
    rondo = construct_form('rondo', total_measures=64, key='C')
    
    for section in rondo:
        print(f"  Section {section['label']:2s}: "
              f"{section['measures']:2d} measures in {section['key']:10s}  "
              f"({section['character']})")
    
    # Validation
    print("\n" + "-" * 70)
    print("\nForm Validation:")
    validation = validate_structure(ternary, total_measures=48)
    print(f"  Valid: {validation['valid']}")
    print(f"  Warnings: {len(validation['warnings'])}")
    print(f"  Suggestions: {len(validation['suggestions'])}")
    
    if validation['warnings']:
        print("\n  Warnings:")
        for w in validation['warnings']:
            print(f"    - {w}")
    
    if validation['suggestions']:
        print("\n  Suggestions:")
        for s in validation['suggestions']:
            print(f"    - {s}")


def demo_complete_workflow():
    """Demonstrate a complete compositional workflow"""
    from schoenberg_logic import develop_theme, analyze_harmony, construct_form
    
    print_header("COMPLETE COMPOSITIONAL WORKFLOW")
    
    print("Step 1: Create Initial Theme")
    print("  Motif: C - E - G - A")
    print()
    
    theme = develop_theme(
        notes=['C', 'E', 'G', 'A'],
        rhythm=[0.25, 0.25, 0.25, 0.25],
        variation_types=['retrograde', 'inversion']
    )
    
    print("  Generated variations:")
    for i, var in enumerate(theme):
        print(f"    Variation {i}: {var['notes']}")
    
    print("\nStep 2: Design Harmonic Framework")
    progression = ['C', 'Am', 'Dm', 'G', 'C']
    print(f"  Progression: {' → '.join(progression)}")
    
    harmony = analyze_harmony(progression, key='C')
    print(f"  Strength: {harmony['overall_strength']}")
    
    print("\nStep 3: Construct Overall Form")
    print("  Form type: Ternary (ABA)")
    
    form = construct_form('ternary', total_measures=48, key='C')
    
    print("\n  Formal Plan:")
    for section in form:
        print(f"    {section['label']}: {section['measures']}m, "
              f"{section['key']}, {section['thematic_material']}")
    
    print("\n  Step 4: Compositional Instructions")
    print("    - Use variation 0 (original) for section A")
    print("    - Use variation 2 (inversion) for section B (contrast)")
    print("    - Return to variation 0 for section A' (recapitulation)")
    print("    - Apply harmonic progression throughout")
    print("    - Maintain 48-measure structure")
    
    print("\n✅ Compositional blueprint complete!")


def main():
    """Run all demonstrations"""
    print("\n" + "=" * 70)
    print("  SCHOENBERG COMPOSITIONAL LOGIC SYSTEM")
    print("  Interactive Demonstration")
    print("=" * 70)
    print("\n  Source: Fundamentals of Musical Composition (125 pages)")
    print("  Extracted: 346,764 characters via OCR")
    print("  Generated: 29 logic modules, 21 schemas")
    
    try:
        # Run all demos
        demo_theme_development()
        input("\n[Press Enter to continue to Harmonic Analysis...]")
        
        demo_harmonic_analysis()
        input("\n[Press Enter to continue to Form Construction...]")
        
        demo_form_construction()
        input("\n[Press Enter to see Complete Workflow...]")
        
        demo_complete_workflow()
        
        # Final summary
        print_header("DEMONSTRATION COMPLETE")
        print("This system implements Schoenberg's principles for:")
        print("  ✓ Theme development and variation")
        print("  ✓ Harmonic analysis and progression")
        print("  ✓ Musical form construction")
        print("  ✓ Integrated compositional workflows")
        print()
        print("Documentation: schoenberg_logic/README.md")
        print("Full system: logic_system_dumps/schoenberg_logic_system_*.json")
        print("Tests: test_schoenberg_system.py")
        print()
        print("Ready for algorithmic composition, analysis, and education!")
        print("\n" + "=" * 70 + "\n")
        
    except KeyboardInterrupt:
        print("\n\nDemo interrupted by user.")
    except Exception as e:
        print(f"\n\nError during demonstration: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
