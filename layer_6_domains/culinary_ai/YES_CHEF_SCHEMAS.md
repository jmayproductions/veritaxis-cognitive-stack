# YES_CHEF CANONICAL DATA SCHEMAS

**Version:** 1.0  
**Document Type:** Canonical Schema Definitions  
**Source:** yeschef.md, YES_CHEF_SYSTEM_MAP.md, YES_CHEF_MODULE_SPECS.md  
**Purpose:** Machine-readable, enforceable data structures

---

# SECTION 1: TASTE & PALATE DATA

---

## Schema: TasteAxis

```json
{
  "name": "TasteAxis",
  "description": "Enumeration of all measurable taste dimensions in the system",
  "type": "enum",
  "values": [
    "acid",
    "sweet",
    "salt",
    "heat",
    "umami",
    "fat",
    "bitter",
    "aromatic_intensity",
    "funk",
    "texture_contrast"
  ],
  "constraints": {
    "total_count": 10,
    "extensible": false
  }
}
```

---

## Schema: TasteAxisValue

```json
{
  "name": "TasteAxisValue",
  "description": "A single axis measurement with preference and tolerance bounds",
  "fields": {
    "axis": {
      "type": "TasteAxis",
      "required": true,
      "description": "Which taste axis this value represents"
    },
    "preference_score": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 10,
      "description": "User's preferred intensity for this axis"
    },
    "tolerance_min": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 10,
      "description": "Lowest acceptable intensity",
      "constraint": "must be <= preference_score"
    },
    "tolerance_max": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 10,
      "description": "Highest acceptable intensity",
      "constraint": "must be >= preference_score"
    }
  },
  "required_fields": ["axis", "preference_score", "tolerance_min", "tolerance_max"]
}
```

---

## Schema: ToleranceBand

```json
{
  "name": "ToleranceBand",
  "description": "The acceptable range around a preference score",
  "fields": {
    "axis": {
      "type": "TasteAxis",
      "required": true
    },
    "min": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 10
    },
    "max": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 10,
      "constraint": "must be >= min"
    },
    "width": {
      "type": "integer",
      "inferred": true,
      "description": "Calculated as max - min"
    }
  },
  "required_fields": ["axis", "min", "max"]
}
```

---

## Schema: TasteVector

```json
{
  "name": "TasteVector",
  "description": "Complete taste profile across all 10 axes",
  "fields": {
    "axes": {
      "type": "array",
      "items": "TasteAxisValue",
      "required": true,
      "min_items": 10,
      "max_items": 10,
      "description": "One entry per TasteAxis enum value"
    },
    "profile_completeness": {
      "type": "float",
      "required": true,
      "min": 0.0,
      "max": 1.0,
      "inferred": true,
      "description": "Ratio of calibrated axes to total axes"
    },
    "calibration_timestamp": {
      "type": "datetime",
      "required": true,
      "description": "When this vector was last calibrated"
    }
  },
  "required_fields": ["axes", "profile_completeness", "calibration_timestamp"],
  "constraints": {
    "all_axes_required": "Each TasteAxis enum value must appear exactly once"
  }
}
```

---

## Schema: CalibrationQuestion

```json
{
  "name": "CalibrationQuestion",
  "description": "A single forced-choice question for palate calibration",
  "fields": {
    "question_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "prompt": {
      "type": "string",
      "required": true,
      "description": "The question text shown to user"
    },
    "question_type": {
      "type": "enum",
      "values": ["forced_choice", "rating_scale"],
      "required": true
    },
    "options": {
      "type": "array",
      "items": "string",
      "required": true,
      "min_items": 2,
      "max_items": 5,
      "description": "Answer options for forced_choice type"
    },
    "target_axis": {
      "type": "TasteAxis",
      "required": true,
      "description": "Which axis this question calibrates"
    },
    "scoring_map": {
      "type": "object",
      "required": true,
      "description": "Maps each option to a score contribution"
    }
  },
  "required_fields": ["question_id", "prompt", "question_type", "options", "target_axis", "scoring_map"]
}
```

---

## Schema: CalibrationResponse

```json
{
  "name": "CalibrationResponse",
  "description": "User's answer to a calibration question",
  "fields": {
    "question_id": {
      "type": "string",
      "required": true,
      "references": "CalibrationQuestion.question_id"
    },
    "selected_option": {
      "type": "string",
      "required": true,
      "description": "The option the user selected"
    },
    "response_timestamp": {
      "type": "datetime",
      "required": true
    }
  },
  "required_fields": ["question_id", "selected_option", "response_timestamp"]
}
```

---

## Schema: PalateProfile

```json
{
  "name": "PalateProfile",
  "description": "Complete user taste profile with history and interpretation context",
  "fields": {
    "user_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "taste_vector": {
      "type": "TasteVector",
      "required": true
    },
    "tolerance_bands": {
      "type": "array",
      "items": "ToleranceBand",
      "required": true,
      "min_items": 10,
      "max_items": 10
    },
    "calibration_history": {
      "type": "array",
      "items": "PreferenceEvent",
      "required": false,
      "description": "Historical preference changes"
    },
    "created_at": {
      "type": "datetime",
      "required": true
    },
    "last_calibration": {
      "type": "datetime",
      "required": true
    },
    "stale_threshold_days": {
      "type": "integer",
      "required": false,
      "default": 90,
      "description": "Days after which profile is considered stale"
    }
  },
  "required_fields": ["user_id", "taste_vector", "tolerance_bands", "created_at", "last_calibration"]
}
```

---

## Schema: PreferenceEvent

```json
{
  "name": "PreferenceEvent",
  "description": "A logged change to user taste preferences",
  "fields": {
    "event_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "user_id": {
      "type": "string",
      "required": true,
      "references": "PalateProfile.user_id"
    },
    "event_type": {
      "type": "enum",
      "values": ["calibration", "manual_adjustment", "inferred_refinement"],
      "required": true
    },
    "axis_changes": {
      "type": "array",
      "items": {
        "axis": "TasteAxis",
        "old_value": "integer",
        "new_value": "integer"
      },
      "required": true
    },
    "timestamp": {
      "type": "datetime",
      "required": true,
      "immutable": true
    }
  },
  "required_fields": ["event_id", "user_id", "event_type", "axis_changes", "timestamp"],
  "constraints": {
    "append_only": true,
    "no_deletion": true
  }
}
```

---

## Schema: CuisineTasteInterpretation

