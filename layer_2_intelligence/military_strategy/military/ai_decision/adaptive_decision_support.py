"""
Adaptive Decision Support
==========================

Real-time adaptive decision making with reinforcement learning.
Implements concepts from "AI for Military Applications with Blockchain" (Ch. 8-9, pages 270-300)

Key capabilities:
- Real-time decision adaptation
- Reinforcement learning from outcomes
- Context-aware recommendations
- Multi-criteria decision analysis
- Decision tree construction
- Continuous learning and improvement

Usage:
    from core.intelligence.military.ai_decision import AdaptiveDecisionSupport, DecisionType

    decision_support = AdaptiveDecisionSupport()
    context = decision_support.create_context(
        situation="Enemy contact",
        available_actions=["engage", "withdraw", "request_support"]
    )
    decision = decision_support.recommend_action(context)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
import random

try:
    from ...base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config=None):
            self.config = config or {}


class DecisionType(Enum):
    """Types of military decisions."""
    TACTICAL = "tactical"  # Immediate combat decisions
    OPERATIONAL = "operational"  # Campaign-level decisions
    STRATEGIC = "strategic"  # Long-term planning
    LOGISTICAL = "logistical"  # Resource allocation
    FORCE_PROTECTION = "force_protection"  # Safety decisions


class AdaptationStrategy(Enum):
    """Learning/adaptation strategies."""
    Q_LEARNING = "q_learning"  # Reinforcement learning
    GRADIENT_DESCENT = "gradient_descent"  # Optimization
    BAYESIAN_UPDATE = "bayesian_update"  # Probabilistic
    CASE_BASED = "case_based"  # Historical similarity
    RULE_BASED = "rule_based"  # Expert systems


class OutcomeType(Enum):
    """Decision outcome classifications."""
    SUCCESS = "success"
    PARTIAL_SUCCESS = "partial_success"
    NEUTRAL = "neutral"
    FAILURE = "failure"
    CATASTROPHIC = "catastrophic"


@dataclass
class DecisionContext:
    """Context for decision making."""
    context_id: str
    decision_type: DecisionType
    situation: str
    available_actions: List[str]
    constraints: List[str] = field(default_factory=list)
    time_pressure: float = 0.5  # 0-1 (1 = urgent)
    information_certainty: float = 0.7  # 0-1
    stakes: str = "moderate"  # low, moderate, high, critical
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Decision:
    """Decision recommendation."""
    decision_id: str
    context_id: str
    recommended_action: str
    confidence: float  # 0-1
    expected_value: float  # Expected utility
    risk_score: float  # 0-1
    rationale: str
    alternatives: List[Tuple[str, float]] = field(default_factory=list)  # (action, score)
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class DecisionOutcome:
    """Actual outcome of decision."""
    decision_id: str
    outcome_type: OutcomeType
    actual_result: str
    success_score: float  # 0-1
    lessons_learned: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.utcnow)


@dataclass
class QValue:
    """Q-learning state-action value."""
    state: str
    action: str
    value: float
    visits: int = 0


class AdaptiveDecisionSupport(BaseModule):
    """
    Adaptive AI decision support system.
    
    Features from book (Chapters 8-9, pages 270-300):
    1. Reinforcement Learning - Learn from decision outcomes
    2. Q-Learning - State-action value estimation
    3. Context Awareness - Adapt to situation
    4. Multi-Criteria Analysis - Balance multiple objectives
    5. Continuous Improvement - Update models in real-time
    6. Explainable AI - Provide decision rationale
    """

    # Q-learning parameters
    LEARNING_RATE = 0.1  # Alpha
    DISCOUNT_FACTOR = 0.9  # Gamma
    EXPLORATION_RATE = 0.1  # Epsilon (epsilon-greedy)
    
    # Decision weights
    WEIGHT_SUCCESS = 0.4
    WEIGHT_RISK = 0.3
    WEIGHT_EFFICIENCY = 0.3

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        
        # Q-learning table
        self.q_table: Dict[Tuple[str, str], QValue] = {}
        
        # Decision history
        self.contexts: Dict[str, DecisionContext] = {}
        self.decisions: Dict[str, Decision] = {}
        self.outcomes: Dict[str, DecisionOutcome] = {}
        
        # Adaptation strategy
        self.strategy: AdaptationStrategy = AdaptationStrategy.Q_LEARNING
        
        # Statistics
        self.total_decisions: int = 0
        self.successful_decisions: int = 0

    def create_context(
        self,
        situation: str,
        available_actions: List[str],
        decision_type: DecisionType = DecisionType.TACTICAL,
        **kwargs
    ) -> DecisionContext:
        """Create decision context."""
        context_id = f"CTX_{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}"
        
        context = DecisionContext(
            context_id=context_id,
            decision_type=decision_type,
            situation=situation,
            available_actions=available_actions,
            **kwargs
        )
        
        self.contexts[context_id] = context
        
        return context

    def recommend_action(
        self,
        context: DecisionContext,
        strategy: Optional[AdaptationStrategy] = None,
    ) -> Decision:
        """
        Recommend best action for context.
        
        Uses Q-learning or other strategy to select action.
        """
        strategy = strategy or self.strategy
        
        if strategy == AdaptationStrategy.Q_LEARNING:
            return self._recommend_q_learning(context)
        elif strategy == AdaptationStrategy.CASE_BASED:
            return self._recommend_case_based(context)
        else:
            return self._recommend_rule_based(context)

    def _recommend_q_learning(self, context: DecisionContext) -> Decision:
        """
        Q-learning based recommendation.
        
        Epsilon-greedy policy:
        - Exploit: Choose action with highest Q-value
        - Explore: Random action (with probability epsilon)
        """
        state = self._context_to_state(context)
        
        # Epsilon-greedy exploration
        if random.random() < self.EXPLORATION_RATE:
            # Explore: Random action
            action = random.choice(context.available_actions)
            confidence = 0.5
            rationale = "Exploration: Trying alternative action"
        else:
            # Exploit: Best known action
            action, q_value = self._get_best_action(state, context.available_actions)
            confidence = self._q_value_to_confidence(q_value)
            rationale = f"Exploitation: Action with highest estimated value (Q={q_value:.2f})"
        
        # Calculate expected value and risk
        expected_value = self._get_q_value(state, action)
        risk_score = self._estimate_risk(context, action)
        
        # Get alternatives
        alternatives = []
        for alt_action in context.available_actions:
            if alt_action != action:
                alt_value = self._get_q_value(state, alt_action)
                alternatives.append((alt_action, alt_value))
        
        # Sort alternatives by value
        alternatives.sort(key=lambda x: x[1], reverse=True)
        
        decision_id = f"DEC_{context.context_id}"
        
        decision = Decision(
            decision_id=decision_id,
            context_id=context.context_id,
            recommended_action=action,
            confidence=confidence,
            expected_value=expected_value,
            risk_score=risk_score,
            rationale=rationale,
            alternatives=alternatives,
        )
        
        self.decisions[decision_id] = decision
        self.total_decisions += 1
        
        return decision

    def _context_to_state(self, context: DecisionContext) -> str:
        """Convert context to state representation."""
        # Simplified state: situation + decision type
        state = f"{context.decision_type.value}_{context.situation}_{context.stakes}"
        return state

    def _get_best_action(
        self,
        state: str,
        available_actions: List[str]
    ) -> Tuple[str, float]:
        """Get action with highest Q-value."""
        best_action = available_actions[0]
        best_value = self._get_q_value(state, best_action)
        
        for action in available_actions[1:]:
            value = self._get_q_value(state, action)
            if value > best_value:
                best_value = value
                best_action = action
        
        return (best_action, best_value)

    def _get_q_value(self, state: str, action: str) -> float:
        """Get Q-value for state-action pair."""
        key = (state, action)
        
        if key in self.q_table:
            return self.q_table[key].value
        else:
            # Initialize with optimistic value
            return 0.5

    def _q_value_to_confidence(self, q_value: float) -> float:
        """Convert Q-value to confidence score."""
        # Map Q-value [0, 1] to confidence [0.5, 1.0]
        return 0.5 + 0.5 * q_value

    def _estimate_risk(self, context: DecisionContext, action: str) -> float:
        """Estimate risk of action."""
        # Base risk from stakes
        if context.stakes == "critical":
            base_risk = 0.8
        elif context.stakes == "high":
            base_risk = 0.6
        elif context.stakes == "moderate":
            base_risk = 0.4
        else:
            base_risk = 0.2
        
        # Adjust for time pressure
        risk = base_risk * (1 + context.time_pressure * 0.5)
        
        # Adjust for information certainty
        risk *= (2.0 - context.information_certainty)
        
        return min(1.0, risk)

    def _recommend_case_based(self, context: DecisionContext) -> Decision:
        """Case-based reasoning recommendation."""
        # Find most similar historical context
        similar_context = self._find_similar_context(context)
        
        if similar_context:
            # Use action from similar case
            similar_decision = self.decisions.get(f"DEC_{similar_context.context_id}")
            
            if similar_decision:
                action = similar_decision.recommended_action
                confidence = 0.7
                rationale = f"Similar to previous case: {similar_context.situation}"
            else:
                action = context.available_actions[0]
                confidence = 0.5
                rationale = "No similar case found, using default"
        else:
            action = context.available_actions[0]
            confidence = 0.5
            rationale = "No historical data, using default action"
        
        decision_id = f"DEC_{context.context_id}"
        
        decision = Decision(
            decision_id=decision_id,
            context_id=context.context_id,
            recommended_action=action,
            confidence=confidence,
            expected_value=0.5,
            risk_score=0.4,
            rationale=rationale,
        )
        
        self.decisions[decision_id] = decision
        self.total_decisions += 1
        
        return decision

    def _find_similar_context(self, context: DecisionContext) -> Optional[DecisionContext]:
        """Find most similar historical context."""
        best_match = None
        best_similarity = 0.0
        
        for historical_context in self.contexts.values():
            if historical_context.context_id == context.context_id:
                continue
            
            # Calculate similarity
            similarity = 0.0
            
            # Same decision type
            if historical_context.decision_type == context.decision_type:
                similarity += 0.4
            
            # Similar stakes
            if historical_context.stakes == context.stakes:
                similarity += 0.3
            
            # Similar situation (simple string matching)
            if context.situation.lower() in historical_context.situation.lower():
                similarity += 0.3
            
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = historical_context
        
        return best_match if best_similarity > 0.5 else None

    def _recommend_rule_based(self, context: DecisionContext) -> Decision:
        """Rule-based expert system recommendation."""
        # Simple rule-based logic
        action = context.available_actions[0]
        confidence = 0.6
        rationale = "Default rule-based action"
        
        # Rule: High stakes + low certainty = request more info
        if context.stakes in ["high", "critical"] and context.information_certainty < 0.5:
            if "request_information" in context.available_actions:
                action = "request_information"
                confidence = 0.8
                rationale = "Rule: High stakes + low certainty → gather more information"
        
        # Rule: High time pressure = quick action
        elif context.time_pressure > 0.8:
            # Prefer defensive actions under time pressure
            defensive_actions = [a for a in context.available_actions if "defend" in a.lower() or "withdraw" in a.lower()]
            if defensive_actions:
                action = defensive_actions[0]
                confidence = 0.7
                rationale = "Rule: High time pressure → defensive action"
        
        decision_id = f"DEC_{context.context_id}"
        
        decision = Decision(
            decision_id=decision_id,
            context_id=context.context_id,
            recommended_action=action,
            confidence=confidence,
            expected_value=0.6,
            risk_score=0.3,
            rationale=rationale,
        )
        
        self.decisions[decision_id] = decision
        self.total_decisions += 1
        
        return decision

    def record_outcome(
        self,
        decision_id: str,
        outcome_type: OutcomeType,
        actual_result: str,
        lessons_learned: Optional[List[str]] = None,
    ) -> DecisionOutcome:
        """
        Record decision outcome and update learning.
        
        Uses Q-learning update:
        Q(s,a) ← Q(s,a) + α[r + γ max Q(s',a') - Q(s,a)]
        """
        if decision_id not in self.decisions:
            raise ValueError(f"Unknown decision: {decision_id}")
        
        decision = self.decisions[decision_id]
        context = self.contexts[decision.context_id]
        
        # Convert outcome to reward
        reward = self._outcome_to_reward(outcome_type)
        
        # Record outcome
        outcome = DecisionOutcome(
            decision_id=decision_id,
            outcome_type=outcome_type,
            actual_result=actual_result,
            success_score=reward,
            lessons_learned=lessons_learned or [],
        )
        
        self.outcomes[decision_id] = outcome
        
        # Update statistics
        if outcome_type in [OutcomeType.SUCCESS, OutcomeType.PARTIAL_SUCCESS]:
            self.successful_decisions += 1
        
        # Update Q-learning
        self._update_q_learning(context, decision, reward)
        
        return outcome

    def _outcome_to_reward(self, outcome_type: OutcomeType) -> float:
        """Convert outcome type to reward value."""
        rewards = {
            OutcomeType.SUCCESS: 1.0,
            OutcomeType.PARTIAL_SUCCESS: 0.6,
            OutcomeType.NEUTRAL: 0.3,
            OutcomeType.FAILURE: 0.0,
            OutcomeType.CATASTROPHIC: -0.5,
        }
        return rewards.get(outcome_type, 0.3)

    def _update_q_learning(
        self,
        context: DecisionContext,
        decision: Decision,
        reward: float,
    ):
        """
        Update Q-value using Q-learning algorithm.
        
        Q(s,a) ← Q(s,a) + α[r + γ max Q(s',a') - Q(s,a)]
        """
        state = self._context_to_state(context)
        action = decision.recommended_action
        
        key = (state, action)
        
        # Get current Q-value
        if key in self.q_table:
            q_val = self.q_table[key]
        else:
            q_val = QValue(state=state, action=action, value=0.5)
            self.q_table[key] = q_val
        
        # Q-learning update
        # Simplified: assume next state same as current (no explicit next state)
        max_next_q = max(
            (self._get_q_value(state, a) for a in context.available_actions),
            default=0.0
        )
        
        # Update formula
        new_value = q_val.value + self.LEARNING_RATE * (
            reward + self.DISCOUNT_FACTOR * max_next_q - q_val.value
        )
        
        q_val.value = new_value
        q_val.visits += 1

    def get_learning_statistics(self) -> Dict[str, Any]:
        """Get adaptive learning statistics."""
        success_rate = (self.successful_decisions / self.total_decisions * 100) if self.total_decisions > 0 else 0
        
        # Q-table statistics
        q_values = [qv.value for qv in self.q_table.values()]
        avg_q_value = sum(q_values) / len(q_values) if q_values else 0
        
        return {
            "total_decisions": self.total_decisions,
            "successful_decisions": self.successful_decisions,
            "success_rate": success_rate,
            "q_table_size": len(self.q_table),
            "avg_q_value": avg_q_value,
            "strategy": self.strategy.value,
        }


# Example usage
if __name__ == "__main__":
    print("=== ADAPTIVE DECISION SUPPORT DEMO ===\n")
    
    decision_support = AdaptiveDecisionSupport()
    
    # Scenario 1: Enemy contact
    print("=== SCENARIO 1: ENEMY CONTACT ===")
    context1 = decision_support.create_context(
        situation="Enemy contact at 500m",
        available_actions=["engage", "withdraw", "request_support", "flank"],
        decision_type=DecisionType.TACTICAL,
        time_pressure=0.7,
        information_certainty=0.6,
        stakes="high"
    )
    
    print(f"Situation: {context1.situation}")
    print(f"Available actions: {', '.join(context1.available_actions)}")
    print(f"Time pressure: {context1.time_pressure*100:.0f}%")
    print(f"Information certainty: {context1.information_certainty*100:.0f}%")
    
    decision1 = decision_support.recommend_action(context1)
    
    print(f"\nRecommended: {decision1.recommended_action}")
    print(f"Confidence: {decision1.confidence*100:.0f}%")
    print(f"Expected value: {decision1.expected_value:.2f}")
    print(f"Risk score: {decision1.risk_score*100:.0f}%")
    print(f"Rationale: {decision1.rationale}")
    
    if decision1.alternatives:
        print("\nAlternatives:")
        for alt, score in decision1.alternatives[:3]:
            print(f"  - {alt}: {score:.2f}")
    
    # Record outcome
    print("\n=== RECORDING OUTCOME ===")
    outcome1 = decision_support.record_outcome(
        decision1.decision_id,
        OutcomeType.SUCCESS,
        "Enemy withdrew after engagement",
        lessons_learned=["Flanking maneuver effective in this terrain"]
    )
    
    print(f"Outcome: {outcome1.outcome_type.value}")
    print(f"Success score: {outcome1.success_score:.2f}")
    print(f"Lessons: {outcome1.lessons_learned[0]}")
    
    # Scenario 2: Similar situation (adaptive learning)
    print("\n=== SCENARIO 2: SIMILAR ENEMY CONTACT ===")
    context2 = decision_support.create_context(
        situation="Enemy contact at 400m",
        available_actions=["engage", "withdraw", "request_support", "flank"],
        decision_type=DecisionType.TACTICAL,
        time_pressure=0.6,
        information_certainty=0.7,
        stakes="high"
    )
    
    # Use case-based reasoning
    decision2 = decision_support.recommend_action(
        context2,
        strategy=AdaptationStrategy.CASE_BASED
    )
    
    print(f"Situation: {context2.situation}")
    print(f"Recommended: {decision2.recommended_action}")
    print(f"Confidence: {decision2.confidence*100:.0f}%")
    print(f"Rationale: {decision2.rationale}")
    
    # Statistics
    print("\n=== LEARNING STATISTICS ===")
    stats = decision_support.get_learning_statistics()
    print(f"Total decisions: {stats['total_decisions']}")
    print(f"Successful: {stats['successful_decisions']}")
    print(f"Success rate: {stats['success_rate']:.1f}%")
    print(f"Q-table size: {stats['q_table_size']}")
    print(f"Avg Q-value: {stats['avg_q_value']:.2f}")
    print(f"Strategy: {stats['strategy']}")
