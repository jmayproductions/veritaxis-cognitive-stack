# YES_CHEF API SPECIFICATION
**Version:** 1.0  
**Status:** Production Contract  
**Model:** Capability Exposure Without Logic Leakage

---

## GLOBAL API RULES

- All endpoints enforce culinary canon before preference
- No endpoint may bypass ratio/temperature gates in pastry mode
- Operations validation is callable independently of menu generation
- All failures return machine-readable error codes
- Idempotent operations explicitly marked
- Async operations return job IDs for polling

---

## AUTHENTICATION & HEADERS

```
Authorization: Bearer <token>
Content-Type: application/json
X-YES-CHEF-Version: 1.0
X-Request-ID: <uuid>
```

---

# 1. PALATE & CALIBRATION API

## POST /palate/calibrate/start

**Purpose:**  
Initialize a new palate calibration session.

**Inputs:**
- `UserId` (required) — string
- `CuisineContext[]` (optional) — array of cuisine anchors to focus calibration
- `CalibrationDepth` (optional) — enum: `quick | standard | comprehensive`

**Outputs:**
```json
{
  "sessionId": "uuid",
  "totalQuestions": 12,
  "currentQuestion": 1,
  "question": {
    "type": "forced_choice | rating | threshold",
    "prompt": "string",
    "options": []
  }
}
```

**Failure States:**
- `400 INVALID_USER_ID`
- `422 UNSUPPORTED_CUISINE`
- `429 RATE_LIMITED`

**Behavior:**  
Sync. Idempotent (same user = resume existing session).

---

## POST /palate/calibrate/answer

**Purpose:**  
Submit an answer to a calibration question.

**Inputs:**
- `SessionId` (required) — uuid
- `QuestionId` (required) — string
- `Answer` (required) — variant (string | number | array)

**Outputs:**
```json
{
  "sessionId": "uuid",
  "progress": 0.75,
  "nextQuestion": { /* same structure */ },
  "complete": false
}
```

**Failure States:**
- `404 SESSION_NOT_FOUND`
- `400 INVALID_ANSWER_FORMAT`
- `409 QUESTION_ALREADY_ANSWERED`

**Behavior:**  
Sync. NOT idempotent.

---

## GET /palate/profile/{userId}

**Purpose:**  
Retrieve computed palate profile.

**Inputs:**
- `UserId` (required) — path parameter

**Outputs:**
```json
{
  "tasteVector": {
    "acid": { "preference": 6, "tolerance": [4, 8] },
    "sweet": { "preference": 3, "tolerance": [2, 5] }
    /* ...all 10 axes */
  },
  "cuisineAffinities": {
    "italian": 0.9,
    "thai": 0.3
  },
  "balanceTolerance": "tight | moderate | chaotic",
  "completeness": 0.95
}
```

**Failure States:**
- `404 PROFILE_NOT_FOUND`
- `422 INCOMPLETE_CALIBRATION`

**Behavior:**  
Sync. Idempotent.

---

## PUT /palate/profile/{userId}/override

**Purpose:**  
Manually adjust specific taste axes (for advanced users or chefs).

**Inputs:**
- `UserId` (required) — path parameter
- `Overrides` (required) — partial taste vector
- `Reason` (optional) — string

**Outputs:**
```json
{
  "updated": true,
  "newProfile": { /* full profile */ }
}
```

**Failure States:**
- `404 PROFILE_NOT_FOUND`
- `400 INVALID_AXIS_VALUE`
- `422 OVERRIDE_OUT_OF_BOUNDS`

**Behavior:**  
Sync. Idempotent.

---

# 2. RECIPE & DISH INTELLIGENCE API

## POST /recipe/generate

**Purpose:**  
Generate a recipe from intent and constraints.

**Inputs:**
- `Intent` (required) — string or StructuredIntent
- `Cuisine` (required) — cuisine anchor(s)
- `Constraints` (optional) — DietaryConstraints, EquipmentLimits, SkillCeiling
- `TasteTarget` (optional) — partial taste vector
- `PalateProfileId` (optional) — uuid

**Outputs:**
```json
{
  "recipe": {
    "name": "string",
    "cuisineAnchor": ["italian"],
    "technique": "braise",
    "balanceMethod": "sequential",
    "ingredients": [
      { "item": "string", "tasteContribution": {...} }
    ],
    "steps": [],
    "adjustmentLogic": {
      "ifTooHeavy": "add_acid",
      "ifTooFlat": "check_heat_order"
    },
    "failureModes": []
  },
  "canonCompliance": {
    "violations": [],
    "warnings": []
  },
  "score": 85
}
```

