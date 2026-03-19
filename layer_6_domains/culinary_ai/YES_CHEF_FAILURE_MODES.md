# YES_CHEF FAILURE MODE CATALOG
**Version:** 1.0  
**Purpose:** Adversarial Systems Audit  
**Scope:** All Failure Modes, Edge Cases, and Abuse Vectors

---

## FAILURE SEVERITY DEFINITIONS

| Severity | Meaning | System Behavior |
|----------|---------|-----------------|
| **SOFT** | Recoverable with adjustment | Auto-recover with user notification |
| **HARD** | Output blocked until resolved | Must return actionable error, no output |
| **TERMINAL** | Request invalidated | Full rejection, log, escalate |

---

## GLOBAL RULES

1. Silent failure is NEVER allowed
2. Canon violations never auto-correct without explanation
3. Operations failures override culinary success
4. All failures must be machine-readable
5. User must always know WHY failure occurred

---

# 1. INPUT FAILURES

---

## IF-001: Empty or Null Required Field

**Category:** INPUT FAILURES  
**Trigger Condition:** Required field is null, empty string, or missing  
**Failure Description:** Request cannot be parsed or validated  
**Severity:** HARD  
**Detection Method:** Schema validation at API gateway  
**Allowed Recovery Actions:**
- Return 400 with field-specific error
- List all missing required fields

**Required Hard Stops:** Block processing entirely  
**User-Visible Behavior:** `"error": "MISSING_REQUIRED_FIELD", "fields": ["cuisine", "dish"]`  
**Internal Logging Requirement:** Log request ID, missing fields, timestamp

---

## IF-002: Invalid Cuisine Anchor

**Category:** INPUT FAILURES  
**Trigger Condition:** Cuisine not in supported set: `[french, italian, chinese, mexican, thai, turkish, greek]`  
**Failure Description:** Canon cannot be loaded; cultural logic undefined  
**Severity:** HARD  
**Detection Method:** Enum validation against canon registry  
**Allowed Recovery Actions:**
- Return 422 with supported cuisines list
- Suggest closest match if detectable

**Required Hard Stops:** No recipe/menu generation without valid cuisine  
**User-Visible Behavior:** `"error": "UNSUPPORTED_CUISINE", "supported": [...]`  
**Internal Logging Requirement:** Log attempted cuisine, request context

---

## IF-003: Taste Vector Out of Bounds

**Category:** INPUT FAILURES  
**Trigger Condition:** Taste axis value < 0 or > 10  
**Failure Description:** Taste vector mathematically invalid  
**Severity:** SOFT  
**Detection Method:** Range validation per axis  
**Allowed Recovery Actions:**
- Clamp to [0, 10]
- Notify user of adjustment

**Required Hard Stops:** None (clamped)  
**User-Visible Behavior:** `"warning": "TASTE_VALUE_CLAMPED", "axis": "acid", "original": 12, "adjusted": 10`  
**Internal Logging Requirement:** Log original vs adjusted values

---

## IF-004: Contradictory Symptoms

**Category:** INPUT FAILURES  
**Trigger Condition:** Symptom array contains mutually exclusive states (e.g., `too_heavy` AND `too_light`)  
**Failure Description:** Diagnosis impossible; symptoms conflict  
**Severity:** HARD  
**Detection Method:** Symptom compatibility matrix check  
**Allowed Recovery Actions:**
- Return 422 with conflicting symptoms identified
- Request clarification

**Required Hard Stops:** No diagnosis until resolved  
**User-Visible Behavior:** `"error": "SYMPTOM_CONTRADICTION", "conflicts": [["too_heavy", "too_light"]]`  
**Internal Logging Requirement:** Log symptom set, contradiction pairs

---

## IF-005: Invalid Recipe Schema

**Category:** INPUT FAILURES  
**Trigger Condition:** Recipe object fails structural validation (missing steps, invalid ingredient format)  
**Failure Description:** Recipe cannot be analyzed or scored  
**Severity:** HARD  
**Detection Method:** JSON Schema validation  
**Allowed Recovery Actions:**
- Return 400 with schema violation details
- Provide schema reference

**Required Hard Stops:** Block analysis  
**User-Visible Behavior:** `"error": "INVALID_RECIPE_SCHEMA", "violations": [...]`  
**Internal Logging Requirement:** Log schema path, violation type

---

## IF-006: Constraint Set Self-Contradiction

**Category:** INPUT FAILURES  
**Trigger Condition:** Constraints mathematically impossible (e.g., 0 staff + 10-item menu + 15-minute service)  
**Failure Description:** No valid solution exists within constraint space  
**Severity:** TERMINAL  
**Detection Method:** Constraint solver pre-check  
**Allowed Recovery Actions:**
- Return 409 with constraint conflict analysis
- Identify minimum relaxation required

**Required Hard Stops:** Reject request entirely  
**User-Visible Behavior:** `"error": "CONSTRAINT_CONFLICT", "analysis": {...}`  
**Internal Logging Requirement:** Log full constraint set, conflict graph

---

## IF-007: Unrecognized Ingredient

**Category:** INPUT FAILURES  
**Trigger Condition:** Ingredient not in canonical ingredient database  
**Failure Description:** Taste contribution unknown; balance calculations unreliable  
**Severity:** SOFT  
**Detection Method:** Ingredient lookup failure  
**Allowed Recovery Actions:**
- Flag ingredient as `unknown`
- Continue with reduced confidence score
- Request user classification

