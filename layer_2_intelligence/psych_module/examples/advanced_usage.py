"""
Advanced Usage Examples for PSYCH_MODULE.

Demonstrates advanced features including:
- LLM framework integration
- Batch analysis
- Custom analyzers
- Real-world scenarios
"""

from typing import Dict, List, Any


# =============================================================================
# LLM FRAMEWORK INTEGRATION
# =============================================================================

def example_llm_framework_integration():
    """
    Integrate PSYCH_MODULE with LLM_FRAMEWORK.
    
    This example shows how to use the psychological analysis
    within an LLM workflow.
    """
    from PSYCH_MODULE import PsychAnalyzer, BiasDetector
    from PSYCH_MODULE.integration import LLMPsychAnalyzer, LLMConfig
    
    # Scenario: Analyze customer feedback for psychological patterns
    
    customer_feedback = [
        "Your product is the worst I've ever used! I want a full refund!",
        "I'm a bit disappointed with the delivery time, but the quality is good.",
        "This is exactly what I needed! You've made a customer for life.",
        "Everyone I know hates this company. You people are crooks!",
        "I've been a loyal customer for years. Please fix this issue for me."
    ]
    
    analyzer = PsychAnalyzer()
    
    print("=== Customer Feedback Analysis ===\n")
    
    for i, feedback in enumerate(customer_feedback, 1):
        result = analyzer.analyze({"text": feedback})
        
        # Get emotions
        emotions = [e for e in result.emotions]
        primary_emotion = emotions[0] if emotions else None
        
        # Get biases
        biases = [b.name for b in result.biases]
        
        print(f"Feedback {i}:")
        print(f"  Text: {feedback[:50]}...")
        if primary_emotion:
            print(f"  Primary Emotion: {primary_emotion.emotion.value}")
            print(f"  Emotional Intensity: {primary_emotion.intensity:.2f}")
        print(f"  Detected Biases: {biases if biases else 'None'}")
        print()


def example_mega_identity_analysis():
    """
    Analyze mega-identity patterns (from Dannagal Young's work).
    
    Useful for understanding how identity fusion affects
    reasoning and belief systems.
    """
    from PSYCH_MODULE import MegaIdentityEngine
    from PSYCH_MODULE.core.schemas import IdentityType
    
    engine = MegaIdentityEngine()
    
    # Political identity analysis
    political_text = """
    Being a conservative isn't just a political stance for me - it's who I am.
    My faith, my values, my community, my family traditions - they all align
    with conservative principles. When people attack conservatism, they're
    attacking me personally. I can't understand how anyone could think
    differently if they truly understood what's at stake.
    """
    
    result = engine.analyze({"text": political_text})
    
    print("=== Mega-Identity Analysis ===\n")
    print("Input: Political identity statement")
    print(f"Fusion Level: {result.raw_output.get('fusion_level', 'N/A')}")
    print(f"Identity Markers: {len(result.identity_markers)}")
    print(f"Risk Factors: {result.risk_factors}")
    
    # Simulate identity threat
    threat_result = engine.simulate_identity_threat(
        identity_type=IdentityType.POLITICAL,
        threat_severity=0.7
    )
    
    print(f"\nThreat Simulation:")
    print(f"  Defensive Response Likelihood: {threat_result.get('defensive_response', 0):.2f}")
    print(f"  Recommended Approach: {threat_result.get('recommended_approach', 'N/A')}")


