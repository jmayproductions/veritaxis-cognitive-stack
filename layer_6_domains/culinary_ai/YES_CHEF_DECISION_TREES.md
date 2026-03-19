# YES_CHEF DECISION TREES

**Version:** 1.0  
**Document Type:** Deterministic Decision Infrastructure  
**Source:** YES_CHEF_SCHEMAS.md, YES_CHEF_MODULE_SPECS.md  
**Purpose:** Machine-executable diagnostic logic

---

# TREE 1: FIX MY DISH — SAVORY

---

## TREE NAME
`savory_dish_diagnosis_tree`

## INPUT SIGNALS

| Signal | Schema Reference | Type | Required |
|--------|------------------|------|----------|
| symptom_set | SymptomSet | array of Symptom | YES |
| cuisine_anchor | CuisineAnchor | enum | YES |
| cooking_method | Technique | enum | NO |
| available_ingredients | array of Ingredient | array | NO |

## EVALUATION ORDER

```
1. TECHNIQUE_CHECK
2. BALANCE_CHECK
3. TEXTURE_CHECK
4. AROMA_CHECK
5. SEASONING_CHECK
```

## BRANCH LOGIC

```
ENTRY:
  REQUIRE symptom_set IS NOT EMPTY
  REQUIRE cuisine_anchor IS VALID CuisineAnchor
  LOAD canon_rules FROM culinary_canon WHERE cuisine == cuisine_anchor

STAGE 1: TECHNIQUE_CHECK
  IF "undercooked" IN symptom_set:
    SET failure_layer = "technique"
    SET failure_type = "undercooked"
    SET root_cause = "insufficient_heat_or_time"
    SET primary_fix = {
      action_type: "adjust_technique",
      target: "continue_cooking",
      dosage: "until_internal_temp_reached"
    }
    SET forbidden_actions = ["add_salt", "add_sauce", "add_seasoning"]
    GOTO OUTPUT

  ELSE IF "overcooked" IN symptom_set:
    SET failure_layer = "technique"
    SET failure_type = "overcooked"
    SET root_cause = "excess_heat_or_time"
    SET primary_fix = {
      action_type: "add",
      target: "moisture_or_fat",
      specific_options: ["pan_sauce", "broth_splash", "compound_butter"]
    }
    SET forbidden_actions = ["continue_cooking", "add_salt"]
    GOTO OUTPUT

  ELSE IF symptom_set CONTAINS ["flat", "boring"] AND cooking_method IS NOT NULL:
    IF cooking_method IN ["saute", "grill", "roast"]:
      EVALUATE browning_achieved
      IF browning_achieved == FALSE:
        SET failure_layer = "technique"
        SET failure_type = "wrong_method"
        SET root_cause = "insufficient_browning"
        SET primary_fix = {
          action_type: "adjust_technique",
          target: "increase_heat_or_sear_time"
        }
        SET forbidden_actions = ["add_salt", "add_sauce"]
        GOTO OUTPUT

  ELSE:
    CONTINUE TO STAGE 2

STAGE 2: BALANCE_CHECK
  IF "flat" IN symptom_set:
    SET failure_layer = "balance"
    SET failure_type = "too_flat"
    SET root_cause = "missing_acid_or_bitter"

    CUISINE_GATE:
      IF cuisine_anchor == "thai":
        SET primary_fix = {
          action_type: "add",
          target: "acid",
          specific_options: ["lime", "tamarind"],
          dosage: "micro"
        }
      ELSE IF cuisine_anchor == "mexican":
        SET primary_fix = {
          action_type: "add",
          target: "acid",
          specific_options: ["lime", "vinegar", "tomatillo"],
          dosage: "small"
        }
      ELSE IF cuisine_anchor == "greek":
        SET primary_fix = {
          action_type: "add",
          target: "acid",
          specific_options: ["lemon"],
          dosage: "moderate"
        }
      ELSE:
        SET primary_fix = {
          action_type: "add",
          target: "acid",
          specific_options: ["lemon", "vinegar", "wine"],
          dosage: "micro"
        }

    SET secondary_fix = {
      action_type: "add",
      target: "bitter",
      specific_options: ["herbs", "greens"],
      dosage: "small"
    }
    SET forbidden_actions = ["add_salt_first", "add_fat", "add_sugar"]
    GOTO OUTPUT

  ELSE IF "too_heavy" IN symptom_set:
    SET failure_layer = "balance"
    SET failure_type = "too_heavy"
    SET root_cause = "excess_fat_or_umami"
    SET primary_fix = {
      action_type: "add",
      target: "acid",
      specific_options: ["citrus", "vinegar", "pickle"],
      dosage: "small"
    }
    SET secondary_fix = {
      action_type: "add",
      target: "freshness",
      specific_options: ["raw_herbs", "crisp_vegetable"],
      dosage: "moderate"
    }
    SET forbidden_actions = ["add_fat", "add_salt", "add_cream", "add_cheese"]
    GOTO OUTPUT

  ELSE IF "too_sharp" IN symptom_set:
    SET failure_layer = "balance"
    SET failure_type = "too_sharp"
    SET root_cause = "acid_or_heat_dominance"
    SET primary_fix = {
      action_type: "add",
      target: "fat",
      specific_options: ["butter", "cream", "olive_oil"],
      dosage: "small"
    }
    SET secondary_fix = {
      action_type: "add",
      target: "sweet",
      specific_options: ["honey", "sugar_pinch"],
      dosage: "micro"
    }
    SET forbidden_actions = ["add_acid", "add_vinegar", "add_citrus"]
    GOTO OUTPUT

  ELSE IF "unbalanced" IN symptom_set:
    SET failure_layer = "balance"
    SET failure_type = "unbalanced"
    SET root_cause = "single_axis_dominance"
    ANALYZE taste_vector FOR dominant_axis
    SET primary_fix = {
      action_type: "add",
      target: "counterweight_to_dominant_axis"
    }
    SET forbidden_actions = ["add_more_of_dominant_axis"]
    GOTO OUTPUT

  ELSE:
    CONTINUE TO STAGE 3

STAGE 3: TEXTURE_CHECK
  IF "one_note" IN symptom_set OR "mushy" IN symptom_set:
    SET failure_layer = "texture"

    IF "mushy" IN symptom_set:
      SET failure_type = "mushy"
      SET root_cause = "no_structural_contrast"
      SET primary_fix = {
        action_type: "add",
        target: "crisp_element",
        specific_options: ["toasted_nuts", "crispy_shallots", "breadcrumbs", "raw_vegetable"],
        dosage: "moderate"
      }

    ELSE IF "one_note" IN symptom_set:
      SET failure_type = "one_note"
      SET root_cause = "missing_texture_contrast"
      SET primary_fix = {
        action_type: "add",
        target: "texture_contrast",
        specific_options: ["crunch", "snap", "creaminess"]
      }

    SET forbidden_actions = ["add_more_sauce", "add_liquid"]
    GOTO OUTPUT

  ELSE IF "dry" IN symptom_set:
    SET failure_layer = "texture"
    SET failure_type = "dry_mouthfeel"
    SET root_cause = "insufficient_lubrication"
    SET primary_fix = {
      action_type: "add",
      target: "fat_or_liquid",
      specific_options: ["sauce", "broth", "oil_drizzle"],
      dosage: "moderate"
    }
    SET forbidden_actions = ["add_salt_without_liquid"]
    GOTO OUTPUT

  ELSE:
    CONTINUE TO STAGE 4

STAGE 4: AROMA_CHECK
  IF "boring" IN symptom_set AND failure_layer IS NULL:
    SET failure_layer = "aroma"
    SET failure_type = "boring"
    SET root_cause = "missing_aromatic_finish"
    SET primary_fix = {
      action_type: "add",
      target: "aromatics_late",
      specific_options: ["fresh_herbs", "citrus_zest", "spice_bloom"],
      dosage: "small"
    }
    SET forbidden_actions = ["add_dried_herbs_now", "overcook_aromatics"]
    GOTO OUTPUT

  ELSE IF "harsh" IN symptom_set:
    SET failure_layer = "aroma"
    SET failure_type = "harsh"
    SET root_cause = "aromatic_imbalance"
    SET primary_fix = {
      action_type: "add",
      target: "fat_or_time",
      specific_options: ["butter", "simmer_longer"],
      dosage: "small"
    }
    SET forbidden_actions = ["add_more_spice", "add_raw_aromatics"]
    GOTO OUTPUT

  ELSE:
    CONTINUE TO STAGE 5

STAGE 5: SEASONING_CHECK
  PRECONDITION: ALL previous stages passed
  
  IF symptom_set STILL UNRESOLVED:
    SET failure_layer = "seasoning"
    SET failure_type = "underseasoned"
    SET root_cause = "final_salt_or_pepper_missing"
    SET primary_fix = {
      action_type: "add",
      target: "finishing_salt",
      specific_options: ["flaky_salt", "finishing_brine"],
      dosage: "micro"
    }
    SET forbidden_actions = ["oversalt", "table_salt_dump"]
    GOTO OUTPUT

OUTPUT:
  RETURN {
    diagnosis: {
      failure_layer: failure_layer,
      failure_type: failure_type,
      root_cause: root_cause,
      investigation_complete: TRUE
    },
    primary_fix: primary_fix,
    secondary_fix: secondary_fix OR NULL,
    forbidden_actions: forbidden_actions,
    explanation_ref: "ExplanationBlock"
  }
```