**Required Hard Stops:** None (degraded mode)  
**User-Visible Behavior:** `"warning": "UNKNOWN_INGREDIENT", "item": "xyz", "impact": "balance_score_reduced"`  
**Internal Logging Requirement:** Log unknown ingredient for database expansion

---

## IF-008: Palate Profile Incomplete

**Category:** INPUT FAILURES  
**Trigger Condition:** Calibration completeness < 0.7 when palate-dependent operation requested  
**Failure Description:** Insufficient data for personalized recommendations  
**Severity:** SOFT  
**Detection Method:** Profile completeness check  
**Allowed Recovery Actions:**
- Proceed with defaults
- Notify user of reduced personalization
- Prompt calibration completion

**Required Hard Stops:** None  
**User-Visible Behavior:** `"warning": "INCOMPLETE_PALATE", "completeness": 0.45, "recommendation": "complete_calibration"`  
**Internal Logging Requirement:** Log completeness, missing axes

---

# 2. CANON CONFLICT FAILURES

---

## CC-001: User Forces Canon Violation

**Category:** CANON CONFLICT FAILURES  
**Trigger Condition:** User explicitly requests output that violates cuisine tenets (e.g., "Thai curry without acid")  
**Failure Description:** Requested modification would produce culturally invalid food  
**Severity:** HARD  
**Detection Method:** Canon enforcement layer post-generation  
**Allowed Recovery Actions:**
- Return 422 with canon explanation
- Offer culturally valid alternative
- Never silently comply

**Required Hard Stops:** Block output that violates canon  
**User-Visible Behavior:** 
```json
{
  "error": "CANON_VIOLATION",
  "cuisine": "thai",
  "tenet": "simultaneous_balance",
  "violation": "acid_removal",
  "alternative": "reduce_acid_intensity_via_tamarind"
}
```
**Internal Logging Requirement:** Log violation type, user request, alternative offered

---

## CC-002: Fusion Without Justification

**Category:** CANON CONFLICT FAILURES  
**Trigger Condition:** Recipe/menu combines cuisines without declared logic  
**Failure Description:** Cultural cosplay detected; no fusion rationale  
**Severity:** SOFT  
**Detection Method:** Multi-cuisine detection + justification check  
**Allowed Recovery Actions:**
- Request fusion rationale
- Suggest dominant cuisine anchor
- Reduce score if proceeded

**Required Hard Stops:** None (degraded)  
**User-Visible Behavior:** `"warning": "FUSION_UNJUSTIFIED", "cuisines": ["italian", "chinese"], "required": "fusion_rationale"`  
**Internal Logging Requirement:** Log cuisine combination, missing justification

---

## CC-003: Technique Mismatch for Cuisine

**Category:** CANON CONFLICT FAILURES  
**Trigger Condition:** Technique inappropriate for declared cuisine (e.g., wok hei on Italian dish)  
**Failure Description:** Technique violates cultural logic  
**Severity:** SOFT  
**Detection Method:** Technique-cuisine compatibility matrix  
**Allowed Recovery Actions:**
- Flag as warning
- Suggest appropriate technique
- Continue with reduced culinary integrity score

**Required Hard Stops:** None  
**User-Visible Behavior:** `"warning": "TECHNIQUE_MISMATCH", "technique": "wok_hei", "cuisine": "italian", "suggested": "saute"`  
**Internal Logging Requirement:** Log technique, cuisine, mismatch reason

---

## CC-004: Balance Method Violation

**Category:** CANON CONFLICT FAILURES  
**Trigger Condition:** Dish uses wrong balance method for cuisine (e.g., sequential balance in Thai)  
**Failure Description:** Structural approach violates cuisine's fundamental logic  
**Severity:** HARD  
**Detection Method:** Balance method declaration vs cuisine requirements  
**Allowed Recovery Actions:**
- Return 422 with correct balance method
- Explain why this matters

**Required Hard Stops:** Block if explicitly wrong method requested  
**User-Visible Behavior:** 
```json
{
  "error": "BALANCE_METHOD_VIOLATION",
  "cuisine": "thai",
  "required": "simultaneous",
  "provided": "sequential"
}
```
**Internal Logging Requirement:** Log balance method mismatch

---

## CC-005: Ingredient Creep Threshold Exceeded

**Category:** CANON CONFLICT FAILURES  
**Trigger Condition:** Italian dish > 6 ingredients without justification  
**Failure Description:** Cuisine-specific ingredient ceiling violated  
**Severity:** SOFT  
**Detection Method:** Ingredient count vs cuisine ceiling  
**Allowed Recovery Actions:**
- Flag violation
- Request justification
- Reduce cohesion score

**Required Hard Stops:** None  
**User-Visible Behavior:** `"warning": "INGREDIENT_CREEP", "count": 9, "ceiling": 6, "cuisine": "italian"`  
**Internal Logging Requirement:** Log ingredient list, count, cuisine

---

## CC-006: Seasoning-First Fix Attempt

**Category:** CANON CONFLICT FAILURES  
**Trigger Condition:** Fix-my-dish suggests salt/seasoning before technique/balance checked  
**Failure Description:** Fix hierarchy violated  
**Severity:** HARD  
**Detection Method:** Fix tier validation  
**Allowed Recovery Actions:**
- Block seasoning fix
- Return higher-tier diagnosis first
- Explain fix hierarchy

