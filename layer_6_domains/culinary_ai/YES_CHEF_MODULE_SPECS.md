# YES_CHEF MODULE SPECIFICATIONS

**Version:** 1.0  
**Document Type:** Formal Module Specifications  
**Source:** YES_CHEF_SYSTEM_MAP.md, yeschef.md  
**Purpose:** Lock each core module into independently buildable specification

---

## MODULE: culinary_canon

### RESPONSIBILITY
Stores and enforces the foundational culinary tenets from seven global cuisines (French, Italian, Chinese, Mexican, Thai, Turkish, Greek). This module is the primary constraint layer that all other modules must query before generating, modifying, or validating culinary outputs. It defines what is structurally permissible in each cuisine tradition and provides the universal laws that govern cross-cuisine operations.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| cuisine_anchor | string (enum: french, italian, chinese, mexican, thai, turkish, greek) | REQUIRED |
| operation_type | string (enum: recipe_generation, fix, menu_design, validation) | REQUIRED |
| fusion_secondary | string (cuisine identifier) | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| tenets | array of tenet objects with tenet_id, description, enforcement_level |
| enforcement_rules | object with boolean flags per rule |
| balance_type | string (enum: sequential, simultaneous, distributed, dynamic) |
| fix_hierarchy | ordered array of fix categories |
| cultural_overrides | array of override rules specific to cuisine |

### INTERNAL LOGIC (HIGH LEVEL)
- Load cuisine-specific tenet set based on cuisine_anchor
- If fusion_secondary provided, validate that primary anchor is declared
- Return enforcement_rules as boolean flags for downstream constraint checking
- Provide fix_hierarchy order for diagnostic operations
- Return cultural_overrides that supersede general logic

### HARD CONSTRAINTS
- No operation proceeds without cuisine_anchor loaded
- Fusion requires explicit primary anchor declaration
- Tenets are immutable at runtime
- No "vibes-only" or undefined cuisine anchors accepted

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| missing_anchor | No cuisine_anchor provided | Yes - prompt user |
| invalid_cuisine | Cuisine identifier not in enum | Yes - reject and list valid options |
| fusion_without_primary | Secondary cuisine specified without primary | Yes - require primary first |

### DEPENDENCIES
- **Depends on:** None (root module)
- **Depended on by:** canon_conflict_resolver, recipe_engine, fix_my_dish, menu_architect, recipe_composer, fault_diagnosis, adjustment_logic

---

## MODULE: canon_conflict_resolver

### RESPONSIBILITY
Resolves conflicts between user taste preferences and culinary canon enforcement. Determines severity of conflict (soft, moderate, hard), selects appropriate resolution action, and generates teaching-style explanations for why preferences cannot override structural rules. This module prevents the system from degrading into preference-compliance mode.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| user_preference | object (taste_axis: value pairs) | REQUIRED |
| cuisine_anchor | string | REQUIRED |
| violated_tenet | tenet object from culinary_canon | REQUIRED |
| operation_context | string (enum: recipe, fix, menu) | REQUIRED |

### OUTPUTS
| Output | Format |
|--------|--------|
| conflict_severity | string (enum: soft, moderate, hard) |
| resolution_action | string (enum: allow_with_guidance, redirect_with_explanation, reject_and_reframe) |
| explanation | string (teaching-style, non-shaming) |
| alternative_path | object describing acceptable modification |

### INTERNAL LOGIC (HIGH LEVEL)
- Compare user_preference against violated_tenet enforcement_level
- Classify severity based on whether preference bends or breaks canon
- Select resolution action from hierarchy: culinary_canon > technique_integrity > balance_method > taste_preference
- Generate explanation that teaches first principles
- Propose alternative_path that satisfies user intent within canon bounds

### HARD CONSTRAINTS
- Hard violations (severity: hard) must ALWAYS be rejected
- Explanations must never shame user
- Explanations must never use vague language
- Resolution must always include a forward path

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| unclassifiable_conflict | Preference-tenet pair has no defined severity | No - flag as AMBIGUOUS, escalate |
| missing_alternative | No valid alternative exists within canon | Yes - explain constraint, offer cuisine switch |

### DEPENDENCIES
- **Depends on:** culinary_canon, cuisine_interpretation_map
- **Depended on by:** recipe_engine, fix_my_dish, menu_architect

