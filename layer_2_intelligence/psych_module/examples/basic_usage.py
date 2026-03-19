"""
Basic Usage Examples for PSYCH_MODULE.

Demonstrates core functionality of the psychological analysis framework.
"""

# =============================================================================
# QUICK START
# =============================================================================

def example_quick_analysis():
    """Quick psychological analysis of text."""
    from PSYCH_MODULE import PsychAnalyzer
    
    # Initialize the comprehensive analyzer
    analyzer = PsychAnalyzer()
    
    # Analyze some text
    text = """
    I know I'm right about this investment. Everyone else is just too scared
    to see the opportunity. Sure, I've lost money before, but this time is
    different. I've done my research and this stock is guaranteed to go up.
    My friend made a fortune last year doing exactly this.
    """
    
    result = analyzer.analyze({"text": text})
    
    print("=== Quick Analysis Results ===")
    print(f"Biases detected: {len(result.biases)}")
    for bias in result.biases:
        print(f"  - {bias.name} (confidence: {bias.confidence:.2f})")
    
    print(f"\nRisk factors: {result.risk_factors}")
    print(f"Confidence: {result.confidence:.2f}")


def example_comprehensive_profile():
    """Create a detailed psychological profile."""
    from PSYCH_MODULE import PsychAnalyzer
    
    analyzer = PsychAnalyzer()
    
    text = """
    I've been really stressed at work lately. My boss never appreciates
    my contributions, and my colleagues seem to be conspiring against me.
    I used to love this job but now I dread going in every day. I've
    started stress eating and can't seem to break the habit. Sometimes
    I wonder if I'm even good at what I do anymore.
    """
    
    profile = analyzer.create_profile(
        text=text,
        context={"occupation": "office worker", "age_range": "30-40"}
    )
    
    print("=== Comprehensive Profile ===")
    print(f"Overall Risk Score: {profile.overall_risk:.2f}")
    print(f"Resilience Index: {profile.resilience_index:.2f}")
    print(f"Wellbeing Estimate: {profile.wellbeing_estimate:.2f}")
    print(f"Cognitive Flexibility: {profile.cognitive_flexibility:.2f}")
    
    print(f"\nBiases: {[b.name for b in profile.biases_detected]}")
    print(f"Emotions: {[str(e.emotion) for e in profile.emotions_detected]}")
    
    print("\nRecommendations:")
    for rec in profile.recommendations:
        print(f"  - {rec}")
    
    print("\nProtective Factors:")
    for pf in profile.protective_factors:
        print(f"  + {pf}")


# =============================================================================
# SPECIFIC ANALYZERS
# =============================================================================

def example_bias_detection():
    """Detailed cognitive bias detection."""
    from PSYCH_MODULE import BiasDetector
    
    detector = BiasDetector()
    
    text = """
    I've always trusted my gut on these decisions and it's never failed me.
    Besides, the first option we looked at is clearly the best - I knew it
    right away. Anyone who disagrees just doesn't understand the situation
    as well as I do.
    """
    
    result = detector.analyze({"text": text})
    
    print("=== Bias Detection Results ===")
    for bias in result.biases:
        print(f"\n{bias.name}")
        print(f"  Category: {bias.category}")
        print(f"  Confidence: {bias.confidence:.2f}")
        print(f"  Evidence: {bias.evidence[:100]}...")
        print(f"  Counter-strategy: {bias.counter_strategy}")


def example_emotion_analysis():
    """Analyze emotional content in text."""
    from PSYCH_MODULE import EmotionAnalyzer
    
    analyzer = EmotionAnalyzer()
    
    text = """
    I'm absolutely thrilled about the news! After months of hard work
    and worry, everything finally came together. I was so anxious
    leading up to the announcement, but now I feel a huge sense of
    relief and joy.
    """
    
    result = analyzer.analyze({"text": text})
    
    print("=== Emotion Analysis Results ===")
    for emotion in result.emotions:
        print(f"\n{emotion.emotion.value}")
        print(f"  Intensity: {emotion.intensity:.2f}")
        print(f"  Valence: {emotion.valence:.2f}")
        print(f"  Arousal: {emotion.arousal:.2f}")