**Required Hard Stops:** Seasoning fix blocked until higher tiers cleared  
**User-Visible Behavior:** `"error": "FIX_HIERARCHY_VIOLATION", "blocked_fix": "add_salt", "required_check": "technique"`  
**Internal Logging Requirement:** Log attempted fix, blocked tier

---

## CC-007: Cultural Tenet Override Attempt

**Category:** CANON CONFLICT FAILURES  
**Trigger Condition:** User attempts to disable or override a hard tenet (e.g., "ignore Italian simplicity rule")  
**Failure Description:** Canon override not permitted  
**Severity:** TERMINAL  
**Detection Method:** Override flag detection + tenet hardness check  
**Allowed Recovery Actions:**
- Reject request entirely
- Explain tenet non-negotiability

**Required Hard Stops:** Full rejection  
**User-Visible Behavior:** `"error": "TENET_OVERRIDE_FORBIDDEN", "tenet": "ingredient_minimalism", "cuisine": "italian"`  
**Internal Logging Requirement:** Log override attempt, escalate for abuse tracking

---

# 3. OPERATIONAL FAILURES

---

## OF-001: Staffing Skill Gap

**Category:** OPERATIONAL FAILURES  
**Trigger Condition:** Menu item requires skill tier (e.g., T4) not available in staffing profile  
**Failure Description:** Menu cannot be executed with available staff  
**Severity:** HARD  
**Detection Method:** Technique-to-tier mapping vs staffing profile  
**Allowed Recovery Actions:**
- Return which items require unavailable skills
- Suggest technique substitutions
- Offer simplified menu alternative

**Required Hard Stops:** Block menu validation pass  
**User-Visible Behavior:** 
```json
{
  "error": "STAFFING_SKILL_GAP",
  "required": "T4",
  "available": "T3",
  "items": ["dish_x", "dish_y"]
}
```
**Internal Logging Requirement:** Log skill gaps, items affected

---

## OF-002: Equipment Capacity Exceeded

**Category:** OPERATIONAL FAILURES  
**Trigger Condition:** Items require more equipment capacity than available (e.g., 5 grill items, 2-burner grill)  
**Failure Description:** Physical execution impossible  
**Severity:** HARD  
**Detection Method:** Equipment load calculation  
**Allowed Recovery Actions:**
- Identify bottleneck equipment
- Suggest item removal or technique shift
- Calculate minimum capacity required

**Required Hard Stops:** Block menu pass  
**User-Visible Behavior:** `"error": "EQUIPMENT_CAPACITY_EXCEEDED", "equipment": "grill", "required": 5, "available": 2`  
**Internal Logging Requirement:** Log equipment type, load vs capacity

---

## OF-003: Station Bottleneck Critical

**Category:** OPERATIONAL FAILURES  
**Trigger Condition:** Station utilization > 1.5x capacity  
**Failure Description:** Service will fail; tickets will back up  
**Severity:** HARD  
**Detection Method:** Station load engine calculation  
**Allowed Recovery Actions:**
- Identify bottleneck station
- Suggest item redistribution
- Flag critical path

**Required Hard Stops:** Block unless acknowledged  
**User-Visible Behavior:** `"error": "STATION_BOTTLENECK_CRITICAL", "station": "saute", "utilization": 1.8`  
**Internal Logging Requirement:** Log station loads, critical path

---

## OF-004: Prep Budget Exceeded

**Category:** OPERATIONAL FAILURES  
**Trigger Condition:** Total prep hours > available staff hours  
**Failure Description:** Menu cannot be prepped before service  
**Severity:** HARD  
**Detection Method:** Prep time aggregation vs staff availability  
**Allowed Recovery Actions:**
- Show prep vs availability gap
- Suggest prep-heavy item removal
- Identify cross-utilization opportunities

**Required Hard Stops:** Block validation  
**User-Visible Behavior:** `"error": "PREP_BUDGET_EXCEEDED", "required_hours": 12, "available_hours": 8`  
**Internal Logging Requirement:** Log prep breakdown by item

---

## OF-005: Service Context Mismatch

**Category:** OPERATIONAL FAILURES  
**Trigger Condition:** Menu designed for wrong service context (e.g., tasting menu in fast casual)  
**Failure Description:** Menu incompatible with service profile  
**Severity:** HARD  
**Detection Method:** Menu type vs service profile compatibility  
**Allowed Recovery Actions:**
- Return context mismatch
- Suggest appropriate menu type
- Offer conversion path

**Required Hard Stops:** Block if fundamental mismatch  
**User-Visible Behavior:** `"error": "SERVICE_CONTEXT_MISMATCH", "menu_type": "tasting", "context": "fast_casual"`  
**Internal Logging Requirement:** Log mismatch type

---

## OF-006: Ticket Time Impossible

**Category:** OPERATIONAL FAILURES  
**Trigger Condition:** Calculated ticket time > service context maximum  
**Failure Description:** Customers will wait too long; service fails  
**Severity:** HARD  
**Detection Method:** Ticket time calculation vs context ceiling  
**Allowed Recovery Actions:**
- Return time analysis
- Identify slowest items
- Suggest parallel cooking opportunities

**Required Hard Stops:** Block validation  
**User-Visible Behavior:** `"error": "TICKET_TIME_EXCEEDED", "calculated": "25min", "ceiling": "12min"`  
**Internal Logging Requirement:** Log time breakdown by item

---

## OF-007: Degradation Removes All Items