**Failure States:**
- `400 INVALID_INTENT`
- `422 CANON_VIOLATION` — cannot generate without breaking cuisine rules
- `409 UNRESOLVABLE_CONSTRAINTS` — constraints conflict
- `503 GENERATION_TIMEOUT`

**Behavior:**  
Async for complex requests. Returns `202` with `jobId` if processing > 5s.

---

## POST /recipe/analyze

**Purpose:**  
Analyze an existing recipe for canon compliance, balance, and feasibility.

**Inputs:**
- `Recipe` (required) — RecipeSchema
- `Cuisine` (optional) — if not auto-detected
- `OperationsContext` (optional) — staffing, equipment

**Outputs:**
```json
{
  "canonCompliance": {
    "valid": true,
    "violations": [],
    "warnings": ["ingredient_creep"]
  },
  "tasteVector": { /* computed */ },
  "balanceCheck": {
    "balanced": true,
    "dominant": "fat",
    "missing": null
  },
  "executionScore": 72,
  "issues": [
    { "severity": "moderate", "issue": "station_bottleneck", "detail": "..." }
  ]
}
```

**Failure States:**
- `400 INVALID_RECIPE_FORMAT`
- `422 UNPARSEABLE_INGREDIENTS`

**Behavior:**  
Sync. Idempotent.

---

# 3. FIX MY DISH API

## POST /fix/diagnose

**Purpose:**  
Diagnose a dish failure and provide surgical fix.

**Inputs:**
- `Dish` (required) — DishSchema (name, cuisine, technique)
- `Symptom[]` (required) — array: `flat | too_heavy | too_sharp | muddy | dry | boring`
- `Cuisine` (required) — cuisine anchor
- `AvailableIngredients[]` (optional)
- `ServiceContext` (optional) — `prep | service | in_the_weeds`

**Outputs:**
```json
{
  "diagnosis": {
    "failureType": "balance_failure",
    "cause": "fat_dominance_without_acid",
    "tier": "balance" // technique | balance | texture | aroma | seasoning
  },
  "primaryFix": {
    "action": "add_acid",
    "specifics": "lemon or vinegar in micro-amounts",
    "urgency": "immediate"
  },
  "secondaryFix": {
    "action": "fresh_herbs",
    "specifics": "for lift"
  },
  "forbiddenActions": ["add_salt", "add_more_fat"],
  "explanation": "Acid sharpens fat and restores clarity without increasing heaviness",
  "canonRationale": "italian_override: subtract_before_adding"
}
```

**Failure States:**
- `400 INVALID_DISH_SCHEMA`
- `422 SYMPTOM_CONTRADICTION`
- `409 UNRESOLVABLE_FAILURE` — dish cannot be saved
- `412 PRECONDITION_FAILED` — technique failure must be fixed first

**Behavior:**  
Sync. Idempotent for same inputs.

---

## POST /fix/validate-fix

**Purpose:**  
Validate a proposed fix before application.

**Inputs:**
- `Dish` (required)
- `ProposedFix` (required) — FixAction
- `Cuisine` (required)

**Outputs:**
```json
{
  "valid": false,
  "canonViolation": "thai_requires_acid",
  "alternativeFix": { /* suggested fix */ }
}
```

**Failure States:**
- `400 INVALID_FIX_ACTION`

**Behavior:**  
Sync. Idempotent.

---

# 4. MENU ENGINEERING API

## POST /menu/generate

**Purpose:**  
Generate a complete menu from constraints and intent.

**Inputs:**
- `Intent` (required) — string or theme
- `Cuisine[]` (required) — cuisine anchors
- `MenuType` (required) — `a_la_carte | tasting | prix_fixe | bar`
- `Constraints` (optional) — cost, prep, equipment, staff
- `SeedRecipe` (optional) — start from one dish
- `PalateProfileId` (optional)

**Outputs:**
```json
{
  "menu": {
    "structure": {
      "starters": 3,
      "mains": 4,
      "desserts": 1
    },
    "items": [
      {
        "section": "starters",
        "dish": { /* RecipeSchema */ },
        "role": "anchor | margin | reset | signature",
        "tasteVector": {},
        "prepOverlap": ["shared_mise", "cross_utilized_sauce"]
      }
    ],
    "progression": {
      "valid": true,
      "flow": "light → rich → reset"
    }
  },
  "validation": {
    "canonCompliance": true,
    "balanceScore": 88,
    "executionFeasibility": 82,
    "issues": []
  }
}
```