```json
{
  "name": "CuisineTasteInterpretation",
  "description": "How a taste axis is interpreted within a specific cuisine context",
  "fields": {
    "cuisine_anchor": {
      "type": "CuisineAnchor",
      "required": true
    },
    "axis": {
      "type": "TasteAxis",
      "required": true
    },
    "required": {
      "type": "boolean",
      "required": true,
      "description": "Whether this axis must be present in this cuisine"
    },
    "removal_allowed": {
      "type": "boolean",
      "required": true,
      "constraint": "If required=true, removal_allowed must be false"
    },
    "expression_options": {
      "type": "array",
      "items": "string",
      "required": true,
      "description": "Culturally authentic ingredients/methods for this axis"
    },
    "softening_methods": {
      "type": "array",
      "items": "string",
      "required": false,
      "description": "Ways to reduce intensity without removal"
    },
    "intensity_default": {
      "type": "integer",
      "required": false,
      "min": 0,
      "max": 10,
      "description": "Typical intensity for this axis in this cuisine"
    }
  },
  "required_fields": ["cuisine_anchor", "axis", "required", "removal_allowed", "expression_options"]
}
```

---

# SECTION 2: CULINARY CANON & ENFORCEMENT

---

## Schema: CuisineAnchor

```json
{
  "name": "CuisineAnchor",
  "description": "Enumeration of supported cuisine traditions",
  "type": "enum",
  "values": [
    "french",
    "italian",
    "chinese",
    "mexican",
    "thai",
    "turkish",
    "greek"
  ],
  "constraints": {
    "extensible": false,
    "requires_canon_definition": true
  }
}
```

---

## Schema: BalanceMethod

```json
{
  "name": "BalanceMethod",
  "description": "How taste balance is achieved in a dish or cuisine",
  "type": "enum",
  "values": [
    "sequential",
    "simultaneous",
    "distributed",
    "dynamic"
  ],
  "definitions": {
    "sequential": "Balance achieved in order (French, Italian, Greek)",
    "simultaneous": "All tastes present at once (Thai, Mexican)",
    "distributed": "Balance across multiple dishes (Turkish meze)",
    "dynamic": "Balance through motion and timing (Chinese)"
  }
}
```

---

## Schema: FixHierarchyLayer

```json
{
  "name": "FixHierarchyLayer",
  "description": "Ordered layers for dish failure diagnosis and correction",
  "type": "enum",
  "values": [
    "technique",
    "balance",
    "texture",
    "aroma",
    "seasoning"
  ],
  "order": [1, 2, 3, 4, 5],
  "constraints": {
    "higher_precedes_lower": true,
    "description": "Higher layers must be checked/fixed before lower layers"
  }
}
```

---

## Schema: FixHierarchy

```json
{
  "name": "FixHierarchy",
  "description": "The ordered sequence of fix categories",
  "fields": {
    "layers": {
      "type": "array",
      "items": "FixHierarchyLayer",
      "required": true,
      "ordered": true,
      "default": ["technique", "balance", "texture", "aroma", "seasoning"]
    }
  },
  "required_fields": ["layers"],
  "constraints": {
    "immutable_order": true
  }
}
```

---

## Schema: CuisineTenet

```json
{
  "name": "CuisineTenet",
  "description": "A foundational rule for a specific cuisine tradition",
  "fields": {
    "tenet_id": {
      "type": "string",
      "required": true,
      "format": "snake_case"
    },
    "cuisine_anchor": {
      "type": "CuisineAnchor",
      "required": true
    },
    "description": {
      "type": "string",
      "required": true,
      "description": "Human-readable statement of the rule"
    },
    "enforcement_level": {
      "type": "enum",
      "values": ["hard", "moderate", "soft"],
      "required": true
    },
    "machine_checkable": {
      "type": "boolean",
      "required": true,
      "description": "Whether this tenet can be validated programmatically"
    },
    "violation_response": {
      "type": "ConflictResolutionAction",
      "required": true
    }
  },
  "required_fields": ["tenet_id", "cuisine_anchor", "description", "enforcement_level", "machine_checkable", "violation_response"]
}
```

---

## Schema: ConflictSeverity

```json
{
  "name": "ConflictSeverity",
  "description": "Classification of how severely a preference violates canon",
  "type": "enum",
  "values": ["soft", "moderate", "hard"],
  "definitions": {
    "soft": "Preference bends but does not break canon",
    "moderate": "Preference risks dish quality or authenticity",
    "hard": "Preference violates foundational law"
  }
}
```

---

## Schema: ConflictResolutionAction

```json
{
  "name": "ConflictResolutionAction",
  "description": "Action to take when preference conflicts with canon",
  "type": "enum",
  "values": [
    "allow_with_guidance",
    "redirect_with_explanation",
    "reject_and_reframe"
  ],
  "definitions": {
    "allow_with_guidance": "Apply preference with corrective technique or balance adjustment",
    "redirect_with_explanation": "Offer canon-aligned alternative that satisfies intent",
    "reject_and_reframe": "Refuse change and explain why, then propose acceptable path"
  }
}
```

---

## Schema: CanonRule

```json
{
  "name": "CanonRule",
  "description": "An enforceable rule from the culinary canon",
  "fields": {
    "rule_id": {
      "type": "string",
      "required": true,
      "format": "snake_case"
    },
    "scope": {
      "type": "enum",
      "values": ["global", "cuisine_specific"],
      "required": true
    },
    "cuisine_anchor": {
      "type": "CuisineAnchor",
      "required": false,
      "description": "Required if scope is cuisine_specific"
    },
    "rule_type": {
      "type": "enum",
      "values": ["constraint", "requirement", "prohibition", "hierarchy"],
      "required": true
    },
    "condition": {
      "type": "string",
      "required": true,
      "description": "Machine-evaluable condition statement"
    },
    "enforcement_level": {
      "type": "ConflictSeverity",
      "required": true
    },
    "violation_action": {
      "type": "ConflictResolutionAction",
      "required": true
    }
  },
  "required_fields": ["rule_id", "scope", "rule_type", "condition", "enforcement_level", "violation_action"]
}
```

---

## Schema: ConflictResolution

```json
{
  "name": "ConflictResolution",
  "description": "The result of resolving a preference-canon conflict",
  "fields": {
    "conflict_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "user_preference": {
      "type": "TasteAxisValue",
      "required": true
    },
    "violated_tenet": {
      "type": "CuisineTenet",
      "required": true
    },
    "cuisine_anchor": {
      "type": "CuisineAnchor",
      "required": true
    },
    "severity": {
      "type": "ConflictSeverity",
      "required": true,
      "inferred": true
    },
    "resolution_action": {
      "type": "ConflictResolutionAction",
      "required": true,
      "inferred": true
    },
    "explanation": {
      "type": "string",
      "required": true,
      "description": "Teaching-style explanation of why preference cannot override"
    },
    "alternative_path": {
      "type": "object",
      "required": true,
      "description": "Acceptable modification that satisfies user intent within canon"
    }
  },
  "required_fields": ["conflict_id", "user_preference", "violated_tenet", "cuisine_anchor", "severity", "resolution_action", "explanation", "alternative_path"]
}
```

---

# SECTION 3: RECIPE & DISH STRUCTURES

---

## Schema: DishType

