/**
 * ITT++ Engine - Audit Trail Builder
 * Constructs complete audit logs for evaluation runs
 */

import { AuditTrail, Conflict, ActivatedRule } from "./types";

export class AuditBuilder {
  private rulesTriggered: Set<string>;
  private rulesSuppressed: Set<string>;
  private conflicts: Conflict[];
  private overridesApplied: Set<string>;

  constructor() {
    this.rulesTriggered = new Set();
    this.rulesSuppressed = new Set();
    this.conflicts = [];
    this.overridesApplied = new Set();
  }

  addTriggered(ruleId: string): void {
    this.rulesTriggered.add(ruleId);
  }

  addSuppressed(ruleId: string): void {
    this.rulesSuppressed.add(ruleId);
  }

  addConflict(conflict: Conflict): void {
    this.conflicts.push(conflict);
  }

  addOverride(overrideId: string): void {
    this.overridesApplied.add(overrideId);
  }

  build(): AuditTrail {
    return {
      rules_triggered: Array.from(this.rulesTriggered),
      rules_suppressed: Array.from(this.rulesSuppressed),
      conflicts: this.conflicts,
      overrides_applied: Array.from(this.overridesApplied),
    };
  }

  /**
   * Create conflict record from conflicting rules
   */
  static createConflict(
    conflictingRules: ActivatedRule[],
    strategy: string,
    winnerId: string
  ): Conflict {
    return {
      rule_ids: conflictingRules.map((ar) => ar.rule.id),
      strategy: strategy as any,
      resolved_rule_id: winnerId,
    };
  }
}