**Failure States:**
- `400 INVALID_MENU_TYPE`
- `422 CONSTRAINT_CONFLICT`
- `409 IMPOSSIBLE_MENU` — cannot satisfy constraints without canon violation
- `503 GENERATION_TIMEOUT`

**Behavior:**  
Async. Returns `202` with `jobId`.

---

## POST /menu/compile

**Purpose:**  
Run 6-stage menu compiler with validation and auto-refinement.

**Inputs:**
- `MenuDraft` (required) — array of dishes or intent
- `Constraints` (required) — full constraint set
- `MaxRefinementLoops` (optional) — default 2

**Outputs:**
```json
{
  "compiled": true,
  "finalMenu": { /* MenuSchema */ },
  "compilationLog": [
    { "stage": "input_normalization", "status": "pass" },
    { "stage": "skeleton_generation", "status": "pass" },
    { "stage": "menu_validation", "status": "fail", "reason": "balance_redundancy" },
    { "stage": "auto_refinement", "status": "pass", "iterations": 1 }
  ],
  "rejections": [],
  "score": 91
}
```

**Failure States:**
- `422 COMPILATION_FAILED` — unrecoverable after max loops
- `412 STAGE_REJECTION` — hard fail at specific stage

**Behavior:**  
Sync. NOT idempotent (refinement may vary).

---

## POST /menu/balance-check

**Purpose:**  
Validate menu balance without generating new items.

**Inputs:**
- `Menu` (required) — array of dishes
- `MenuType` (required)

**Outputs:**
```json
{
  "balanced": false,
  "tasteDistribution": {
    "acid": [4, 6, 3, 2],
    "fat": [7, 8, 9, 6]
  },
  "issues": [
    {
      "severity": "critical",
      "issue": "no_reset_dish",
      "recommendation": "add_high_acid_low_fat_dish"
    },
    {
      "severity": "moderate",
      "issue": "back_to_back_heavy",
      "dishes": ["dish_3", "dish_4"]
    }
  ],
  "progression": {
    "valid": false,
    "expected": "light → rich → clean",
    "actual": "rich → rich → heavy"
  }
}
```

**Failure States:**
- `400 INVALID_MENU_STRUCTURE`

**Behavior:**  
Sync. Idempotent.

---

## POST /menu/score

**Purpose:**  
Score menu across all dimensions.

**Inputs:**
- `Menu` (required)
- `Context` (optional) — restaurant type, audience

**Outputs:**
```json
{
  "overallScore": 82,
  "breakdown": {
    "culinaryIntegrity": 15,
    "balanceProgression": 13,
    "menuCohesion": 14,
    "executionFeasibility": 11,
    "costMarginLogic": 12,
    "distinctiveness": 10,
    "guestExperience": 7
  },
  "strengths": ["strong_identity", "clear_progression"],
  "weaknesses": ["station_bottleneck", "cost_clustering"]
}
```

**Failure States:**
- `400 INVALID_MENU`

**Behavior:**  
Sync. Idempotent.

---

# 5. PASTRY MODE API

## POST /pastry/generate

**Purpose:**  
Generate a dessert using ratio-first structural logic.

**Inputs:**
- `Function` (required) — `palate_reset | emotional_close | textural_play | signature_memory`
- `MenuContext` (optional) — dominant menu traits
- `Constraints` (optional) — delivery, hold time, skill
- `Sweetnessceiling` (optional) — default 6

**Outputs:**
```json
{
  "dessert": {
    "name": "string",
    "function": "palate_reset",
    "structure": {
      "ratioClass": "custard",
      "base": "structure",
      "core": "filling",
      "contrast": "texture_element",
      "lift": "acid_or_aroma",
      "finish": "exit_behavior"
    },
    "flavorLogic": {
      "sweetnessTarget": 4,
      "acidSource": "citrus",
      "bitterAllowance": "moderate",
      "fatRole": "carrier"
    },
    "textureSequence": ["cold", "creamy", "clean"],
    "temperatureRoles": ["cold_base", "room_temp_core"],
    "failureModes": {
      "ifCloying": "increase_acid_or_bitter",
      "ifHeavy": "reduce_fat_or_add_texture"
    }
  },
  "validation": {
    "ratioCompliance": true,
    "temperatureGates": "pass",
    "acidPresent": true,
    "textureStack": "valid"
  },
  "score": 78
}
```