def example_financial_psychology():
    """Analyze financial behavior patterns."""
    from PSYCH_MODULE import FinancialBehaviorAnalyzer
    
    analyzer = FinancialBehaviorAnalyzer()
    
    text = """
    I grew up never having enough money, so now I save aggressively.
    Maybe too aggressively - I sometimes pass up good opportunities
    because I'm afraid of losing what I have. My partner says I need
    to relax about money, but they didn't experience what I did.
    """
    
    result = analyzer.analyze({"text": text})
    
    print("=== Financial Psychology Analysis ===")
    print(f"Raw output: {result.raw_output}")
    for behavior in result.behaviors:
        print(f"\nPattern: {behavior.pattern_type}")
        print(f"  Strength: {behavior.strength:.2f}")
        print(f"  Sustainability: {behavior.sustainability:.2f}")


def example_polarization_analysis():
    """Analyze polarization and identity patterns."""
    from PSYCH_MODULE import PolarizationAnalyzer
    
    analyzer = PolarizationAnalyzer()
    
    text = """
    The other side just doesn't get it. They're either stupid or
    deliberately ignoring the facts. Everyone in my community knows
    the truth, but the mainstream media keeps pushing their agenda.
    You're either with us or against us on this issue.
    """
    
    result = analyzer.analyze({"text": text})
    
    print("=== Polarization Analysis ===")
    polarization_score = result.raw_output.get("polarization_score", 0)
    print(f"Polarization Score: {polarization_score:.2f}")
    print(f"Identity markers: {len(result.identity_markers)}")
    print(f"Risk factors: {result.risk_factors}")


# =============================================================================
# DECISION ANALYSIS
# =============================================================================

def example_decision_analysis():
    """Analyze a decision scenario."""
    from PSYCH_MODULE import DecisionAnalyzer, DecisionOption
    
    analyzer = DecisionAnalyzer()
    
    # Define decision options
    options = [
        DecisionOption(
            name="Take new job",
            pros=["Higher salary", "Growth potential", "New challenges"],
            cons=["Relocation required", "Unknown team", "Risk"],
            probability_success=0.7,
            expected_value=0.8
        ),
        DecisionOption(
            name="Stay current job",
            pros=["Stability", "Known environment", "Good relationships"],
            cons=["Limited growth", "Lower salary", "Boredom"],
            probability_success=0.9,
            expected_value=0.5
        )
    ]
    
    result = analyzer.analyze({
        "text": "Should I take the new job offer or stay where I am?",
        "options": [o.__dict__ for o in options]
    })
    
    print("=== Decision Analysis ===")
    print(f"Analysis: {result.raw_output}")


# =============================================================================
# LLM INTEGRATION
# =============================================================================

def example_llm_analysis():
    """Use LLM-powered analysis (requires LLM provider)."""
    from PSYCH_MODULE.integration import create_llm_analyzer
    
    # Create analyzer (uses mock by default)
    analyzer = create_llm_analyzer(provider_type="mock")
    
    text = """
    I've been thinking a lot about my life choices lately.
    Sometimes I wonder if I made the right decisions in my career.
    The path not taken haunts me occasionally.
    """
    
    result = analyzer.analyze({
        "text": text,
        "type": "comprehensive"
    })
    
    print("=== LLM Analysis Results ===")
    print(f"Biases: {len(result.biases)}")
    print(f"Emotions: {len(result.emotions)}")
    print(f"Raw output: {result.raw_output}")


# =============================================================================
# MAIN DEMO
# =============================================================================

if __name__ == "__main__":
    print("\n" + "="*60)
    print("PSYCH_MODULE - Basic Usage Examples")
    print("="*60)
    
    print("\n\n--- Example 1: Quick Analysis ---")
    example_quick_analysis()
    
    print("\n\n--- Example 2: Comprehensive Profile ---")
    example_comprehensive_profile()
    
    print("\n\n--- Example 3: Bias Detection ---")
    example_bias_detection()
    
    print("\n\n--- Example 4: Emotion Analysis ---")
    example_emotion_analysis()
    
    print("\n\n--- Example 5: Financial Psychology ---")
    example_financial_psychology()
    
    print("\n\n--- Example 6: Polarization Analysis ---")
    example_polarization_analysis()
    
    print("\n\n--- Example 7: Decision Analysis ---")
    example_decision_analysis()
    
    print("\n\n--- Example 8: LLM Integration ---")
    example_llm_analysis()
    
    print("\n\n" + "="*60)
    print("Examples Complete!")
    print("="*60)