## ALLOWED ACTIONS

| Action Type | Targets |
|-------------|---------|
| add | acid, fat, sweet, salt, bitter, aromatics, texture_element, liquid |
| reduce | (not applicable mid-service) |
| adjust_technique | continue_cooking, increase_heat, rest_protein |

## FORBIDDEN ACTIONS (GLOBAL)

- Salt is NEVER primary_fix for balance failures
- Fat is NEVER primary_fix for "too_heavy"
- Acid is NEVER primary_fix for "too_sharp"
- Seasoning fixes are NEVER applied before technique is validated

## OUTPUT STRUCTURE

```json
{
  "diagnosis": "Diagnosis",
  "primary_fix": "FixAction",
  "secondary_fix": "FixAction | null",
  "forbidden_actions": "array of ForbiddenAction",
  "explanation_ref": "ExplanationBlock"
}
```

---

# TREE 2: FIX MY DISH — PASTRY

---

## TREE NAME
`pastry_dish_diagnosis_tree`

## INPUT SIGNALS

| Signal | Schema Reference | Type | Required |
|--------|------------------|------|----------|
| symptom_description | string | free text mapped to enum | YES |
| ratio_class | RatioClass | enum | YES |
| temperature_log | array of TemperatureConstraint | array | NO |
| texture_assessment | array of TextureLayer | array | NO |