def example_behavioral_finance_scenario():
    """
    Analyze a complex financial decision scenario.
    
    Based on concepts from Morgan Housel's "Psychology of Money".
    """
    from PSYCH_MODULE import FinancialBehaviorAnalyzer
    from PSYCH_MODULE.core.metrics import PsychMetrics
    
    analyzer = FinancialBehaviorAnalyzer()
    metrics = PsychMetrics()
    
    # Scenario: Investment decision during market volatility
    scenario = """
    The market dropped 20% last month and I'm panicking. I've been investing
    for 15 years and built a nice nest egg, but seeing those losses makes
    me want to sell everything and go to cash. My neighbor sold at the bottom
    last time and regretted it, but I keep thinking "this time it's different."
    
    My financial advisor says to stay the course, but they make money whether
    I win or lose, so can I really trust them? I've been checking my portfolio
    5-6 times a day now. My spouse says I'm becoming obsessed.
    """
    
    result = analyzer.analyze({"text": scenario})
    
    print("=== Behavioral Finance Analysis ===\n")
    print("Scenario: Market volatility stress")
    print(f"\nDetected Behaviors: {len(result.behaviors)}")
    
    for behavior in result.behaviors:
        print(f"\n  Pattern: {behavior.pattern_type}")
        print(f"  Description: {behavior.description}")
        print(f"  Strength: {behavior.strength:.2f}")
        print(f"  Sustainability: {behavior.sustainability:.2f}")
    
    print(f"\nRisk Factors:")
    for rf in result.risk_factors:
        print(f"  - {rf}")
    
    # Calculate compound effect risk
    compound_risk = metrics.calculate_compound_effect(
        behavior_frequency=6.0,  # Checking 6 times daily
        behavior_impact=-0.3,    # Negative emotional impact
        time_horizon=30          # Over 30 days
    )
    print(f"\nCompound Stress Risk (30 days): {compound_risk:.2f}")


def example_resilience_assessment():
    """
    Assess psychological resilience and coping mechanisms.
    """
    from PSYCH_MODULE import ResilienceAnalyzer
    
    analyzer = ResilienceAnalyzer()
    
    # Scenario: Person facing adversity
    narrative = """
    When I lost my job last year, I thought my life was over. For the first
    few weeks, I just stayed in bed. But then I started reaching out to
    friends and family, which helped a lot. I began exercising again and
    even started learning new skills.
    
    Looking back, the job loss was actually a blessing in disguise. It
    forced me to reevaluate what I really wanted from my career. I'm now
    doing work I actually enjoy, even though I make less money. The
    experience taught me that I'm stronger than I thought.
    """
    
    result = analyzer.analyze({"text": narrative})
    
    print("=== Resilience Assessment ===\n")
    print("Narrative: Post-traumatic growth story")
    
    profile = result.raw_output.get("profile", {})
    print(f"\nResilience Score: {profile.get('score', 0):.2f}")
    print(f"Coping Styles Identified: {profile.get('coping_styles', [])}")
    
    print("\nProtective Factors:")
    for factor in result.raw_output.get("protective_factors", []):
        print(f"  + {factor}")
    
    print("\nGrowth Indicators:")
    for indicator in result.raw_output.get("growth_indicators", []):
        print(f"  → {indicator}")


def example_narrative_therapy_analysis():
    """
    Analyze personal narratives for therapeutic insights.
    """
    from PSYCH_MODULE import NarrativeAnalyzer
    
    analyzer = NarrativeAnalyzer()
    
    # Life story excerpt
    story = """
    I've always been the black sheep of my family. From childhood, I never
    fit in with what my parents expected. I chose art over business, love
    over security, adventure over stability.
    
    People say I'm brave, but really I've just been running from something
    my whole life. Maybe from their expectations, maybe from my own fears.
    The hero's journey they see is really just someone lost in the woods,
    pretending to know the way.
    """
    
    result = analyzer.analyze({"text": story})
    
    print("=== Narrative Analysis ===\n")
    print("Story Type: Life narrative excerpt")
    
    print(f"\nPrimary Archetype: {result.raw_output.get('primary_archetype', 'Unknown')}")
    print(f"Narrative Themes: {result.raw_output.get('themes', [])}")
    
    print("\nNarrative Tensions:")
    for tension in result.raw_output.get("tensions", []):
        print(f"  ⚡ {tension}")
    
    print("\nReframing Opportunities:")
    for opportunity in result.raw_output.get("reframing_opportunities", []):
        print(f"  💡 {opportunity}")


# =============================================================================
# BATCH PROCESSING
# =============================================================================

