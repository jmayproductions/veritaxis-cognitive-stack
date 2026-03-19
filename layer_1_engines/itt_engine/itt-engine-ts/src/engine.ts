/**
 * ITT++ Engine - Core Evaluation Engine
 * Deterministic decision evaluation with full audit trail
 */

import {
  EngineInput,
  EngineResult,
  Signal,
  Rule,
  Override,
  ActivatedRule,
  Decision,
  ConflictStrategy,
} from "./types";
import { ConditionEvaluator } from "./evaluators";
import { ResolverRegistry } from "./resolvers";
import { OverrideManager } from "./overrides";
import { AuditBuilder } from "./audit";

export class ITTPlusPlusEngine {
  private evaluator: ConditionEvaluator;
  private resolvers: ResolverRegistry;
  private overrideManager: OverrideManager;

  constructor() {
    this.evaluator = new ConditionEvaluator();
    this.resolvers = new ResolverRegistry();
    this.overrideManager = new OverrideManager();
  }

  /**
   * Main evaluation entry point
   * Executes deterministic evaluation lifecycle
   */
  evaluate(input: EngineInput): EngineResult {
    const audit = new AuditBuilder();
    const currentTime = new Date(input.context.timestamp);

    // Step 1: Check for global overrides
    const globalOverride = this.overrideManager.hasGlobalOverride(
      input.overrides ?? [],
      currentTime
    );

    if (globalOverride) {
      audit.addOverride(globalOverride.id);
      // Suppress all rules
      input.rules.forEach((rule) => audit.addSuppressed(rule.id));

      return {
        decisions: [],
        confidence: 1.0,
        audit: audit.build(),
      };
    }

    // Step 2: Build signal map
    const signalMap = this.buildSignalMap(input.signals);

    // Step 3: Evaluate and activate rules
    const activatedRules = this.evaluateRules(
      input.rules,
      signalMap,
      input.overrides ?? [],
      currentTime,
      audit
    );

    // Step 4: Handle empty activation
    if (activatedRules.length === 0) {
      return {
        decisions: [],
        confidence: 0,
        audit: audit.build(),
      };
    }

    // Step 5: Detect conflicts
    const conflicts = this.detectConflicts(activatedRules);

    // Step 6: Resolve conflicts
    const { finalDecisions, aggregateConfidence } = this.resolveConflicts(
      activatedRules,
      conflicts,
      audit
    );

    // Step 7: Build result
    return {
      decisions: finalDecisions,
      confidence: aggregateConfidence,
      audit: audit.build(),
    };
  }

  /**
   * Build signal lookup map
   */
  private buildSignalMap(signals: Signal[]): Map<string, Signal> {
    const map = new Map<string, Signal>();
    for (const signal of signals) {
      map.set(signal.id, signal);
    }
    return map;
  }

  /**
   * Evaluate all rules and return activated ones
   */
  private evaluateRules(
    rules: Rule[],
    signals: Map<string, Signal>,
    overrides: Override[],
    currentTime: Date,
    audit: AuditBuilder
  ): ActivatedRule[] {
    const activated: ActivatedRule[] = [];

    for (const rule of rules) {
      // Check if rule is overridden
      if (this.overrideManager.shouldSuppress(rule.id, overrides, currentTime)) {
        const activeOverrides = this.overrideManager.findActiveOverrides(
          rule.id,
          overrides,
          currentTime
        );
        activeOverrides.forEach((override) => audit.addOverride(override.id));
        audit.addSuppressed(rule.id);
        continue;
      }

      // Evaluate conditions
      const { activated: isActivated, confidence } =
        this.evaluator.evaluateRule(rule.conditions, signals);

      // Check confidence floor
      if (isActivated && confidence >= rule.confidence_floor) {
        audit.addTriggered(rule.id);
        activated.push({ rule, confidence });
      }
    }

    return activated;
  }

  /**
   * Detect conflicts between activated rules
   */
  private detectConflicts(activatedRules: ActivatedRule[]): ActivatedRule[][] {
    if (activatedRules.length <= 1) {
      return [];
    }

    const conflicts: ActivatedRule[][] = [];
    const processed = new Set<number>();

    for (let i = 0; i < activatedRules.length; i++) {
      if (processed.has(i)) continue;

      const rule1 = activatedRules[i];
      if (rule1.rule.allow_multi) continue;

      const conflictGroup: ActivatedRule[] = [rule1];

      for (let j = i + 1; j < activatedRules.length; j++) {
        if (processed.has(j)) continue;

        const rule2 = activatedRules[j];
        if (rule2.rule.allow_multi) continue;

        // Check if decisions conflict
        if (this.decisionsConflict(rule1.rule.decision, rule2.rule.decision)) {
          conflictGroup.push(rule2);
          processed.add(j);
        }
      }

      if (conflictGroup.length > 1) {
        conflicts.push(conflictGroup);
        processed.add(i);
      }
    }

    return conflicts;
  }

  /**
   * Check if two decisions conflict
   */
  private decisionsConflict(dec1: Decision, dec2: Decision): boolean {
    // Different decision types always conflict (unless one allows multi)
    if (dec1.type !== dec2.type) {
      return true;
    }
    // Same type - assume compatible for now
    return false;
  }

  /**
   * Resolve all conflicts and produce final decisions
   */
  private resolveConflicts(
    activatedRules: ActivatedRule[],
    conflicts: ActivatedRule[][],
    audit: AuditBuilder
  ): { finalDecisions: Decision[]; aggregateConfidence: number } {
    if (conflicts.length === 0) {
      // No conflicts - all rules produce decisions
      const decisions = activatedRules.map((ar) => ar.rule.decision);
      const avgConfidence =
        activatedRules.reduce((sum, ar) => sum + ar.confidence, 0) /
        activatedRules.length;
      return { finalDecisions: decisions, aggregateConfidence: avgConfidence };
    }

    const winningRules = new Set<string>();
    const suppressedRules = new Set<string>();

    // Resolve each conflict
    for (const conflictGroup of conflicts) {
      const strategy: ConflictStrategy = "priority"; // Default strategy
      const resolver = this.resolvers.get(strategy);
      const { winner, losers } = resolver.resolve(conflictGroup);

      winningRules.add(winner.rule.id);
      losers.forEach((loser) => {
        suppressedRules.add(loser.rule.id);
        audit.addSuppressed(loser.rule.id);
      });

      // Record conflict
      audit.addConflict(
        AuditBuilder.createConflict(conflictGroup, strategy, winner.rule.id)
      );
    }

    // Collect final decisions
    const finalDecisions: Decision[] = [];
    let totalConfidence = 0;
    let count = 0;

    for (const ar of activatedRules) {
      if (!suppressedRules.has(ar.rule.id)) {
        finalDecisions.push(ar.rule.decision);
        totalConfidence += ar.confidence;
        count++;
      }
    }

    const aggregateConfidence = count > 0 ? totalConfidence / count : 0;

    return { finalDecisions, aggregateConfidence };
  }
}