## EVALUATION ORDER

```
1. STRUCTURE_CHECK
2. RATIO_CHECK
3. TEMPERATURE_CHECK
4. TEXTURE_CHECK
5. SWEETNESS_CHECK
```

## BRANCH LOGIC

```
ENTRY:
  REQUIRE ratio_class IS VALID RatioClass
  LOAD ratio_spec FROM RatioSpecification WHERE ratio_class == ratio_class
  LOAD temp_constraints FROM TemperatureConstraint WHERE ratio_class == ratio_class

STAGE 1: STRUCTURE_CHECK
  IF symptom_description CONTAINS ["collapsed", "didn't set", "fell", "dense"]:
    SET failure_layer = "structure"
    SET failure_type = "structural_failure"
    
    IF ratio_class == "choux":
      SET root_cause = "insufficient_steam_or_egg"
      SET primary_fix = {
        action_type: "adjust_technique",
        target: "verify_egg_ratio_and_oven_temp"
      }
      SET recoverable = FALSE
      
    ELSE IF ratio_class == "meringue":
      SET root_cause = "fat_contamination_or_underwhipping"
      SET primary_fix = {
        action_type: "restart",
        target: "clean_bowl_rewhip"
      }
      SET recoverable = FALSE
      
    ELSE IF ratio_class == "sponge":
      SET root_cause = "overmixing_or_deflation"
      SET primary_fix = {
        action_type: "restart",
        target: "fold_gently_next_time"
      }
      SET recoverable = FALSE

    ELSE:
      SET root_cause = "generic_structure_failure"
      SET primary_fix = {
        action_type: "diagnose_ratio"
      }
      SET recoverable = FALSE

    SET forbidden_actions = ["add_more_sugar", "add_gelatin_without_diagnosis"]
    GOTO OUTPUT

STAGE 2: RATIO_CHECK
  IF symptom_description CONTAINS ["too_dry", "crumbly", "tough", "greasy"]:
    SET failure_layer = "ratio"
    
    IF "too_dry" IN symptom_description OR "crumbly" IN symptom_description:
      SET failure_type = "ratio_violation"
      SET root_cause = "insufficient_fat_or_liquid"
      SET primary_fix = {
        action_type: "verify_ratio",
        target: "fat_to_flour_ratio"
      }
      SET recoverable = FALSE
      
    ELSE IF "tough" IN symptom_description:
      SET failure_type = "ratio_violation"
      SET root_cause = "overworked_or_excess_flour"
      SET primary_fix = {
        action_type: "verify_ratio",
        target: "reduce_flour_or_mixing"
      }
      SET recoverable = FALSE
      
    ELSE IF "greasy" IN symptom_description:
      SET failure_type = "ratio_violation"
      SET root_cause = "excess_fat"
      SET primary_fix = {
        action_type: "verify_ratio",
        target: "reduce_fat_ratio"
      }
      SET recoverable = FALSE

    SET forbidden_actions = ["add_more_butter", "add_more_flour_blindly"]
    GOTO OUTPUT

STAGE 3: TEMPERATURE_CHECK
  IF symptom_description CONTAINS ["seized", "split", "curdled", "burned", "raw_center"]:
    SET failure_layer = "temperature"
    
    IF "seized" IN symptom_description:
      SET failure_type = "temperature_violation"
      SET root_cause = "chocolate_temp_exceeded_or_water_contact"
      SET primary_fix = {
        action_type: "add",
        target: "warm_cream_to_emulsify",
        dosage: "small"
      }
      SET recoverable = TRUE
      
    ELSE IF "split" IN symptom_description OR "curdled" IN symptom_description:
      SET failure_type = "temperature_violation"
      SET root_cause = "custard_overheated"
      IF ratio_class == "custard":
        SET primary_fix = {
          action_type: "strain_and_blend",
          target: "immersion_blender"
        }
        SET recoverable = TRUE
      ELSE:
        SET primary_fix = {
          action_type: "restart"
        }
        SET recoverable = FALSE
        
    ELSE IF "burned" IN symptom_description:
      SET failure_type = "temperature_violation"
      SET root_cause = "oven_too_hot"
      SET primary_fix = {
        action_type: "discard_burned_portion"
      }
      SET recoverable = FALSE
      
    ELSE IF "raw_center" IN symptom_description:
      SET failure_type = "temperature_violation"
      SET root_cause = "insufficient_bake_time_or_oven_too_hot"
      SET primary_fix = {
        action_type: "adjust_technique",
        target: "lower_temp_extend_time"
      }
      SET recoverable = TRUE

    SET forbidden_actions = ["add_heat_rapidly", "microwave"]
    GOTO OUTPUT

STAGE 4: TEXTURE_CHECK
  IF symptom_description CONTAINS ["gummy", "rubbery", "too_soft", "no_contrast"]:
    SET failure_layer = "texture"
    
    IF "gummy" IN symptom_description:
      SET failure_type = "texture_collapse"
      SET root_cause = "underbaked_or_excess_moisture"
      SET primary_fix = {
        action_type: "adjust_technique",
        target: "extend_bake_or_chill"
      }
      SET recoverable = TRUE
      
    ELSE IF "rubbery" IN symptom_description:
      SET failure_type = "texture_collapse"
      SET root_cause = "overmixed_or_overbaked"
      SET primary_fix = {
        action_type: "diagnose_technique"
      }
      SET recoverable = FALSE
      
    ELSE IF "no_contrast" IN symptom_description:
      SET failure_type = "texture_failure"
      SET root_cause = "missing_texture_layers"
      SET primary_fix = {
        action_type: "add",
        target: "crisp_or_frozen_element"
      }
      SET recoverable = TRUE

    SET forbidden_actions = ["add_more_cream", "mask_with_sauce"]
    GOTO OUTPUT

STAGE 5: SWEETNESS_CHECK
  IF symptom_description CONTAINS ["cloying", "too_sweet", "one_dimensional"]:
    SET failure_layer = "sweetness"
    SET failure_type = "sweetness_overload"
    SET root_cause = "missing_counterweight"
    
    SET primary_fix = {
      action_type: "add",
      target: "acid",
      specific_options: ["citrus", "berry_coulis", "creme_fraiche"],
      dosage: "small"
    }
    SET secondary_fix = {
      action_type: "add",
      target: "salt",
      specific_options: ["flaky_salt", "salted_element"],
      dosage: "micro"
    }
    SET forbidden_actions = ["add_more_sugar", "add_whipped_cream_plain"]
    SET recoverable = TRUE
    GOTO OUTPUT

OUTPUT:
  RETURN {
    diagnosis: {
      failure_layer: failure_layer,
      failure_type: failure_type,
      root_cause: root_cause,
      investigation_complete: TRUE
    },
    primary_fix: primary_fix,
    secondary_fix: secondary_fix OR NULL,
    forbidden_actions: forbidden_actions,
    recoverable: recoverable,
    explanation_ref: "ExplanationBlock"
  }
```

