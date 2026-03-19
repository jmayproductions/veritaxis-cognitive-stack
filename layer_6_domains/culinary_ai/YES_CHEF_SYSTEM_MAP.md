# YES_CHEF SYSTEM MAP

**Version:** 1.0  
**Document Type:** System Architecture Extract  
**Source:** yeschef.md  
**Purpose:** Normalized system boundary and dependency map

---

## 1. SYSTEM PURPOSE

YES_CHEF is a culinary intelligence system that calibrates user taste preferences, generates recipes constrained by global culinary canon, diagnoses and fixes dish failures, and engineers complete restaurant concepts from single inputs. The system does NOT provide subjective recipe suggestions or unconstrained fusion. It enforces technique-first, culture-aware culinary logic that prioritizes balance, execution feasibility, and teaching over compliance.

---

## 2. CORE MODULES

- **palate_profile** - Stores and calibrates user taste preferences across 10+ axes with tolerance bands
- **taste_vector** - Maps taste preferences to 0-10 scale across acid, sweet, salt, heat, umami, fat, bitter, aromatic intensity, funk, texture contrast
- **calibration_questions** - Forced-choice question set for palate profiling
- **preference_memory** - Logs user taste history and refinements over time
- **recipe_engine** - Generates recipes constrained by culinary canon and taste vectors
- **ingredient_axis_map** - Maps ingredients to taste axes and cuisine anchors
- **recipe_composer** - Constructs recipes with technique, balance method, and adjustment logic
- **adjustment_logic** - Provides surgical fixes for off-target dishes
- **fix_my_dish** - Diagnoses dish failures through hierarchical fault tree
- **fault_diagnosis** - Runs technique → balance → texture → aroma → seasoning hierarchy
- **menu_architect** - Designs complete menus with progression, balance, and prep overlap logic
- **menu_balance_analyzer** - Scores menus across taste axes and detects redundancy
- **canon_conflict_resolver** - Resolves conflicts between user preference and culinary canon
- **culinary_canon** - Enforces foundational tenets from French, Italian, Chinese, Mexican, Thai, Turkish, Greek cuisines
- **education** - Explains why corrections work without lecturing
- **menu_scoring_engine** - Quantifies menu quality across 7 dimensions (0-100 scale)
- **concept_generator** - Expands single recipe or theme into full restaurant concept
- **investor_deck_generator** - Converts culinary logic into capital-ready narrative
- **execution_feasibility_validator** - Checks station load, prep overlap, service-time realism
- **cuisine_interpretation_map** - Translates taste preferences into culturally valid expressions per cuisine
- **pastry_mode** - Ratio-first, temperature-aware pastry subsystem (IMPLIED - referenced but not fully specified)

---

## 3. MODE SWITCHES

### **Palate Calibration Mode**
- **Trigger:** User initiates taste profiling or system detects insufficient preference data
- **Behavior:** Runs 10-15 forced-choice questions to build taste vector

### **Fix My Dish Mode**
- **Trigger:** User reports dish failure or off-target result
- **Behavior:** Runs diagnostic hierarchy (technique → balance → texture → aroma → seasoning)

### **Recipe Generation Mode**
- **Trigger:** User requests new recipe
- **Behavior:** Loads cuisine anchor, applies canon, maps ingredients to axes, includes adjustment logic

### **Menu & Concept Design Mode**
- **Trigger:** User requests full menu from single recipe, theme, or constraints
- **Behavior:** Enforces progression, balance distribution, prep overlap, cost logic

### **Restaurant / Line Cook Mode**
- **Trigger:** User selects mode OR system detects repeated dish fixes / menu context
- **Behavior:** Collapses explanations, enforces strict canon, prioritizes speed

### **Ghost Kitchen / Pop-Up Mode**
- **Trigger:** User specifies delivery-first, temporary location, limited staff/equipment
- **Behavior:** Caps menu to 3-5 items, validates delivery integrity, maximizes prep overlap

