"""
ITT++ Core Evaluation Engine
"""

import re
import time
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from .models import (
    Condition,
    ConditionOperator,
    ConflictResolutionStrategy,
    Decision,
    DecisionType,
    EvaluationContext,
    EngineOutput,
    FallbackStrategy,
    Override,
    Rule,
    Signal,
)
from .resolvers import (
    ConfidenceWinsResolver,
    ConflictResolver,
    MultiWinnerResolver,
    PriorityWinsResolver,
    WeightedResolver,
)


class ITTPlusPlus:
    """
    Main evaluation engine for ITT++
    
    Lifecycle:
    1. Signal Extraction (caller responsibility)
    2. Condition Evaluation
    3. Rule Activation
    4. Conflict Detection
    5. Priority + Confidence Stacking
    6. Conflict Resolution
    7. Override Application
    8. Decision Synthesis
    9. Output Generation
    """
    
    def __init__(self, rules: List[Rule], resolvers: Optional[Dict[ConflictResolutionStrategy, ConflictResolver]] = None):
        self.rules = rules
        self.resolvers = resolvers or self._default_resolvers()
    
    def _default_resolvers(self) -> Dict[ConflictResolutionStrategy, ConflictResolver]:
        """Default conflict resolution strategies"""
        return {
            ConflictResolutionStrategy.PRIORITY_WINS: PriorityWinsResolver(),
            ConflictResolutionStrategy.CONFIDENCE_WINS: ConfidenceWinsResolver(),
            ConflictResolutionStrategy.WEIGHTED: WeightedResolver(),
            ConflictResolutionStrategy.MULTI_WINNER: MultiWinnerResolver(),
        }
    
    def evaluate(
        self,
        signals: Dict[str, Signal],
        overrides: Optional[List[Override]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> EngineOutput:
        """
        Main evaluation entry point
        
        Args:
            signals: Extracted signals from input
            overrides: Active overrides
            metadata: Additional context
        
        Returns:
            Complete evaluation output with decisions and audit trail
        """
        start_time = time.time()
        
        # Create evaluation context
        context = EvaluationContext(
            signals=signals,
            active_rules=self.rules,
            overrides=overrides or [],
            metadata=metadata or {},
        )
        
        # Check for pre-emptive overrides
        override_result = self._check_overrides(context)
        if override_result:
            elapsed = (time.time() - start_time) * 1000
            return self._build_override_output(override_result, context, elapsed)
        
        # Evaluate conditions for all rules
        condition_results = self._evaluate_conditions(context)
        
        # Activate rules
        activated_rules = self._activate_rules(context, condition_results)
        
        if not activated_rules:
            # No rules triggered
            elapsed = (time.time() - start_time) * 1000
            return self._build_empty_output(context, elapsed)
        
        # Detect conflicts
        conflicts = self._detect_conflicts(activated_rules)
        
        # Resolve conflicts
        resolved_decisions, suppressed = self._resolve_conflicts(conflicts, activated_rules)
        
        # Check for post-resolution overrides
        override_result = self._check_overrides(context)
        if override_result:
            resolved_decisions = [override_result[0]]
            suppressed.extend([d.rule_id for d in resolved_decisions[1:]])
        
        # Build output
        elapsed = (time.time() - start_time) * 1000
        return self._build_output(
            decisions=resolved_decisions,
            conflicts=conflicts,
            activated=[r.id for r, _, _ in activated_rules],
            suppressed=suppressed,
            context=context,
            elapsed=elapsed,
            override=override_result[1] if override_result else None
        )
    
    def _evaluate_conditions(self, context: EvaluationContext) -> Dict[str, Dict[str, Any]]:
        """
        Evaluate all conditions for all rules
        
        Returns:
            Dict mapping rule_id -> {activated: bool, confidence: float, condition_strengths: dict}
        """
        results = {}
        
        for rule in context.active_rules:
            activated, strengths = self._evaluate_condition_set(
                rule.condition_set,
                context.signals
            )
            
            confidence = rule.compute_confidence(context.signals, strengths) if activated else 0.0
            
            results[rule.id] = {
                "activated": activated,
                "confidence": confidence,
                "condition_strengths": strengths,
            }
        
        return results
    
    def _evaluate_condition_set(
        self,
        condition_set,
        signals: Dict[str, Signal]
    ) -> Tuple[bool, Dict[str, float]]:
        """
        Evaluate a set of conditions with boolean logic
        
        Returns:
            (activated, condition_strengths)
        """
        results = []
        strengths = {}
        
        for condition in condition_set.conditions:
            result, strength = self._evaluate_single_condition(condition, signals)
            results.append(result)
            strengths[condition.signal_name] = strength
        
        # Apply boolean logic
        if condition_set.logic == "AND":
            activated = all(results)
        elif condition_set.logic == "OR":
            activated = any(results)
        elif condition_set.logic == "NOT":
            activated = not all(results)
        else:
            activated = False
        
        return activated, strengths
    
    def _evaluate_single_condition(
        self,
        condition: Condition,
        signals: Dict[str, Signal]
    ) -> Tuple[bool, float]:
        """
        Evaluate a single condition
        
        Returns:
            (result, strength)
            - result: bool indicating if condition is satisfied
            - strength: float 0-1 indicating strength (for soft conditions)
        """
        # Handle missing signal
        if condition.signal_name not in signals:
            if condition.fallback == FallbackStrategy.FAIL:
                return False, 0.0
            elif condition.fallback == FallbackStrategy.SKIP:
                return True, 0.5  # Neutral
            elif condition.fallback == FallbackStrategy.DEFAULT:
                signal_value = condition.default_value
            else:
                return False, 0.0
        else:
            signal_value = signals[condition.signal_name].value
        
        # Evaluate based on operator
        result = self._apply_operator(
            signal_value,
            condition.operator,
            condition.threshold
        )
        
        # For soft conditions, compute strength
        if condition.is_soft and isinstance(signal_value, (int, float)):
            strength = self._compute_strength(signal_value, condition.threshold, condition.operator)
        else:
            strength = 1.0 if result else 0.0
        
        return result, strength
    
    def _apply_operator(self, value: Any, operator: ConditionOperator, threshold: Any) -> bool:
        """Apply comparison operator"""
        try:
            if operator == ConditionOperator.EQUALS:
                return value == threshold
            elif operator == ConditionOperator.NOT_EQUALS:
                return value != threshold
            elif operator == ConditionOperator.GREATER_THAN:
                return value > threshold
            elif operator == ConditionOperator.GREATER_THAN_OR_EQUAL:
                return value >= threshold
            elif operator == ConditionOperator.LESS_THAN:
                return value < threshold
            elif operator == ConditionOperator.LESS_THAN_OR_EQUAL:
                return value <= threshold
            elif operator == ConditionOperator.IN:
                return value in threshold
            elif operator == ConditionOperator.NOT_IN:
                return value not in threshold
            elif operator == ConditionOperator.CONTAINS:
                return threshold in value
            elif operator == ConditionOperator.MATCHES:
                return bool(re.match(threshold, str(value)))
            elif operator == ConditionOperator.EXISTS:
                return value is not None
            else:
                return False
        except Exception:
            return False
    
    def _compute_strength(self, value: float, threshold: float, operator: ConditionOperator) -> float:
        """Compute strength for soft conditions (0-1 scale)"""
        if operator in [ConditionOperator.GREATER_THAN, ConditionOperator.GREATER_THAN_OR_EQUAL]:
            if value >= threshold:
                return min(1.0, (value - threshold) / threshold + 0.5) if threshold != 0 else 1.0
            else:
                return max(0.0, value / threshold * 0.5) if threshold != 0 else 0.0
        elif operator in [ConditionOperator.LESS_THAN, ConditionOperator.LESS_THAN_OR_EQUAL]:
            if value <= threshold:
                return min(1.0, (threshold - value) / threshold + 0.5) if threshold != 0 else 1.0
            else:
                return max(0.0, threshold / value * 0.5) if value != 0 else 0.0
        else:
            return 1.0 if self._apply_operator(value, operator, threshold) else 0.0
    
    def _activate_rules(
        self,
        context: EvaluationContext,
        condition_results: Dict[str, Dict[str, Any]]
    ) -> List[Tuple[Rule, Decision, float]]:
        """
        Activate rules whose conditions are satisfied
        
        Returns:
            List of (rule, decision, confidence) tuples
        """
        activated = []
        
        for rule in context.active_rules:
            result = condition_results[rule.id]
            if result["activated"]:
                decision = Decision(
                    decision_type=DecisionType(rule.decision_template.get("type", "custom")),
                    payload=rule.decision_template,
                    confidence=result["confidence"],
                    rule_id=rule.id,
                    rule_name=rule.name,
                )
                activated.append((rule, decision, result["confidence"]))
        
        return activated
    
    def _detect_conflicts(
        self,
        activated_rules: List[Tuple[Rule, Decision, float]]
    ) -> List[List[Tuple[Rule, Decision, float]]]:
        """
        Detect conflicts between activated rules
        
        Returns:
            List of conflict groups (each group is a list of conflicting rules)
        """
        if len(activated_rules) <= 1:
            return []
        
        conflicts = []
        processed = set()
        
        for i, (rule1, dec1, conf1) in enumerate(activated_rules):
            if i in processed:
                continue
            
            conflict_group = [(rule1, dec1, conf1)]
            
            for j, (rule2, dec2, conf2) in enumerate(activated_rules[i+1:], start=i+1):
                if j in processed:
                    continue
                
                if self._is_conflicting(dec1, dec2):
                    conflict_group.append((rule2, dec2, conf2))
                    processed.add(j)
            
            if len(conflict_group) > 1:
                conflicts.append(conflict_group)
                processed.add(i)
        
        return conflicts
    
    def _is_conflicting(self, dec1: Decision, dec2: Decision) -> bool:
        """Check if two decisions conflict"""
        # Type collision
        if dec1.decision_type != dec2.decision_type:
            # ALLOW vs BLOCK is a conflict
            if {dec1.decision_type, dec2.decision_type} == {DecisionType.ALLOW, DecisionType.BLOCK}:
                return True
        
        # Same type but different payloads may conflict (domain-specific)
        # For now, treat same type as non-conflicting
        return False
    
    def _resolve_conflicts(
        self,
        conflicts: List[List[Tuple[Rule, Decision, float]]],
        all_activated: List[Tuple[Rule, Decision, float]]
    ) -> Tuple[List[Decision], List[Dict[str, Any]]]:
        """
        Resolve all conflicts
        
        Returns:
            (resolved_decisions, suppressed_rules_info)
        """
        if not conflicts:
            return [dec for _, dec, _ in all_activated], []
        
        resolved = []
        suppressed = []
        processed_rules = set()
        
        for conflict_group in conflicts:
            # Determine resolution strategy (use first rule's strategy)
            strategy = conflict_group[0][0].conflict_strategy
            resolver = self.resolvers.get(strategy)
            
            if not resolver:
                # Default to priority wins
                resolver = self.resolvers[ConflictResolutionStrategy.PRIORITY_WINS]
            
            # Resolve conflict
            winner, losers = resolver.resolve(conflict_group)
            resolved.append(winner)
            
            # Track processed rules
            for rule, _, _ in conflict_group:
                processed_rules.add(rule.id)
            
            # Record suppressed
            for rule, dec, conf in losers:
                suppressed.append({
                    "rule_id": rule.id,
                    "rule_name": rule.name,
                    "decision_type": dec.decision_type.value,
                    "confidence": conf,
                    "suppression_reason": f"Lost conflict resolution ({strategy.value})",
                })
        
        # Add non-conflicting rules
        for rule, dec, _ in all_activated:
            if rule.id not in processed_rules:
                resolved.append(dec)
        
        return resolved, suppressed
    
    def _check_overrides(self, context: EvaluationContext) -> Optional[Tuple[Decision, Dict[str, Any]]]:
        """
        Check if any overrides apply
        
        Returns:
            (override_decision, override_metadata) or None
        """
        current_time = context.timestamp
        
        for override in context.overrides:
            if not override.is_active(current_time):
                continue
            
            if override.matches_context(context.signals):
                decision = Decision(
                    decision_type=DecisionType(override.decision.get("type", "custom")),
                    payload=override.decision,
                    confidence=1.0,
                    rule_id=f"override_{override.id}",
                    rule_name=f"Override: {override.reason}",
                )
                
                metadata = {
                    "type": override.override_type.value,
                    "reason": override.reason,
                    "author": override.author,
                    "override_id": override.id,
                }
                
                return decision, metadata
        
        return None
    
    def _build_output(
        self,
        decisions: List[Decision],
        conflicts: List[List[Tuple[Rule, Decision, float]]],
        activated: List[str],
        suppressed: List[Dict[str, Any]],
        context: EvaluationContext,
        elapsed: float,
        override: Optional[Dict[str, Any]] = None
    ) -> EngineOutput:
        """Build complete engine output"""
        return EngineOutput(
            decisions=decisions,
            conflicts_detected=[
                {
                    "rules": [r.id for r, _, _ in group],
                    "resolution_strategy": group[0][0].conflict_strategy.value,
                }
                for group in conflicts
            ],
            rules_triggered=activated,
            rules_suppressed=suppressed,
            signals_used=[
                {
                    "name": s.name,
                    "value": s.value,
                    "confidence": s.confidence,
                    "source": s.source,
                }
                for s in context.signals.values()
            ],
            override_applied=override,
            evaluation_time_ms=elapsed,
        )
    
    def _build_empty_output(self, context: EvaluationContext, elapsed: float) -> EngineOutput:
        """Build output when no rules triggered"""
        return EngineOutput(
            decisions=[],
            conflicts_detected=[],
            rules_triggered=[],
            rules_suppressed=[],
            signals_used=[
                {
                    "name": s.name,
                    "value": s.value,
                    "confidence": s.confidence,
                }
                for s in context.signals.values()
            ],
            evaluation_time_ms=elapsed,
        )
    
    def _build_override_output(
        self,
        override_result: Tuple[Decision, Dict[str, Any]],
        context: EvaluationContext,
        elapsed: float
    ) -> EngineOutput:
        """Build output when override is applied"""
        decision, override_meta = override_result
        return EngineOutput(
            decisions=[decision],
            conflicts_detected=[],
            rules_triggered=[],
            rules_suppressed=[{"reason": "Override applied", "all_rules": "suppressed"}],
            signals_used=[
                {
                    "name": s.name,
                    "value": s.value,
                    "confidence": s.confidence,
                }
                for s in context.signals.values()
            ],
            override_applied=override_meta,
            evaluation_time_ms=elapsed,
        )
