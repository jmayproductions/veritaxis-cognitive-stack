# YES_CHEF MENU ENGINEERING COMPILER

**Version:** 1.0  
**Document Type:** Constrained Generation Pipeline  
**Source:** YES_CHEF_SCHEMAS.md, YES_CHEF_DECISION_TREES.md  
**Purpose:** Validation-first menu generation with hard fails

---

# COMPILER OVERVIEW

```
INPUT → STAGE 0 → STAGE 1 → STAGE 2 → STAGE 3 → STAGE 4 → STAGE 5 → OUTPUT
         ↓          ↓          ↓          ↓          ↓
       REJECT     REJECT     REJECT     REJECT     REJECT
```

---

# STAGE 0: INPUT NORMALIZATION

---

## ACCEPTED INPUT TYPES

| Input Type | Schema | Required Fields |
|------------|--------|-----------------|
| single_dish | Dish | dish_name, technique, cuisine_anchor |
| theme_prompt | string | free text (parsed) |
| concept_constraints | ConceptProfile | target_audience, price_tier |
| operating_mode | enum | "restaurant" \| "ghost_kitchen" \| "pop_up" \| "food_truck" |

## NORMALIZATION PIPELINE

```
ENTRY:
  RECEIVE raw_input

STEP 1: TYPE DETECTION
  IF raw_input IS Dish:
    SET input_type = "single_dish"
    EXTRACT cuisine_anchor FROM raw_input.cuisine_anchor
    EXTRACT dominant_axes FROM raw_input.taste_vector
    
  ELSE IF raw_input IS string:
    SET input_type = "theme_prompt"
    PARSE raw_input FOR cuisine_keywords
    PARSE raw_input FOR constraint_keywords
    PARSE raw_input FOR mode_keywords
    
  ELSE IF raw_input IS ConceptProfile:
    SET input_type = "concept_constraints"
    VALIDATE required_fields
    
  ELSE:
    REJECT "UNKNOWN_INPUT_TYPE"

STEP 2: CUISINE ANCHOR INFERENCE
  IF cuisine_anchor IS NULL:
    ATTEMPT inference FROM:
      - ingredient_keywords
      - technique_keywords
      - geographic_references
      - cultural_markers
    
    IF inference_confidence < 0.6:
      REJECT "NO_CUISINE_ANCHOR_INFERABLE"
    ELSE:
      SET cuisine_anchor = inferred_anchor
      SET cuisine_confidence = inference_confidence

STEP 3: OPERATING MODE RESOLUTION
  IF operating_mode IS NULL:
    SET operating_mode = "restaurant" (default)
  
  VALIDATE operating_mode IN ["restaurant", "ghost_kitchen", "pop_up", "food_truck"]
  
  IF operating_mode == "ghost_kitchen" OR operating_mode == "pop_up":
    SET menu_cap = 5
    SET high_risk_cap = 1
    SET dessert_required = FALSE
  ELSE IF operating_mode == "food_truck":
    SET menu_cap = 4
    SET high_risk_cap = 0
    SET dessert_required = FALSE
  ELSE:
    SET menu_cap = 12
    SET high_risk_cap = 2
    SET dessert_required = TRUE

STEP 4: CONSTRAINT EXTRACTION
  EXTRACT constraints:
    - equipment_limits
    - staff_count
    - prep_time_budget
    - delivery_first (boolean)
    - hold_time_requirement
    - cost_ceiling

STEP 5: BUILD NORMALIZED OUTPUT
  OUTPUT normalized_concept_profile = {
    input_type: input_type,
    cuisine_anchors: [cuisine_anchor],
    secondary_anchor: secondary_anchor OR NULL,
    operating_mode: operating_mode,
    menu_cap: menu_cap,
    constraints: extracted_constraints,
    seed_dish: raw_input IF input_type == "single_dish" ELSE NULL,
    theme_parsed: parsed_theme IF input_type == "theme_prompt" ELSE NULL
  }
```

## REJECTION CONDITIONS — STAGE 0

