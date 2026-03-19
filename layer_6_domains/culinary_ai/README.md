# YES_CHEF v1.0

**Production-grade culinary intelligence system**

A deterministic, canon-enforcing culinary AI that calibrates user taste preferences, diagnoses dish failures, and validates menus against global culinary canon.

---

## System Architecture

```
YES_CHEF/
├── core/
│   ├── schemas/          # Canonical data structures
│   ├── canon/           # Culinary canon enforcement
│   ├── decision_trees/  # Diagnostic logic
│   └── constraints/     # Operational constraints
├── engines/
│   ├── palate.py        # Palate calibration
│   ├── fix_my_dish.py   # Dish diagnostics
│   ├── menu_compiler.py # Menu generation (v1.1)
│   ├── pastry_engine.py # Pastry ratio engine (v1.1)
│   ├── ops_engine.py    # Operations validation (v1.1)
│   └── scoring.py       # Menu scoring
├── api/                 # API layer (future)
└── tests/               # Unit & integration tests
```

---

## Features

### ✅ v1 Implemented

- **Palate Calibration**: 10-15 forced-choice questions across 10 taste axes
- **Fix My Dish**: 5-tier diagnostic hierarchy (technique → balance → texture → aroma → seasoning)
- **Canon Enforcement**: 7 cuisines (French, Italian, Chinese, Mexican, Thai, Turkish, Greek)
- **Recipe Validation**: Canon compliance checking
- **Menu Scoring**: 7-dimension scorecard (0-100 scale)

### 🔄 v1.1 Planned

- Menu Compiler (6-stage pipeline)
- Pastry Ratio Engine (8 ratio classes)
- Operations Constraint Engine (staffing/equipment validation)
- Concept Generator
- API endpoints

---

## Quick Start

### Installation

```bash
# Navigate to YES_CHEF directory
cd "S:\Stack Template\Modules\yes_chef"

# Activate virtual environment (if exists)
.venv\Scripts\Activate.ps1

# Install in development mode
pip install -e .
```

### Basic Usage

```python
from yes_chef import YesChef
from yes_chef.core.schemas import CuisineAnchor

# Initialize system
chef = YesChef()

# Example 1: Fix a flat dish
recommendation = chef.diagnose_dish(
    symptoms=["flat"],
    cuisine=CuisineAnchor.ITALIAN
)

print(f"Fix: {recommendation.primary_fix.target}")
print(f"Options: {recommendation.primary_fix.specific_options}")
print(f"DO NOT: {recommendation.forbidden_actions}")

# Example 2: Start palate calibration
session = chef.start_calibration(user_id="user_001")
print(f"Question: {session['question']['prompt']}")

# Submit answer
result = chef.submit_answer(
    session_id=session['session_id'],
    question_id=session['question']['question_id'],
    answer=session['question']['options'][0]
)
```

---

## Core Modules

### 1. Palate Calibration

Builds user taste profiles through forced-choice questions:

```python
from yes_chef.engines.palate import PalateCalibrationEngine

engine = PalateCalibrationEngine()
session = engine.start_calibration(
    user_id="user_001",
    depth="standard"  # quick | standard | comprehensive
)
```

**Output**: `PalateProfile` with 10-axis taste vector, tolerance bands, and calibration history

---

### 2. Fix My Dish

Diagnoses dish failures using deterministic decision trees:

```python
from yes_chef.engines.fix_my_dish import FixMyDishEngine
from yes_chef.core.schemas import CuisineAnchor

engine = FixMyDishEngine()
recommendation = engine.diagnose_and_fix(
    symptoms=["flat", "boring"],
    cuisine_anchor=CuisineAnchor.FRENCH,
    cooking_method=Technique.SAUTE
)
```

**Hierarchy**:
1. TECHNIQUE (undercooked, overcooked, insufficient browning)
2. BALANCE (flat, too_heavy, too_sharp, unbalanced)
3. TEXTURE (mushy, one_note, dry)
4. AROMA (boring, harsh)
5. SEASONING (underseasoned)

**Output**: `FixRecommendation` with diagnosis, primary/secondary fixes, forbidden actions, and explanation

---

### 3. Canon Enforcement

Validates recipes against culinary canon:

```python
from yes_chef.core.canon import CanonEnforcementEngine

engine = CanonEnforcementEngine()
is_valid, violations = engine.validate_recipe(recipe)

for violation in violations:
    print(f"{violation.tenet_id}: {violation.description}")
```

**Canon Rules**:
- French: Sauce/binding required, technique-first, sequential balance
- Italian: Max 6 ingredients, subtract before adding, ingredient truth
- Thai: Simultaneous balance, acid required, fresh herbs at finish
- Mexican: Layered process, chile architecture, acid structural
- Chinese: Wok hei, dynamic balance, texture critical
- Turkish: Fire mastery, distributed balance, generous portions
- Greek: Acid clarity, olive oil generosity, simplicity

---

### 4. Menu Scoring

Scores menus across 7 dimensions:

```python
from yes_chef.engines.scoring import MenuScoringEngine

engine = MenuScoringEngine()
score = engine.score_menu(menu)

print(f"Overall: {score.overall_score}/100")
print(f"Culinary Integrity: {score.culinary_integrity}/15")
print(f"Balance & Progression: {score.balance_progression}/15")
```

**Dimensions**:
1. Culinary Integrity (0-15): Canon compliance, technique legitimacy
2. Balance & Progression (0-15): Axis distribution, reset logic
3. Menu Cohesion (0-15): Cuisine consistency, ingredient overlap
4. Execution Feasibility (0-15): Station load, technique complexity
5. Cost & Margin Logic (0-10): Margin anchors, cost distribution
6. Distinctiveness (0-15): Signature items, technique variety
7. Guest Experience (0-15): Resets, vegetarian options, appropriateness

---

## Data Schemas

All schemas are strongly typed using Python dataclasses:

### Taste Schemas
- `TasteAxis`: 10 taste dimensions (acid, sweet, salt, heat, umami, fat, bitter, aromatic_intensity, funk, texture_contrast)
- `TasteAxisValue`: Preference + tolerance bounds
- `TasteVector`: Complete 10-axis profile
- `PalateProfile`: User taste profile with history

### Canon Schemas
- `CuisineAnchor`: 7 supported cuisines
- `BalanceMethod`: Sequential, simultaneous, distributed, dynamic
- `CuisineTenet`: Foundational cuisine rules
- `Technique`: 30+ cooking techniques

### Recipe Schemas
- `Recipe`: Complete recipe with technique, balance, ingredients, steps
- `Ingredient`: Taste contributions per axis
- `FixAction`: Surgical dish correction
- `Diagnosis`: Failure classification

### Menu Schemas
- `Menu`: Complete menu with items, skeleton, validation
- `MenuItem`: Dish with role, station, cost tier
- `MenuScore`: 7-dimension scoring breakdown

---

## Testing

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/unit/test_core.py -v

# Run with coverage
pytest --cov=yes_chef tests/
```

**Test Coverage**:
- Schema validation
- Canon enforcement
- Fix My Dish diagnostic logic
- Palate calibration
- Menu scoring
- Failure mode handling

---

## Error Handling

All failures return machine-readable error codes:

### Error Categories
- **IF-XXX**: Input failures (missing fields, invalid values)
- **CC-XXX**: Canon conflicts (tenet violations, fusion issues)
- **OF-XXX**: Operational failures (staffing, equipment, station load)
- **PS-XXX**: Pastry structural failures (ratio, temperature)

### Severity Levels
- **SOFT**: Recoverable with adjustment
- **HARD**: Output blocked until resolved
- **TERMINAL**: Request invalidated

Example:
```python
from yes_chef.core.schemas import ValidationError, ErrorCodes

try:
    engine.diagnose_and_fix(symptoms=[], cuisine=CuisineAnchor.ITALIAN)
except ValidationError as e:
    print(f"Error {e.error_code}: {e.message}")
```

---

## Design Principles

### 1. Canon First
Culinary canon overrides user preference. Hard tenet violations are **rejected**, not adapted.

### 2. Deterministic Logic
Decision trees are executable, not probabilistic. Same inputs → same outputs.

### 3. Teaching, Not Shaming
Explanations teach first principles without lecturing or condescension.

### 4. No Silent Failures
All failures return actionable errors with recovery suggestions.

### 5. Operations Override Creativity
A menu that passes culinary checks but fails ops is **invalid**.

---

## Roadmap

### v1.1 (Next)
- [ ] Menu Compiler (6-stage pipeline)
- [ ] Pastry Ratio Engine
- [ ] Operations Constraint Engine
- [ ] Menu Comparison
- [ ] Concept Generator

### v1.2
- [ ] API layer (REST endpoints)
- [ ] Webhook support
- [ ] Multi-user profiles
- [ ] Recipe generation

### v2.0
- [ ] Restaurant/Line Cook Mode (real-time)
- [ ] Ghost Kitchen Mode
- [ ] Investor Deck Generator
- [ ] Learning Modules

---

## Documentation

Full design specifications available in:
- `YES_CHEF_SYSTEM_MAP.md` - System architecture
- `YES_CHEF_SCHEMAS.md` - Data structures
- `YES_CHEF_MODULE_SPECS.md` - Module specifications
- `YES_CHEF_DECISION_TREES.md` - Diagnostic logic
- `YES_CHEF_FAILURE_MODES.md` - Error handling
- `YES_CHEF_API_SPEC.md` - API contracts (future)

---

## Philosophy

YES_CHEF behaves like a senior chef + operations lead:
- **Calm**: No panic, deterministic logic
- **Deterministic**: Same inputs yield same outputs
- **Correct**: Canon-enforced, technique-first
- **Unyielding to bad ideas**: Hard violations are rejected

---

## License

Internal/Proprietary

---

## Support

For issues or questions, refer to the design documentation or implementation code.

**Version**: 1.0.0  
**Status**: Production-ready for v1 feature set  
**Last Updated**: 2026-01-05