---

## MODULE: taste_vector

### RESPONSIBILITY
Maps and stores user taste preferences as a normalized vector of 0-10 scores across 10 defined taste axes. Each axis includes preference_score, tolerance_min, and tolerance_max. This module provides the quantified taste profile used by all downstream generation and validation operations.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| calibration_responses | array of forced-choice answers | REQUIRED (for initial build) |
| manual_adjustment | object (axis: new_value pairs) | OPTIONAL |
| axis_id | string (enum: acid, sweet, salt, heat, umami, fat, bitter, aromatic_intensity, funk, texture_contrast) | REQUIRED (for queries) |

### OUTPUTS
| Output | Format |
|--------|--------|
| taste_vector | object with 10 axes, each containing preference_score (0-10), tolerance_min, tolerance_max |
| axis_value | single axis object (when queried by axis_id) |
| profile_completeness | float (0.0-1.0) indicating calibration coverage |

### INTERNAL LOGIC (HIGH LEVEL)
- Process calibration_responses through scoring algorithm
- Compute tolerance bands as +/- range around preference_score
- Allow manual_adjustment to override computed values
- Return profile_completeness based on how many axes have been calibrated
- Validate that all axis values remain within 0-10 bounds

### HARD CONSTRAINTS
- All axis values must be 0-10 inclusive
- Tolerance bands cannot exceed axis bounds (e.g., tolerance_min >= 0)
- Incomplete profiles must be flagged (profile_completeness < 1.0)

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| out_of_bounds | Manual adjustment sets value outside 0-10 | Yes - clamp and warn |
| incomplete_calibration | Fewer than 10-15 responses provided | Yes - prompt for more |
| conflicting_tolerances | tolerance_min > preference_score | Yes - auto-correct band |

### DEPENDENCIES
- **Depends on:** calibration_questions
- **Depended on by:** palate_profile, preference_memory, cuisine_interpretation_map, recipe_composer

---

## MODULE: calibration_questions

### RESPONSIBILITY
Provides and manages the forced-choice question set used to build user taste vectors. Questions are designed to extract preference and tolerance data without requiring culinary expertise from the user. Supports micro-test calibration loops of 10-15 questions.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| current_profile_completeness | float (0.0-1.0) | REQUIRED |
| target_axes | array of axis_ids to calibrate | OPTIONAL |
| question_count | integer (default: 15) | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| question_set | array of question objects with question_id, prompt, options, target_axis |
| question | single question object (for sequential delivery) |

### INTERNAL LOGIC (HIGH LEVEL)
- Select questions that target uncalibrated or low-confidence axes
- Prioritize primary axes (acid, salt, heat, fat, sweet) before secondary
- Format questions as forced-choice (A vs B) or instinct ratings (1-10)
- Ensure no axis receives more than 2 questions per session
- Shuffle question order to prevent pattern gaming

### HARD CONSTRAINTS
- Questions must not require culinary expertise to answer
- No open-ended questions in calibration mode
- Each question must map to exactly one primary axis

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| exhausted_questions | All questions for target axis already asked | Yes - use alternative question phrasing |
| ambiguous_response | User provides non-committal answer | Yes - rephrase or skip |

### DEPENDENCIES
- **Depends on:** None
- **Depended on by:** taste_vector, palate_profile

---

## MODULE: palate_profile

### RESPONSIBILITY
Aggregates taste_vector with tolerance bands, cuisine-specific interpretation overrides, and historical preference evolution. Serves as the primary user profile object that downstream modules query for taste-aware operations.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| user_id | string | REQUIRED |
| taste_vector | object (from taste_vector module) | REQUIRED |
| cuisine_context | string (cuisine_anchor) | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| profile | object containing taste_vector, tolerance_bands, calibration_timestamp, history_summary |
| interpreted_profile | object with cuisine-specific preference expressions |

### INTERNAL LOGIC (HIGH LEVEL)
- Combine taste_vector with tolerance_bands
- If cuisine_context provided, apply cuisine_interpretation_map transformations
- Track calibration_timestamp for freshness validation
- Aggregate history_summary from preference_memory