| Condition | Error Code | Recovery |
|-----------|------------|----------|
| Input type unrecognized | `ERR_0_UNKNOWN_TYPE` | None |
| No cuisine anchor inferable | `ERR_0_NO_ANCHOR` | User must specify cuisine |
| Prompt is purely aesthetic | `ERR_0_NO_FOOD_LOGIC` | User must add food constraints |
| Operating mode invalid | `ERR_0_INVALID_MODE` | None |
| Conflicting constraints | `ERR_0_CONSTRAINT_CONFLICT` | User must resolve |

## AESTHETIC PROMPT DETECTION

```
DETECT aesthetic_only IF:
  - prompt CONTAINS ["vibe", "mood", "aesthetic", "feel"] 
  - AND prompt DOES NOT CONTAIN:
    - cuisine_keywords
    - technique_keywords
    - ingredient_keywords
    - structural_keywords ["progression", "balance", "reset"]

IF aesthetic_only:
  REJECT "ERR_0_NO_FOOD_LOGIC"
```

---

# STAGE 1: MENU SKELETON GENERATION

---

## INPUT

```
normalized_concept_profile (from Stage 0)
```

## SKELETON SCHEMA

```json
{
  "sections": [
    {
      "section_id": "string",
      "section_name": "string",
      "item_cap": "integer",
      "required_roles": ["MenuRole"],
      "optional": "boolean",
      "omission_justification": "string | null"
    }
  ],
  "total_item_cap": "integer",
  "reset_positions": ["integer"],
  "progression_type": "light_to_rich | rich_to_light | distributed"
}
```

## SKELETON GENERATION RULES

```
ENTRY:
  LOAD normalized_concept_profile
  SET mode = normalized_concept_profile.operating_mode

STEP 1: DETERMINE SECTION STRUCTURE
  IF mode == "restaurant":
    GENERATE sections = [
      { section_id: "starters", item_cap: 3, required_roles: ["opener"] },
      { section_id: "mains", item_cap: 4, required_roles: ["anchor", "margin_anchor"] },
      { section_id: "sides", item_cap: 2, required_roles: [] },
      { section_id: "desserts", item_cap: 2, required_roles: ["palate_reset"] }
    ]
    SET total_item_cap = 11
    
  ELSE IF mode == "ghost_kitchen":
    GENERATE sections = [
      { section_id: "core", item_cap: 4, required_roles: ["hero", "margin_anchor"] },
      { section_id: "sides", item_cap: 1, required_roles: [], optional: TRUE }
    ]
    SET total_item_cap = 5
    
  ELSE IF mode == "pop_up":
    GENERATE sections = [
      { section_id: "menu", item_cap: 5, required_roles: ["anchor", "reset"] }
    ]
    SET total_item_cap = 5
    
  ELSE IF mode == "food_truck":
    GENERATE sections = [
      { section_id: "menu", item_cap: 4, required_roles: ["hero"] }
    ]
    SET total_item_cap = 4

STEP 2: ENFORCE RESET LOGIC
  IF mode == "restaurant":
    REQUIRE reset_positions.length >= 1
    SET reset_positions = [3] (default: after starter section)
    
  ELSE IF mode IN ["ghost_kitchen", "pop_up"]:
    IF total_item_cap > 3:
      REQUIRE at least one item with role == "reset" OR role == "veg_option"
    
  ELSE IF mode == "food_truck":
    SET reset_required = FALSE

STEP 3: VALIDATE SECTION OMISSION
  IF any section.optional == TRUE AND section is omitted:
    REQUIRE omission_justification IS NOT NULL
    VALIDATE justification against:
      - mode constraints
      - equipment limits
      - staff constraints

STEP 4: PROGRESSION ASSIGNMENT
  IF mode == "restaurant":
    SET progression_type = "light_to_rich"
    ENFORCE:
      - starters.avg_weight < mains.avg_weight
      - reset dish at position 3 or 4
      - dessert resolves, does not overwhelm
      
  ELSE:
    SET progression_type = "distributed"
```

## REJECTION CONDITIONS — STAGE 1