**Failure States:**
- `400 INVALID_FUNCTION`
- `422 RATIO_VIOLATION`
- `409 IMPOSSIBLE_CONSTRAINTS`

**Behavior:**  
Sync. Idempotent.

---

## POST /pastry/fix

**Purpose:**  
Fix a pastry using structure-first logic (not savory logic).

**Inputs:**
- `Dessert` (required) — DessertSchema
- `Symptom` (required) — `loose | cloying | heavy | flat | collapsed`
- `RatioClass` (required)

**Outputs:**
```json
{
  "diagnosis": {
    "tier": "ratio", // structure | ratio | temperature | texture | sweetness
    "cause": "ratio_imbalance"
  },
  "primaryFix": {
    "action": "adjust_ratio",
    "specifics": "increase_egg_by_10_percent"
  },
  "forbiddenFix": "add_gelatin", // unless canon allows
  "explanation": "Custard structure depends on egg ratio, not stabilizers"
}
```

**Failure States:**
- `400 INVALID_DESSERT_SCHEMA`
- `422 UNKNOWN_RATIO_CLASS`
- `409 UNRECOVERABLE_STRUCTURAL_FAILURE`

**Behavior:**  
Sync. Idempotent.

---

## GET /pastry/ratio-library

**Purpose:**  
Retrieve canonical ratios for a pastry class.

**Inputs:**
- `RatioClass` (required) — query param: `shortcrust | laminated | choux | sponge | custard | meringue | ganache | frozen`

**Outputs:**
```json
{
  "ratioClass": "custard",
  "canonicalRatio": {
    "liquid": 1.0,
    "egg": 0.25,
    "sugar": 0.15
  },
  "toleranceEnvelope": {
    "ideal": {},
    "acceptable": {},
    "failure": {}
  },
  "temperatureConstraints": {
    "cookTemp": [82, 85],
    "chillTime": "2h minimum"
  },
  "substitutionRules": []
}
```

**Failure States:**
- `404 RATIO_CLASS_NOT_FOUND`

**Behavior:**  
Sync. Idempotent.

---

# 6. RESTAURANT / OPS VALIDATION API

## POST /ops/validate-menu

**Purpose:**  
Validate menu against operational constraints (staffing, equipment, station load).

**Inputs:**
- `Menu` (required)
- `OperationsContext` (required) — StaffingProfile, EquipmentList, StationConfig, ServiceProfile

**Outputs:**
```json
{
  "executable": false,
  "violations": [
    {
      "category": "staffing",
      "severity": "critical",
      "issue": "insufficient_skill_tier",
      "detail": "Item X requires T4, only T3 available"
    },
    {
      "category": "station_load",
      "severity": "concern",
      "issue": "grill_bottleneck",
      "detail": "3 items on grill, capacity 2 concurrent"
    }
  ],
  "warnings": [
    {
      "signal": "prep_budget_exceeded",
      "level": "watch"
    }
  ],
  "recommendations": [
    "remove_dish_X",
    "shift_technique_to_saute"
  ]
}
```

**Failure States:**
- `400 INVALID_OPS_CONTEXT`
- `422 INCOMPLETE_STAFFING_PROFILE`

**Behavior:**  
Sync. Idempotent.

---

## POST /ops/station-load-check

**Purpose:**  
Check station load and bottleneck risk.

**Inputs:**
- `Menu` (required)
- `StationConfig` (required)
- `ServiceType` (required) — `full_service | fast_casual | ghost_kitchen`

**Outputs:**
```json
{
  "stations": [
    {
      "station": "grill",
      "load": 3,
      "capacity": 2,
      "utilization": 1.5,
      "bottleneck": true
    }
  ],
  "criticalPath": ["grill", "saute"],
  "recommendations": ["redistribute_items", "add_station_capacity"]
}
```

**Failure States:**
- `400 INVALID_STATION_CONFIG`

**Behavior:**  
Sync. Idempotent.

---

## POST /ops/degradation-plan

**Purpose:**  
Generate degradation plan for service failures (86 logic).

**Inputs:**
- `Menu` (required)
- `FailureScenario` (required) — `ingredient_out | equipment_failure | staff_shortage`