## ALLOWED ACTIONS

| Action Type | Targets |
|-------------|---------|
| add | acid, salt, crisp_element, frozen_element, cream |
| adjust_technique | extend_bake, lower_temp, chill, blend |
| verify_ratio | fat, flour, sugar, egg |
| restart | full_restart |
| discard | burned_portion |

## FORBIDDEN ACTIONS (GLOBAL)

- Adding sugar is NEVER a fix for pastry failures
- Adding gelatin is NEVER first fix unless diagnosed as setting failure
- Microwave is NEVER an allowed recovery method
- Masking with sauce is NEVER a structural fix

## OUTPUT STRUCTURE

```json
{
  "diagnosis": "Diagnosis",
  "primary_fix": "FixAction",
  "secondary_fix": "FixAction | null",
  "forbidden_actions": "array of ForbiddenAction",
  "recoverable": "boolean",
  "explanation_ref": "ExplanationBlock"
}
```

---

# TREE 3: MENU FAILURE DIAGNOSIS

---

## TREE NAME
`menu_failure_diagnosis_tree`

## INPUT SIGNALS

| Signal | Schema Reference | Type | Required |
|--------|------------------|------|----------|
| menu | Menu | object | YES |
| balance_analysis | MenuBalanceAnalysis | object | YES |
| execution_analysis | ExecutionFeasibilityAnalysis | object | YES |
| scorecard | MenuScorecard | object | NO |