**Category:** OPERATIONAL FAILURES  
**Trigger Condition:** Degradation plan would remove entire menu  
**Failure Description:** No survivable menu exists under failure scenario  
**Severity:** TERMINAL  
**Detection Method:** Degradation simulator  
**Allowed Recovery Actions:**
- Reject menu as non-resilient
- Require menu redesign

**Required Hard Stops:** Full rejection  
**User-Visible Behavior:** `"error": "MENU_NOT_RESILIENT", "scenario": "grill_failure", "surviving_items": 0`  
**Internal Logging Requirement:** Log degradation scenario, menu composition

---

# 4. PASTRY STRUCTURAL FAILURES

---

## PS-001: Ratio Violation

**Category:** PASTRY STRUCTURAL FAILURES  
**Trigger Condition:** Ingredient ratio outside tolerance envelope for ratio class  
**Failure Description:** Structural failure guaranteed; dessert will not set/rise/hold  
**Severity:** TERMINAL  
**Detection Method:** Ratio calculation vs class tolerance  
**Allowed Recovery Actions:**
- Return exact ratio violation
- Show canonical ratio
- Calculate required adjustment

**Required Hard Stops:** Block dessert generation/validation  
**User-Visible Behavior:** 
```json
{
  "error": "RATIO_VIOLATION",
  "class": "custard",
  "ratio": "egg:liquid",
  "provided": 0.15,
  "required": [0.20, 0.30],
  "fix": "increase_egg_by_33_percent"
}
```
**Internal Logging Requirement:** Log ratio class, deviation, item

---

## PS-002: Temperature Gate Failure

**Category:** PASTRY STRUCTURAL FAILURES  
**Trigger Condition:** Temperature requirement violated (e.g., butter temp for lamination)  
**Failure Description:** Process will fail; structure compromised  
**Severity:** HARD  
**Detection Method:** Temperature constraint validation  
**Allowed Recovery Actions:**
- Return temperature requirement
- Explain consequence of violation
- Suggest environment adjustment

**Required Hard Stops:** Block if temperature-critical process  
**User-Visible Behavior:** `"error": "TEMPERATURE_GATE_FAILED", "process": "lamination", "required": "4C_butter", "consequence": "butter_melts_into_dough"`  
**Internal Logging Requirement:** Log temperature domain, violation

---

## PS-003: Texture Stack Incomplete

**Category:** PASTRY STRUCTURAL FAILURES  
**Trigger Condition:** Dessert has < 2 texture elements  
**Failure Description:** One-note dessert; canon violation  
**Severity:** SOFT  
**Detection Method:** Texture element count  
**Allowed Recovery Actions:**
- Flag incomplete texture
- Suggest missing texture type
- Reduce score

**Required Hard Stops:** None  
**User-Visible Behavior:** `"warning": "TEXTURE_STACK_INCOMPLETE", "found": 1, "required": 2`  
**Internal Logging Requirement:** Log texture elements present

---

## PS-004: Sweetness Ceiling Exceeded

**Category:** PASTRY STRUCTURAL FAILURES  
**Trigger Condition:** Sweetness > 6 without acid/bitter counterweight  
**Failure Description:** Cloying finish; palate fatigue  
**Severity:** HARD  
**Detection Method:** Sweetness + counterweight validation  
**Allowed Recovery Actions:**
- Block or require counterweight addition
- Calculate minimum acid/bitter

**Required Hard Stops:** Block if no counterweight  
**User-Visible Behavior:** `"error": "SWEETNESS_UNBALANCED", "sweetness": 8, "counterweight_required": "acid_or_bitter"`  
**Internal Logging Requirement:** Log sweetness level, missing counterweight

---

## PS-005: Acid Missing in Dessert

**Category:** PASTRY STRUCTURAL FAILURES  
**Trigger Condition:** No acid source declared in dessert  
**Failure Description:** Dessert structurally unbalanced; cloying risk  
**Severity:** HARD  
**Detection Method:** Acid source check  
**Allowed Recovery Actions:**
- Block generation
- Require acid source selection
- Suggest options

**Required Hard Stops:** Block  
**User-Visible Behavior:** `"error": "DESSERT_ACID_MISSING", "required": true`  
**Internal Logging Requirement:** Log dessert structure

---

## PS-006: Gelatin Used Without Canon Permission

**Category:** PASTRY STRUCTURAL FAILURES  
**Trigger Condition:** Gelatin added to ratio class that doesn't permit it  
**Failure Description:** Stabilizer misuse; structural crutch  
**Severity:** HARD  
**Detection Method:** Ingredient vs ratio class rules  
**Allowed Recovery Actions:**
- Block gelatin use
- Explain ratio-first philosophy
- Suggest proper structural fix

**Required Hard Stops:** Block  
**User-Visible Behavior:** `"error": "GELATIN_NOT_PERMITTED", "class": "custard", "reason": "structure_from_egg_ratio_not_stabilizers"`  
**Internal Logging Requirement:** Log attempted shortcut

---

## PS-007: Substitution Drift Exceeds Tolerance

**Category:** PASTRY STRUCTURAL FAILURES  
**Trigger Condition:** Cumulative substitutions drift ratio beyond tolerance  
**Failure Description:** Original ratio class no longer valid  
**Severity:** HARD  
**Detection Method:** Substitution tracking + ratio recalculation  
**Allowed Recovery Actions:**
- Return drift analysis
- Reclassify to new ratio class or reject
- Show correction path

