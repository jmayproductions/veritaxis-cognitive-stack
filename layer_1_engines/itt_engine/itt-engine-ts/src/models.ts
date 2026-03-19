/**
 * ITT++ Engine - Model Builders and Validators
 * Helper functions for constructing schema-compliant objects
 */

import {
  Signal,
  Condition,
  Rule,
  Override,
  EvaluationContext,
  EngineInput,
} from "./types";

/**
 * Build a signal with defaults
 */
export function createSignal(
  id: string,
  value: any,
  confidence: number = 1.0,
  source: string = "input"
): Signal {
  if (confidence < 0 || confidence > 1) {
    throw new Error("Signal confidence must be between 0 and 1");
  }
  return {
    id,
    value,
    confidence,
    source,
    timestamp: new Date().toISOString(),
  };
}

/**
 * Build a condition with defaults
 */
export function createCondition(
  id: string,
  signalId: string,
  operator: string,
  expectedValue?: any,
  options?: {
    weight?: number;
    required?: boolean;
  }
): Condition {
  return {
    id,
    signal_id: signalId,
    operator: operator as any,
    expected_value: expectedValue,
    weight: options?.weight ?? 1.0,
    required: options?.required ?? true,
  };
}

/**
 * Build a rule with defaults
 */
export function createRule(
  id: string,
  conditions: Condition[],
  decision: { type: string; payload?: any },
  priority: number,
  confidenceFloor: number = 0.5,
  options?: {
    description?: string;
    priorityGroup?: string;
    allowMulti?: boolean;
  }
): Rule {
  if (confidenceFloor < 0 || confidenceFloor > 1) {
    throw new Error("Confidence floor must be between 0 and 1");
  }

  return {
    id,
    description: options?.description,
    conditions,
    decision,
    priority,
    priority_group: options?.priorityGroup,
    confidence_floor: confidenceFloor,
    allow_multi: options?.allowMulti ?? false,
  };
}

/**
 * Build an override with defaults
 */
export function createOverride(
  id: string,
  targetRuleId: string,
  reason: string,
  authority: string,
  options?: {
    expiresAt?: string;
    active?: boolean;
  }
): Override {
  return {
    id,
    target_rule_id: targetRuleId,
    reason,
    active: options?.active ?? true,
    expires_at: options?.expiresAt,
    authority,
  };
}

/**
 * Build evaluation context
 */
export function createContext(
  runId: string,
  options?: {
    domain?: string;
    metadata?: Record<string, any>;
  }
): EvaluationContext {
  return {
    run_id: runId,
    timestamp: new Date().toISOString(),
    domain: options?.domain,
    metadata: options?.metadata,
  };
}

/**
 * Validate engine input structure
 */
export function validateInput(input: EngineInput): void {
  if (!input.context || !input.context.run_id) {
    throw new Error("Invalid context: run_id required");
  }
  if (!input.signals || input.signals.length === 0) {
    throw new Error("Invalid input: at least one signal required");
  }
  if (!input.rules || input.rules.length === 0) {
    throw new Error("Invalid input: at least one rule required");
  }
}