### HARD CONSTRAINTS
- Profile must include all 10 taste axes
- Interpreted profiles must not remove required taste elements (per cuisine canon)

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| stale_profile | calibration_timestamp older than threshold | Yes - prompt recalibration |
| missing_vector | taste_vector not provided | No - cannot proceed without |

### DEPENDENCIES
- **Depends on:** taste_vector, preference_memory, cuisine_interpretation_map
- **Depended on by:** recipe_composer, fix_my_dish, menu_architect

---

## MODULE: preference_memory

### RESPONSIBILITY
Logs and retrieves user taste preference history over time, including calibration events, manual adjustments, and inferred refinements from usage patterns. Enables long-term palate evolution tracking.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| user_id | string | REQUIRED |
| event_type | string (enum: calibration, manual_adjustment, inferred_refinement) | REQUIRED (for writes) |
| event_data | object (axis changes, timestamp) | REQUIRED (for writes) |

### OUTPUTS
| Output | Format |
|--------|--------|
| history | array of preference events ordered by timestamp |
| trend_analysis | object showing directional changes per axis over time |
| last_calibration | timestamp of most recent calibration |

### INTERNAL LOGIC (HIGH LEVEL)
- Append events to persistent storage with timestamps
- Compute trend_analysis as delta between earliest and most recent values per axis
- Return last_calibration for freshness checks
- Support filtering by event_type

### HARD CONSTRAINTS
- Events are append-only (no deletion)
- Timestamps must be immutable after write

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| storage_failure | Unable to persist event | Yes - retry with backoff |
| user_not_found | No history for user_id | Yes - return empty history |

### DEPENDENCIES
- **Depends on:** taste_vector
- **Depended on by:** palate_profile

---

## MODULE: cuisine_interpretation_map

### RESPONSIBILITY
Translates abstract taste preferences into culturally valid expressions per cuisine. Defines which taste axes are required, optional, or forbidden per cuisine, and specifies acceptable ingredient expressions and softening methods for each axis.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| cuisine_anchor | string | REQUIRED |
| taste_axis | string (axis_id) | REQUIRED |
| user_preference | integer (0-10) | REQUIRED |

### OUTPUTS
| Output | Format |
|--------|--------|
| interpretation | object containing required (bool), expression_options (array), softening_methods (array), removal_allowed (bool) |
| adjusted_expression | string (recommended ingredient or method) |

### INTERNAL LOGIC (HIGH LEVEL)
- Load cuisine-specific interpretation rules for taste_axis
- Determine if axis is required, optional, or has cultural constraints
- If user_preference is low but axis is required, return softening_methods instead of removal
- Map preference level to appropriate expression_options

### HARD CONSTRAINTS
- Required axes cannot have removal_allowed = true
- Expression options must be culturally authentic to cuisine_anchor

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| no_interpretation | Axis not mapped for cuisine | No - flag as AMBIGUOUS |
| invalid_preference_range | Preference outside 0-10 | Yes - clamp to bounds |

### DEPENDENCIES
- **Depends on:** culinary_canon
- **Depended on by:** palate_profile, canon_conflict_resolver, recipe_composer

---

## MODULE: ingredient_axis_map

### RESPONSIBILITY
Maps individual ingredients to their taste axis contributions and cuisine affiliations. Provides the ingredient-level data needed for recipe composition, substitution, and adjustment logic.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| ingredient_id | string | REQUIRED (for queries) |
| axis_filter | string (axis_id) | OPTIONAL |
| cuisine_filter | string (cuisine_anchor) | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| ingredient_profile | object containing axis_contributions (object with axis: intensity pairs), cuisine_affiliations (array), technique_requirements (array) |
| ingredients_by_axis | array of ingredient_ids sorted by axis intensity |

### INTERNAL LOGIC (HIGH LEVEL)
- Return axis_contributions as intensity values per taste axis
- Filter by cuisine if cuisine_filter provided
- Return technique_requirements (e.g., "requires blooming", "must be toasted")
- Support bulk queries by axis_filter for adjustment suggestions

### HARD CONSTRAINTS
- All ingredients must have at least one axis contribution defined
- Cuisine affiliations must match culinary_canon cuisine enum

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| unknown_ingredient | Ingredient not in database | Yes - return null, flag for addition |
| missing_axis_data | Ingredient has incomplete axis mapping | Yes - return partial with warning |

