"""
Basic usage examples for ITT++ Engine
"""

from datetime import datetime
from itt_engine import (
    ITTPlusPlus,
    Signal,
    Condition,
    ConditionSet,
    Rule,
    Override,
    SignalType,
    ConditionOperator,
    DecisionType,
    ConflictResolutionStrategy,
    OverrideType,
    PriorityGroup,
)


def example_content_moderation():
    """Example: Content moderation system"""
    
    # Define rules
    rules = [
        Rule(
            id="block_toxic",
            name="Block Toxic Content",
            priority=200,
            priority_group=PriorityGroup.SAFETY,
            condition_set=ConditionSet(
                conditions=[
                    Condition(
                        signal_name="content.toxicity",
                        operator=ConditionOperator.GREATER_THAN,
                        threshold=0.8,
                    )
                ],
                logic="AND"
            ),
            decision_template={
                "type": "block",
                "action": "reject",
                "reason": "High toxicity detected"
            },
            conflict_strategy=ConflictResolutionStrategy.PRIORITY_WINS,
        ),
        Rule(
            id="approve_high_rep",
            name="Approve High Reputation User",
            priority=100,
            priority_group=PriorityGroup.UX,
            condition_set=ConditionSet(
                conditions=[
                    Condition(
                        signal_name="user.reputation",
                        operator=ConditionOperator.GREATER_THAN_OR_EQUAL,
                        threshold=0.9,
                    )
                ],
                logic="AND"
            ),
            decision_template={
                "type": "allow",
                "action": "approve",
                "reason": "High reputation user"
            },
            conflict_strategy=ConflictResolutionStrategy.PRIORITY_WINS,
        ),
        Rule(
            id="review_new_user",
            name="Review New User Content",
            priority=50,
            priority_group=PriorityGroup.COMPLIANCE,
            condition_set=ConditionSet(
                conditions=[
                    Condition(
                        signal_name="user.account_age_days",
                        operator=ConditionOperator.LESS_THAN,
                        threshold=7,
                    )
                ],
                logic="AND"
            ),
            decision_template={
                "type": "review",
                "action": "queue_for_review",
                "reason": "New user account"
            },
            conflict_strategy=ConflictResolutionStrategy.PRIORITY_WINS,
        ),
    ]
    
    # Create engine
    engine = ITTPlusPlus(rules=rules)
    
    # Scenario 1: Toxic content from high-rep user
    print("=" * 60)
    print("SCENARIO 1: Toxic content from high-rep user")
    print("=" * 60)
    
    signals1 = {
        "content.toxicity": Signal(
            name="content.toxicity",
            value=0.95,
            signal_type=SignalType.NUMBER,
            confidence=0.9,
            source="ml_model"
        ),
        "user.reputation": Signal(
            name="user.reputation",
            value=0.95,
            signal_type=SignalType.NUMBER,
            confidence=1.0,
            source="database"
        ),
        "user.account_age_days": Signal(
            name="user.account_age_days",
            value=365,
            signal_type=SignalType.NUMBER,
            confidence=1.0,
            source="database"
        ),
    }
    
    result1 = engine.evaluate(signals=signals1)
    print(f"\nDecisions: {len(result1.decisions)}")
    for dec in result1.decisions:
        print(f"  - {dec.decision_type.value}: {dec.payload['reason']} (confidence: {dec.confidence:.2f})")
    
    print(f"\nRules Triggered: {result1.rules_triggered}")
    print(f"Rules Suppressed: {len(result1.rules_suppressed)}")
    for sup in result1.rules_suppressed:
        print(f"  - {sup.get('rule_name', sup.get('rule_id'))}: {sup.get('suppression_reason', 'N/A')}")
    
    print(f"\nConflicts Detected: {len(result1.conflicts_detected)}")
    for conflict in result1.conflicts_detected:
        print(f"  - Strategy: {conflict['resolution_strategy']}, Rules: {conflict['rules']}")
    
    print(f"\nEvaluation Time: {result1.evaluation_time_ms:.2f}ms")
    
    # Scenario 2: Clean content from new user
    print("\n" + "=" * 60)
    print("SCENARIO 2: Clean content from new user")
    print("=" * 60)
    
    signals2 = {
        "content.toxicity": Signal(
            name="content.toxicity",
            value=0.05,
            signal_type=SignalType.NUMBER,
            confidence=0.9,
            source="ml_model"
        ),
        "user.reputation": Signal(
            name="user.reputation",
            value=0.5,
            signal_type=SignalType.NUMBER,
            confidence=1.0,
            source="database"
        ),
        "user.account_age_days": Signal(
            name="user.account_age_days",
            value=2,
            signal_type=SignalType.NUMBER,
            confidence=1.0,
            source="database"
        ),
    }
    
    result2 = engine.evaluate(signals=signals2)
    print(f"\nDecisions: {len(result2.decisions)}")
    for dec in result2.decisions:
        print(f"  - {dec.decision_type.value}: {dec.payload['reason']} (confidence: {dec.confidence:.2f})")
    
    print(f"\nRules Triggered: {result2.rules_triggered}")
    print(f"\nEvaluation Time: {result2.evaluation_time_ms:.2f}ms")
    
    # Scenario 3: Manual override for VIP user
    print("\n" + "=" * 60)
    print("SCENARIO 3: Toxic content with manual override")
    print("=" * 60)
    
    override = Override(
        id="vip_override_001",
        override_type=OverrideType.MANUAL,
        scope={"user.reputation": 0.95},
        decision={
            "type": "allow",
            "action": "approve",
            "reason": "VIP user override"
        },
        reason="VIP user exception - editorial review",
        author="admin@example.com",
    )
    
    result3 = engine.evaluate(signals=signals1, overrides=[override])
    print(f"\nDecisions: {len(result3.decisions)}")
    for dec in result3.decisions:
        print(f"  - {dec.decision_type.value}: {dec.payload['reason']} (confidence: {dec.confidence:.2f})")
    
    if result3.override_applied:
        print(f"\nOverride Applied:")
        print(f"  - Type: {result3.override_applied['type']}")
        print(f"  - Reason: {result3.override_applied['reason']}")
        print(f"  - Author: {result3.override_applied['author']}")
    
    print(f"\nEvaluation Time: {result3.evaluation_time_ms:.2f}ms")