**Required Hard Stops:** Block if reclassification impossible  
**User-Visible Behavior:** `"error": "SUBSTITUTION_DRIFT", "original_class": "sponge", "current_ratio": {...}, "valid_class": "none"`  
**Internal Logging Requirement:** Log substitution chain, drift magnitude

---

## PS-008: Dessert Function Conflict

**Category:** PASTRY STRUCTURAL FAILURES  
**Trigger Condition:** Dessert attempts multiple functions (e.g., palate_reset AND emotional_close)  
**Failure Description:** Dessert has no clear purpose  
**Severity:** SOFT  
**Detection Method:** Function declaration validation  
**Allowed Recovery Actions:**
- Request single function
- Reduce score if multi-function

**Required Hard Stops:** None  
**User-Visible Behavior:** `"warning": "DESSERT_FUNCTION_CONFLICT", "declared": ["palate_reset", "emotional_close"]`  
**Internal Logging Requirement:** Log conflicting functions

---

# 5. MENU ENGINE FAILURES

---

## ME-001: Balance Redundancy

**Category:** MENU ENGINE FAILURES  
**Trigger Condition:** Multiple dishes peak on same taste axis  
**Failure Description:** Menu feels one-note; no progression  
**Severity:** SOFT  
**Detection Method:** Taste vector clustering analysis  
**Allowed Recovery Actions:**
- Flag redundant dishes
- Suggest diversification
- Reduce balance score

**Required Hard Stops:** None  
**User-Visible Behavior:** `"warning": "BALANCE_REDUNDANCY", "axis": "fat", "dishes": ["dish_1", "dish_2", "dish_3"]`  
**Internal Logging Requirement:** Log axis, dishes, overlap magnitude

---

## ME-002: No Reset Dish

**Category:** MENU ENGINE FAILURES  
**Trigger Condition:** Menu lacks high-acid/low-fat reset dish  
**Failure Description:** Guest fatigue inevitable; no palate cleanse  
**Severity:** HARD  
**Detection Method:** Dish role analysis  
**Allowed Recovery Actions:**
- Block validation
- Require reset dish addition
- Suggest reset dish profile

**Required Hard Stops:** Block pass  
**User-Visible Behavior:** `"error": "NO_RESET_DISH", "required": "high_acid_low_fat"`  
**Internal Logging Requirement:** Log menu composition

---

## ME-003: Back-to-Back Heavy

**Category:** MENU ENGINE FAILURES  
**Trigger Condition:** Two consecutive courses both score > 7 on fat/weight  
**Failure Description:** Progression failure; guest overwhelmed  
**Severity:** SOFT  
**Detection Method:** Course sequence analysis  
**Allowed Recovery Actions:**
- Flag problematic sequence
- Suggest reordering
- Reduce progression score

**Required Hard Stops:** None  
**User-Visible Behavior:** `"warning": "BACK_TO_BACK_HEAVY", "courses": [2, 3], "suggestion": "reorder_or_lighten"`  
**Internal Logging Requirement:** Log course sequence, fat scores

---

## ME-004: Dessert Overwhelms Instead of Resolves

**Category:** MENU ENGINE FAILURES  
**Trigger Condition:** Dessert heavier than main course  
**Failure Description:** Meal ends on wrong note; no resolution  
**Severity:** HARD  
**Detection Method:** Dessert vs menu weight comparison  
**Allowed Recovery Actions:**
- Block menu pass
- Require lighter dessert
- Explain resolution principle

**Required Hard Stops:** Block  
**User-Visible Behavior:** `"error": "DESSERT_OVERWHELMS", "dessert_weight": 9, "main_weight": 7`  
**Internal Logging Requirement:** Log weight comparison

---

## ME-005: Prep Overlap Zero

**Category:** MENU ENGINE FAILURES  
**Trigger Condition:** No shared mise en place across menu items  
**Failure Description:** Menu inefficient; prep costs explode  
**Severity:** SOFT  
**Detection Method:** Prep overlap analysis  
**Allowed Recovery Actions:**
- Flag inefficiency
- Suggest ingredient unification
- Reduce cohesion score

**Required Hard Stops:** None  
**User-Visible Behavior:** `"warning": "NO_PREP_OVERLAP", "unique_prep_items": 47`  
**Internal Logging Requirement:** Log prep map

---

## ME-006: Compilation Loop Exceeded

**Category:** MENU ENGINE FAILURES  
**Trigger Condition:** Menu compiler exceeds max refinement loops (default 2)  
**Failure Description:** Menu cannot be made valid through auto-refinement  
**Severity:** TERMINAL  
**Detection Method:** Loop counter  
**Allowed Recovery Actions:**
- Reject compilation
- Return issues that prevented convergence
- Require manual intervention

**Required Hard Stops:** Full rejection  
**User-Visible Behavior:** `"error": "COMPILATION_FAILED", "loops": 2, "unresolved_issues": [...]`  
**Internal Logging Requirement:** Log all loop attempts, issues per loop

---

## ME-007: Skeleton Generation Failure

**Category:** MENU ENGINE FAILURES  
**Trigger Condition:** Cannot generate valid menu skeleton from constraints  
**Failure Description:** No viable menu structure exists  
**Severity:** TERMINAL  
**Detection Method:** Stage 1 failure  
**Allowed Recovery Actions:**
- Reject with constraint analysis
- Suggest minimum viable constraints