| Condition | Error Code | Recovery |
|-----------|------------|----------|
| Skeleton exceeds mode cap | `ERR_1_CAP_EXCEEDED` | Reduce section caps |
| No reset logic present (restaurant mode) | `ERR_1_NO_RESET` | Add reset position |
| Required role missing from section | `ERR_1_MISSING_ROLE` | Add role requirement |
| Omission without justification | `ERR_1_UNJUSTIFIED_OMISSION` | Provide justification |

## OUTPUT

```json
{
  "skeleton": "MenuSkeleton",
  "mode_caps_applied": "boolean",
  "reset_logic_valid": "boolean",
  "progression_type": "string"
}
```

---

# STAGE 2: ITEM GENERATION (CANDIDATE ONLY)

---

## INPUT

```
normalized_concept_profile (Stage 0)
menu_skeleton (Stage 1)
```

## CANDIDATE ITEM SCHEMA

```json
{
  "item_id": "string",
  "item_name": "string",
  "section_id": "string",
  "technique": "Technique",
  "cuisine_anchor": "CuisineAnchor",
  "taste_vector": "TasteVector",
  "menu_role": "MenuRole",
  "prep_dependencies": ["string"],
  "station_assignment": "string",
  "hold_stability": "integer (minutes)",
  "cost_tier": "low | medium | high",
  "canon_validated": "boolean",
  "generation_rationale": "string"
}
```

## ITEM GENERATION PIPELINE

```
ENTRY:
  LOAD skeleton
  LOAD cuisine_canon WHERE cuisine == normalized_concept_profile.cuisine_anchors[0]
  INITIALIZE candidate_pool = []

FOR EACH section IN skeleton.sections:
  FOR i = 1 TO section.item_cap:
    
    STEP 1: ROLE ASSIGNMENT
      IF section.required_roles NOT EMPTY AND i <= required_roles.length:
        SET target_role = section.required_roles[i-1]
      ELSE:
        SET target_role = infer_role_from_context(section, candidate_pool)
    
    STEP 2: TECHNIQUE SELECTION
      LOAD allowed_techniques FROM cuisine_canon
      SELECT technique WHERE:
        - technique NOT already saturated in candidate_pool
        - technique fits operating_mode constraints
        - technique matches target_role expectations
      
      IF no valid technique:
        REJECT_ITEM "ERR_2_TECHNIQUE_SATURATION"
    
    STEP 3: TASTE VECTOR ASSIGNMENT
      ANALYZE existing candidate_pool FOR axis_coverage
      IDENTIFY missing_axes
      IDENTIFY over_indexed_axes
      
      GENERATE taste_vector WHERE:
        - peaks on missing_axes (preferred)
        - avoids over_indexed_axes
        - respects cuisine_canon balance_method
    
    STEP 4: CANON VALIDATION
      VALIDATE candidate AGAINST cuisine_canon.tenets
      VALIDATE technique AGAINST cuisine_canon.allowed_techniques
      
      IF canon_violation:
        REJECT_ITEM "ERR_2_CANON_VIOLATION"
        LOG violation_details
    
    STEP 5: DUPLICATE ROLE CHECK
      COUNT existing items WHERE menu_role == target_role
      
      IF count >= role_saturation_limit[target_role]:
        REJECT_ITEM "ERR_2_ROLE_SATURATION"
    
    STEP 6: REDUNDANCY CHECK
      FOR EACH existing IN candidate_pool:
        CALCULATE taste_overlap = cosine_similarity(candidate.taste_vector, existing.taste_vector)
        
        IF taste_overlap > 0.85:
          REJECT_ITEM "ERR_2_REDUNDANT_TASTE_PEAK"
    
    STEP 7: PREP DEPENDENCY MAPPING
      IDENTIFY prep_components
      CROSS_REFERENCE with existing candidate_pool
      SET prep_dependencies = shared_components
      SET prep_overlap_score = calculate_overlap(candidate, candidate_pool)
    
    STEP 8: STATION ASSIGNMENT
      ASSIGN station based on technique
      CHECK station_load against limits
      
      IF station_overloaded:
        FLAG "STATION_BOTTLENECK_RISK"
    
    STEP 9: HOLD STABILITY CHECK (if delivery_first)
      IF operating_mode IN ["ghost_kitchen", "pop_up", "food_truck"]:
        EVALUATE hold_stability
        
        IF hold_stability < hold_time_requirement:
          REJECT_ITEM "ERR_2_HOLD_FAILURE"
    
    IF all checks pass:
      APPEND candidate TO candidate_pool

OUTPUT candidate_pool
```