def example_batch_analysis():
    """
    Analyze multiple texts and aggregate results.
    """
    from PSYCH_MODULE import PsychAnalyzer
    
    analyzer = PsychAnalyzer()
    
    # Social media posts over time
    posts = [
        "Great day today! Finally finished that project.",
        "Why does everything have to be so hard?",
        "Feeling grateful for my friends and family.",
        "Nobody understands what I'm going through.",
        "Small wins add up. Celebrating progress!",
        "Can't sleep. Too many thoughts racing.",
        "Had a tough conversation but feel better now.",
    ]
    
    print("=== Batch Analysis: Social Media Posts ===\n")
    
    aggregate_wellbeing = []
    aggregate_risks = []
    all_biases = []
    
    for i, post in enumerate(posts, 1):
        result = analyzer.analyze({"text": post})
        
        # Track wellbeing from emotions
        if result.emotions:
            avg_valence = sum(e.valence for e in result.emotions) / len(result.emotions)
            aggregate_wellbeing.append(avg_valence)
        
        all_biases.extend([b.name for b in result.biases])
        aggregate_risks.extend(result.risk_factors)
        
        print(f"Post {i}: {post[:40]}...")
        print(f"  Emotions: {[e.emotion.value for e in result.emotions]}")
        print()
    
    print("=== Aggregate Insights ===")
    if aggregate_wellbeing:
        print(f"Average Wellbeing: {sum(aggregate_wellbeing)/len(aggregate_wellbeing):.2f}")
    print(f"Total Biases Detected: {len(all_biases)}")
    print(f"Unique Risk Factors: {list(set(aggregate_risks))}")


# =============================================================================
# CUSTOM ANALYZER EXAMPLE
# =============================================================================

def example_custom_analyzer():
    """
    Create a custom analyzer combining multiple modules.
    """
    from PSYCH_MODULE import PsychAnalyzer
    from PSYCH_MODULE.core.base import PsychOutput
    
    class WorkplaceWellnessAnalyzer:
        """Custom analyzer for workplace wellness assessment."""
        
        def __init__(self):
            # Use only relevant modules
            self.analyzer = PsychAnalyzer(
                enable_all=False,
                enabled_modules=["emotions", "biases", "resilience", "habits"]
            )
        
        def assess_employee_message(self, message: str) -> Dict[str, Any]:
            """Analyze an employee message for wellness indicators."""
            profile = self.analyzer.create_profile(message)
            
            # Calculate wellness score
            wellness_score = (
                profile.wellbeing_estimate * 0.4 +
                profile.resilience_index * 0.3 +
                (1 - profile.overall_risk) * 0.3
            )
            
            # Determine intervention level
            if wellness_score < 0.3:
                intervention = "URGENT: Consider immediate support resources"
            elif wellness_score < 0.5:
                intervention = "MODERATE: Schedule wellness check-in"
            elif wellness_score < 0.7:
                intervention = "MILD: Monitor and offer optional support"
            else:
                intervention = "GOOD: No intervention needed"
            
            return {
                "wellness_score": wellness_score,
                "intervention_level": intervention,
                "risk_factors": profile.risk_factors,
                "recommendations": profile.recommendations,
            }
    
    # Use the custom analyzer
    wellness_analyzer = WorkplaceWellnessAnalyzer()
    
    messages = [
        "I love working here! Great team and interesting projects.",
        "Feeling a bit overwhelmed with deadlines but managing okay.",
        "I can't take this anymore. No one listens and nothing matters.",
    ]
    
    print("=== Workplace Wellness Assessment ===\n")
    
    for i, msg in enumerate(messages, 1):
        result = wellness_analyzer.assess_employee_message(msg)
        print(f"Employee {i}: {msg[:50]}...")
        print(f"  Wellness Score: {result['wellness_score']:.2f}")
        print(f"  Intervention: {result['intervention_level']}")
        print()


# =============================================================================
# MAIN DEMO
# =============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("PSYCH_MODULE - Advanced Usage Examples")
    print("="*60)
    
    print("\n\n--- Example 1: LLM Framework Integration ---")
    example_llm_framework_integration()
    
    print("\n\n--- Example 2: Mega-Identity Analysis ---")
    example_mega_identity_analysis()
    
    print("\n\n--- Example 3: Behavioral Finance ---")
    example_behavioral_finance_scenario()
    
    print("\n\n--- Example 4: Resilience Assessment ---")
    example_resilience_assessment()
    
    print("\n\n--- Example 5: Narrative Analysis ---")
    example_narrative_therapy_analysis()
    
    print("\n\n--- Example 6: Batch Processing ---")
    example_batch_analysis()
    
    print("\n\n--- Example 7: Custom Analyzer ---")
    example_custom_analyzer()
    
    print("\n\n" + "="*60)
    print("Advanced Examples Complete!")
    print("="*60)