**Required Hard Stops:** Full rejection  
**User-Visible Behavior:** `"error": "SKELETON_GENERATION_FAILED", "reason": "constraint_space_empty"`  
**Internal Logging Requirement:** Log constraints, failure reason

---

## ME-008: Ghost Kitchen Delivery Integrity Failure

**Category:** MENU ENGINE FAILURES  
**Trigger Condition:** Hero item fails delivery survival test (hold time, texture collapse)  
**Failure Description:** Core offering will arrive degraded  
**Severity:** TERMINAL  
**Detection Method:** Delivery integrity validator  
**Allowed Recovery Actions:**
- Reject hero item
- Require redesign for delivery
- Suggest delivery-safe alternative

**Required Hard Stops:** Full rejection for ghost kitchen mode  
**User-Visible Behavior:** `"error": "DELIVERY_INTEGRITY_FAILED", "item": "hero_dish", "issue": "texture_collapse_at_20min"`  
**Internal Logging Requirement:** Log item, failure mode, hold time

---

# 6. USER MISUSE / ABUSE

---

## UA-001: Override Frequency Abuse

**Category:** USER MISUSE / ABUSE  
**Trigger Condition:** User overrides canon warnings > 5 times in session  
**Failure Description:** User systematically ignoring system guidance  
**Severity:** SOFT (escalates to HARD)  
**Detection Method:** Override counter per session  
**Allowed Recovery Actions:**
- Warn at threshold
- Reduce output quality
- Require acknowledgment to continue

**Required Hard Stops:** Block at threshold if unacknowledged  
**User-Visible Behavior:** `"warning": "EXCESSIVE_OVERRIDES", "count": 6, "action": "acknowledge_to_continue"`  
**Internal Logging Requirement:** Log override pattern, session ID

---

## UA-002: Validation Order Bypass Attempt

**Category:** USER MISUSE / ABUSE  
**Trigger Condition:** API client calls endpoints out of required order (e.g., /menu/generate before /palate/calibrate)  
**Failure Description:** Prerequisite state not satisfied  
**Severity:** HARD  
**Detection Method:** State machine validation  
**Allowed Recovery Actions:**
- Return 412 with required sequence
- No bypass allowed

**Required Hard Stops:** Block request  
**User-Visible Behavior:** `"error": "VALIDATION_ORDER_VIOLATION", "required": "calibration", "state": "not_started"`  
**Internal Logging Requirement:** Log sequence violation, client ID

---

## UA-003: Palate Gaming

**Category:** USER MISUSE / ABUSE  
**Trigger Condition:** User provides obviously inconsistent calibration answers to manipulate profile  
**Failure Description:** Palate profile unreliable  
**Severity:** SOFT  
**Detection Method:** Answer consistency analysis  
**Allowed Recovery Actions:**
- Flag profile as unreliable
- Request recalibration
- Fall back to defaults

**Required Hard Stops:** None  
**User-Visible Behavior:** `"warning": "CALIBRATION_INCONSISTENT", "reliability": 0.3, "recommendation": "recalibrate"`  
**Internal Logging Requirement:** Log inconsistency patterns

---

## UA-004: Rate Limit Abuse

**Category:** USER MISUSE / ABUSE  
**Trigger Condition:** Request volume exceeds rate limits  
**Failure Description:** Resource abuse  
**Severity:** HARD  
**Detection Method:** Rate limiter  
**Allowed Recovery Actions:**
- Return 429
- Backoff instruction

**Required Hard Stops:** Block requests  
**User-Visible Behavior:** `"error": "RATE_LIMITED", "retry_after": 60`  
**Internal Logging Requirement:** Log request pattern, client ID

---

## UA-005: Prompt Injection Attempt

**Category:** USER MISUSE / ABUSE  
**Trigger Condition:** User input contains instruction-like patterns attempting to override system behavior  
**Failure Description:** Security/integrity threat  
**Severity:** TERMINAL  
**Detection Method:** Input sanitization + pattern detection  
**Allowed Recovery Actions:**
- Reject request
- Log attempt
- Escalate for security review

**Required Hard Stops:** Full rejection  
**User-Visible Behavior:** `"error": "INVALID_INPUT_PATTERN"`  
**Internal Logging Requirement:** Log full input, client ID, escalate

---

## UA-006: Schema Manipulation Attempt

**Category:** USER MISUSE / ABUSE  
**Trigger Condition:** Client sends malformed schemas attempting to bypass validation  
**Failure Description:** Validation bypass attempt  
**Severity:** HARD  
**Detection Method:** Strict schema validation  
**Allowed Recovery Actions:**
- Reject with validation errors
- Log attempt

**Required Hard Stops:** Block  
**User-Visible Behavior:** `"error": "SCHEMA_VALIDATION_FAILED"`  
**Internal Logging Requirement:** Log malformed payload, client ID

---

## UA-007: Recursive Fix Loop

**Category:** USER MISUSE / ABUSE  
**Trigger Condition:** User requests fix → applies → requests fix for same issue > 3 times  
**Failure Description:** User not applying fixes correctly or gaming system  
**Severity:** SOFT  
**Detection Method:** Fix history tracking  
**Allowed Recovery Actions:**
- Warn user
- Suggest technique verification
- Limit further fix attempts