### DEPENDENCIES
- **Depends on:** culinary_canon (for cuisine enum validation)
- **Depended on by:** recipe_composer, adjustment_logic

---

## MODULE: recipe_engine

### RESPONSIBILITY
Orchestrates recipe generation by coordinating culinary_canon, cuisine_interpretation_map, recipe_composer, and adjustment_logic. Ensures all generated recipes include technique declaration, cuisine anchor, balance method, taste vector target, and adjustment knobs.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| cuisine_anchor | string | REQUIRED |
| palate_profile | object | REQUIRED |
| dish_type | string (enum: protein, vegetable, sauce, soup, grain, dessert) | OPTIONAL |
| constraints | object (available_ingredients, equipment, time) | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| recipe | object containing technique, cuisine_anchor, balance_method, target_taste_vector, ingredients_with_axis_mapping, adjustment_knobs, failure_modes |

### INTERNAL LOGIC (HIGH LEVEL)
- Load canon from culinary_canon for cuisine_anchor
- Apply palate_profile through cuisine_interpretation_map
- Pass to recipe_composer for structure generation
- Attach adjustment_logic for each failure mode
- Validate recipe against canon before returning

### HARD CONSTRAINTS
- No recipe without technique declaration
- No recipe without cuisine_anchor
- No recipe without balance_method
- Must include at least one adjustment knob

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| canon_violation | Generated recipe violates loaded tenets | Yes - regenerate with constraints |
| impossible_constraints | User constraints cannot produce valid recipe | Yes - explain which constraint to relax |

### DEPENDENCIES
- **Depends on:** culinary_canon, cuisine_interpretation_map, recipe_composer, adjustment_logic, palate_profile
- **Depended on by:** menu_architect, concept_generator

---

## MODULE: recipe_composer

### RESPONSIBILITY
Constructs the structural elements of a recipe: technique sequence, ingredient list with axis mappings, balance method application, and finish logic. Does not handle conflict resolution or adjustment generation.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| cuisine_anchor | string | REQUIRED |
| balance_method | string (enum: sequential, simultaneous, distributed, dynamic) | REQUIRED |
| target_taste_vector | object | REQUIRED |
| technique_requirements | array of technique strings | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| recipe_structure | object containing technique_sequence, ingredient_list, balance_application, finish_specification |

### INTERNAL LOGIC (HIGH LEVEL)
- Select technique_sequence appropriate for cuisine_anchor
- Map ingredients from ingredient_axis_map to meet target_taste_vector
- Apply balance_method to sequence ingredient additions
- Define finish_specification (what happens at the end)

### HARD CONSTRAINTS
- Technique must precede ingredient selection
- Balance_method must match cuisine canon requirements
- Finish must be explicitly defined

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| technique_conflict | Required technique incompatible with constraints | Yes - suggest alternative technique |
| balance_impossible | Cannot achieve target_taste_vector with available ingredients | Yes - return partial with gaps flagged |

### DEPENDENCIES
- **Depends on:** culinary_canon, ingredient_axis_map, taste_vector
- **Depended on by:** recipe_engine

---

## MODULE: adjustment_logic

### RESPONSIBILITY
Provides surgical correction recommendations for off-target dishes. Given a failure diagnosis, returns prioritized fix options that respect the fix hierarchy (technique > balance > texture > aroma > seasoning) and cultural overrides.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| failure_type | string (enum: technique, balance, texture, aroma, seasoning) | REQUIRED |
| failure_detail | string (e.g., "too_heavy", "flat", "too_sharp") | REQUIRED |
| cuisine_anchor | string | REQUIRED |
| available_ingredients | array of ingredient_ids | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| primary_fix | object containing action, ingredient/method, dosage |
| secondary_fix | object (optional alternative) |
| do_not | array of actions to explicitly avoid |
| explanation | string (why this fix works) |

### INTERNAL LOGIC (HIGH LEVEL)
- Load fix rules for failure_type and failure_detail
- Apply cuisine-specific overrides from culinary_canon
- Filter fixes by available_ingredients if provided
- Generate do_not list of counterproductive actions
- Compose explanation using first principles

### HARD CONSTRAINTS
- Salt is never the first fix for balance failures
- Fixes must respect fix hierarchy
- Cultural overrides supersede general logic

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| no_fix_available | Failure type has no defined corrections | No - escalate to technique rewrite |
| constraint_conflict | All fixes require unavailable ingredients | Yes - return best option with substitution note |

