"""
Example 1: LLM Agent with Learning Loop
========================================

Shows how to use learning loop with an LLM agent.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from learning_loop import LearningLoop
from learning_loop.integrations import LLMIntegration
from learning_loop.feedback_collector import FeedbackType


def simulate_llm_agent():
    """Simulate an LLM agent with learning loop."""
    
    print("=" * 60)
    print("LLM Agent with Learning Loop")
    print("=" * 60)
    
    # Initialize learning loop
    loop = LearningLoop()
    llm = LLMIntegration(loop)
    
    # Simulate LLM responses
    print("\n1. Processing LLM responses...")
    
    responses = [
        {
            "id": "resp_1",
            "prompt": "What is Python?",
            "response": "Python is a high-level programming language created by Guido van Rossum in 1991.",
            "confidence": 0.95
        },
        {
            "id": "resp_2",
            "prompt": "Who invented the internet?",
            "response": "I think maybe Tim Berners-Lee invented the internet in 1989.",
            "confidence": 0.6
        },
        {
            "id": "resp_3",
            "prompt": "What is machine learning?",
            "response": "Machine learning is a subset of AI that enables systems to learn from data.",
            "confidence": 0.9
        }
    ]
    
    for resp in responses:
        llm.process_response(
            response_id=resp["id"],
            response=resp["response"],
            prompt=resp["prompt"],
            confidence=resp["confidence"]
        )
        print(f"  ✓ Processed: {resp['prompt']}")
    
    # Add user feedback
    print("\n2. Collecting user feedback...")
    
    llm.add_user_feedback(
        response_id="resp_1",
        was_helpful=True,
        rating=5,
        comment="Perfect answer!"
    )
    print("  ✓ resp_1: Helpful (5/5)")
    
    llm.add_user_feedback(
        response_id="resp_2",
        was_helpful=False,
        rating=2,
        comment="Uncertain and possibly wrong"
    )
    print("  ✓ resp_2: Not helpful (2/5)")
    
    # Check for hallucination
    print("\n3. Checking for hallucinations...")
    
    if llm.check_for_hallucination(responses[1]["response"]):
        print("  ⚠ Hallucination detected in resp_2")
        llm.report_hallucination(
            response_id="resp_2",
            description="Response uses uncertain language",
            severity=3
        )
    
    # Get quality scores
    print("\n4. Quality scores:")
    for resp in responses:
        score = llm.get_response_quality_score(resp["id"])
        print(f"  {resp['id']}: {score:.2f}")
    
    # Run learning cycle
    print("\n5. Running learning cycle...")
    insights = llm.learn()
    
    print(f"\n  Results:")
    print(f"    Feedbacks: {insights['feedbacks_processed']}")
    print(f"    Errors: {insights['errors_detected']}")
    print(f"    Satisfaction: {insights['satisfaction_rate']:.1%}")
    
    # Generate report
    print("\n6. Generating improvement report...")
    report = loop.generate_report(period_days=1)
    
    print(f"\n  Improvements:")
    for improvement in report.top_improvements:
        print(f"    ✓ {improvement}")
    
    print(f"\n  Issues:")
    for issue in report.remaining_issues[:3]:
        print(f"    ⚠ {issue}")
    
    print(f"\n  Recommendations:")
    for rec in report.recommendations:
        print(f"    → {rec}")
    
    print("\n" + "=" * 60)
    print("✓ LLM learning loop complete!")
    print("=" * 60)


if __name__ == "__main__":
    simulate_llm_agent()