```json
{
  "name": "DishType",
  "description": "Classification of dish categories",
  "type": "enum",
  "values": [
    "protein",
    "vegetable",
    "sauce",
    "soup",
    "grain",
    "dessert",
    "appetizer",
    "salad"
  ]
}
```

---

## Schema: Technique

```json
{
  "name": "Technique",
  "description": "A cooking method or technique",
  "type": "enum",
  "values": [
    "saute",
    "braise",
    "roast",
    "grill",
    "poach",
    "confit",
    "fry",
    "steam",
    "raw",
    "ferment",
    "smoke",
    "cure"
  ],
  "constraints": {
    "extensible": true,
    "requires_canon_mapping": true
  }
}
```

---

## Schema: TechniqueDeclaration

```json
{
  "name": "TechniqueDeclaration",
  "description": "The declared primary and secondary techniques for a dish",
  "fields": {
    "primary_technique": {
      "type": "Technique",
      "required": true,
      "description": "The main cooking method"
    },
    "secondary_techniques": {
      "type": "array",
      "items": "Technique",
      "required": false,
      "description": "Supporting techniques"
    },
    "technique_sequence": {
      "type": "array",
      "items": "Technique",
      "required": false,
      "ordered": true,
      "description": "Order in which techniques are applied"
    }
  },
  "required_fields": ["primary_technique"]
}
```

---

## Schema: IngredientRole

```json
{
  "name": "IngredientRole",
  "description": "The functional role an ingredient plays in a dish",
  "type": "enum",
  "values": [
    "primary_protein",
    "primary_vegetable",
    "aromatic_base",
    "acid_source",
    "fat_carrier",
    "sweetness_source",
    "heat_source",
    "umami_source",
    "texture_element",
    "garnish",
    "binding_element",
    "liquid_base"
  ]
}
```

---

## Schema: Ingredient

```json
{
  "name": "Ingredient",
  "description": "An ingredient with its taste axis contributions and metadata",
  "fields": {
    "ingredient_id": {
      "type": "string",
      "required": true,
      "format": "snake_case"
    },
    "name": {
      "type": "string",
      "required": true
    },
    "axis_contributions": {
      "type": "object",
      "required": true,
      "description": "Map of TasteAxis to intensity (0-10)",
      "schema": {
        "acid": "integer (0-10)",
        "sweet": "integer (0-10)",
        "salt": "integer (0-10)",
        "heat": "integer (0-10)",
        "umami": "integer (0-10)",
        "fat": "integer (0-10)",
        "bitter": "integer (0-10)",
        "aromatic_intensity": "integer (0-10)",
        "funk": "integer (0-10)",
        "texture_contrast": "integer (0-10)"
      }
    },
    "cuisine_affiliations": {
      "type": "array",
      "items": "CuisineAnchor",
      "required": false
    },
    "technique_requirements": {
      "type": "array",
      "items": "string",
      "required": false,
      "description": "Required prep techniques (e.g., 'must_toast', 'requires_blooming')"
    },
    "role_affinities": {
      "type": "array",
      "items": "IngredientRole",
      "required": false,
      "description": "Typical roles this ingredient fills"
    }
  },
  "required_fields": ["ingredient_id", "name", "axis_contributions"]
}
```

---

## Schema: DishIngredient

```json
{
  "name": "DishIngredient",
  "description": "An ingredient as used in a specific dish",
  "fields": {
    "ingredient": {
      "type": "Ingredient",
      "required": true
    },
    "role": {
      "type": "IngredientRole",
      "required": true
    },
    "quantity_descriptor": {
      "type": "string",
      "required": false,
      "description": "Relative quantity (e.g., 'primary', 'supporting', 'micro')"
    },
    "preparation": {
      "type": "string",
      "required": false,
      "description": "How ingredient is prepared before use"
    }
  },
  "required_fields": ["ingredient", "role"]
}
```

---

## Schema: AdjustmentRule

```json
{
  "name": "AdjustmentRule",
  "description": "A rule for adjusting a dish when off-target",
  "fields": {
    "trigger_condition": {
      "type": "string",
      "required": true,
      "description": "When this adjustment applies (e.g., 'too_heavy', 'flat')"
    },
    "action": {
      "type": "string",
      "required": true,
      "description": "What to do (e.g., 'add_acid', 'reduce_fat')"
    },
    "ingredient_options": {
      "type": "array",
      "items": "string",
      "required": false,
      "description": "Specific ingredients that can fulfill this action"
    },
    "dosage": {
      "type": "string",
      "required": false,
      "description": "How much to apply (e.g., 'micro', 'moderate', 'generous')"
    },
    "priority": {
      "type": "integer",
      "required": true,
      "min": 1,
      "max": 5,
      "description": "Order in which to try this adjustment"
    }
  },
  "required_fields": ["trigger_condition", "action", "priority"]
}
```

---

## Schema: FailureMode

```json
{
  "name": "FailureMode",
  "description": "A defined way a dish can fail and its correction",
  "fields": {
    "failure_id": {
      "type": "string",
      "required": true,
      "format": "snake_case"
    },
    "layer": {
      "type": "FixHierarchyLayer",
      "required": true
    },
    "symptom": {
      "type": "string",
      "required": true,
      "description": "What the failure looks/tastes like"
    },
    "root_cause": {
      "type": "string",
      "required": true,
      "description": "Why this failure occurs"
    },
    "correction": {
      "type": "AdjustmentRule",
      "required": true
    }
  },
  "required_fields": ["failure_id", "layer", "symptom", "root_cause", "correction"]
}
```

---

## Schema: FinishSpecification

```json
{
  "name": "FinishSpecification",
  "description": "How a dish should be completed before service",
  "fields": {
    "finish_type": {
      "type": "enum",
      "values": ["sauce", "garnish", "acid_hit", "fat_drizzle", "herb_finish", "textural_top", "temperature_contrast", "none"],
      "required": true
    },
    "finish_elements": {
      "type": "array",
      "items": "string",
      "required": false
    },
    "timing": {
      "type": "enum",
      "values": ["immediate", "rest_first", "tableside"],
      "required": false
    }
  },
  "required_fields": ["finish_type"]
}
```

---

## Schema: RecipeSystem