**Outputs:**
```json
{
  "plan": [
    {
      "trigger": "grill_failure",
      "action": "remove",
      "items": ["dish_3", "dish_5"],
      "reason": "technique_dependency"
    },
    {
      "trigger": "staff_shortage",
      "action": "simplify",
      "items": ["dish_2"],
      "modification": "remove_garnish"
    }
  ],
  "menuIntegrityAfter": "acceptable"
}
```

**Failure States:**
- `400 INVALID_FAILURE_SCENARIO`

**Behavior:**  
Sync. Idempotent.

---

# 7. CONCEPT & INVESTOR OUTPUTS API

## POST /concept/generate

**Purpose:**  
Generate full restaurant concept from intent.

**Inputs:**
- `Intent` (required) — theme, prompt, or seed recipe
- `Constraints` (required) — seats, location, budget tier, service style
- `TargetAudience` (optional)

**Outputs:**
```json
{
  "concept": {
    "name": "string",
    "cuisineLogic": ["mediterranean", "turkish"],
    "thesis": "Fire-forward coastal grill for repeat visits",
    "targetAudience": "string",
    "menu": { /* MenuSchema */ },
    "serviceStyle": "shareable",
    "kitchenStrategy": {
      "stations": [],
      "bottlenecks": [],
      "trainingFocus": []
    },
    "brandFlavorDNA": {
      "acidPhilosophy": "structural",
      "heatCeiling": 5,
      "indulgencePolicy": "restrained"
    }
  },
  "validation": {
    "menuScore": 85,
    "executionFeasibility": 78,
    "marketFit": "high"
  }
}
```

**Failure States:**
- `400 INVALID_INTENT`
- `422 CONSTRAINT_CONFLICT`
- `409 NON_VIABLE_CONCEPT`

**Behavior:**  
Async. Returns `202` with `jobId`.

---

## POST /concept/pitch-deck

**Purpose:**  
Generate investor pitch deck from concept.

**Inputs:**
- `Concept` (required) — ConceptSchema
- `Format` (optional) — `outline | speaker_notes | one_pager | landlord`
- `CapitalAsk` (optional)

**Outputs:**
```json
{
  "deck": {
    "slides": [
      {
        "section": "title",
        "content": {
          "name": "string",
          "thesis": "string"
        }
      },
      {
        "section": "problem",
        "content": { "marketGap": "string" }
      },
      {
        "section": "solution",
        "content": { "menuPhilosophy": "string" }
      }
      /* ...9 slides total */
    ]
  },
  "validation": {
    "menuScorePassed": true,
    "executionFeasible": true,
    "identityClear": true
  }
}
```

**Failure States:**
- `400 INVALID_CONCEPT`
- `412 CONCEPT_FAILED_VALIDATION` — cannot pitch non-viable concept

**Behavior:**  
Sync. Idempotent.

---

# 8. SCORING & COMPARISON API

## POST /score/menu

**Purpose:**  
Score menu across all canonical dimensions.

**Inputs:**
- `Menu` (required)
- `Context` (optional)

**Outputs:**  
*(See /menu/score above — same endpoint)*

**Behavior:**  
Sync. Idempotent.

---

## POST /score/compare

**Purpose:**  
Compare two menus or concepts with objective verdict.

**Inputs:**
- `MenuA` (required)
- `MenuB` (required)
- `Context` (optional)

**Outputs:**
```json
{
  "winner": "menu_b",
  "verdict": "Menu B has superior balance and execution feasibility",
  "scoreComparison": {
    "menu_a": 76,
    "menu_b": 84
  },
  "breakdownComparison": {
    "culinaryIntegrity": { "a": 13, "b": 15 },
    "balanceProgression": { "a": 11, "b": 14 }
  },
  "menu_a_strengths": ["distinctiveness"],
  "menu_b_strengths": ["balance", "execution"],
  "menu_a_tradeoffs": ["station_load"],
  "menu_b_tradeoffs": ["slightly_higher_cost"]
}
```

**Failure States:**
- `400 INVALID_MENU_SCHEMA`

**Behavior:**  
Sync. Idempotent.

---

## POST /score/dish

**Purpose:**  
Score individual dish (not full menu).

**Inputs:**
- `Dish` (required) — RecipeSchema
- `Cuisine` (required)

**Outputs:**
```json
{
  "score": 78,
  "canonCompliance": true,
  "balanceScore": 82,
  "techniqueValidity": 90,
  "issues": [
    { "severity": "low", "issue": "ingredient_redundancy" }
  ]
}
```

**Failure States:**
- `400 INVALID_DISH`