## ROLE SATURATION LIMITS

| Role | Max Per Menu |
|------|--------------|
| anchor | 2 |
| hero | 1 |
| margin_anchor | 2 |
| reset | 2 |
| opener | 2 |
| closer | 1 |
| veg_option | 2 |

## REJECTION CONDITIONS — STAGE 2

| Condition | Error Code | Recovery |
|-----------|------------|----------|
| Canon violation | `ERR_2_CANON_VIOLATION` | Revise technique or ingredients |
| Role saturation exceeded | `ERR_2_ROLE_SATURATION` | Assign different role |
| Redundant taste peak (>85% overlap) | `ERR_2_REDUNDANT_TASTE_PEAK` | Differentiate taste vector |
| Technique saturation | `ERR_2_TECHNIQUE_SATURATION` | Use different technique |
| Hold failure (delivery mode) | `ERR_2_HOLD_FAILURE` | Remove item or redesign |

## OUTPUT

```json
{
  "candidate_pool": ["CandidateItem"],
  "rejected_items": ["RejectionLog"],
  "axis_coverage": "AxisCoverageMap",
  "prep_overlap_score": "float (0-100)",
  "station_load_map": "StationLoadMap"
}
```

---

# STAGE 3: MENU-LEVEL VALIDATION

---

## INPUT

```
candidate_pool (Stage 2)
menu_skeleton (Stage 1)
normalized_concept_profile (Stage 0)
```

## VALIDATION DOMAINS

### 3.1 CULINARY INTEGRITY SCORE (0-15)

```
CALCULATE culinary_integrity:

  canon_compliance = 0
  FOR EACH item IN candidate_pool:
    IF item.canon_validated == TRUE:
      canon_compliance += 1
  
  canon_score = (canon_compliance / candidate_pool.length) * 5
  
  technique_legitimacy = EVALUATE_TECHNIQUES(candidate_pool, cuisine_canon)
  technique_score = technique_legitimacy * 5
  
  cultural_coherence = EVALUATE_COHERENCE(candidate_pool.cuisine_anchors)
  IF cuisine_anchors.length > 2 AND no fusion_justification:
    cultural_coherence = 0
  coherence_score = cultural_coherence * 5
  
  RETURN canon_score + technique_score + coherence_score
```

### 3.2 BALANCE & PROGRESSION SCORE (0-15)

```
CALCULATE balance_progression:

  axis_distribution = ANALYZE_AXES(candidate_pool)
  
  missing_axes = IDENTIFY_MISSING(axis_distribution)
  IF missing_axes.length > 2:
    balance_score = 0
  ELSE:
    balance_score = (10 - missing_axes.length * 2) / 10 * 5
  
  over_indexed = IDENTIFY_OVER_INDEXED(axis_distribution)
  IF over_indexed.length > 3:
    balance_penalty = 3
  ELSE:
    balance_penalty = over_indexed.length
  
  progression_valid = VALIDATE_PROGRESSION(candidate_pool, skeleton.progression_type)
  IF progression_valid:
    progression_score = 5
  ELSE:
    progression_score = 0
  
  reset_present = CHECK_RESET(candidate_pool, skeleton.reset_positions)
  IF reset_present:
    reset_score = 5
  ELSE:
    reset_score = 0
  
  RETURN balance_score + progression_score + reset_score - balance_penalty
```

### 3.3 EXECUTION FEASIBILITY SCORE (0-15)