```json
{
  "name": "RecipeSystem",
  "description": "A complete recipe as a system, not just steps",
  "fields": {
    "recipe_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "name": {
      "type": "string",
      "required": true
    },
    "cuisine_anchor": {
      "type": "CuisineAnchor",
      "required": true
    },
    "dish_type": {
      "type": "DishType",
      "required": true
    },
    "technique_declaration": {
      "type": "TechniqueDeclaration",
      "required": true
    },
    "balance_method": {
      "type": "BalanceMethod",
      "required": true
    },
    "target_taste_vector": {
      "type": "TasteVector",
      "required": true,
      "description": "The intended taste profile of the finished dish"
    },
    "ingredients": {
      "type": "array",
      "items": "DishIngredient",
      "required": true,
      "min_items": 1
    },
    "finish_specification": {
      "type": "FinishSpecification",
      "required": true
    },
    "adjustment_knobs": {
      "type": "array",
      "items": "AdjustmentRule",
      "required": true,
      "min_items": 1,
      "description": "Ways to correct if off-target"
    },
    "failure_modes": {
      "type": "array",
      "items": "FailureMode",
      "required": true,
      "min_items": 1
    },
    "canon_validated": {
      "type": "boolean",
      "required": true,
      "inferred": true,
      "description": "Whether recipe passes all canon rules for its cuisine"
    }
  },
  "required_fields": ["recipe_id", "name", "cuisine_anchor", "dish_type", "technique_declaration", "balance_method", "target_taste_vector", "ingredients", "finish_specification", "adjustment_knobs", "failure_modes", "canon_validated"],
  "constraints": {
    "technique_required": "No recipe without technique_declaration",
    "cuisine_required": "No recipe without cuisine_anchor",
    "balance_required": "No recipe without balance_method",
    "adjustment_required": "Must include at least one adjustment_knob"
  }
}
```

---

## Schema: Dish

```json
{
  "name": "Dish",
  "description": "A dish instance derived from a recipe, contextualized for service",
  "fields": {
    "dish_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "recipe": {
      "type": "RecipeSystem",
      "required": true,
      "references": "RecipeSystem.recipe_id"
    },
    "menu_role": {
      "type": "MenuRole",
      "required": false,
      "description": "Role when placed on a menu"
    },
    "prep_overlap_tags": {
      "type": "array",
      "items": "string",
      "required": false,
      "description": "Shared prep components with other dishes"
    },
    "station_assignment": {
      "type": "string",
      "required": false,
      "description": "Which kitchen station executes this dish"
    },
    "execution_time_minutes": {
      "type": "integer",
      "required": false,
      "description": "Time to execute during service"
    }
  },
  "required_fields": ["dish_id", "recipe"]
}
```

---

# SECTION 4: FIX-MY-DISH DIAGNOSTICS

---

## Schema: Symptom

```json
{
  "name": "Symptom",
  "description": "A user-reported characteristic of a failing dish",
  "type": "enum",
  "values": [
    "flat",
    "too_heavy",
    "too_sharp",
    "muddy",
    "dry",
    "boring",
    "harsh",
    "one_note",
    "mushy",
    "undercooked",
    "overcooked",
    "unbalanced"
  ]
}
```

---

## Schema: SymptomSet

```json
{
  "name": "SymptomSet",
  "description": "Collection of symptoms reported for a dish",
  "fields": {
    "symptoms": {
      "type": "array",
      "items": "Symptom",
      "required": true,
      "min_items": 1,
      "max_items": 3,
      "description": "User can report up to 3 symptoms"
    }
  },
  "required_fields": ["symptoms"]
}
```

---

## Schema: TechniqueFailure

```json
{
  "name": "TechniqueFailure",
  "description": "Failures at the technique layer",
  "type": "enum",
  "values": [
    "undercooked",
    "overcooked",
    "wrong_method"
  ],
  "layer": "technique"
}
```

---

## Schema: BalanceFailure

```json
{
  "name": "BalanceFailure",
  "description": "Failures at the balance layer",
  "type": "enum",
  "values": [
    "too_flat",
    "too_heavy",
    "too_sharp",
    "unbalanced"
  ],
  "layer": "balance"
}
```

---

## Schema: TextureFailure

```json
{
  "name": "TextureFailure",
  "description": "Failures at the texture layer",
  "type": "enum",
  "values": [
    "one_note",
    "mushy",
    "dry_mouthfeel"
  ],
  "layer": "texture"
}
```

---

## Schema: AromaFailure

```json
{
  "name": "AromaFailure",
  "description": "Failures at the aroma layer",
  "type": "enum",
  "values": [
    "boring",
    "harsh"
  ],
  "layer": "aroma"
}
```

---

## Schema: RootCause

```json
{
  "name": "RootCause",
  "description": "The underlying cause of a dish failure",
  "fields": {
    "cause_id": {
      "type": "string",
      "required": true,
      "format": "snake_case"
    },
    "layer": {
      "type": "FixHierarchyLayer",
      "required": true
    },
    "description": {
      "type": "string",
      "required": true
    },
    "common_triggers": {
      "type": "array",
      "items": "string",
      "required": false,
      "description": "What typically causes this"
    }
  },
  "required_fields": ["cause_id", "layer", "description"]
}
```

---

## Schema: Diagnosis

```json
{
  "name": "Diagnosis",
  "description": "The result of analyzing dish symptoms",
  "fields": {
    "diagnosis_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "symptom_set": {
      "type": "SymptomSet",
      "required": true
    },
    "failure_layer": {
      "type": "FixHierarchyLayer",
      "required": true,
      "inferred": true,
      "description": "The highest layer where failure was detected"
    },
    "failure_type": {
      "type": "string",
      "required": true,
      "inferred": true,
      "description": "Specific failure within the layer"
    },
    "root_cause": {
      "type": "RootCause",
      "required": true,
      "inferred": true
    },
    "investigation_complete": {
      "type": "boolean",
      "required": true,
      "description": "True if diagnosis is definitive"
    },
    "cuisine_anchor": {
      "type": "CuisineAnchor",
      "required": true,
      "description": "Context for cultural overrides"
    }
  },
  "required_fields": ["diagnosis_id", "symptom_set", "failure_layer", "failure_type", "root_cause", "investigation_complete", "cuisine_anchor"]
}
```

---

## Schema: FixAction

```json
{
  "name": "FixAction",
  "description": "A specific corrective action for a dish failure",
  "fields": {
    "action_id": {
      "type": "string",
      "required": true,
      "format": "snake_case"
    },
    "action_type": {
      "type": "enum",
      "values": ["add", "reduce", "replace", "adjust_technique", "extend_time", "change_temperature"],
      "required": true
    },
    "target": {
      "type": "string",
      "required": true,
      "description": "What to act on (ingredient, technique, etc.)"
    },
    "dosage": {
      "type": "enum",
      "values": ["micro", "small", "moderate", "generous"],
      "required": false
    },
    "specific_options": {
      "type": "array",
      "items": "string",
      "required": false,
      "description": "Specific ingredients or methods"
    },
    "priority": {
      "type": "enum",
      "values": ["primary", "secondary"],
      "required": true
    }
  },
  "required_fields": ["action_id", "action_type", "target", "priority"]
}
```

---

## Schema: ForbiddenAction

```json
{
  "name": "ForbiddenAction",
  "description": "An action that must NOT be taken for a given failure",
  "fields": {
    "action_description": {
      "type": "string",
      "required": true
    },
    "reason": {
      "type": "string",
      "required": true,
      "description": "Why this action is counterproductive"
    }
  },
  "required_fields": ["action_description", "reason"]
}
```

---

## Schema: ExplanationBlock

