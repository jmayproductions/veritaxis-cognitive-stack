/**
 * ITT++ Engine - Override Handler
 * Manages rule overrides with audit logging
 */

import { Override, Signal } from "./types";

export class OverrideManager {
  /**
   * Check if an override is currently active
   */
  isActive(override: Override, currentTime: Date): boolean {
    if (!override.active) {
      return false;
    }

    if (override.expires_at) {
      const expiryTime = new Date(override.expires_at);
      if (currentTime > expiryTime) {
        return false;
      }
    }

    return true;
  }

  /**
   * Find active overrides for a given rule
   */
  findActiveOverrides(
    ruleId: string,
    overrides: Override[],
    currentTime: Date
  ): Override[] {
    return overrides.filter((override) => {
      if (!this.isActive(override, currentTime)) {
        return false;
      }
      // Check if override targets this rule or all rules
      return override.target_rule_id === ruleId || override.target_rule_id === "*";
    });
  }

  /**
   * Check if any global overrides are active (target_rule_id === "*")
   */
  hasGlobalOverride(overrides: Override[], currentTime: Date): Override | null {
    for (const override of overrides) {
      if (
        override.target_rule_id === "*" &&
        this.isActive(override, currentTime)
      ) {
        return override;
      }
    }
    return null;
  }

  /**
   * Determine if a rule should be suppressed by overrides
   */
  shouldSuppress(
    ruleId: string,
    overrides: Override[],
    currentTime: Date
  ): boolean {
    const activeOverrides = this.findActiveOverrides(
      ruleId,
      overrides,
      currentTime
    );
    return activeOverrides.length > 0;
  }
}
