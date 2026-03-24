/**
 * ITT++ Engine - Core Type Definitions
 * Strict conformance to itt_engine.schema.json
 */

export type ConditionOperator =
  | "eq"
  | "neq"
  | "gt"
  | "gte"
  | "lt"
  | "lte"
  | "in"
  | "not_in"
  | "exists";

export type ConflictStrategy = "priority" | "confidence" | "override" | "custom";

export interface Signal {
  id: string;
  value: any;
  confidence: number;
  source?: string;
  timestamp?: string;
}

export interface Condition {
  id: string;
  signal_id: string;
  operator: ConditionOperator;
  expected_value?: any;
  weight?: number;
  required?: boolean;
}

export interface Decision {
  type: string;
  payload?: Record<string, any>;
}

export interface Rule {
  id: string;
  description?: string;
  conditions: Condition[];
  decision: Decision;
  priority: number;
  priority_group?: string;
  confidence_floor: number;
  allow_multi?: boolean;
}

export interface Conflict {
  rule_ids: string[];
  strategy: ConflictStrategy;
  resolved_rule_id?: string;
}

export interface Override {
  id: string;
  target_rule_id: string;
  reason: string;
  active: boolean;
  expires_at?: string;
  authority?: string;
}

export interface EvaluationContext {
  run_id: string;
  timestamp: string;
  domain?: string;
  metadata?: Record<string, any>;
}

export interface AuditTrail {
  rules_triggered: string[];
  rules_suppressed: string[];
  conflicts: Conflict[];
  overrides_applied: string[];
}

export interface EngineResult {
  decisions: Decision[];
  confidence: number;
  audit: AuditTrail;
}

export interface EngineInput {
  context: EvaluationContext;
  signals: Signal[];
  rules: Rule[];
  overrides?: Override[];
}

export interface ActivatedRule {
  rule: Rule;
  confidence: number;
}

export interface ConditionEvalResult {
  satisfied: boolean;
  strength: number;
}