```json
{
  "name": "ExplanationBlock",
  "description": "Teaching-style explanation for a fix or constraint",
  "fields": {
    "context": {
      "type": "enum",
      "values": ["fix", "conflict", "recipe", "menu"],
      "required": true
    },
    "principle": {
      "type": "string",
      "required": true,
      "description": "The underlying culinary law"
    },
    "explanation": {
      "type": "string",
      "required": true,
      "description": "Teaching-style text explaining why"
    },
    "user_level": {
      "type": "enum",
      "values": ["home_cook", "enthusiast", "professional"],
      "required": false,
      "default": "enthusiast"
    }
  },
  "required_fields": ["context", "principle", "explanation"],
  "constraints": {
    "tone": "calm, direct, instructor-level",
    "forbidden_words": ["just", "simply", "it's subjective"],
    "no_shaming": true
  }
}
```

---

## Schema: FixMyDishResult

```json
{
  "name": "FixMyDishResult",
  "description": "Complete output of the Fix My Dish flow",
  "fields": {
    "result_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "diagnosis": {
      "type": "Diagnosis",
      "required": true
    },
    "primary_fix": {
      "type": "FixAction",
      "required": true
    },
    "secondary_fix": {
      "type": "FixAction",
      "required": false
    },
    "forbidden_actions": {
      "type": "array",
      "items": "ForbiddenAction",
      "required": true,
      "min_items": 1
    },
    "explanation": {
      "type": "ExplanationBlock",
      "required": true
    },
    "timestamp": {
      "type": "datetime",
      "required": true
    }
  },
  "required_fields": ["result_id", "diagnosis", "primary_fix", "forbidden_actions", "explanation", "timestamp"],
  "constraints": {
    "salt_not_first": "Salt is never the primary_fix for balance failures",
    "hierarchy_respected": "Fixes must follow FixHierarchy order"
  }
}
```

---

# SECTION 5: MENU & CONCEPT ENGINEERING

---

## Schema: MenuRole

```json
{
  "name": "MenuRole",
  "description": "The functional role a dish plays on a menu",
  "type": "enum",
  "values": [
    "anchor",
    "margin",
    "reset",
    "crowd_pleaser",
    "signature",
    "seasonal",
    "indulgent"
  ],
  "definitions": {
    "anchor": "The core dish that defines menu identity",
    "margin": "High-margin dish for profitability",
    "reset": "Light, acidic dish to cleanse palate between courses",
    "crowd_pleaser": "Broadly appealing, safe choice",
    "signature": "Unique, memorable, brand-defining",
    "seasonal": "Rotating based on ingredient availability",
    "indulgent": "Rich, heavy, treat-yourself dish"
  }
}
```

---

## Schema: MenuSection

```json
{
  "name": "MenuSection",
  "description": "A logical grouping of dishes on a menu",
  "type": "enum",
  "values": [
    "cold_openers",
    "warm_small_plates",
    "mains",
    "sides",
    "reset_dishes",
    "desserts",
    "beverages"
  ]
}
```

---

## Schema: MenuItem

```json
{
  "name": "MenuItem",
  "description": "A dish as it appears on a menu with context",
  "fields": {
    "item_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "dish": {
      "type": "Dish",
      "required": true,
      "references": "Dish.dish_id"
    },
    "section": {
      "type": "MenuSection",
      "required": true
    },
    "role": {
      "type": "MenuRole",
      "required": true
    },
    "position_in_section": {
      "type": "integer",
      "required": false,
      "description": "Order within the section"
    },
    "price_tier": {
      "type": "enum",
      "values": ["low", "mid", "high", "premium"],
      "required": false
    },
    "prep_overlap_tags": {
      "type": "array",
      "items": "string",
      "required": false,
      "description": "Shared components with other items"
    }
  },
  "required_fields": ["item_id", "dish", "section", "role"]
}
```

---

## Schema: ProgressionLogic

```json
{
  "name": "ProgressionLogic",
  "description": "The taste journey across a menu",
  "fields": {
    "progression_type": {
      "type": "enum",
      "values": ["light_to_rich", "rich_to_light", "wave", "flat"],
      "required": true,
      "default": "light_to_rich"
    },
    "reset_positions": {
      "type": "array",
      "items": "integer",
      "required": false,
      "description": "Positions where reset dishes appear"
    },
    "climax_position": {
      "type": "integer",
      "required": false,
      "description": "Position of richest/most intense dish"
    }
  },
  "required_fields": ["progression_type"]
}
```

---

## Schema: AxisDistribution

```json
{
  "name": "AxisDistribution",
  "description": "Coverage of taste axes across the menu",
  "fields": {
    "axis_scores": {
      "type": "object",
      "required": true,
      "description": "Map of TasteAxis to coverage score (0-100)",
      "schema": {
        "acid": "integer (0-100)",
        "sweet": "integer (0-100)",
        "salt": "integer (0-100)",
        "heat": "integer (0-100)",
        "umami": "integer (0-100)",
        "fat": "integer (0-100)",
        "bitter": "integer (0-100)",
        "aromatic_intensity": "integer (0-100)",
        "funk": "integer (0-100)",
        "texture_contrast": "integer (0-100)"
      }
    },
    "over_indexed": {
      "type": "array",
      "items": "TasteAxis",
      "required": false,
      "inferred": true,
      "description": "Axes with >80% coverage"
    },
    "under_indexed": {
      "type": "array",
      "items": "TasteAxis",
      "required": false,
      "inferred": true,
      "description": "Axes with <20% coverage"
    }
  },
  "required_fields": ["axis_scores"]
}
```

---

## Schema: RedundancyFlag

```json
{
  "name": "RedundancyFlag",
  "description": "Identifies dishes that overlap excessively",
  "fields": {
    "dish_a": {
      "type": "string",
      "required": true,
      "references": "MenuItem.item_id"
    },
    "dish_b": {
      "type": "string",
      "required": true,
      "references": "MenuItem.item_id"
    },
    "overlap_percentage": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100
    },
    "overlapping_axes": {
      "type": "array",
      "items": "TasteAxis",
      "required": true
    }
  },
  "required_fields": ["dish_a", "dish_b", "overlap_percentage", "overlapping_axes"],
  "constraints": {
    "threshold": "overlap_percentage > 80 triggers flag"
  }
}
```

---

## Schema: PrepOverlap

```json
{
  "name": "PrepOverlap",
  "description": "Shared preparation components across menu items",
  "fields": {
    "component_name": {
      "type": "string",
      "required": true
    },
    "used_by": {
      "type": "array",
      "items": "string",
      "required": true,
      "min_items": 2,
      "description": "Item IDs that use this component"
    },
    "prep_time_minutes": {
      "type": "integer",
      "required": false
    },
    "shelf_life_hours": {
      "type": "integer",
      "required": false
    }
  },
  "required_fields": ["component_name", "used_by"]
}
```

---

## Schema: StationLoad

