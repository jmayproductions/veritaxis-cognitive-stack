"""
Example 3: Content Generator with Learning Loop
================================================

Shows how to use learning loop with content generation.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from learning_loop import LearningLoop
from learning_loop.integrations import ContentIntegration


def simulate_content_generator():
    """Simulate content generation with learning loop."""
    
    print("=" * 60)
    print("Content Generator with Learning Loop")
    print("=" * 60)
    
    # Initialize learning loop
    loop = LearningLoop()
    content = ContentIntegration(loop)
    
    # Generate content
    print("\n1. Generating content...")
    
    content_items = [
        {
            "id": "content_1",
            "text": "🌞 Summer Sale Alert! Get 30% off all summer items this week only!",
            "type": "marketing_email",
            "confidence": 0.95
        },
        {
            "id": "content_2",
            "text": "Check out products probably maybe you might like",
            "type": "marketing_email",
            "confidence": 0.4
        },
        {
            "id": "content_3",
            "text": "5 Tips for Better Python Code: 1. Use type hints 2. Write tests...",
            "type": "blog_post",
            "confidence": 0.9
        },
        {
            "id": "content_4",
            "text": "New product launch! Features include: amazing, great, awesome, incredible...",
            "type": "social_media",
            "confidence": 0.6
        }
    ]
    
    for item in content_items:
        content.generate_content(
            content_id=item["id"],
            content=item["text"],
            content_type=item["type"],
            confidence=item["confidence"]
        )
        print(f"  ✓ {item['id']} ({item['type']}): {item['text'][:50]}...")
    
    # Record engagement
    print("\n2. Recording user engagement...")
    
    # Content 1: High engagement
    content.record_engagement("content_1", "view", value=1.0)
    content.record_engagement("content_1", "click", value=2.0)
    content.record_engagement("content_1", "conversion", value=5.0)
    print("  ✓ content_1: View + Click + Conversion (high engagement)")
    
    # Content 2: No engagement (poor quality)
    print("  ✓ content_2: No engagement")
    
    # Content 3: Good engagement
    content.record_engagement("content_3", "view", value=1.0)
    content.record_engagement("content_3", "like", value=1.5)
    content.record_engagement("content_3", "share", value=3.0)
    print("  ✓ content_3: View + Like + Share")
    
    # Content 4: Some engagement
    content.record_engagement("content_4", "view", value=1.0)
    print("  ✓ content_4: View only")
    
    # Add quality feedback
    print("\n3. Adding quality feedback...")
    
    content.add_quality_feedback(
        content_id="content_1",
        is_high_quality=True,
        rating=5,
        feedback_text="Great content! Clear and engaging"
    )
    print("  ✓ content_1: High quality (5/5)")
    
    content.add_quality_feedback(
        content_id="content_2",
        is_high_quality=False,
        rating=1,
        feedback_text="Uncertain and unprofessional"
    )
    print("  ✓ content_2: Low quality (1/5)")
    
    # Report quality issues
    print("\n4. Reporting quality issues...")
    
    content.report_quality_issue(
        content_id="content_2",
        issue_type="tone",
        description="Uses uncertain language ('probably', 'maybe')",
        severity=3
    )
    print("  ⚠ content_2: Tone issue reported")
    
    content.report_quality_issue(
        content_id="content_4",
        issue_type="repetition",
        description="Repetitive adjectives without substance",
        severity=2
    )
    print("  ⚠ content_4: Repetition issue reported")
    
    # Performance metrics
    print("\n5. Performance metrics:")
    print(f"  Engagement Rate: {content.get_engagement_rate():.1f}%")
    print(f"  Avg Engagement Value: {content.get_average_engagement_value():.2f}")
    
    # Top content
    print("\n6. Top performing content:")
    top = content.get_top_content(top_n=3)
    for i, item in enumerate(top, 1):
        print(f"  {i}. {item['content_id']} ({item['content_type']})")
        print(f"     Engagement Value: {item['engagement_value']:.1f}")
        print(f"     Engagement Count: {item['engagement_count']}")
    
    # Performance by type
    print("\n7. Performance by content type:")
    type_stats = content.analyze_content_performance_by_type()
    for content_type, stats in type_stats.items():
        print(f"  {content_type}:")
        print(f"    Count: {stats['count']}")
        print(f"    Engagement Rate: {stats['engagement_rate']:.1f}%")
        print(f"    Avg Engagement: {stats['avg_engagement']:.2f}")
    
    # Run learning cycle
    print("\n8. Running learning cycle...")
    insights = content.learn()
    
    print(f"\n  Results:")
    print(f"    Content Generated: {insights['content_generated']}")
    print(f"    Engagement Rate: {insights['engagement_rate']:.1f}%")
    print(f"    Avg Engagement: {insights['avg_engagement_value']:.2f}")
    
    # Generate report
    print("\n9. Generating improvement report...")
    report = loop.generate_report(period_days=1)
    
    print(f"\n  Issues to address:")
    for issue in report.remaining_issues[:3]:
        print(f"    ⚠ {issue}")
    
    print(f"\n  Recommendations:")
    for rec in report.recommendations:
        print(f"    → {rec}")
    
    print("\n" + "=" * 60)
    print("✓ Content generation learning loop complete!")
    print("=" * 60)


if __name__ == "__main__":
    simulate_content_generator()
