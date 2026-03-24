/**
 * ITT++ Engine - Conflict Resolvers
 * Deterministic conflict resolution strategies
 */

import { ActivatedRule, Conflict, ConflictStrategy } from "./types";

export interface ConflictResolver {
  resolve(
    conflictingRules: ActivatedRule[]
  ): { winner: ActivatedRule; losers: ActivatedRule[] };
}

/**
 * Priority-based resolution
 * Highest priority wins
 */
export class PriorityResolver implements ConflictResolver {
  resolve(
    conflictingRules: ActivatedRule[]
  ): { winner: ActivatedRule; losers: ActivatedRule[] } {
    const sorted = [...conflictingRules].sort(
      (a, b) => b.rule.priority - a.rule.priority
    );
    return {
      winner: sorted[0],
      losers: sorted.slice(1),
    };
  }
}

/**
 * Confidence-based resolution
 * Highest confidence wins
 */
export class ConfidenceResolver implements ConflictResolver {
  resolve(
    conflictingRules: ActivatedRule[]
  ): { winner: ActivatedRule; losers: ActivatedRule[] } {
    const sorted = [...conflictingRules].sort(
      (a, b) => b.confidence - a.confidence
    );
    return {
      winner: sorted[0],
      losers: sorted.slice(1),
    };
  }
}

/**
 * Override-based resolution
 * Defers to override mechanism
 */
export class OverrideResolver implements ConflictResolver {
  resolve(
    conflictingRules: ActivatedRule[]
  ): { winner: ActivatedRule; losers: ActivatedRule[] } {
    // Default to first rule if no explicit override logic
    // Actual override handling happens in engine
    return {
      winner: conflictingRules[0],
      losers: conflictingRules.slice(1),
    };
  }
}

/**
 * Resolver registry
 */
export class ResolverRegistry {
  private resolvers: Map<ConflictStrategy, ConflictResolver>;

  constructor() {
    this.resolvers = new Map();
    this.registerDefaults();
  }

  private registerDefaults(): void {
    this.register("priority", new PriorityResolver());
    this.register("confidence", new ConfidenceResolver());
    this.register("override", new OverrideResolver());
  }

  register(strategy: ConflictStrategy, resolver: ConflictResolver): void {
    this.resolvers.set(strategy, resolver);
  }

  get(strategy: ConflictStrategy): ConflictResolver {
    const resolver = this.resolvers.get(strategy);
    if (!resolver) {
      // Default to priority
      return this.resolvers.get("priority")!;
    }
    return resolver;
  }
}
