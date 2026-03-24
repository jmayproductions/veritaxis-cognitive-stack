/**
 * ITT++ Engine - Condition Evaluators
 * Deterministic signal and condition evaluation
 */

import {
  Signal,
  Condition,
  ConditionOperator,
  ConditionEvalResult,
} from "./types";

export class ConditionEvaluator {
  /**
   * Evaluate a single condition against available signals
   */
  evaluate(
    condition: Condition,
    signals: Map<string, Signal>
  ): ConditionEvalResult {
    const signal = signals.get(condition.signal_id);

    // Handle missing signal
    if (!signal) {
      if (condition.required !== false) {
        return { satisfied: false, strength: 0 };
      }
      // Optional condition - neutral contribution
      return { satisfied: true, strength: 0.5 };
    }

    const satisfied = this.applyOperator(
      signal.value,
      condition.operator,
      condition.expected_value
    );

    // Compute strength (for weighted confidence)
    const weight = condition.weight ?? 1.0;
    const signalConfidence = signal.confidence;
    const strength = satisfied ? signalConfidence * weight : 0;

    return { satisfied, strength };
  }

  /**
   * Apply comparison operator
   * Must match Python implementation exactly
   */
  private applyOperator(
    value: any,
    operator: ConditionOperator,
    expected: any
  ): boolean {
    try {
      switch (operator) {
        case "eq":
          return value === expected;
        case "neq":
          return value !== expected;
        case "gt":
          return value > expected;
        case "gte":
          return value >= expected;
        case "lt":
          return value < expected;
        case "lte":
          return value <= expected;
        case "in":
          return Array.isArray(expected) && expected.includes(value);
        case "not_in":
          return Array.isArray(expected) && !expected.includes(value);
        case "exists":
          return value !== null && value !== undefined;
        default:
          return false;
      }
    } catch {
      return false;
    }
  }

  /**
   * Evaluate all conditions for a rule
   * Returns activation status and aggregate confidence
   */
  evaluateRule(
    conditions: Condition[],
    signals: Map<string, Signal>
  ): { activated: boolean; confidence: number } {
    const results: ConditionEvalResult[] = [];
    let totalWeight = 0;
    let weightedStrength = 0;

    for (const condition of conditions) {
      const result = this.evaluate(condition, signals);
      results.push(result);

      const weight = condition.weight ?? 1.0;
      totalWeight += weight;
      weightedStrength += result.strength;

      // If required condition fails, rule does not activate
      if (condition.required !== false && !result.satisfied) {
        return { activated: false, confidence: 0 };
      }
    }

    // All required conditions passed
    const activated = results.some((r) => r.satisfied);

    // Compute confidence as weighted average
    const confidence = totalWeight > 0 ? weightedStrength / totalWeight : 0;

    return { activated, confidence };
  }
}