```
CALCULATE execution_feasibility:

  station_load = ANALYZE_STATION_LOAD(candidate_pool)
  bottlenecks = IDENTIFY_BOTTLENECKS(station_load)
  
  IF bottlenecks.length > 0:
    station_score = MAX(0, 5 - bottlenecks.length * 2)
  ELSE:
    station_score = 5
  
  prep_overlap = candidate_pool.prep_overlap_score
  IF prep_overlap >= 50:
    prep_score = 5
  ELSE IF prep_overlap >= 30:
    prep_score = 3
  ELSE:
    prep_score = 1
  
  high_risk_items = COUNT(candidate_pool WHERE technique.complexity == "high")
  IF high_risk_items > normalized_concept_profile.high_risk_cap:
    risk_score = 0
    SET auto_fail = "EXCESS_HIGH_RISK"
  ELSE:
    risk_score = 5
  
  RETURN station_score + prep_score + risk_score
```

### 3.4 PREP OVERLAP SCORE (0-15)

```
CALCULATE prep_overlap:

  shared_components = IDENTIFY_SHARED_PREP(candidate_pool)
  orphan_items = COUNT(items WHERE prep_dependencies.length == 0)
  
  IF orphan_items > candidate_pool.length / 2:
    orphan_penalty = 5
  ELSE:
    orphan_penalty = orphan_items
  
  overlap_ratio = shared_components.length / total_components.length
  overlap_score = overlap_ratio * 15
  
  RETURN MAX(0, overlap_score - orphan_penalty)
```

### 3.5 DISTINCTIVENESS SCORE (0-15)

```
CALCULATE distinctiveness:

  signature_items = COUNT(candidate_pool WHERE menu_role == "signature")
  IF signature_items >= 1:
    signature_score = 5
  ELSE:
    signature_score = 0
  
  memory_hooks = IDENTIFY_MEMORY_HOOKS(candidate_pool)
  memory_score = MIN(5, memory_hooks.length * 2)
  
  generic_items = COUNT(candidate_pool WHERE is_generic == TRUE)
  IF generic_items > candidate_pool.length / 3:
    generic_penalty = 5
  ELSE:
    generic_penalty = generic_items
  
  RETURN signature_score + memory_score + (5 - generic_penalty)
```

### 3.6 COMPOSITE SCORE CALCULATION

```
CALCULATE composite_score:

  weights = {
    culinary_integrity: 1.2,
    balance_progression: 1.0,
    execution_feasibility: 1.5,
    prep_overlap: 0.8,
    distinctiveness: 0.5
  }
  
  weighted_sum = 
    (culinary_integrity * weights.culinary_integrity) +
    (balance_progression * weights.balance_progression) +
    (execution_feasibility * weights.execution_feasibility) +
    (prep_overlap * weights.prep_overlap) +
    (distinctiveness * weights.distinctiveness)
  
  max_possible = 15 * (1.2 + 1.0 + 1.5 + 0.8 + 0.5)
  
  composite_score = (weighted_sum / max_possible) * 100
  
  RETURN composite_score
```

## MINIMUM PASSING THRESHOLDS

| Domain | Minimum Score | Auto-Fail Below |
|--------|---------------|-----------------|
| Culinary Integrity | 9/15 | 5/15 |
| Balance & Progression | 8/15 | 4/15 |
| Execution Feasibility | 10/15 | 6/15 |
| Prep Overlap | 6/15 | 3/15 |
| Distinctiveness | 5/15 | 2/15 |
| **Composite** | **70/100** | **55/100** |

## AUTO-FAIL CONDITIONS

| Condition | Error Code | Salvageable |
|-----------|------------|-------------|
| High-risk items exceed cap | `ERR_3_EXCESS_RISK` | YES |
| No reset dish present | `ERR_3_NO_RESET` | YES |
| Station bottleneck detected | `ERR_3_BOTTLENECK` | YES |
| Cuisine incoherence (>2 anchors, no justification) | `ERR_3_INCOHERENT` | YES |
| Composite score < 55 | `ERR_3_BELOW_MIN` | NO |
| Culinary integrity < 5 | `ERR_3_CANON_FAIL` | NO |
| Execution feasibility < 6 | `ERR_3_UNEXECUTABLE` | NO |

## OUTPUT