## EVALUATION ORDER

```
1. BALANCE_FAILURE_CHECK
2. PROGRESSION_FAILURE_CHECK
3. REDUNDANCY_FAILURE_CHECK
4. EXECUTION_FAILURE_CHECK
5. COHESION_FAILURE_CHECK
```

## BRANCH LOGIC

```
ENTRY:
  REQUIRE menu.items.length >= 1
  REQUIRE balance_analysis IS NOT NULL
  REQUIRE execution_analysis IS NOT NULL

STAGE 1: BALANCE_FAILURE_CHECK
  IF balance_analysis.missing_elements.length > 0:
    SET failure_type = "balance_gap"
    SET severity = "high" IF missing_elements CONTAINS ["acid", "fat"] ELSE "moderate"
    
    FOR EACH axis IN balance_analysis.missing_elements:
      APPEND TO recommendations: {
        action: "add_dish",
        target: axis,
        description: "Add dish that peaks on " + axis
      }
    
    CONTINUE TO STAGE 2

  ELSE IF balance_analysis.axis_distribution.over_indexed.length > 2:
    SET failure_type = "balance_overload"
    SET severity = "moderate"
    
    FOR EACH axis IN balance_analysis.axis_distribution.over_indexed:
      APPEND TO recommendations: {
        action: "reduce_or_replace_dish",
        target: axis,
        description: "Remove or modify dish peaking on " + axis
      }
    
    CONTINUE TO STAGE 2

  ELSE:
    CONTINUE TO STAGE 2

STAGE 2: PROGRESSION_FAILURE_CHECK
  IF menu.progression_logic.progression_type == "flat":
    SET failure_type = "progression_missing"
    SET severity = "moderate"
    SET recommendations = [{
      action: "reorder_menu",
      description: "Sequence dishes from light to rich with reset"
    }]
    CONTINUE TO STAGE 3

  ELSE IF menu.progression_logic.reset_positions.length == 0:
    SET failure_type = "reset_missing"
    SET severity = "high"
    SET recommendations = [{
      action: "add_reset_dish",
      description: "Insert acid-forward, light dish at position 3 or 4"
    }]
    CONTINUE TO STAGE 3

  ELSE:
    CONTINUE TO STAGE 3

STAGE 3: REDUNDANCY_FAILURE_CHECK
  IF balance_analysis.redundancy_flags.length > 0:
    SET failure_type = "redundancy_detected"
    SET severity = "moderate"
    
    FOR EACH flag IN balance_analysis.redundancy_flags:
      IF flag.overlap_percentage > 80:
        APPEND TO recommendations: {
          action: "remove_or_differentiate",
          target: [flag.dish_a, flag.dish_b],
          description: "Dishes overlap " + flag.overlap_percentage + "% - remove one or differentiate"
        }
    
    CONTINUE TO STAGE 4

  ELSE:
    CONTINUE TO STAGE 4

STAGE 4: EXECUTION_FAILURE_CHECK
  IF execution_analysis.bottlenecks.length > 0:
    SET failure_type = "station_bottleneck"
    SET severity = "high"
    
    FOR EACH station IN execution_analysis.bottlenecks:
      APPEND TO recommendations: {
        action: "redistribute_or_remove",
        target: station,
        description: "Station " + station + " overloaded - move dishes or simplify"
      }
    
    CONTINUE TO STAGE 5

  ELSE IF execution_analysis.high_risk_dishes.length > 2:
    SET failure_type = "excess_risk"
    SET severity = "moderate"
    SET recommendations = [{
      action: "simplify_menu",
      description: "Reduce high-risk dishes to maximum 2"
    }]
    CONTINUE TO STAGE 5

  ELSE IF execution_analysis.prep_overlap_score < 30:
    SET failure_type = "inefficient_prep"
    SET severity = "low"
    SET recommendations = [{
      action: "increase_shared_components",
      description: "Design dishes with more shared mise en place"
    }]
    CONTINUE TO STAGE 5

  ELSE:
    CONTINUE TO STAGE 5

STAGE 5: COHESION_FAILURE_CHECK
  IF menu.cuisine_anchors.length > 2:
    EVALUATE cuisine_justification
    IF cuisine_justification == NULL OR cuisine_justification == "undefined":
      SET failure_type = "incoherent_fusion"
      SET severity = "high"
      SET recommendations = [{
        action: "reduce_cuisine_anchors",
        description: "Limit to primary anchor + one justified secondary"
      }]
      GOTO OUTPUT

  ELSE IF menu.items CONTAINS dish WHERE dish.prep_overlap_tags.length == 0:
    IF COUNT(such dishes) > menu.items.length / 2:
      SET failure_type = "orphan_dishes"
      SET severity = "low"
      SET recommendations = [{
        action: "integrate_orphans",
        description: "Redesign orphan dishes to share prep with others"
      }]
      GOTO OUTPUT

  ELSE:
    GOTO OUTPUT

OUTPUT:
  SET menu_valid = (failure_type == NULL)
  
  IF scorecard IS NOT NULL:
    IF scorecard.composite_score < 75:
      SET investor_ready = FALSE
    ELSE:
      SET investor_ready = TRUE
  
  RETURN {
    menu_valid: menu_valid,
    failures: collected_failures,
    recommendations: collected_recommendations,
    investor_ready: investor_ready
  }
```