```json
{
  "name": "StationLoad",
  "description": "Workload distribution across kitchen stations",
  "fields": {
    "station": {
      "type": "enum",
      "values": ["grill", "saute", "fry", "garde_manger", "pastry", "expo"],
      "required": true
    },
    "load_percentage": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 150,
      "description": "Percentage of station capacity used"
    },
    "assigned_items": {
      "type": "array",
      "items": "string",
      "required": true,
      "description": "Item IDs assigned to this station"
    },
    "is_bottleneck": {
      "type": "boolean",
      "required": true,
      "inferred": true,
      "description": "True if load_percentage > 80"
    }
  },
  "required_fields": ["station", "load_percentage", "assigned_items", "is_bottleneck"]
}
```

---

## Schema: ExecutionRisk

```json
{
  "name": "ExecutionRisk",
  "description": "Risk assessment for a dish during service",
  "fields": {
    "item_id": {
      "type": "string",
      "required": true,
      "references": "MenuItem.item_id"
    },
    "risk_level": {
      "type": "enum",
      "values": ["low", "medium", "high"],
      "required": true,
      "inferred": true
    },
    "risk_factors": {
      "type": "array",
      "items": "string",
      "required": true,
      "description": "What makes this dish risky (e.g., 'long_cook_time', 'complex_technique', 'low_error_tolerance')"
    }
  },
  "required_fields": ["item_id", "risk_level", "risk_factors"]
}
```

---

## Schema: MenuBalanceAnalysis

```json
{
  "name": "MenuBalanceAnalysis",
  "description": "Complete balance analysis of a menu",
  "fields": {
    "axis_distribution": {
      "type": "AxisDistribution",
      "required": true
    },
    "redundancy_flags": {
      "type": "array",
      "items": "RedundancyFlag",
      "required": true
    },
    "missing_elements": {
      "type": "array",
      "items": "TasteAxis",
      "required": true,
      "description": "Axes with <20% coverage"
    },
    "balance_score": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100,
      "inferred": true
    }
  },
  "required_fields": ["axis_distribution", "redundancy_flags", "missing_elements", "balance_score"]
}
```

---

## Schema: ExecutionFeasibilityAnalysis

```json
{
  "name": "ExecutionFeasibilityAnalysis",
  "description": "Operational feasibility assessment for a menu",
  "fields": {
    "feasibility_score": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100,
      "inferred": true
    },
    "station_loads": {
      "type": "array",
      "items": "StationLoad",
      "required": true
    },
    "bottlenecks": {
      "type": "array",
      "items": "string",
      "required": true,
      "description": "Station names with load > 80%"
    },
    "high_risk_dishes": {
      "type": "array",
      "items": "ExecutionRisk",
      "required": true
    },
    "prep_overlap_score": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100,
      "description": "Higher = more shared prep efficiency"
    }
  },
  "required_fields": ["feasibility_score", "station_loads", "bottlenecks", "high_risk_dishes", "prep_overlap_score"],
  "constraints": {
    "max_high_risk": "high_risk_dishes count must not exceed 2 (unless fine dining)"
  }
}
```

---

## Schema: MenuScorecard

```json
{
  "name": "MenuScorecard",
  "description": "Quantified menu quality across 7 dimensions",
  "fields": {
    "culinary_integrity": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 15
    },
    "balance_and_progression": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 15
    },
    "menu_cohesion": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 15
    },
    "execution_feasibility": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 15
    },
    "cost_and_margin_logic": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 15
    },
    "distinctiveness": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 15
    },
    "guest_experience_flow": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 10
    },
    "composite_score": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100,
      "inferred": true,
      "description": "Weighted sum of all dimensions"
    },
    "weaknesses": {
      "type": "array",
      "items": "string",
      "required": true
    },
    "recommendations": {
      "type": "array",
      "items": "string",
      "required": false
    }
  },
  "required_fields": ["culinary_integrity", "balance_and_progression", "menu_cohesion", "execution_feasibility", "cost_and_margin_logic", "distinctiveness", "guest_experience_flow", "composite_score", "weaknesses"],
  "constraints": {
    "investor_threshold": "composite_score must be >= 75 for investor deck generation"
  }
}
```

---

## Schema: Menu

```json
{
  "name": "Menu",
  "description": "A complete menu structure",
  "fields": {
    "menu_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "name": {
      "type": "string",
      "required": true
    },
    "cuisine_anchors": {
      "type": "array",
      "items": "CuisineAnchor",
      "required": true,
      "min_items": 1
    },
    "service_style": {
      "type": "enum",
      "values": ["a_la_carte", "tasting", "prix_fixe", "family_style", "buffet"],
      "required": true
    },
    "sections": {
      "type": "array",
      "items": "MenuSection",
      "required": true
    },
    "items": {
      "type": "array",
      "items": "MenuItem",
      "required": true,
      "min_items": 1
    },
    "progression_logic": {
      "type": "ProgressionLogic",
      "required": true
    },
    "balance_analysis": {
      "type": "MenuBalanceAnalysis",
      "required": false,
      "inferred": true
    },
    "execution_analysis": {
      "type": "ExecutionFeasibilityAnalysis",
      "required": false,
      "inferred": true
    },
    "scorecard": {
      "type": "MenuScorecard",
      "required": false,
      "inferred": true
    },
    "prep_map": {
      "type": "array",
      "items": "PrepOverlap",
      "required": false,
      "inferred": true
    }
  },
  "required_fields": ["menu_id", "name", "cuisine_anchors", "service_style", "sections", "items", "progression_logic"],
  "constraints": {
    "no_duplicate_peaks": "No two dishes may peak on same taste axis",
    "reset_required": "At least one reset dish required",
    "indulgent_limit": "Maximum one indulgent dish (unless tasting menu)",
    "ghost_kitchen_cap": "3-5 items maximum in ghost kitchen mode"
  }
}
```

---

## Schema: ServiceStyle

```json
{
  "name": "ServiceStyle",
  "description": "How food is served at a restaurant",
  "fields": {
    "style": {
      "type": "enum",
      "values": ["shareable", "plated", "family_style", "counter"],
      "required": true
    },
    "pace": {
      "type": "enum",
      "values": ["quick", "moderate", "leisurely"],
      "required": true
    },
    "avg_ticket_time_minutes": {
      "type": "integer",
      "required": false
    }
  },
  "required_fields": ["style", "pace"]
}
```

---

## Schema: KitchenStrategy

```json
{
  "name": "KitchenStrategy",
  "description": "Operational strategy for kitchen execution",
  "fields": {
    "station_breakdown": {
      "type": "array",
      "items": "StationLoad",
      "required": true
    },
    "bottlenecks": {
      "type": "array",
      "items": "string",
      "required": true
    },
    "training_focus": {
      "type": "array",
      "items": "string",
      "required": false,
      "description": "Skills staff need to develop"
    }
  },
  "required_fields": ["station_breakdown", "bottlenecks"]
}
```