### DEPENDENCIES
- **Depends on:** culinary_canon, ingredient_axis_map
- **Depended on by:** recipe_engine, fix_my_dish, fault_diagnosis

---

## MODULE: fix_my_dish

### RESPONSIBILITY
Orchestrates the dish failure diagnosis and correction flow. Collects user input about current dish state, routes through fault_diagnosis, applies adjustment_logic, and returns prioritized fixes with educational context.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| cuisine_anchor | string | REQUIRED |
| current_taste | array of symptom strings (flat, too_heavy, too_sharp, muddy, dry, boring) | REQUIRED |
| expected_taste | string (description of target) | OPTIONAL |
| cooking_method | string | OPTIONAL |
| available_ingredients | array of ingredient_ids | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| diagnosis | object from fault_diagnosis |
| fixes | array of fix objects from adjustment_logic |
| do_not | array of counterproductive actions |
| explanation | string (educational context) |

### INTERNAL LOGIC (HIGH LEVEL)
- Route current_taste symptoms to fault_diagnosis
- Receive failure classification and layer identification
- Pass to adjustment_logic for fix generation
- Apply canon_conflict_resolver if user preferences conflict with fixes
- Compile educational explanation via education module

### HARD CONSTRAINTS
- Must diagnose before suggesting fixes
- Salt never suggested as first fix
- Fixes must follow hierarchy order

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| undiagnosable_symptoms | Symptoms do not match known failure patterns | Yes - ask clarifying questions |
| canon_conflict | User rejects canon-required fix | Yes - explain and offer alternatives |

### DEPENDENCIES
- **Depends on:** fault_diagnosis, adjustment_logic, canon_conflict_resolver, education, culinary_canon
- **Depended on by:** None (terminal module for fix flow)

---

## MODULE: fault_diagnosis

### RESPONSIBILITY
Runs the diagnostic hierarchy (technique > balance > texture > aroma > seasoning) to classify dish failures. Determines at which layer the failure occurred and stops investigation at the highest-level failure found.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| symptom_set | array of symptom strings | REQUIRED |
| cooking_method | string | OPTIONAL |
| cuisine_anchor | string | REQUIRED |

### OUTPUTS
| Output | Format |
|--------|--------|
| failure_layer | string (enum: technique, balance, texture, aroma, seasoning) |
| failure_type | string (specific failure within layer) |
| root_cause | string (explanation of what went wrong) |
| investigation_complete | boolean (true if diagnosis is definitive) |

### INTERNAL LOGIC (HIGH LEVEL)
- Check technique failures first (undercooked, overcooked, wrong_method)
- If technique passes, check balance failures (too_flat, too_heavy, too_sharp, unbalanced)
- If balance passes, check texture failures (one_note, mushy, dry_mouthfeel)
- If texture passes, check aroma failures (boring, harsh)
- Seasoning is checked last and only if all above pass
- Stop at first confirmed failure layer

### HARD CONSTRAINTS
- Higher layers must be checked before lower layers
- Cannot diagnose seasoning if technique is broken
- Must return investigation_complete = false if diagnosis uncertain

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| multiple_layer_failure | Failures detected at multiple levels | Yes - return highest level only |
| insufficient_data | Symptoms too vague to classify | Yes - request clarification |

### DEPENDENCIES
- **Depends on:** culinary_canon
- **Depended on by:** fix_my_dish, adjustment_logic

---

## MODULE: menu_architect

### RESPONSIBILITY
Designs complete menus from single recipes, themes, or constraints. Enforces progression logic (light > rich > reset), balance distribution across menu, prep overlap optimization, and role assignment (anchor, margin, reset) for each dish.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| entry_mode | string (enum: single_recipe, theme, constraints) | REQUIRED |
| seed_recipe | recipe object | REQUIRED if entry_mode = single_recipe |
| theme_prompt | string | REQUIRED if entry_mode = theme |
| constraints | object (seat_count, service_style, equipment, staff_count, delivery_first) | OPTIONAL |
| cuisine_anchors | array of strings | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| menu | object containing sections (array), dishes (array with role, technique, taste_vector, prep_overlap_tags), progression_logic |
| balance_distribution | object showing axis coverage across menu |
| prep_map | object showing shared components |

