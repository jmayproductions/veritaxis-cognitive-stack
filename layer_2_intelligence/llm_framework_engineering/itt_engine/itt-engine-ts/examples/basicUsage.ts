/**
 * ITT++ Engine - Basic Usage Example
 * Demonstrates content moderation with conflict resolution
 */

import {
  ITTPlusPlusEngine,
  createSignal,
  createCondition,
  createRule,
  createContext,
  EngineInput,
} from "../src";

/**
 * Example 1: Content Moderation with Conflict
 */
function contentModerationExample() {
  console.log("=" .repeat(60));
  console.log("EXAMPLE 1: Content Moderation - Toxic Content vs High Reputation");
  console.log("=".repeat(60));

  // Create signals
  const signals = [
    createSignal("toxicity_score", 0.92, 0.95, "nlp_model"),
    createSignal("user_reputation", 0.88, 1.0, "database"),
    createSignal("content_length", 54, 1.0, "derived"),
    createSignal("user_account_age_days", 365, 1.0, "database"),
  ];

  // Define rules
  const rules = [
    createRule(
      "block_high_toxicity",
      [
        createCondition("tox_check", "toxicity_score", "gte", 0.9, {
          weight: 1.0,
          required: true,
        }),
      ],
      {
        type: "block",
        payload: {
          reason: "toxicity",
          message: "Content contains high toxicity and has been blocked",
        },
      },
      100, // priority
      0.8, // confidence floor
      {
        description: "Block content with high toxicity score",
        priorityGroup: "safety",
      }
    ),

    createRule(
      "approve_trusted_user",
      [
        createCondition("rep_check", "user_reputation", "gte", 0.85, {
          weight: 1.0,
          required: true,
        }),
        createCondition("age_check", "user_account_age_days", "gt", 30, {
          weight: 0.5,
          required: false,
        }),
      ],
      {
        type: "allow",
        payload: {
          reason: "trusted_user",
          message: "User has excellent reputation",
        },
      },
      50, // priority (lower than block_high_toxicity)
      0.7,
      {
        description: "Auto-approve content from highly reputed users",
        priorityGroup: "ux",
      }
    ),
  ];

  // Create context
  const context = createContext("run-moderation-001", {
    domain: "moderation",
    metadata: {
      session_id: "sess_abc123",
      user_id: "usr_12345",
    },
  });

  // Build input
  const input: EngineInput = {
    context,
    signals,
    rules,
    overrides: [],
  };

  // Evaluate
  const engine = new ITTPlusPlusEngine();
  const result = engine.evaluate(input);

  // Display results
  console.log("\n📊 EVALUATION RESULTS:");
  console.log(`\nDecisions: ${result.decisions.length}`);
  result.decisions.forEach((decision) => {
    console.log(`  - Type: ${decision.type}`);
    console.log(`    Payload:`, JSON.stringify(decision.payload, null, 2));
  });

  console.log(`\nAggregate Confidence: ${result.confidence.toFixed(2)}`);

  console.log("\n📋 AUDIT TRAIL:");
  console.log(`Rules Triggered: ${result.audit.rules_triggered.join(", ")}`);
  console.log(`Rules Suppressed: ${result.audit.rules_suppressed.join(", ")}`);

  if (result.audit.conflicts.length > 0) {
    console.log(`\nConflicts Detected: ${result.audit.conflicts.length}`);
    result.audit.conflicts.forEach((conflict) => {
      console.log(`  - Rules: ${conflict.rule_ids.join(" vs ")}`);
      console.log(`    Strategy: ${conflict.strategy}`);
      console.log(`    Winner: ${conflict.resolved_rule_id}`);
    });
  }

  console.log(
    `\nOverrides Applied: ${result.audit.overrides_applied.length > 0 ? result.audit.overrides_applied.join(", ") : "None"}`
  );

  console.log("\n✅ Outcome: Safety rule (block) overrode UX rule (allow)");
  console.log("   Reason: Priority 100 > Priority 50\n");
}

/**
 * Example 2: Pricing Engine with Multiple Conflicts
 */
function pricingExample() {
  console.log("=" .repeat(60));
  console.log("EXAMPLE 2: Dynamic Pricing - Surge vs VIP Discount");
  console.log("=".repeat(60));

  const signals = [
    createSignal("market_demand", 0.85, 0.92, "analytics_engine"),
    createSignal("customer_lifetime_value", 125000, 1.0, "crm_database"),
    createSignal("inventory_level", 0.15, 1.0, "inventory_system"),
  ];

  const rules = [
    createRule(
      "surge_pricing_high_demand",
      [createCondition("demand_check", "market_demand", "gte", 0.8)],
      {
        type: "price",
        payload: {
          base_price: 100.0,
          multiplier: 1.5,
          final_price: 150.0,
          reason: "high_demand_surge",
        },
      },
      100,
      0.85,
      {
        description: "Apply surge pricing when demand is high",
        priorityGroup: "monetization",
      }
    ),

    createRule(
      "vip_customer_discount",
      [createCondition("ltv_check", "customer_lifetime_value", "gte", 100000)],
      {
        type: "price",
        payload: {
          base_price: 100.0,
          discount: 0.2,
          final_price: 80.0,
          reason: "vip_loyalty_discount",
        },
      },
      90,
      0.9,
      {
        description: "Apply discount for high-value customers",
        priorityGroup: "ux",
      }
    ),

    createRule(
      "low_inventory_premium",
      [createCondition("inventory_check", "inventory_level", "lte", 0.2)],
      {
        type: "price",
        payload: {
          base_price: 100.0,
          multiplier: 1.3,
          final_price: 130.0,
          reason: "low_inventory_scarcity",
        },
      },
      80,
      0.95,
      {
        description: "Increase price when inventory is low",
        priorityGroup: "monetization",
      }
    ),
  ];

  const context = createContext("run-pricing-001", {
    domain: "pricing",
    metadata: {
      product_id: "prod_premium_001",
      customer_tier: "enterprise",
    },
  });

  const input: EngineInput = {
    context,
    signals,
    rules,
  };

  const engine = new ITTPlusPlusEngine();
  const result = engine.evaluate(input);

  console.log("\n📊 EVALUATION RESULTS:");
  console.log(`\nDecisions: ${result.decisions.length}`);
  result.decisions.forEach((decision) => {
    console.log(`  - Type: ${decision.type}`);
    console.log(`    Final Price: $${decision.payload?.final_price}`);
    console.log(`    Reason: ${decision.payload?.reason}`);
  });

  console.log(`\nAggregate Confidence: ${result.confidence.toFixed(2)}`);

  console.log("\n📋 AUDIT TRAIL:");
  console.log(`Rules Triggered: ${result.audit.rules_triggered.join(", ")}`);
  console.log(`Rules Suppressed: ${result.audit.rules_suppressed.join(", ")}`);

  if (result.audit.conflicts.length > 0) {
    console.log(`\nConflicts Detected: ${result.audit.conflicts.length}`);
    result.audit.conflicts.forEach((conflict) => {
      console.log(`  - Conflicting Rules: ${conflict.rule_ids.length}`);
      console.log(`    Winner: ${conflict.resolved_rule_id}`);
    });
  }

  console.log("\n✅ Outcome: Surge pricing won (Priority 100)");
  console.log("   VIP discount and scarcity pricing were suppressed\n");
}

/**
 * Run all examples
 */
function main() {
  console.log("\n🔱 ITT++ ENGINE - TypeScript Examples\n");

  contentModerationExample();
  pricingExample();

  console.log("=" .repeat(60));
  console.log("✅ All examples completed successfully!");
  console.log("=" .repeat(60) + "\n");
}

main();