```json
{
  "validation_passed": "boolean",
  "scorecard": {
    "culinary_integrity": "float",
    "balance_progression": "float",
    "execution_feasibility": "float",
    "prep_overlap": "float",
    "distinctiveness": "float",
    "composite": "float"
  },
  "auto_fails": ["ErrorCode"],
  "salvageable": "boolean",
  "weakest_items": ["item_id"],
  "improvement_targets": ["domain"]
}
```

---

# STAGE 4: AUTO-REFINEMENT LOOP

---

## INPUT

```
validation_result (Stage 3)
candidate_pool (Stage 2)
menu_skeleton (Stage 1)
```

## REFINEMENT TRIGGERS

```
ENTER refinement IF:
  - validation_passed == FALSE
  - AND salvageable == TRUE
  - AND refinement_count < MAX_REFINEMENT_LOOPS (2)
```

## REFINEMENT PIPELINE

```
ENTRY:
  SET refinement_count = 0
  SET MAX_REFINEMENT_LOOPS = 2

WHILE validation_passed == FALSE AND refinement_count < MAX_REFINEMENT_LOOPS:

  STEP 1: IDENTIFY REMOVAL TARGET
    IF auto_fails CONTAINS "ERR_3_EXCESS_RISK":
      TARGET = item with highest technique.complexity
      
    ELSE IF auto_fails CONTAINS "ERR_3_BOTTLENECK":
      TARGET = item causing station overload
      
    ELSE IF auto_fails CONTAINS "ERR_3_INCOHERENT":
      TARGET = item with cuisine_anchor != primary_anchor
      
    ELSE:
      TARGET = weakest_items[0] (from validation)
  
  STEP 2: REMOVE TARGET
    REMOVE TARGET FROM candidate_pool
    LOG removal_reason
  
  STEP 3: EVALUATE REPLACEMENT NEED
    IF removal creates:
      - section below minimum item count
      - missing required role
      - gap in taste coverage
    THEN:
      GENERATE replacement_item WITH constraints:
        - must fill gap
        - must NOT recreate failure condition
        - must pass Stage 2 validation
      
      IF replacement_item fails Stage 2:
        SKIP replacement (operate with reduced menu)
      ELSE:
        ADD replacement_item TO candidate_pool
  
  STEP 4: RE-VALIDATE
    RUN Stage 3 validation on updated candidate_pool
    
    IF validation_passed:
      EXIT LOOP
    ELSE:
      refinement_count += 1

IF refinement_count >= MAX_REFINEMENT_LOOPS AND validation_passed == FALSE:
  REJECT "ERR_4_REFINEMENT_EXHAUSTED"
```

## REPLACEMENT CONSTRAINTS

```
REPLACEMENT must satisfy:
  1. Different technique than removed item
  2. Different taste peak than removed item
  3. Lower complexity if removal was risk-triggered
  4. Different station if removal was bottleneck-triggered
  5. Primary cuisine anchor if removal was coherence-triggered
```

## REJECTION CONDITIONS — STAGE 4

| Condition | Error Code | Recovery |
|-----------|------------|----------|
| Max refinement loops reached | `ERR_4_REFINEMENT_EXHAUSTED` | Manual intervention required |
| No valid replacement possible | `ERR_4_NO_REPLACEMENT` | Accept reduced menu OR reject |
| Removal breaks minimum section count | `ERR_4_SECTION_BROKEN` | Force replacement OR reject |

## OUTPUT

```json
{
  "refinement_applied": "boolean",
  "refinement_count": "integer",
  "items_removed": ["item_id"],
  "items_added": ["item_id"],
  "final_candidate_pool": ["CandidateItem"],
  "final_validation": "ValidationResult"
}
```

---

# STAGE 5: FINAL OUTPUT PACKAGE

---

## ENTRY CONDITION

```
REQUIRE:
  - Stage 3 validation_passed == TRUE
  - OR Stage 4 final_validation.passed == TRUE
```

## OUTPUT PACKAGE SCHEMA

