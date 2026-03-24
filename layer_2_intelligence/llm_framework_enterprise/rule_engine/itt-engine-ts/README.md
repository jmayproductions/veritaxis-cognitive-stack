# ITT++ Engine - TypeScript

**If-This-Then-That Plus Plus**  
Production-Grade Conditional Reasoning Engine

**Status:** Strict parity with Python implementation  
**Schema:** Fully conforms to `itt_engine.schema.json`

---

## 🎯 Guarantees

✅ **Deterministic** - Same input = same output  
✅ **Schema Compliant** - 100% adherence to JSON schema  
✅ **Python Parity** - Identical behavior to reference implementation  
✅ **Auditable** - Complete decision provenance  
✅ **Edge-Safe** - No Node.js dependencies, runs anywhere  

---

## 📦 Installation

```bash
npm install
npm run build
```

---

## 🚀 Quick Start

```typescript
import {
  ITTPlusPlusEngine,
  createSignal,
  createCondition,
  createRule,
  createContext,
  EngineInput,
} from "itt-engine-ts";

// Define signals
const signals = [
  createSignal("toxicity_score", 0.92, 0.95, "nlp_model"),
  createSignal("user_reputation", 0.85, 1.0, "database"),
];

// Define rules
const rules = [
  createRule(
    "block_high_toxicity",
    [createCondition("tox_check", "toxicity_score", "gte", 0.9)],
    {
      type: "block",
      payload: { reason: "High toxicity detected" },
    },
    100, // priority
    0.8  // confidence floor
  ),
];

// Create context
const context = createContext("run-001", { domain: "moderation" });

// Evaluate
const engine = new ITTPlusPlusEngine();
const result = engine.evaluate({ context, signals, rules });

console.log(result.decisions);
console.log(result.audit);
```

---

## 📖 Examples

Run the included examples:

```bash
npm run example
```

Examples demonstrate:
- Content moderation with conflict resolution
- Dynamic pricing with multiple competing rules
- Complete audit trail generation

---

## 🏗️ Architecture

### Evaluation Lifecycle (Deterministic Order)

```
1. Ingest context, signals, rules, overrides
2. Build signal map
3. Check global overrides
4. Evaluate conditions for each rule
5. Apply confidence floors
6. Activate qualifying rules
7. Detect conflicts
8. Resolve conflicts via strategy
9. Apply rule-specific overrides
10. Produce final decisions
11. Generate audit trail
```

### Core Components

| Module | Purpose |
|--------|---------|
| `engine.ts` | Main evaluation orchestrator |
| `evaluators.ts` | Condition and rule evaluation |
| `resolvers.ts` | Conflict resolution strategies |
| `overrides.ts` | Override management |
| `audit.ts` | Audit trail construction |
| `models.ts` | Helper functions for object creation |
| `types.ts` | TypeScript type definitions |

---

## 🔧 Operators

| Operator | Meaning | Example |
|----------|---------|---------|
| `eq` | Equal | `createCondition("c1", "status", "eq", "active")` |
| `neq` | Not equal | `createCondition("c2", "tier", "neq", "free")` |
| `gt` | Greater than | `createCondition("c3", "score", "gt", 0.8)` |
| `gte` | Greater or equal | `createCondition("c4", "age", "gte", 18)` |
| `lt` | Less than | `createCondition("c5", "price", "lt", 100)` |
| `lte` | Less or equal | `createCondition("c6", "stock", "lte", 10)` |
| `in` | Value in array | `createCondition("c7", "country", "in", ["US", "CA"])` |
| `not_in` | Not in array | `createCondition("c8", "id", "not_in", ["banned"])` |
| `exists` | Signal present | `createCondition("c9", "email", "exists")` |

---

## 🔄 Conflict Resolution

### Strategies

- **priority** - Highest priority wins (default)
- **confidence** - Highest confidence wins
- **override** - Manual override applied
- **custom** - Pluggable resolver (extend `ConflictResolver`)

### Example

```typescript
import { PriorityResolver, ConfidenceResolver } from "itt-engine-ts";

const engine = new ITTPlusPlusEngine();
// Resolvers are registered by default
// Custom resolvers can be added via ResolverRegistry
```

---

## 📊 Output Format

All evaluations return `EngineResult`:

```typescript
interface EngineResult {
  decisions: Decision[];        // Final decisions
  confidence: number;           // Aggregate confidence (0-1)
  audit: {
    rules_triggered: string[];  // IDs of activated rules
    rules_suppressed: string[]; // IDs of suppressed rules
    conflicts: Conflict[];      // Detected conflicts
    overrides_applied: string[];// Applied override IDs
  };
}
```

---

## 🧪 Testing Parity

To verify TypeScript matches Python:

```bash
# Run Python evaluation
python -c "
from itt_engine import ITTPlusPlus
# ... setup and evaluate
print(result.to_dict())
"

# Run TypeScript evaluation
npm run example

# Compare JSON outputs - they must match
```

---

## 🚫 Not Included

This library is **deterministic and stateless**. It does NOT:
- Execute actions (only proposes decisions)
- Store state (evaluation is pure)
- Make network calls (signals provided externally)
- Include UI components
- Use async operations (all synchronous)

---

## 📜 Schema Compliance

This implementation is a **mechanical translation** of:
1. Python reference implementation
2. `itt_engine.schema.json` (canonical)

If behavior diverges from Python or schema, this implementation is wrong.

---

## 🔒 Version Compatibility

| Component | Version |
|-----------|---------|
| TypeScript | 5.3+ |
| Node.js | 18+ |
| Schema Draft | JSON Schema 2020-12 |
| Python Engine | 1.0.0 |

---

## 📄 License

MIT