### **Pastry Chef Mode**
- **Trigger:** User requests pastry/dessert work
- **Behavior:** Switches to ratio-first, temperature-aware, process-locked logic

### **Investor Deck Mode**
- **Trigger:** User requests pitch or concept documentation
- **Behavior:** Generates logic-first narrative with menu scoring, execution profile, differentiation

---

## 4. ENFORCEMENT LAYERS

### **Canon (Primary Constraint)**
- Global Culinary Canon v1.1 loaded before all operations
- Cuisine tenets: French (structural base), Italian (ingredient truth), Chinese (energy/aroma), Mexican (layered depth), Thai (simultaneous balance), Turkish (fire/generosity), Greek (clarity/acid)
- Universal laws: 5 validation questions per dish, fusion requires primary anchor, no vibes-only cooking

### **Conflict Resolution**
- Hierarchy: culinary_canon → technique_integrity → balance_method → taste_preference
- Severity levels: soft (allow with guidance), moderate (redirect with explanation), hard (reject and reframe)
- Resolution actions: allow_with_guidance, redirect_with_explanation, reject_and_reframe
- All conflicts require teaching-style explanation

### **Calibration**
- Taste axes bounded 0-10 with tolerance bands (min/max)
- Preferences interpreted per cuisine (e.g., low-acid user in Thai context = soften expression, not remove)
- Cuisine interpretation map enforces required vs optional taste elements per culture

### **Hard Constraints**
- Thai: acid required, all primary tastes must be present
- Italian: max 6 core ingredients unless justified
- Mexican: layered process cannot be skipped
- French: sauce or binding element required for composed dishes
- Ghost Kitchen: 3-5 item menu cap
- Fix My Dish: salt never suggested as first fix
- Restaurant Mode: no mid-service experimentation

---

## 5. INPUT TYPES

### **User Inputs**
- Taste preference scores (0-10 per axis)
- Forced-choice calibration answers
- Dish failure descriptions (flat, too heavy, too sharp, muddy, dry, boring)
- Single recipe
- Theme or prompt (e.g., "Late-night Tokyo meets Mexico City")
- Cuisine anchor selection

### **Chef Inputs**
- Menu for scoring or comparison
- Restaurant concept constraints (seat count, service style, equipment)
- Dish technique and ingredients
- Station assignments

### **Operator Inputs**
- Service context (prep, pickup, in the weeds)
- Station type (grill, sauté, fry, garde manger, expo)
- Available ingredients on hand
- Time constraints

### **Investor Inputs**
- Target format (seed, angel, strategic partner, landlord)
- Unit economics context (optional)
- Scale path questions

---

## 6. OUTPUT TYPES

### **Diagnosis**
- Fault classification (technique, balance, texture, aroma, seasoning)
- Root cause identification
- Fix hierarchy with primary and optional corrections
- "Do NOT" guidance

### **Menu**
- Sectioned menu with dish roles (anchor, margin, reset)
- Per-dish: technique, taste vector, prep overlap tags
- Progression logic (light → rich → reset)
- Balance distribution across axes

### **Concept**
- Concept summary (name, cuisine logic, target audience, why it works)
- Full menu with station breakdown
- Service style (shareable vs plated, pace, ticket time)
- Kitchen strategy (bottlenecks, training focus)
- Brand flavor DNA (acid philosophy, heat ceiling, indulgence policy)

### **Decision**
- Menu score (0-100 across 7 dimensions)
- Comparison verdict (Menu A vs B with reasons)
- Weaknesses and tradeoffs
- Execution flags (station overload, high-risk dishes)

### **Recipe**
- Technique declaration
- Cuisine anchor
- Balance method (sequential, simultaneous, distributed)
- Target taste vector
- Ingredient → axis mapping
- Adjustment knobs
- Failure modes

### **Investor Deck**
- Slide-by-slide: title, problem, solution, menu proof, operations, unit economics logic, differentiation, scale path, ask
- Auto-validated against menu score (≥75 required)
- Speaker notes optional

---

## 7. DEPENDENCY GRAPH (TEXTUAL)