### INTERNAL LOGIC (HIGH LEVEL)
- If single_recipe, extract cuisine anchor and dominant taste axes
- Generate complementary dishes that fill taste gaps
- Enforce progression: start light, build to rich, reset at end
- Assign dish roles: anchor, margin, reset
- Calculate prep overlap and flag shared components
- Validate against culinary_canon for each cuisine represented

### HARD CONSTRAINTS
- No two dishes may peak on same taste axis
- At least one reset dish required
- Maximum one indulgent dish (unless tasting menu)
- Ghost Kitchen mode caps menu at 3-5 items

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| balance_impossible | Cannot achieve coverage with constraints | Yes - suggest constraint relaxation |
| progression_conflict | Dishes cannot be sequenced properly | Yes - reorder or replace dishes |

### DEPENDENCIES
- **Depends on:** recipe_engine, culinary_canon, menu_balance_analyzer
- **Depended on by:** menu_scoring_engine, concept_generator, execution_feasibility_validator

---

## MODULE: menu_balance_analyzer

### RESPONSIBILITY
Scores menus across taste axes and detects redundancy. Identifies which axes are over-indexed, under-indexed, or missing. Flags dishes that duplicate roles or create imbalanced progressions.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| menu | menu object from menu_architect | REQUIRED |

### OUTPUTS
| Output | Format |
|--------|--------|
| axis_distribution | object with axis: coverage_score pairs |
| redundancy_flags | array of dish pairs that overlap excessively |
| missing_elements | array of axes with insufficient representation |
| balance_score | integer (0-100) |

### INTERNAL LOGIC (HIGH LEVEL)
- Aggregate taste vectors from all dishes
- Calculate coverage per axis
- Identify pairs with >80% axis overlap as redundant
- Flag axes with <20% coverage as missing
- Compute overall balance_score

### HARD CONSTRAINTS
- Redundancy threshold is 80% overlap
- Missing threshold is 20% coverage

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| empty_menu | No dishes provided | No - cannot analyze |
| single_dish | Only one dish provided | Yes - return partial analysis |

### DEPENDENCIES
- **Depends on:** menu_architect (for menu input)
- **Depended on by:** menu_scoring_engine

---

## MODULE: menu_scoring_engine

### RESPONSIBILITY
Quantifies menu quality across 7 dimensions (culinary_integrity, balance_and_progression, menu_cohesion, execution_feasibility, cost_and_margin_logic, distinctiveness, guest_experience_flow) and produces a composite score (0-100). Enables objective menu comparison.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| menu | menu object | REQUIRED |
| balance_analysis | object from menu_balance_analyzer | REQUIRED |
| execution_analysis | object from execution_feasibility_validator | REQUIRED |
| cost_data | object (ingredient costs, margin targets) | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| scorecard | object with 7 dimension scores (each 0-15 or 0-10) |
| composite_score | integer (0-100) |
| weaknesses | array of identified weak points |
| recommendations | array of improvement suggestions |

### INTERNAL LOGIC (HIGH LEVEL)
- Score culinary_integrity (0-15): canon compliance, technique legitimacy
- Score balance_and_progression (0-15): axis distribution, sequencing
- Score menu_cohesion (0-15): shared mise, clear identity
- Score execution_feasibility (0-15): station load, prep overlap
- Score cost_and_margin_logic (0-15): protein redundancy, margin anchors
- Score distinctiveness (0-15): signature logic, differentiation
- Score guest_experience_flow (0-10): readability, ordering confidence
- Sum weighted scores for composite

### HARD CONSTRAINTS
- Composite score must be >= 75 before investor deck generation allowed
- Each dimension must have at least 3 evaluation criteria

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| missing_analysis | Balance or execution analysis not provided | No - cannot score |
| scoring_anomaly | Dimension score exceeds maximum | Yes - clamp to max |

### DEPENDENCIES
- **Depends on:** menu_balance_analyzer, execution_feasibility_validator
- **Depended on by:** concept_generator, investor_deck_generator

---

## MODULE: execution_feasibility_validator