def example_pricing_engine():
    """Example: Dynamic pricing system"""
    
    rules = [
        Rule(
            id="premium_pricing",
            name="Premium Customer Pricing",
            priority=100,
            priority_group=PriorityGroup.MONETIZATION,
            condition_set=ConditionSet(
                conditions=[
                    Condition(
                        signal_name="customer.tier",
                        operator=ConditionOperator.EQUALS,
                        threshold="premium",
                    )
                ],
                logic="AND"
            ),
            decision_template={
                "type": "price",
                "base_price": 100.0,
                "discount": 0.20,
                "final_price": 80.0,
            },
        ),
        Rule(
            id="high_demand_surge",
            name="High Demand Surge Pricing",
            priority=150,
            priority_group=PriorityGroup.MONETIZATION,
            condition_set=ConditionSet(
                conditions=[
                    Condition(
                        signal_name="market.demand",
                        operator=ConditionOperator.GREATER_THAN,
                        threshold=0.8,
                    )
                ],
                logic="AND"
            ),
            decision_template={
                "type": "price",
                "base_price": 100.0,
                "surge_multiplier": 1.5,
                "final_price": 150.0,
            },
        ),
    ]
    
    engine = ITTPlusPlus(rules=rules)
    
    print("\n" + "=" * 60)
    print("PRICING ENGINE EXAMPLE")
    print("=" * 60)
    
    signals = {
        "customer.tier": Signal(
            name="customer.tier",
            value="premium",
            signal_type=SignalType.STRING,
            confidence=1.0,
        ),
        "market.demand": Signal(
            name="market.demand",
            value=0.85,
            signal_type=SignalType.NUMBER,
            confidence=0.95,
        ),
    }
    
    result = engine.evaluate(signals=signals)
    
    print(f"\nDecisions: {len(result.decisions)}")
    for dec in result.decisions:
        print(f"  - Final Price: ${dec.payload.get('final_price', 'N/A')}")
        print(f"    Rule: {dec.rule_name}")
        print(f"    Confidence: {dec.confidence:.2f}")
    
    if result.conflicts_detected:
        print(f"\nConflicts: {len(result.conflicts_detected)}")
        print("  - Both premium discount and surge pricing applied")
        print("  - Resolution: Surge pricing won (higher priority)")


if __name__ == "__main__":
    print("ITT++ ENGINE - EXAMPLES\n")
    
    example_content_moderation()
    example_pricing_engine()
    
    print("\n" + "=" * 60)
    print("Examples completed successfully!")
    print("=" * 60)