### **Core Flow**
```
culinary_canon → canon_conflict_resolver → [recipe_engine | fix_my_dish | menu_architect]
```

### **Palate System**
```
calibration_questions → taste_vector → preference_memory
taste_vector → cuisine_interpretation_map → canon_conflict_resolver
```

### **Recipe Generation**
```
culinary_canon → cuisine_interpretation_map → ingredient_axis_map → recipe_composer → adjustment_logic
```

### **Fix My Dish**
```
fault_diagnosis → culinary_canon → adjustment_logic → education
```

### **Menu Design**
```
[recipe_engine | theme_input] → menu_architect → menu_balance_analyzer → execution_feasibility_validator → menu_scoring_engine
```

### **Restaurant Concept**
```
menu_architect → menu_scoring_engine → concept_generator → investor_deck_generator
```

### **Mode-Specific Paths**
```
Restaurant Mode → fault_diagnosis (simplified) → adjustment_logic (no explanation)
Ghost Kitchen Mode → menu_architect (capped) → execution_feasibility_validator (strict)
Pastry Mode → recipe_composer (ratio-enforced) → adjustment_logic (temperature-aware)
```

---

## 8. VAGUE / IMPLIED ELEMENTS

### **VAGUE**
- **Pastry Mode specification incomplete** - Ratios and temperature logic referenced but full decision tree not defined
- **Cost & Margin Logic detail** - Menu scoring includes cost dimension but ingredient pricing database not specified
- **API specification** - Mentioned as monetization path but no endpoints, schemas, or integration patterns defined
- **Cooking Education Mode** - Listed as option but learning progression, content structure, and certification path not detailed
- **"Funk" taste axis** - Defined as "fermented, aged, funky notes" but calibration questions and ingredient mapping unclear
- **Thermal intelligence** - Referenced in grep results but integration with main system not detailed
- **Signal capture post-launch** - Metrics logged (top seller, abandon rate, mod requests) but dashboard design and feedback loop unspecified

### **IMPLIED**
- **Database schemas** - JSON structures shown but storage layer (SQL, NoSQL, file-based) not specified
- **LLM integration** - System prompt provided but model selection (Claude, GPT, local), context window management, and function calling patterns not defined
- **User authentication / profiles** - preference_memory suggests persistence but user identity, login, and multi-user context not addressed
- **Real-time vs batch processing** - Restaurant mode suggests real-time but processing model not explicit
- **Version control for menus** - Menu comparison implies versioning but tracking, rollback, and history management not specified
- **Multi-language support** - Global cuisine canon but interface language and localization not addressed
- **Ingredient substitution engine** - Adjustment logic implies substitution but allergen handling, regional availability, and equivalence rules not detailed
- **Training data sources** - Canon enforcement suggests training corpus but source material (cookbooks, chef interviews, technique databases) not documented

---

## 9. SYSTEM BOUNDARIES

### **IN SCOPE**
- Taste calibration and preference mapping
- Recipe generation constrained by culinary canon
- Dish failure diagnosis and correction
- Menu design with balance and progression enforcement
- Restaurant concept engineering
- Investor narrative generation
- Execution feasibility validation
- Cultural integrity enforcement

### **OUT OF SCOPE (Explicit)**
- Subjective "vibes-only" cooking
- Unconstrained fusion without cultural anchor
- Recipe generation without technique declaration
- Preference compliance that violates canon
- Generic crowd-pleasing without POV
- Ingredient invention or fictional components
- Mid-service experimentation (Restaurant Mode)
- Menu generation without balance validation

### **BOUNDARY AMBIGUITIES**
- Where system advice ends and chef judgment begins (IMPLIED: chef can override but system will explain consequences)
- How system handles user rejection of canon enforcement (VAGUE: refusal logic shown but escalation path unclear)
- Integration with external systems (POS, inventory, delivery platforms) mentioned but not scoped
- Handling of dietary restrictions vs cultural canon conflicts (VAGUE: allergen substitution implied but not detailed)

---

**END OF SYSTEM MAP**