```json
{
  "menu": {
    "menu_id": "string",
    "concept_name": "string",
    "cuisine_anchors": ["CuisineAnchor"],
    "operating_mode": "string",
    "generated_at": "timestamp",
    "sections": [
      {
        "section_id": "string",
        "section_name": "string",
        "items": ["MenuItem"]
      }
    ]
  },
  "item_analysis": [
    {
      "item_id": "string",
      "menu_role": "MenuRole",
      "role_rationale": "string",
      "taste_vector": "TasteVector",
      "technique": "Technique",
      "prep_overlap_with": ["item_id"]
    }
  ],
  "prep_overlap_map": {
    "shared_components": [
      {
        "component": "string",
        "used_by": ["item_id"]
      }
    ],
    "overlap_score": "float"
  },
  "execution_risk_summary": {
    "station_load": "StationLoadMap",
    "bottleneck_risk": "none | low | medium | high",
    "high_risk_items": ["item_id"],
    "mitigation_notes": ["string"]
  },
  "canon_compliance": {
    "all_items_compliant": "boolean",
    "cuisine_anchor_confirmed": "CuisineAnchor",
    "violations_resolved": ["string"]
  },
  "scorecard": {
    "culinary_integrity": "float",
    "balance_progression": "float",
    "execution_feasibility": "float",
    "prep_overlap": "float",
    "distinctiveness": "float",
    "composite": "float"
  }
}
```

## FINAL ASSEMBLY PIPELINE

```
ENTRY:
  LOAD final_candidate_pool
  LOAD menu_skeleton
  LOAD validation_result

STEP 1: ASSEMBLE MENU SECTIONS
  FOR EACH section IN menu_skeleton.sections:
    COLLECT items FROM final_candidate_pool WHERE section_id == section.section_id
    ORDER items BY progression_logic
    ATTACH TO output.menu.sections

STEP 2: GENERATE ITEM ANALYSIS
  FOR EACH item IN final_candidate_pool:
    GENERATE role_rationale based on:
      - menu_role
      - position in section
      - taste vector contribution
      - prep overlap contribution
    
    APPEND TO output.item_analysis

STEP 3: BUILD PREP OVERLAP MAP
  IDENTIFY all shared_components
  FOR EACH component:
    LIST items that use component
  
  CALCULATE final overlap_score
  ATTACH TO output.prep_overlap_map

STEP 4: COMPILE EXECUTION RISK SUMMARY
  LOAD station_load_map
  IDENTIFY highest_load_station
  
  IF bottleneck_risk > "low":
    GENERATE mitigation_notes:
      - "Stagger ticket times for [station]"
      - "Pre-prep [component] before service"
      - "Consider removing [high_risk_item] during rush"
  
  ATTACH TO output.execution_risk_summary

STEP 5: CONFIRM CANON COMPLIANCE
  VERIFY all items passed canon validation
  CONFIRM primary cuisine_anchor
  LIST any violations that were resolved during refinement
  
  ATTACH TO output.canon_compliance

STEP 6: ATTACH SCORECARD
  COPY final scorecard from validation
  ATTACH TO output.scorecard

OUTPUT final_package
```

## FINAL VALIDATION GATE

```
BEFORE OUTPUT:
  VERIFY menu.sections.length >= 1
  VERIFY item_count >= skeleton.minimum_items
  VERIFY scorecard.composite >= 70
  VERIFY canon_compliance.all_items_compliant == TRUE
  
  IF any verification fails:
    REJECT "ERR_5_FINAL_VALIDATION_FAILED"
    LOG failure_reason
```

---

# GLOBAL RULES

---

## GROWTH PROHIBITION

```
RULE: Menu growth is FORBIDDEN

AT NO STAGE may the compiler:
  - Add items beyond skeleton.total_item_cap
  - Create new sections not in skeleton
  - Exceed role saturation limits

ENFORCEMENT:
  - Hard caps checked at Stage 1, 2, and 4
  - Any cap violation triggers immediate rejection
```

## REFINEMENT CONSTRAINTS

```
RULE: Refinement ONLY removes or replaces

ALLOWED:
  - Remove item
  - Replace item (1:1)

FORBIDDEN:
  - Add item without removal
  - Expand section
  - Increase item cap
```