## ALLOWED ACTIONS

| Action | Description |
|--------|-------------|
| add_dish | Insert new dish targeting specific axis or role |
| remove_dish | Remove dish from menu |
| replace_dish | Swap dish for alternative |
| reorder_menu | Change dish sequence |
| redistribute_station | Move dish execution to different station |
| simplify_dish | Reduce technique complexity |
| integrate_prep | Add shared components |

## FORBIDDEN ACTIONS (GLOBAL)

- Adding dishes without balance justification
- Removing reset dish without replacement
- Exceeding 2 high-risk dishes
- Fusion without primary anchor declaration

## OUTPUT STRUCTURE

```json
{
  "menu_valid": "boolean",
  "failures": "array of failure objects",
  "recommendations": "array of recommendation objects",
  "investor_ready": "boolean"
}
```

---

# TREE 4: DELIVERY / GHOST KITCHEN FAILURE MODES

---

## TREE NAME
`delivery_ghost_kitchen_failure_tree`

## INPUT SIGNALS

| Signal | Schema Reference | Type | Required |
|--------|------------------|------|----------|
| menu | Menu | object | YES |
| service_mode | enum | "ghost_kitchen" OR "delivery" OR "pop_up" | YES |
| hold_time_minutes | integer | minutes food will be held | YES |
| packaging_type | enum | "box", "container", "bag" | NO |