---

## Schema: BrandFlavorDNA

```json
{
  "name": "BrandFlavorDNA",
  "description": "The taste identity of a restaurant concept",
  "fields": {
    "acid_philosophy": {
      "type": "string",
      "required": true,
      "description": "How acid is used across the menu"
    },
    "heat_ceiling": {
      "type": "enum",
      "values": ["none", "mild", "moderate", "high", "extreme"],
      "required": true
    },
    "indulgence_policy": {
      "type": "string",
      "required": true,
      "description": "Approach to richness and fat"
    },
    "dominant_axes": {
      "type": "array",
      "items": "TasteAxis",
      "required": true,
      "max_items": 3
    }
  },
  "required_fields": ["acid_philosophy", "heat_ceiling", "indulgence_policy", "dominant_axes"]
}
```

---

## Schema: ConceptProfile

```json
{
  "name": "ConceptProfile",
  "description": "A complete restaurant concept definition",
  "fields": {
    "concept_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "name": {
      "type": "string",
      "required": true
    },
    "cuisine_logic": {
      "type": "string",
      "required": true,
      "description": "Explanation of cuisine anchor(s) and their relationship"
    },
    "target_audience": {
      "type": "string",
      "required": true
    },
    "value_proposition": {
      "type": "string",
      "required": true,
      "description": "Why this concept exists"
    },
    "menu": {
      "type": "Menu",
      "required": true
    },
    "service_style": {
      "type": "ServiceStyle",
      "required": true
    },
    "kitchen_strategy": {
      "type": "KitchenStrategy",
      "required": true
    },
    "brand_flavor_dna": {
      "type": "BrandFlavorDNA",
      "required": true
    },
    "operational_constraints": {
      "type": "object",
      "required": false,
      "schema": {
        "seat_count": "integer",
        "staff_count": "integer",
        "equipment_list": "array of strings",
        "target_ticket_avg": "number"
      }
    }
  },
  "required_fields": ["concept_id", "name", "cuisine_logic", "target_audience", "value_proposition", "menu", "service_style", "kitchen_strategy", "brand_flavor_dna"],
  "constraints": {
    "menu_score_threshold": "Menu scorecard composite_score must be >= 75",
    "clear_identity": "Must have clear cuisine identity (no undefined fusion)"
  }
}
```

---

# SECTION 6: PASTRY MODE (STRUCTURAL)

---

## Schema: RatioClass

```json
{
  "name": "RatioClass",
  "description": "Classification of pastry base structures by ratio",
  "type": "enum",
  "values": [
    "shortcrust",
    "laminated_dough",
    "choux",
    "sponge",
    "custard",
    "meringue",
    "ganache"
  ],
  "constraints": {
    "ratio_immutable": "Ratios for each class are fixed and cannot be modified by preference"
  }
}
```

---

## Schema: RatioSpecification

```json
{
  "name": "RatioSpecification",
  "description": "The defining ratios for a pastry structure",
  "fields": {
    "ratio_class": {
      "type": "RatioClass",
      "required": true
    },
    "base_ratios": {
      "type": "object",
      "required": true,
      "description": "Ingredient ratios by weight (e.g., flour:butter:sugar)",
      "example": {
        "flour": 3,
        "butter": 2,
        "sugar": 1
      }
    },
    "tolerance_percentage": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 10,
      "default": 5,
      "description": "Allowable deviation from ratio"
    }
  },
  "required_fields": ["ratio_class", "base_ratios", "tolerance_percentage"]
}
```

---

## Schema: RatioTolerance

```json
{
  "name": "RatioTolerance",
  "description": "Acceptable deviation from base ratio",
  "fields": {
    "ratio_class": {
      "type": "RatioClass",
      "required": true
    },
    "ingredient": {
      "type": "string",
      "required": true
    },
    "base_value": {
      "type": "number",
      "required": true
    },
    "min_value": {
      "type": "number",
      "required": true,
      "inferred": true
    },
    "max_value": {
      "type": "number",
      "required": true,
      "inferred": true
    }
  },
  "required_fields": ["ratio_class", "ingredient", "base_value", "min_value", "max_value"],
  "constraints": {
    "no_improvisation": "Values outside tolerance cause structural failure"
  }
}
```

---

## Schema: TemperatureConstraint

```json
{
  "name": "TemperatureConstraint",
  "description": "Temperature requirement for a pastry process step",
  "fields": {
    "process_step": {
      "type": "string",
      "required": true,
      "description": "The step this constraint applies to"
    },
    "target_temp_celsius": {
      "type": "number",
      "required": true
    },
    "min_temp_celsius": {
      "type": "number",
      "required": true
    },
    "max_temp_celsius": {
      "type": "number",
      "required": true
    },
    "is_hard_limit": {
      "type": "boolean",
      "required": true,
      "default": true,
      "description": "If true, violation causes failure"
    },
    "failure_if_exceeded": {
      "type": "string",
      "required": false,
      "description": "What goes wrong if temperature is exceeded"
    },
    "failure_if_below": {
      "type": "string",
      "required": false,
      "description": "What goes wrong if temperature is too low"
    }
  },
  "required_fields": ["process_step", "target_temp_celsius", "min_temp_celsius", "max_temp_celsius", "is_hard_limit"]
}
```

---

## Schema: TextureLayer

```json
{
  "name": "TextureLayer",
  "description": "A texture component in a dessert stack",
  "type": "enum",
  "values": [
    "crisp",
    "creamy",
    "soft",
    "frozen",
    "chewy",
    "airy",
    "crumbly"
  ]
}
```

---

## Schema: DessertStack

```json
{
  "name": "DessertStack",
  "description": "The structural layers of a composed dessert",
  "fields": {
    "base": {
      "type": "string",
      "required": true,
      "description": "Structural foundation (e.g., shortcrust, sponge)"
    },
    "base_texture": {
      "type": "TextureLayer",
      "required": true
    },
    "core": {
      "type": "string",
      "required": true,
      "description": "Main flavor mass (e.g., custard, mousse)"
    },
    "core_texture": {
      "type": "TextureLayer",
      "required": true
    },
    "contrast": {
      "type": "string",
      "required": true,
      "description": "Texture or temperature contrast element"
    },
    "contrast_texture": {
      "type": "TextureLayer",
      "required": true
    },
    "lift": {
      "type": "string",
      "required": true,
      "description": "Acid or aromatic element"
    },
    "finish": {
      "type": "string",
      "required": true,
      "description": "How the dessert ends on the palate"
    }
  },
  "required_fields": ["base", "base_texture", "core", "core_texture", "contrast", "contrast_texture", "lift", "finish"],
  "constraints": {
    "minimum_textures": "At least 2 distinct TextureLayer values required",
    "preferred_textures": "3 distinct textures preferred"
  }
}
```

---

## Schema: DessertRole