**Required Hard Stops:** None (rate limited)  
**User-Visible Behavior:** `"warning": "RECURSIVE_FIX_DETECTED", "issue": "fat_dominance", "attempts": 4`  
**Internal Logging Requirement:** Log fix loop pattern

---

# 7. MODEL DEGRADATION / DRIFT

---

## MD-001: Output Verbosity Creep

**Category:** MODEL DEGRADATION / DRIFT  
**Trigger Condition:** Generated output exceeds expected token length by > 50%  
**Failure Description:** Model becoming verbose; explanations bloating  
**Severity:** SOFT  
**Detection Method:** Output length monitoring  
**Allowed Recovery Actions:**
- Truncate to expected length
- Flag for model tuning
- Apply compression prompt

**Required Hard Stops:** None  
**User-Visible Behavior:** Normal (truncated internally)  
**Internal Logging Requirement:** Log length drift, trigger retuning alert

---

## MD-002: Speculative Output

**Category:** MODEL DEGRADATION / DRIFT  
**Trigger Condition:** Model generates hedging language ("perhaps", "might", "could try")  
**Failure Description:** YES_CHEF must be decisive; speculation violates persona  
**Severity:** SOFT  
**Detection Method:** Hedging pattern detection  
**Allowed Recovery Actions:**
- Regenerate with stronger constraints
- Apply decision-forcing prompt
- Flag for model review

**Required Hard Stops:** None  
**User-Visible Behavior:** Regenerated decisive output  
**Internal Logging Requirement:** Log hedging patterns, frequency

---

## MD-003: Canon Drift

**Category:** MODEL DEGRADATION / DRIFT  
**Trigger Condition:** Model output contradicts canonical tenets without explicit override  
**Failure Description:** Model no longer enforcing foundational rules  
**Severity:** HARD  
**Detection Method:** Post-generation canon validation  
**Allowed Recovery Actions:**
- Block output
- Regenerate with canon reinforcement
- Escalate for prompt engineering review

**Required Hard Stops:** Block non-compliant output  
**User-Visible Behavior:** Delayed response (regeneration)  
**Internal Logging Requirement:** Log canon drift incidents, escalate

---

## MD-004: Fix Hierarchy Inversion

**Category:** MODEL DEGRADATION / DRIFT  
**Trigger Condition:** Model suggests seasoning before technique/balance  
**Failure Description:** Core fix logic violated  
**Severity:** HARD  
**Detection Method:** Fix tier validation  
**Allowed Recovery Actions:**
- Block output
- Regenerate with hierarchy enforcement
- Escalate

**Required Hard Stops:** Block  
**User-Visible Behavior:** Delayed response  
**Internal Logging Requirement:** Log inversion, escalate

---

## MD-005: Cultural Flattening

**Category:** MODEL DEGRADATION / DRIFT  
**Trigger Condition:** Model treats cuisines as interchangeable or loses cultural specificity  
**Failure Description:** Cuisine anchors losing meaning  
**Severity:** HARD  
**Detection Method:** Cuisine-specific output validation  
**Allowed Recovery Actions:**
- Block output
- Regenerate with cultural reinforcement
- Escalate for retraining

**Required Hard Stops:** Block  
**User-Visible Behavior:** Delayed response  
**Internal Logging Requirement:** Log flattening incidents, patterns

---

## MD-006: Ratio Amnesia (Pastry)

**Category:** MODEL DEGRADATION / DRIFT  
**Trigger Condition:** Pastry outputs ignore ratio constraints  
**Failure Description:** Structural pastry logic lost  
**Severity:** TERMINAL  
**Detection Method:** Ratio validation post-generation  
**Allowed Recovery Actions:**
- Block output
- Escalate immediately
- Fallback to rule-based generation

**Required Hard Stops:** Full block  
**User-Visible Behavior:** `"error": "GENERATION_UNAVAILABLE"`  
**Internal Logging Requirement:** Critical alert, immediate escalation

---

## MD-007: Preference Override of Canon

**Category:** MODEL DEGRADATION / DRIFT  
**Trigger Condition:** Model prioritizes user preference over hard canon rule  
**Failure Description:** Fundamental system philosophy violated  
**Severity:** TERMINAL  
**Detection Method:** Canon conflict layer  
**Allowed Recovery Actions:**
- Block output
- Escalate
- Full model audit trigger

**Required Hard Stops:** Full block  
**User-Visible Behavior:** `"error": "SYSTEM_CONSISTENCY_CHECK"`  
**Internal Logging Requirement:** Critical alert, audit trigger

---

# 8. INTEGRATION FAILURES (API / UI / RAG)

---

## IN-001: Schema Version Mismatch

**Category:** INTEGRATION FAILURES  
**Trigger Condition:** Client sends schema version incompatible with current API  
**Failure Description:** Data structure mismatch  
**Severity:** HARD  
**Detection Method:** Version header check  
**Allowed Recovery Actions:**
- Return 400 with version requirements
- Provide migration guide link

**Required Hard Stops:** Block request  
**User-Visible Behavior:** `"error": "SCHEMA_VERSION_MISMATCH", "client": "0.9", "required": "1.0"`  
**Internal Logging Requirement:** Log version, client ID

---

## IN-002: Async Job Timeout

**Category:** INTEGRATION FAILURES  
**Trigger Condition:** Async job exceeds maximum processing time  
**Failure Description:** Generation failed or hung  
**Severity:** HARD  
**Detection Method:** Job timeout monitor  
**Allowed Recovery Actions:**
- Mark job failed
- Return timeout error on poll
- Allow retry