## EVALUATION ORDER

```
1. MENU_SIZE_CHECK
2. HOLD_INTEGRITY_CHECK
3. TEXTURE_SURVIVAL_CHECK
4. SAUCE_SEPARATION_CHECK
5. TEMPERATURE_TRANSITION_CHECK
6. HERO_ITEM_CHECK
```

## BRANCH LOGIC

```
ENTRY:
  REQUIRE service_mode IN ["ghost_kitchen", "delivery", "pop_up"]
  REQUIRE hold_time_minutes >= 0
  
  SET max_menu_items = 5 IF service_mode == "ghost_kitchen" ELSE 7
  SET max_hold_time = 30 IF service_mode == "delivery" ELSE 15

STAGE 1: MENU_SIZE_CHECK
  IF menu.items.length > max_menu_items:
    SET failure_type = "menu_too_large"
    SET severity = "hard"
    SET action = {
      type: "reduce_menu",
      target: menu.items.length - max_menu_items,
      description: "Remove " + (menu.items.length - max_menu_items) + " items to meet cap"
    }
    SET forbidden_actions = ["add_more_items", "ignore_cap"]
    APPEND TO failures
    CONTINUE TO STAGE 2
  ELSE:
    CONTINUE TO STAGE 2

STAGE 2: HOLD_INTEGRITY_CHECK
  FOR EACH item IN menu.items:
    EVALUATE item.dish.recipe.finish_specification
    EVALUATE item.dish.recipe.technique_declaration
    
    IF item.dish.recipe.technique_declaration.primary_technique == "fry":
      IF hold_time_minutes > 10:
        SET failure_type = "hold_failure"
        SET failure_item = item.item_id
        SET root_cause = "fried_items_degrade_after_10_min"
        SET action = {
          type: "remove_or_modify",
          target: item.item_id,
          description: "Fried items not hold-stable - remove or provide reheating instructions"
        }
        APPEND TO failures
        
    IF item.dish.recipe.finish_specification.finish_type == "crisp":
      SET failure_type = "crisp_degradation_risk"
      SET failure_item = item.item_id
      SET action = {
        type: "separate_packaging",
        target: item.item_id,
        description: "Package crisp elements separately"
      }
      APPEND TO warnings
      
  CONTINUE TO STAGE 3

STAGE 3: TEXTURE_SURVIVAL_CHECK
  FOR EACH item IN menu.items:
    SET textures = EXTRACT_TEXTURES(item)
    
    IF "crisp" IN textures AND "liquid" IN textures:
      IF packaging_type != "separated":
        SET failure_type = "texture_conflict"
        SET failure_item = item.item_id
        SET action = {
          type: "redesign_or_separate",
          target: item.item_id,
          description: "Crisp + liquid must be packaged separately"
        }
        APPEND TO failures
        
    IF textures.length == 1:
      SET warning_type = "texture_monotony"
      SET warning_item = item.item_id
      SET action = {
        type: "add_contrast",
        target: item.item_id,
        description: "Single-texture dish loses appeal in transit"
      }
      APPEND TO warnings
      
  CONTINUE TO STAGE 4

STAGE 4: SAUCE_SEPARATION_CHECK
  FOR EACH item IN menu.items:
    IF item HAS sauce_component:
      EVALUATE sauce_viscosity
      
      IF sauce_viscosity == "thin":
        SET failure_type = "sauce_separation_risk"
        SET failure_item = item.item_id
        SET action = {
          type: "package_sauce_separately",
          target: item.item_id,
          description: "Thin sauce must be on the side"
        }
        SET required_packaging = "sauce_on_side"
        APPEND TO requirements
        
      IF sauce_viscosity == "emulsion":
        SET failure_type = "emulsion_break_risk"
        SET failure_item = item.item_id
        SET action = {
          type: "stabilize_or_separate",
          target: item.item_id,
          description: "Emulsion may break in transit - stabilize or separate"
        }
        APPEND TO warnings
        
  CONTINUE TO STAGE 5

STAGE 5: TEMPERATURE_TRANSITION_CHECK
  FOR EACH item IN menu.items:
    SET ideal_temp = GET_IDEAL_TEMP(item)
    
    IF ideal_temp == "hot" AND hold_time_minutes > 20:
      SET failure_type = "temperature_drop"
      SET failure_item = item.item_id
      SET action = {
        type: "modify_for_room_temp",
        target: item.item_id,
        description: "Dish must taste good at room temp or include reheating instructions"
      }
      APPEND TO requirements
      
    IF ideal_temp == "cold" AND packaging_type != "insulated":
      SET failure_type = "cold_chain_break"
      SET failure_item = item.item_id
      SET action = {
        type: "require_insulation",
        target: item.item_id,
        description: "Cold item requires insulated packaging"
      }
      APPEND TO requirements
      
  CONTINUE TO STAGE 6

STAGE 6: HERO_ITEM_CHECK
  SET hero_candidates = FILTER menu.items WHERE role == "anchor" OR role == "signature"
  
  IF hero_candidates.length == 0:
    SET failure_type = "no_hero"
    SET severity = "high"
    SET action = {
      type: "designate_hero",
      description: "Every ghost kitchen menu needs one hero item"
    }
    APPEND TO failures
    GOTO OUTPUT
    
  FOR EACH candidate IN hero_candidates:
    EVALUATE hold_stability = PASSES_STAGES_2_THROUGH_5(candidate)
    EVALUATE photo_appeal
    EVALUATE scale_difficulty
    
    IF hold_stability == FALSE:
      SET failure_type = "hero_not_hold_stable"
      SET failure_item = candidate.item_id
      SET action = {
        type: "redesign_hero",
        target: candidate.item_id,
        description: "Hero item must survive 20-30 min hold"
      }
      APPEND TO failures
      
    IF scale_difficulty == "high":
      SET warning_type = "hero_scaling_risk"
      SET action = {
        type: "simplify_hero",
        target: candidate.item_id,
        description: "Hero must scale easily for volume"
      }
      APPEND TO warnings

OUTPUT:
  SET delivery_ready = (failures.length == 0)
  
  RETURN {
    delivery_ready: delivery_ready,
    failures: failures,
    warnings: warnings,
    requirements: requirements,
    packaging_instructions: generated_packaging_instructions
  }
```

## ALLOWED ACTIONS

| Action | Description |
|--------|-------------|
| reduce_menu | Remove items to meet cap |
| remove_item | Remove specific item |
| separate_packaging | Package components separately |
| package_sauce_separately | Sauce on side |
| modify_for_room_temp | Redesign for temperature tolerance |
| require_insulation | Mandate insulated packaging |
| designate_hero | Assign hero item |
| redesign_hero | Modify hero for hold stability |
| simplify_hero | Reduce hero complexity |

## FORBIDDEN ACTIONS (GLOBAL)

- Exceeding menu cap without justification
- Packaging crisp + liquid together
- Hero item with hold time < 20 min survival
- Thin sauce packaged on food
- Ice cream without insulation

## OUTPUT STRUCTURE

```json
{
  "delivery_ready": "boolean",
  "failures": "array of failure objects",
  "warnings": "array of warning objects",
  "requirements": "array of requirement objects",
  "packaging_instructions": "array of instruction objects"
}
```

---

**END OF DECISION TREES**

All 4 trees complete:
- Tree 1: Fix My Dish — Savory
- Tree 2: Fix My Dish — Pastry
- Tree 3: Menu Failure Diagnosis
- Tree 4: Delivery / Ghost Kitchen Failure Modes
