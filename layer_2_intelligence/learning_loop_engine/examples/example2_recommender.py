"""
Example 2: Recommender System with Learning Loop
=================================================

Shows how to use learning loop with a recommendation system.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from learning_loop import LearningLoop
from learning_loop.integrations import RecommenderIntegration


def simulate_recommender_system():
    """Simulate a recommender system with learning loop."""
    
    print("=" * 60)
    print("Recommender System with Learning Loop")
    print("=" * 60)
    
    # Initialize learning loop
    loop = LearningLoop()
    recommender = RecommenderIntegration(loop)
    
    # Make recommendations
    print("\n1. Making recommendations...")
    
    recommendations = [
        {"id": "rec_1", "item": "summer_dress", "user": "user_1", "score": 0.9},
        {"id": "rec_2", "item": "winter_coat", "user": "user_1", "score": 0.3},
        {"id": "rec_3", "item": "running_shoes", "user": "user_2", "score": 0.85},
        {"id": "rec_4", "item": "laptop", "user": "user_3", "score": 0.7},
        {"id": "rec_5", "item": "book", "user": "user_3", "score": 0.6},
    ]
    
    for rec in recommendations:
        recommender.make_recommendation(
            recommendation_id=rec["id"],
            item_id=rec["item"],
            user_id=rec["user"],
            score=rec["score"],
            reasoning=f"Recommended based on user profile"
        )
        print(f"  ✓ {rec['id']}: {rec['item']} for {rec['user']} (score: {rec['score']:.2f})")
    
    # Simulate user behavior
    print("\n2. Recording user behavior...")
    
    # User 1: Clicked and bought summer dress
    recommender.record_click("rec_1")
    recommender.record_conversion("rec_1", value=49.99)
    print("  ✓ rec_1: Clicked + Converted ($49.99)")
    
    # User 1: Ignored winter coat (wrong season)
    recommender.record_ignore("rec_2")
    print("  ✓ rec_2: Ignored")
    
    # User 2: Clicked running shoes, didn't buy
    recommender.record_click("rec_3")
    print("  ✓ rec_3: Clicked only")
    
    # User 3: Bought laptop
    recommender.record_click("rec_4")
    recommender.record_conversion("rec_4", value=999.99)
    print("  ✓ rec_4: Clicked + Converted ($999.99)")
    
    # User 3: Ignored book
    recommender.record_ignore("rec_5")
    print("  ✓ rec_5: Ignored")
    
    # Calculate metrics
    print("\n3. Performance metrics:")
    print(f"  CTR: {recommender.get_click_through_rate():.1f}%")
    print(f"  Conversion Rate: {recommender.get_conversion_rate():.1f}%")
    print(f"  Total Revenue: ${recommender.get_total_revenue():.2f}")
    
    # Best items
    print("\n4. Best performing items:")
    top_items = recommender.get_best_performing_items(top_n=3)
    for i, item in enumerate(top_items, 1):
        print(f"  {i}. {item['item_id']}")
        print(f"     Recommendations: {item['recommendations']}")
        print(f"     Click Rate: {item['click_rate']:.1f}%")
        print(f"     Conversion Rate: {item['conversion_rate']:.1f}%")
        print(f"     Revenue: ${item['revenue']:.2f}")
    
    # Run learning cycle
    print("\n5. Running learning cycle...")
    insights = recommender.learn()
    
    print(f"\n  Results:")
    print(f"    Recommendations: {insights['recommendations_made']}")
    print(f"    CTR: {insights['click_through_rate']:.1f}%")
    print(f"    CVR: {insights['conversion_rate']:.1f}%")
    print(f"    Revenue: ${insights['total_revenue']:.2f}")
    
    # Generate report
    print("\n6. Generating improvement report...")
    report = loop.generate_report(period_days=1)
    
    print(f"\n  Recommendations for improvement:")
    for rec in report.recommendations:
        print(f"    → {rec}")
    
    print("\n" + "=" * 60)
    print("✓ Recommender learning loop complete!")
    print("=" * 60)


if __name__ == "__main__":
    simulate_recommender_system()