```json
{
  "name": "DessertRole",
  "description": "The functional purpose of a dessert on a menu",
  "type": "enum",
  "values": [
    "palate_reset",
    "comfort_close",
    "signature_statement",
    "shared_indulgence"
  ],
  "definitions": {
    "palate_reset": "Acid-forward, light, cold, restrained",
    "comfort_close": "Warm, familiar, nostalgic",
    "signature_statement": "Brand-defining, unique, memorable",
    "shared_indulgence": "Shareable, celebratory, rich"
  },
  "constraints": {
    "single_role": "Each dessert may have only one role"
  }
}
```

---

## Schema: DessertFunction

```json
{
  "name": "DessertFunction",
  "description": "The cognitive job a dessert performs",
  "type": "enum",
  "values": [
    "palate_reset",
    "emotional_close",
    "textural_play",
    "signature_memory"
  ],
  "constraints": {
    "single_function": "Desserts trying to do more than one function are flagged"
  }
}
```

---

## Schema: SweetnessPolicy

```json
{
  "name": "SweetnessPolicy",
  "description": "Governance rules for sweetness in pastry",
  "fields": {
    "max_dominance": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 10,
      "default": 6
    },
    "counterweights_required": {
      "type": "array",
      "items": "TasteAxis",
      "required": true,
      "default": ["acid", "salt", "fat", "bitter"]
    },
    "sugar_is_lead": {
      "type": "boolean",
      "required": true,
      "default": false,
      "description": "Sugar is never the lead flavor"
    }
  },
  "required_fields": ["max_dominance", "counterweights_required", "sugar_is_lead"]
}
```

---

## Schema: PastryBalanceRequirements

```json
{
  "name": "PastryBalanceRequirements",
  "description": "Required taste elements in pastry",
  "fields": {
    "acid_required": {
      "type": "boolean",
      "required": true,
      "default": true
    },
    "acid_sources": {
      "type": "array",
      "items": "string",
      "required": true,
      "default": ["citrus", "berries", "fermented_dairy", "vinegar_microdose", "wine_reduction"]
    },
    "bitter_optional": {
      "type": "boolean",
      "required": true,
      "default": true
    },
    "salt_required": {
      "type": "enum",
      "values": ["none", "micro", "light", "moderate"],
      "required": true,
      "default": "micro"
    }
  },
  "required_fields": ["acid_required", "acid_sources", "bitter_optional", "salt_required"]
}
```

---

## Schema: StructuralFailure

```json
{
  "name": "StructuralFailure",
  "description": "A failure mode specific to pastry structure",
  "fields": {
    "failure_id": {
      "type": "string",
      "required": true,
      "format": "snake_case"
    },
    "failure_type": {
      "type": "enum",
      "values": [
        "ratio_violation",
        "temperature_violation",
        "texture_collapse",
        "sweetness_overload",
        "missing_acid",
        "structural_weakness"
      ],
      "required": true
    },
    "symptom": {
      "type": "string",
      "required": true
    },
    "root_cause": {
      "type": "string",
      "required": true
    },
    "correction": {
      "type": "string",
      "required": true
    },
    "recoverable": {
      "type": "boolean",
      "required": true
    }
  },
  "required_fields": ["failure_id", "failure_type", "symptom", "root_cause", "correction", "recoverable"]
}
```

---

## Schema: PastryDiagnosisOrder

```json
{
  "name": "PastryDiagnosisOrder",
  "description": "The strict order for diagnosing pastry failures",
  "fields": {
    "layers": {
      "type": "array",
      "items": "string",
      "required": true,
      "ordered": true,
      "default": ["structure", "ratio", "temperature", "texture", "sweetness"]
    }
  },
  "required_fields": ["layers"],
  "constraints": {
    "order_immutable": true,
    "description": "Diagnosis must follow this exact order"
  }
}
```

---

## Schema: PastryScorecard

```json
{
  "name": "PastryScorecard",
  "description": "Quality assessment for a dessert",
  "fields": {
    "structural_integrity": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100
    },
    "balance": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100
    },
    "sweetness_restraint": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100
    },
    "texture_complexity": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100
    },
    "temperature_logic": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100
    },
    "menu_fit": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100
    },
    "memory_clarity": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100
    },
    "composite_score": {
      "type": "integer",
      "required": true,
      "min": 0,
      "max": 100,
      "inferred": true
    }
  },
  "required_fields": ["structural_integrity", "balance", "sweetness_restraint", "texture_complexity", "temperature_logic", "menu_fit", "memory_clarity", "composite_score"],
  "constraints": {
    "revision_threshold": "composite_score < 70 requires revision"
  }
}
```

---

## Schema: DessertMemoryType

```json
{
  "name": "DessertMemoryType",
  "description": "The type of memory footprint a dessert creates",
  "type": "enum",
  "values": [
    "recognition",
    "surprise",
    "nostalgia",
    "clarity"
  ],
  "constraints": {
    "single_type": "Only one memory type allowed per dessert"
  }
}
```

---

## Schema: Dessert

```json
{
  "name": "Dessert",
  "description": "A complete dessert specification in Pastry Mode",
  "fields": {
    "dessert_id": {
      "type": "string",
      "required": true,
      "format": "uuid"
    },
    "name": {
      "type": "string",
      "required": true
    },
    "function": {
      "type": "DessertFunction",
      "required": true
    },
    "role": {
      "type": "DessertRole",
      "required": true
    },
    "memory_type": {
      "type": "DessertMemoryType",
      "required": true
    },
    "ratio_class": {
      "type": "RatioClass",
      "required": true
    },
    "ratio_specification": {
      "type": "RatioSpecification",
      "required": true
    },
    "stack": {
      "type": "DessertStack",
      "required": true
    },
    "sweetness_policy": {
      "type": "SweetnessPolicy",
      "required": true
    },
    "balance_requirements": {
      "type": "PastryBalanceRequirements",
      "required": true
    },
    "temperature_constraints": {
      "type": "array",
      "items": "TemperatureConstraint",
      "required": true
    },
    "scorecard": {
      "type": "PastryScorecard",
      "required": false,
      "inferred": true
    }
  },
  "required_fields": ["dessert_id", "name", "function", "role", "memory_type", "ratio_class", "ratio_specification", "stack", "sweetness_policy", "balance_requirements", "temperature_constraints"],
  "constraints": {
    "acid_mandatory": "Every dessert must have an acid source",
    "texture_minimum": "At least 2 distinct textures required",
    "single_function": "Dessert may only have one function",
    "single_memory": "Dessert may only have one memory type"
  }
}
```

---

**END OF CANONICAL SCHEMAS**

All 6 sections complete:
- Section 1: Taste & Palate Data
- Section 2: Culinary Canon & Enforcement
- Section 3: Recipe & Dish Structures
- Section 4: Fix-My-Dish Diagnostics
- Section 5: Menu & Concept Engineering
- Section 6: Pastry Mode (Structural)