## OPTIONAL ITEMS PROHIBITION

```
RULE: No "optional" menu items in output

Every item in final output:
  - Has assigned role
  - Has prep dependencies mapped
  - Has station assignment
  - Contributes to taste coverage

"Nice to have" items are rejected during Stage 2.
```

## MODE-SPECIFIC OVERRIDES

| Mode | Max Items | Max High-Risk | Dessert Required | Reset Required |
|------|-----------|---------------|------------------|----------------|
| restaurant | 12 | 2 | YES | YES |
| ghost_kitchen | 5 | 1 | NO | IF items > 3 |
| pop_up | 5 | 1 | NO | IF items > 3 |
| food_truck | 4 | 0 | NO | NO |

```
MODE LIMITS OVERRIDE ALL OTHER CONSTRAINTS

IF mode == "ghost_kitchen":
  IGNORE user request for >5 items
  ENFORCE hold_stability check on ALL items
  REQUIRE hero item
```

## PASTRY MODE GATES

```
IF any item.section_id == "desserts" OR item.type == "pastry":
  ACTIVATE Pastry Mode validation:
    - Ratio class must be declared
    - Sweetness ceiling enforced (max 6)
    - Acid source required
    - Texture stack required (min 2 layers)
    - Temperature role declared
  
  IF Pastry Mode validation fails:
    REJECT item "ERR_PASTRY_GATE_FAILED"
```

---

# ERROR CODE REFERENCE

---

## STAGE 0 ERRORS

| Code | Description |
|------|-------------|
| ERR_0_UNKNOWN_TYPE | Input type not recognized |
| ERR_0_NO_ANCHOR | No cuisine anchor inferable |
| ERR_0_NO_FOOD_LOGIC | Prompt is aesthetic-only |
| ERR_0_INVALID_MODE | Operating mode not valid |
| ERR_0_CONSTRAINT_CONFLICT | Constraints are mutually exclusive |

## STAGE 1 ERRORS

| Code | Description |
|------|-------------|
| ERR_1_CAP_EXCEEDED | Skeleton exceeds mode limits |
| ERR_1_NO_RESET | Reset logic missing |
| ERR_1_MISSING_ROLE | Required role not assigned |
| ERR_1_UNJUSTIFIED_OMISSION | Section omitted without justification |

## STAGE 2 ERRORS

| Code | Description |
|------|-------------|
| ERR_2_CANON_VIOLATION | Item violates cuisine canon |
| ERR_2_ROLE_SATURATION | Role limit exceeded |
| ERR_2_REDUNDANT_TASTE_PEAK | Items too similar (>85% overlap) |
| ERR_2_TECHNIQUE_SATURATION | Technique overused |
| ERR_2_HOLD_FAILURE | Item fails hold stability (delivery mode) |

## STAGE 3 ERRORS

| Code | Description |
|------|-------------|
| ERR_3_EXCESS_RISK | High-risk items exceed cap |
| ERR_3_NO_RESET | Reset dish missing |
| ERR_3_BOTTLENECK | Station bottleneck detected |
| ERR_3_INCOHERENT | Cuisine incoherence |
| ERR_3_BELOW_MIN | Composite score below minimum |
| ERR_3_CANON_FAIL | Culinary integrity critical failure |
| ERR_3_UNEXECUTABLE | Execution feasibility critical failure |

## STAGE 4 ERRORS

| Code | Description |
|------|-------------|
| ERR_4_REFINEMENT_EXHAUSTED | Max loops reached, still failing |
| ERR_4_NO_REPLACEMENT | Cannot generate valid replacement |
| ERR_4_SECTION_BROKEN | Removal breaks minimum section count |

## STAGE 5 ERRORS

| Code | Description |
|------|-------------|
| ERR_5_FINAL_VALIDATION_FAILED | Output package fails final gate |

---

**END OF MENU ENGINEERING COMPILER**

Compiler Stages: 6 (0-5)  
Rejection Points: 18  
Auto-Fail Conditions: 10  
Refinement Loop Cap: 2
