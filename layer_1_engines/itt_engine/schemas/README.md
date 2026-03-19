# ITT++ Engine Schema

**Status:** Canonical / Source of Truth  
**Draft:** JSON Schema 2020-12  
**Authority:** This schema outranks all implementations

---

## 🔒 What This Schema Locks Forever

| Aspect | Constraint |
|--------|-----------|
| **Rule Semantics** | Frozen - conditions + priority + confidence = decision |
| **Priority Interaction** | Explicit - higher priority wins conflicts |
| **Confidence Scoring** | Explicit - 0-1 range, floor-based activation |
| **Override Authority** | Auditable - not hacks, explicit bypass mechanism |
| **Decision Replay** | Deterministic - same inputs = same outputs |
| **LLM Generation** | Validated - agents produce schema-compliant rules |

---

## 📐 Schema Hierarchy

```
itt_engine.schema.json
├── context (EvaluationContext)
│   ├── run_id
│   ├── timestamp
│   ├── domain
│   └── metadata
├── signals[] (Signal)
│   ├── id
│   ├── value
│   ├── confidence
│   ├── source
│   └── timestamp
├── rules[] (Rule)
│   ├── id
│   ├── description
│   ├── conditions[] (Condition)
│   │   ├── id
│   │   ├── signal_id
│   │   ├── operator (eq|neq|gt|gte|lt|lte|in|not_in|exists)
│   │   ├── expected_value
│   │   ├── weight
│   │   └── required
│   ├── decision (Decision)
│   │   ├── type
│   │   └── payload
│   ├── priority
│   ├── priority_group
│   ├── confidence_floor
│   └── allow_multi
├── overrides[] (Override)
│   ├── id
│   ├── target_rule_id
│   ├── reason
│   ├── active
│   ├── expires_at
│   └── authority
└── result (EngineResult)
    ├── decisions[] (Decision)
    ├── confidence
    └── audit
        ├── rules_triggered[]
        ├── rules_suppressed[]
        ├── conflicts[] (Conflict)
        └── overrides_applied[]
```

---

## 🎯 Core Operators

| Operator | Meaning | Example |
|----------|---------|---------|
| `eq` | Equal | `{"signal_id": "status", "operator": "eq", "expected_value": "active"}` |
| `neq` | Not equal | `{"signal_id": "tier", "operator": "neq", "expected_value": "free"}` |
| `gt` | Greater than | `{"signal_id": "toxicity", "operator": "gt", "expected_value": 0.8}` |
| `gte` | Greater than or equal | `{"signal_id": "reputation", "operator": "gte", "expected_value": 0.9}` |
| `lt` | Less than | `{"signal_id": "price", "operator": "lt", "expected_value": 100}` |
| `lte` | Less than or equal | `{"signal_id": "inventory", "operator": "lte", "expected_value": 0.2}` |
| `in` | Value in array | `{"signal_id": "country", "operator": "in", "expected_value": ["US", "CA"]}` |
| `not_in` | Value not in array | `{"signal_id": "user_id", "operator": "not_in", "expected_value": ["banned_1"]}` |
| `exists` | Signal is present | `{"signal_id": "user_email", "operator": "exists"}` |

---

## 🔄 Conflict Resolution

### Strategies

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `priority` | Highest priority wins | Default behavior - clean hierarchy |
| `confidence` | Highest confidence wins | When signal quality matters more than rule rank |
| `override` | Manual override applied | Human or system intervention |
| `custom` | Domain-specific logic | Business-specific resolution (e.g., average pricing) |

### Priority Groups (Common Patterns)

- `safety` - Overrides all others (content moderation, security)
- `compliance` - Legal/regulatory requirements
- `ux` - User experience optimization
- `monetization` - Revenue/pricing logic
- `other` - General catch-all

---

## 📋 Validation Rules

### Required Fields by Entity

**Signal:**
- `id` (string, pattern: `^[a-zA-Z_][a-zA-Z0-9_.]*$`)
- `value` (any JSON type)
- `confidence` (number, 0-1)

**Condition:**
- `id` (string)
- `signal_id` (string, must reference existing signal)
- `operator` (enum: eq|neq|gt|gte|lt|lte|in|not_in|exists)

**Rule:**
- `id` (string, unique)
- `conditions` (array, min 1)
- `decision` (object with `type`)
- `priority` (integer)
- `confidence_floor` (number, 0-1)

**Override:**
- `id` (string)
- `target_rule_id` (string, or "*" for all)
- `reason` (string, min 1 char)
- `active` (boolean)

**EngineResult:**
- `decisions` (array, may be empty)
- `confidence` (number, 0-1)
- `audit` (object with all sub-fields)

---

## 🧪 Example Files

| File | Description |
|------|-------------|
| [canonical_moderation.json](examples/canonical_moderation.json) | Content moderation with safety rules |
| [canonical_pricing.json](examples/canonical_pricing.json) | Dynamic pricing with multiple strategies |
| [canonical_override.json](examples/canonical_override.json) | Executive override bypassing safety rules |

---

## ⚖️ Authority Hierarchy

This schema is the **single source of truth**. All implementations must conform:

```
itt_engine.schema.json (CANONICAL)
    ↓ must obey
Python Implementation
TypeScript Implementation
Agent-Generated Rules
UI Tools
Documentation
```

**If there is a conflict between the schema and an implementation, the schema wins.**

---

## 🔧 Usage

### Validate a rule set:
```bash
# Using ajv-cli or similar JSON Schema validator
ajv validate -s itt_engine.schema.json -d your_rules.json
```

### Generate from LLM:
```
"Generate a rule set conforming to itt_engine.schema.json that blocks toxic content..."
```

### Serialize evaluation:
All engine runs must produce output matching the `EngineResult` schema for audit compliance.

---

## 📜 License

This schema is the property of the ITT++ project and defines the contract for all compliant engines.