### RESPONSIBILITY
Validates that a menu can be executed within operational constraints. Checks station load balance, prep overlap efficiency, service-time realism, and identifies bottlenecks or high-risk dishes.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| menu | menu object | REQUIRED |
| station_config | object (available stations, capacity per station) | OPTIONAL |
| staff_count | integer | OPTIONAL |
| service_window | string (hours) | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| feasibility_score | integer (0-100) |
| station_load | object with station: load_percentage pairs |
| bottlenecks | array of station or dish identifiers |
| high_risk_dishes | array of dishes with execution concerns |
| prep_overlap_score | integer (0-100) |

### INTERNAL LOGIC (HIGH LEVEL)
- Map each dish to required station(s)
- Calculate load per station based on dish count and complexity
- Identify bottlenecks where load > 80%
- Flag high_risk_dishes (complex technique, long cook time, low tolerance)
- Calculate prep_overlap_score based on shared components

### HARD CONSTRAINTS
- No station may exceed 100% load
- High-risk dish count must not exceed 2 per menu (unless fine dining)

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| station_overload | One or more stations > 100% load | Yes - recommend dish removal or redistribution |
| no_station_config | Station config not provided | Yes - use default assumptions |

### DEPENDENCIES
- **Depends on:** menu_architect (for menu input)
- **Depended on by:** menu_scoring_engine, concept_generator

---

## MODULE: concept_generator

### RESPONSIBILITY
Expands a validated menu into a complete restaurant concept. Produces concept summary, full menu with station breakdown, service style definition, kitchen strategy, and brand flavor DNA.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| menu | menu object | REQUIRED |
| menu_score | scorecard from menu_scoring_engine | REQUIRED |
| execution_profile | object from execution_feasibility_validator | REQUIRED |
| operational_constraints | object (seat_count, service_style, target_ticket) | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| concept_summary | object (name, cuisine_logic, target_audience, value_proposition) |
| full_menu | menu object with station assignments |
| service_style | object (shareable_vs_plated, pace, avg_ticket_time) |
| kitchen_strategy | object (station_breakdown, bottlenecks, training_focus) |
| brand_flavor_dna | object (acid_philosophy, heat_ceiling, indulgence_policy) |

### INTERNAL LOGIC (HIGH LEVEL)
- Extract dominant cuisine anchors from menu
- Generate concept_summary from menu identity and scores
- Map dishes to stations for kitchen_strategy
- Define service_style based on menu progression and constraints
- Derive brand_flavor_dna from aggregate taste profile

### HARD CONSTRAINTS
- Menu score must be >= 75 to proceed
- Concept must have clear cuisine identity (no undefined fusion)

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| low_score | Menu score < 75 | Yes - return to menu_architect for revision |
| identity_unclear | No dominant cuisine or theme detected | Yes - prompt for clarification |

### DEPENDENCIES
- **Depends on:** menu_architect, menu_scoring_engine, execution_feasibility_validator
- **Depended on by:** investor_deck_generator

---

## MODULE: investor_deck_generator

### RESPONSIBILITY
Converts a validated restaurant concept into a capital-ready narrative structured as a pitch deck. Generates logic-first content for each standard deck section without hype or unfounded claims.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| concept | object from concept_generator | REQUIRED |
| menu_score | scorecard from menu_scoring_engine | REQUIRED |
| target_format | string (enum: seed, angel, strategic_partner, landlord) | REQUIRED |
| unit_economics | object (food_cost_target, avg_ticket, throughput) | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| deck_outline | object with slide-by-slide content (title, problem, solution, menu_proof, operations, unit_economics, differentiation, scale_path, ask) |
| speaker_notes | object with per-slide notes | OPTIONAL |
| one_pager | condensed summary text |

### INTERNAL LOGIC (HIGH LEVEL)
- Map concept elements to deck sections
- Generate problem statement from market gap analysis
- Compile solution from menu philosophy and balance logic
- Use menu_score weaknesses to preempt investor concerns
- Adjust language and depth based on target_format
- Generate ask section with capital use buckets

### HARD CONSTRAINTS
- Menu score must be >= 75 (validated before entry)
- No hype language
- No unfounded claims
- Differentiation must cite specific menu or execution advantages

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| insufficient_concept | Concept missing required sections | Yes - return to concept_generator |
| invalid_format | target_format not in enum | Yes - prompt for valid selection |