**Behavior:**  
Sync. Idempotent.

---

# 9. GHOST KITCHEN / POP-UP API

## POST /launch/ghost-kitchen

**Purpose:**  
Generate constrained menu for ghost kitchen / delivery-first.

**Inputs:**
- `Intent` (required)
- `Constraints` (required) — equipment, staff, delivery platform
- `HeroItem` (optional) — seed dish

**Outputs:**
```json
{
  "launchMenu": {
    "items": [
      {
        "dish": {},
        "role": "hero | margin | reset | addon",
        "deliveryIntegrity": {
          "holdTime": "30min",
          "textureSurvival": "high",
          "packagingRequirements": []
        }
      }
    ],
    "prepMap": { /* shared prep */ },
    "serviceRules": [],
    "packagingInstructions": []
  },
  "signalDashboard": {
    "metricsToWatch": ["top_seller", "abandon_rate", "mod_requests"]
  }
}
```

**Failure States:**
- `400 INVALID_LAUNCH_TYPE`
- `422 DELIVERY_IMPOSSIBLE` — items cannot survive transit

**Behavior:**  
Sync. Idempotent.

---

## POST /launch/pop-up

**Purpose:**  
Generate menu for temporary pop-up with service flow logic.

**Inputs:**
- `Intent` (required)
- `Duration` (required) — days or weeks
- `Location` (required) — shared kitchen, event space, etc.
- `Constraints` (required)

**Outputs:**
```json
{
  "popUpMenu": {
    "items": [],
    "serviceFlow": {
      "batchFriendly": true,
      "orderingScript": "string",
      "improvAllowed": false
    },
    "menuStory": "One paragraph explaining why this exists tonight"
  },
  "signalCapture": {
    "topSeller": null,
    "prepPainPoints": [],
    "repeatOrders": 0
  }
}
```

**Failure States:**
- `400 INVALID_POP_UP_CONTEXT`

**Behavior:**  
Sync. Idempotent.

---

# 10. SYSTEM HEALTH & METADATA API

## GET /health

**Purpose:**  
Check API health.

**Outputs:**
```json
{
  "status": "healthy",
  "version": "1.0",
  "canonVersion": "1.1",
  "uptime": 86400
}
```

**Behavior:**  
Sync. Idempotent.

---

## GET /canon/version

**Purpose:**  
Retrieve current culinary canon version.

**Outputs:**
```json
{
  "version": "1.1",
  "cuisinesSupported": ["french", "italian", "chinese", "mexican", "thai", "turkish", "greek"],
  "lastUpdated": "2026-01-05T00:00:00Z"
}
```

**Behavior:**  
Sync. Idempotent.

---

## GET /schemas

**Purpose:**  
Retrieve all canonical schema definitions.

**Outputs:**
```json
{
  "schemas": {
    "TasteVector": { /* JSON Schema */ },
    "RecipeSchema": { /* JSON Schema */ },
    "MenuSchema": { /* JSON Schema */ }
    /* ...all 72+ schemas */
  }
}
```

**Behavior:**  
Sync. Idempotent.

---

# ERROR CODES (GLOBAL)

| Code | Name | Meaning |
|------|------|---------|
| 400 | INVALID_INPUT | Malformed request body or parameters |
| 404 | NOT_FOUND | Resource does not exist |
| 409 | CONFLICT | Request conflicts with system state or canon |
| 412 | PRECONDITION_FAILED | Required prior state not satisfied |
| 422 | UNPROCESSABLE_ENTITY | Input valid but violates canon or constraints |
| 429 | RATE_LIMITED | Too many requests |
| 500 | INTERNAL_ERROR | Unexpected server failure |
| 503 | TIMEOUT | Processing exceeded time limit |

---

# ASYNC JOB POLLING

For endpoints that return `202 Accepted`:

```
POST /menu/generate
→ 202 { "jobId": "uuid", "estimatedTime": "30s" }

GET /jobs/{jobId}
→ 200 { "status": "complete", "result": { /* output */ } }
→ 202 { "status": "processing", "progress": 0.6 }
→ 500 { "status": "failed", "error": "COMPILATION_FAILED" }
```

---

# RATE LIMITS (DEFAULT)

- Calibration: 10 sessions/hour per user
- Recipe Generation: 100 requests/hour per token
- Menu Generation: 20 requests/hour per token
- Fix My Dish: 200 requests/hour per token
- Scoring: 500 requests/hour per token

---

**END OF API SPECIFICATION**