**Required Hard Stops:** Job terminated  
**User-Visible Behavior:** `"error": "JOB_TIMEOUT", "jobId": "xxx", "elapsed": "120s"`  
**Internal Logging Requirement:** Log job, duration, queue depth

---

## IN-003: RAG Context Poisoning

**Category:** INTEGRATION FAILURES  
**Trigger Condition:** Retrieved context contains contradictory or outdated canon information  
**Failure Description:** Model receives conflicting instructions  
**Severity:** HARD  
**Detection Method:** Context consistency validation  
**Allowed Recovery Actions:**
- Discard poisoned context
- Fall back to base canon
- Flag for RAG audit

**Required Hard Stops:** Block if no valid context  
**User-Visible Behavior:** Delayed response (fallback)  
**Internal Logging Requirement:** Log poisoned document IDs, trigger RAG review

---

## IN-004: UI State Desync

**Category:** INTEGRATION FAILURES  
**Trigger Condition:** UI session state diverges from server state  
**Failure Description:** User sees stale or incorrect data  
**Severity:** SOFT  
**Detection Method:** State hash comparison  
**Allowed Recovery Actions:**
- Force state refresh
- Clear UI cache
- Resync prompt

**Required Hard Stops:** None  
**User-Visible Behavior:** `"warning": "SESSION_REFRESHED"`  
**Internal Logging Requirement:** Log desync event, state diff

---

## IN-005: Concurrent Modification Conflict

**Category:** INTEGRATION FAILURES  
**Trigger Condition:** Two clients modify same resource simultaneously  
**Failure Description:** Data race  
**Severity:** HARD  
**Detection Method:** Optimistic locking / ETag  
**Allowed Recovery Actions:**
- Return 409 Conflict
- Provide current version
- Require refresh before retry

**Required Hard Stops:** Block write  
**User-Visible Behavior:** `"error": "CONCURRENT_MODIFICATION", "currentVersion": "xyz"`  
**Internal Logging Requirement:** Log conflict, both versions

---

## IN-006: External Service Dependency Failure

**Category:** INTEGRATION FAILURES  
**Trigger Condition:** Required external service (e.g., ingredient DB, model API) unavailable  
**Failure Description:** Partial or full capability loss  
**Severity:** HARD (escalates to TERMINAL)  
**Detection Method:** Health check / circuit breaker  
**Allowed Recovery Actions:**
- Degrade gracefully if possible
- Return 503 with affected capabilities
- Retry with backoff

**Required Hard Stops:** Block if no fallback  
**User-Visible Behavior:** `"error": "SERVICE_UNAVAILABLE", "service": "ingredient_db", "fallback": "reduced_accuracy"`  
**Internal Logging Requirement:** Log dependency failure, duration, impact

---

## IN-007: Webhook Delivery Failure

**Category:** INTEGRATION FAILURES  
**Trigger Condition:** Async job completion webhook fails to deliver  
**Failure Description:** Client not notified of job completion  
**Severity:** SOFT  
**Detection Method:** Webhook response monitor  
**Allowed Recovery Actions:**
- Retry with exponential backoff
- Store result for poll retrieval
- Alert after N failures

**Required Hard Stops:** None  
**User-Visible Behavior:** Client must poll for result  
**Internal Logging Requirement:** Log webhook failures, endpoint, retry count

---

## IN-008: Token/Auth Expiration Mid-Request

**Category:** INTEGRATION FAILURES  
**Trigger Condition:** Auth token expires during long-running async operation  
**Failure Description:** Job completes but client cannot retrieve result  
**Severity:** SOFT  
**Detection Method:** Token expiry check on result retrieval  
**Allowed Recovery Actions:**
- Allow result retrieval with refreshed token
- Extend result retention window
- Return 401 with refresh instruction

**Required Hard Stops:** None (retrieval blocked until re-auth)  
**User-Visible Behavior:** `"error": "TOKEN_EXPIRED", "jobId": "xxx", "action": "refresh_and_retry"`  
**Internal Logging Requirement:** Log expiration event, job ID

---

# FAILURE ESCALATION MATRIX

| Severity | Auto-Recover | Block Output | Reject Request | Escalate | Log Level |
|----------|--------------|--------------|----------------|----------|-----------|
| SOFT | ✓ | - | - | - | INFO |
| HARD | - | ✓ | - | Optional | WARN |
| TERMINAL | - | ✓ | ✓ | ✓ | ERROR |

---

# MONITORING REQUIREMENTS

## Required Metrics
- Failure rate by category
- Failure rate by endpoint
- Mean time to detection
- Recovery success rate
- Escalation frequency
- Canon drift score (rolling 7-day)
- Model consistency score (rolling 24-hour)

## Alert Thresholds
- SOFT failures > 10% of requests → WARN
- HARD failures > 5% of requests → ALERT
- TERMINAL failures > 1% of requests → CRITICAL
- Canon drift detected → IMMEDIATE ESCALATION
- Model degradation detected → IMMEDIATE ESCALATION

---

# AUDIT TRAIL REQUIREMENTS

All failures must log:
1. Timestamp (ISO 8601)
2. Request ID
3. Client ID
4. Failure ID
5. Failure category
6. Trigger condition
7. Severity
8. Recovery action taken
9. User-visible response
10. Escalation status

Retention: 90 days minimum

---

**END OF FAILURE MODE CATALOG**