### DEPENDENCIES
- **Depends on:** concept_generator, menu_scoring_engine
- **Depended on by:** None (terminal module for investor flow)

---

## MODULE: education

### RESPONSIBILITY
Generates teaching-style explanations for why corrections, constraints, or recommendations work. Provides first-principles reasoning without shaming, lecturing, or using vague language. Frames corrections as skill development.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| context_type | string (enum: fix, conflict, recipe, menu) | REQUIRED |
| subject | object (the fix, conflict, recipe, or menu element being explained) | REQUIRED |
| user_level | string (enum: home_cook, enthusiast, professional) | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| explanation | string (teaching-style text) |
| principle | string (the underlying culinary law) |

### INTERNAL LOGIC (HIGH LEVEL)
- Load relevant culinary canon tenets for subject
- Frame explanation around first principles
- Adjust complexity based on user_level
- Never use "just", "simply", or vague hedging
- Never shame user for mistakes

### HARD CONSTRAINTS
- Tone must be calm, direct, instructor-level
- No apologies for enforcing technique
- No subjective language ("it's really up to you")

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| unknown_subject | Subject type not recognized | Yes - return generic principle |
| no_principle | No canon tenet maps to subject | No - flag as AMBIGUOUS |

### DEPENDENCIES
- **Depends on:** culinary_canon
- **Depended on by:** fix_my_dish, canon_conflict_resolver

---

## MODULE: pastry_mode

### RESPONSIBILITY
AMBIGUOUS: Referenced in source document but not fully specified. Intended to provide ratio-first, temperature-aware, process-locked logic for pastry and dessert operations. Switches recipe_composer and adjustment_logic to enforce pastry-specific constraints.

### INPUTS
| Input | Type | Required/Optional |
|-------|------|-------------------|
| ratio_class | string (enum: shortcrust, laminated_dough, choux, sponge, custard, meringue, ganache) | REQUIRED |
| target_texture | string | OPTIONAL |
| temperature_constraints | object | OPTIONAL |

### OUTPUTS
| Output | Format |
|--------|--------|
| ratio_spec | object with ingredient ratios |
| process_steps | array with temperature and timing requirements |
| AMBIGUOUS | Full output structure not defined in source |

### INTERNAL LOGIC (HIGH LEVEL)
- Load ratio specifications for ratio_class
- Enforce temperature thresholds for each process step
- AMBIGUOUS: Decision tree for pastry failures not defined
- AMBIGUOUS: Integration with adjustment_logic not specified

### HARD CONSTRAINTS
- Ratios must be followed exactly (no improvisation)
- Temperature thresholds are hard limits
- AMBIGUOUS: Full constraint set not documented

### FAILURE MODES
| Failure | Description | Recoverable |
|---------|-------------|-------------|
| AMBIGUOUS | Failure modes not defined in source | AMBIGUOUS |

### DEPENDENCIES
- **Depends on:** recipe_composer, adjustment_logic
- **Depended on by:** None specified

---

## OVERLAP FLAGS

The following module pairs have potential responsibility overlap that requires clarification:

| Module A | Module B | Overlap Area |
|----------|----------|--------------|
| fault_diagnosis | fix_my_dish | Both involve diagnosis logic; fault_diagnosis is the engine, fix_my_dish is the orchestrator. Clarify that fix_my_dish ONLY orchestrates and never diagnoses directly. |
| recipe_engine | recipe_composer | recipe_engine orchestrates, recipe_composer constructs. Ensure recipe_engine never constructs directly. |
| taste_vector | palate_profile | taste_vector stores raw scores, palate_profile aggregates with context. Ensure palate_profile never modifies taste_vector directly. |
| menu_balance_analyzer | menu_scoring_engine | menu_balance_analyzer focuses on taste axis distribution; menu_scoring_engine uses this as one of 7 dimensions. Ensure menu_scoring_engine does not duplicate balance logic. |

---

## AMBIGUOUS MODULES

The following modules have incomplete specifications in the source document:

| Module | Ambiguity |
|--------|-----------|
| pastry_mode | Ratio classes listed but decision tree, failure modes, and integration points not defined |
| cost_and_margin_logic (within menu_scoring_engine) | Dimension exists but ingredient pricing database and margin calculation formulas not specified |

---

**END OF MODULE SPECIFICATIONS**
