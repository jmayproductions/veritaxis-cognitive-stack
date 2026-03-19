# YES_CHEF PASTRY RATIO ENGINE

**Version:** 1.0  
**Document Type:** Ratio-Based Structural Pastry System  
**Source:** YES_CHEF_SCHEMAS.md, YES_CHEF_DECISION_TREES.md  
**Purpose:** Prevent structural pastry failure regardless of user preference

---

# 1. RATIO CLASS DEFINITIONS

---

## 1.1 SHORTCRUST (PÂTE BRISÉE / SABLÉE)

### Ingredient Roles

| Role | Function | Required |
|------|----------|----------|
| flour | structure | YES |
| fat | tenderness, flakiness | YES |
| liquid | binding | YES |
| sugar | flavor, browning (sablée) | OPTIONAL |
| salt | flavor | YES |

### Canonical Ratio Ranges

```
SHORTCRUST RATIO:
  flour : fat : liquid = 3 : 2 : 1

NUMERIC:
  flour = 300g (base)
  fat = 180-220g (60-73% of flour)
  liquid = 45-90g (15-30% of flour)
  salt = 3-6g (1-2% of flour)
  sugar = 0-60g (0-20% of flour, sablée only)
```

### Allowed Substitutions

| Original | Substitute | Constraint |
|----------|------------|------------|
| butter | lard | max 50% replacement |
| butter | shortening | adjust liquid -10% |
| all-purpose flour | pastry flour | no adjustment |
| water | milk | reduce by 10% |
| water | egg yolk | 1 yolk = 15g liquid |

### Structural Failure Triggers

| Failure | Cause | Reversible |
|---------|-------|------------|
| tough | overworked, excess liquid | NO |
| crumbly | insufficient liquid, fat too cold | YES (re-hydrate) |
| greasy | fat too warm during mixing | NO |
| shrinkage | insufficient rest, overworked | NO |

---

## 1.2 LAMINATED DOUGH (PÂTE FEUILLETÉE / CROISSANT)

### Ingredient Roles

| Role | Function | Required |
|------|----------|----------|
| flour | structure, gluten | YES |
| butter block | lamination layers | YES |
| liquid | hydration | YES |
| salt | flavor, gluten control | YES |
| sugar | flavor (croissant) | CONDITIONAL |
| yeast | leavening (croissant) | CONDITIONAL |

### Canonical Ratio Ranges

```
CLASSIC PUFF RATIO:
  flour : butter_block = 1 : 1

CROISSANT RATIO:
  flour : butter_block = 1 : 0.5-0.6

NUMERIC (per 500g flour):
  flour = 500g (base)
  butter_block = 250-500g (50-100% of flour)
  liquid = 200-275g (40-55% of flour)
  salt = 10g (2% of flour)
  sugar = 0-50g (0-10%, croissant)
  yeast = 0-15g (0-3%, croissant)
```

### Allowed Substitutions

| Original | Substitute | Constraint |
|----------|------------|------------|
| butter | high-fat margarine (82%+) | adjust temp +2°C |
| all-purpose flour | bread flour | increase hydration +5% |
| fresh yeast | instant yeast | use 33% weight |

### Structural Failure Triggers

| Failure | Cause | Reversible |
|---------|-------|------------|
| no_layers | butter melted during lamination | NO |
| tough | overworked, insufficient rest | NO |
| dense | butter too cold, cracked layers | PARTIAL |
| greasy | oven too low, butter leaked | NO |

---

## 1.3 CHOUX (PÂTE À CHOUX)

### Ingredient Roles

| Role | Function | Required |
|------|----------|----------|
| liquid | steam generation | YES |
| fat | richness, structure | YES |
| flour | structure | YES |
| eggs | structure, leavening | YES |
| salt | flavor | YES |

### Canonical Ratio Ranges

```
CHOUX RATIO:
  liquid : fat : flour : eggs = 2 : 1 : 1 : 2

NUMERIC:
  liquid = 250g (water, milk, or combination)
  fat = 110-125g (butter)
  flour = 150g (all-purpose)
  eggs = 200-250g (4-5 large eggs)
  salt = 2-3g
```

### Allowed Substitutions

| Original | Substitute | Constraint |
|----------|------------|------------|
| water | milk | increases browning |
| butter | oil | reduces flavor, structure change |
| all-purpose flour | bread flour | reduce eggs by 10% |

### Structural Failure Triggers

| Failure | Cause | Reversible |
|---------|-------|------------|
| collapsed | oven opened early, underbaked | NO |
| didn't_rise | insufficient eggs, paste not dried | NO |
| soft_bottom | underbaked, humidity | PARTIAL (re-bake) |
| greasy | fat not emulsified | NO |

---

## 1.4 SPONGE (GÉNOISE / BISCUIT)

### Ingredient Roles

| Role | Function | Required |
|------|----------|----------|
| eggs | structure, leavening | YES |
| sugar | structure, moisture | YES |
| flour | structure | YES |
| fat | richness (optional) | OPTIONAL |

### Canonical Ratio Ranges

```
GÉNOISE RATIO (EQUAL WEIGHT):
  eggs : sugar : flour = 1 : 1 : 1

BISCUIT RATIO (SEPARATED):
  egg_whites : egg_yolks : sugar : flour = 3 : 3 : 2 : 1

NUMERIC (génoise):
  eggs = 200g (4 large)
  sugar = 150-200g (75-100% of eggs)
  flour = 100-150g (50-75% of eggs)
  butter = 0-60g (0-30% of eggs, optional)
```

### Allowed Substitutions

| Original | Substitute | Constraint |
|----------|------------|------------|
| all-purpose flour | cake flour | no adjustment |
| granulated sugar | caster sugar | preferred |
| butter | oil | structure slightly different |
| whole eggs | 2 yolks + 1 white per egg | adjust sugar -10% |

### Structural Failure Triggers

| Failure | Cause | Reversible |
|---------|-------|------------|
| dense | overmixed, deflated eggs | NO |
| dry | overbaked, excess flour | NO |
| collapsed | underbaked, oven opened | NO |
| rubbery | overmixed batter | NO |

---

## 1.5 CUSTARD (CRÈME ANGLAISE / PÂTISSIÈRE)

### Ingredient Roles

| Role | Function | Required |
|------|----------|----------|
| eggs/yolks | thickening, richness | YES |
| dairy | base liquid | YES |
| sugar | flavor, stability | YES |
| starch | thickening (pâtissière) | CONDITIONAL |
| vanilla | flavor | YES |

### Canonical Ratio Ranges

```
CRÈME ANGLAISE RATIO:
  dairy : yolks : sugar = 5 : 1 : 1

CRÈME PÂTISSIÈRE RATIO:
  dairy : yolks : sugar : starch = 10 : 2 : 2 : 1

NUMERIC (anglaise per 500ml dairy):
  dairy = 500ml
  egg_yolks = 100g (5-6 yolks)
  sugar = 100g

NUMERIC (pâtissière per 500ml dairy):
  dairy = 500ml
  egg_yolks = 80g (4 yolks)
  sugar = 100g
  cornstarch = 40-50g
```

### Allowed Substitutions

| Original | Substitute | Constraint |
|----------|------------|------------|
| whole milk | cream | reduce by 20% |
| cornstarch | flour | use 1.5x weight |
| egg yolks | whole eggs | 1 whole = 1.5 yolks, less rich |
| granulated sugar | honey | reduce by 20%, adjust flavor |

### Structural Failure Triggers

| Failure | Cause | Reversible |
|---------|-------|------------|
| curdled | overheated (>85°C anglaise) | PARTIAL (strain + blend) |
| thin | undercooked, insufficient yolks | YES (cook more) |
| lumpy | starch not tempered | PARTIAL (strain) |
| skin | no covering during cooling | YES (strain) |

---

## 1.6 MERINGUE (FRENCH / SWISS / ITALIAN)

### Ingredient Roles

| Role | Function | Required |
|------|----------|----------|
| egg_whites | structure | YES |
| sugar | stability, sweetness | YES |
| acid | stability (cream of tartar) | RECOMMENDED |
| salt | flavor | OPTIONAL |

### Canonical Ratio Ranges

```
MERINGUE RATIO:
  egg_whites : sugar = 1 : 2

NUMERIC:
  egg_whites = 100g (approx 3 large)
  sugar = 180-220g (French: 180g, Italian: 220g)
  cream_of_tartar = 0.5-1g (optional)
```

### Type-Specific Rules

| Type | Process | Sugar Addition | Use Case |
|------|---------|----------------|----------|
| French | cold whip | gradual, raw | baked, folded |
| Swiss | heated whip (50°C) | heated with whites | stable, piped |
| Italian | hot syrup (118°C) | syrup stream | most stable, mousse |

### Allowed Substitutions

| Original | Substitute | Constraint |
|----------|------------|------------|
| granulated sugar | caster sugar | preferred |
| cream of tartar | lemon juice | 2x volume |
| egg whites | aquafaba | experimental, reduce sugar 10% |

### Structural Failure Triggers

| Failure | Cause | Reversible |
|---------|-------|------------|
| won't_whip | fat contamination | NO (restart) |
| grainy | sugar too fast, undissolved | NO |
| weeping | overbaked, humidity | NO |
| collapsed | underwhipped, fat contact | NO |

---

## 1.7 GANACHE

### Ingredient Roles

| Role | Function | Required |
|------|----------|----------|
| chocolate | structure, flavor | YES |
| cream | liquid, fat | YES |
| butter | shine, texture (optional) | OPTIONAL |
| glucose | stability, texture | OPTIONAL |

### Canonical Ratio Ranges

```
GANACHE RATIO BY USE:

POURABLE (sauce):
  chocolate : cream = 1 : 2

SOFT (filling):
  chocolate : cream = 1 : 1

FIRM (truffles):
  chocolate : cream = 2 : 1

WHIPPED:
  chocolate : cream = 1 : 1.5 (chill + whip)

NUMERIC (soft ganache, 200g chocolate):
  dark_chocolate (70%) = 200g, cream = 200g
  milk_chocolate = 200g, cream = 160g
  white_chocolate = 200g, cream = 120g
```

### Allowed Substitutions

| Original | Substitute | Constraint |
|----------|------------|------------|
| heavy cream | coconut cream | adjust ratio +10% cream |
| butter | cocoa butter | 1:1 |
| glucose | corn syrup | 1:1 |
| dark chocolate | milk chocolate | reduce cream 20% |

### Structural Failure Triggers

| Failure | Cause | Reversible |
|---------|-------|------------|
| seized | water contact, temp shock | YES (add warm cream) |
| split | overheated, over-stirred | YES (blend or add cream) |
| too_thin | excess cream | YES (add chocolate) |
| grainy | bloom, improper melt | PARTIAL (re-melt carefully) |

---

## 1.8 FROZEN / SEMIFREDDO

### Ingredient Roles

| Role | Function | Required |
|------|----------|----------|
| base | cream, custard, or both | YES |
| sugar | freezing point depression | YES |
| eggs | richness, structure | CONDITIONAL |
| stabilizer | texture (optional) | OPTIONAL |
| air | texture, volume | YES |

### Canonical Ratio Ranges

```
SEMIFREDDO RATIO:
  cream : meringue (or pâte à bombe) : flavor = 2 : 1 : 0.5

ICE CREAM BASE RATIO:
  dairy : sugar : fat = 5 : 1 : 1

NUMERIC (semifreddo per 500ml):
  heavy_cream = 300ml (whipped)
  egg_yolks = 60g (3 yolks)
  sugar = 100g
  flavor_base = 50-100g

NUMERIC (ice cream per 1000ml):
  milk = 500ml
  cream = 250ml
  sugar = 180g
  egg_yolks = 100g (5 yolks)
```

### Allowed Substitutions

| Original | Substitute | Constraint |
|----------|------------|------------|
| heavy cream | coconut cream | adjust sugar +10% |
| sugar | glucose/dextrose | 30% replacement max |
| egg yolks | cornstarch base | less rich, different texture |

### Structural Failure Triggers

| Failure | Cause | Reversible |
|---------|-------|------------|
| icy | insufficient fat or sugar | PARTIAL (re-churn) |
| too_soft | excess sugar or alcohol | YES (reduce sugar) |
| grainy | improper freezing, ice crystals | PARTIAL (re-churn) |
| dense | insufficient air | YES (re-whip before freezing) |

---

# 2. RATIO TOLERANCE ENVELOPES

---

## TOLERANCE SCHEMA

```
STRUCTURE:
  ratio_class: string
  ideal_ratio: object
  acceptable_deviation: percentage
  failure_threshold: percentage
  failure_symptoms: array
```

---

## 2.1 SHORTCRUST TOLERANCE

```
RatioClass: shortcrust

IDEAL:
  flour : fat : liquid = 3 : 2 : 1
  fat_percentage = 66% of flour
  liquid_percentage = 20% of flour

TOLERANCE:
  fat = ±10% (60-73% of flour)
  liquid = ±25% (15-30% of flour)

FAILURE:
  fat > 80% of flour → greasy, won't hold shape
  fat < 50% of flour → tough, not tender
  liquid > 35% of flour → tough, shrinks
  liquid < 10% of flour → crumbly, won't bind
```

---

## 2.2 LAMINATED DOUGH TOLERANCE

```
RatioClass: laminated_dough

IDEAL:
  flour : butter_block = 1 : 0.75 (puff)
  flour : butter_block = 1 : 0.55 (croissant)

TOLERANCE:
  butter_block = ±15%

FAILURE:
  butter > 100% of flour → unworkable, greasy
  butter < 40% of flour → insufficient layers
  hydration > 60% → tough, elastic
  hydration < 35% → dry, cracks
```

---

## 2.3 CHOUX TOLERANCE

```
RatioClass: choux

IDEAL:
  liquid : fat : flour : eggs = 2 : 1 : 1.2 : 2

TOLERANCE:
  eggs = ±15% (critical for rise)
  fat = ±10%

FAILURE:
  eggs < 80% of ideal → won't rise
  eggs > 120% of ideal → too wet, spreads
  flour > 130% of ideal → heavy, dense
  fat < 80% of ideal → poor structure
```

---

## 2.4 SPONGE TOLERANCE

```
RatioClass: sponge

IDEAL:
  eggs : sugar : flour = 1 : 0.8 : 0.6

TOLERANCE:
  sugar = ±15%
  flour = ±10%

FAILURE:
  flour > 80% of eggs → dense
  flour < 40% of eggs → collapsed
  sugar > 100% of eggs → crisp crust, soft inside
  sugar < 60% of eggs → dry, tasteless
```

---

## 2.5 CUSTARD TOLERANCE

```
RatioClass: custard

IDEAL (anglaise):
  dairy : yolks : sugar = 5 : 1 : 1

IDEAL (pâtissière):
  dairy : yolks : sugar : starch = 10 : 2 : 2 : 1

TOLERANCE:
  yolks = ±15%
  sugar = ±20%
  starch = ±10%

FAILURE:
  yolks < 80% of ideal → thin, won't coat
  starch < 80% of ideal (pâtissière) → runny
  starch > 120% of ideal → gluey
  sugar > 130% of ideal → cloying
```

---

## 2.6 MERINGUE TOLERANCE

```
RatioClass: meringue

IDEAL:
  egg_whites : sugar = 1 : 2

TOLERANCE:
  sugar = ±10%

FAILURE:
  sugar < 150% of whites → unstable, weeps
  sugar > 230% of whites → won't dissolve, grainy
  any fat present → won't whip (TERMINAL)
```

---

## 2.7 GANACHE TOLERANCE

```
RatioClass: ganache

IDEAL (soft):
  chocolate : cream = 1 : 1

TOLERANCE:
  cream = ±20% (adjusts firmness)

FAILURE:
  cream > 150% of chocolate → won't set
  cream < 40% of chocolate → too firm, cracks
  water contact → seize (recoverable)
```

---

## 2.8 FROZEN TOLERANCE

```
RatioClass: frozen

IDEAL:
  fat : sugar : air = balanced

TOLERANCE:
  sugar = ±15%
  fat = ±10%

FAILURE:
  sugar > 25% of total → too soft
  sugar < 12% of total → icy, hard
  fat < 8% of total → icy texture
  insufficient air incorporation → dense
```

---

# 3. TEMPERATURE CONSTRAINT ENGINE

---

## 3.1 BUTTER PLASTICITY

```
CONTEXT: Laminated doughs, shortcrust, choux

REQUIRED RANGE:
  working_temp = 14-18°C (butter plasticity zone)
  
  below_14°C → butter cracks, layers break
  above_18°C → butter softens, merges with dough

FAILURE SIGNALS:
  - butter crumbles when folded
  - butter oozes from dough edges
  - visible butter streaks (melting)

RECOVERY:
  IF too_cold:
    rest at room temp 5-10 min
    pound gently to soften
    
  IF too_warm:
    chill immediately 15-20 min
    IF butter has melted into dough → TERMINAL
```

---

## 3.2 DOUGH LAMINATION

```
CONTEXT: Puff pastry, croissant, danish

REQUIRED RANGE:
  dough_temp = 4-7°C (during rest)
  working_temp = 14-18°C (during folds)
  
  rest_between_folds = minimum 30 min at 4°C

FOLD PROTOCOL:
  fold_1: work → rest 30 min
  fold_2: work → rest 30 min
  fold_3: work → rest 60 min (minimum)
  total_folds: 4-6 depending on product

FAILURE SIGNALS:
  - dough springs back aggressively → needs more rest
  - butter visible through dough → too thin
  - dough tears → gluten overdeveloped

RECOVERY:
  IF dough_resistant:
    additional 30 min rest at 4°C
    
  IF butter_showing:
    flour lightly, chill, assess
    IF butter_mixed_in → TERMINAL
```

---

## 3.3 CHOCOLATE TEMPER

```
CONTEXT: Ganache, molded chocolate, coating

TEMPER CURVES BY TYPE:

DARK CHOCOLATE (55-70%):
  melt_to = 50-55°C
  cool_to = 27-28°C (seed point)
  work_at = 31-32°C

MILK CHOCOLATE:
  melt_to = 45-50°C
  cool_to = 26-27°C (seed point)
  work_at = 29-30°C

WHITE CHOCOLATE:
  melt_to = 40-45°C
  cool_to = 25-26°C (seed point)
  work_at = 27-28°C

FAILURE SIGNALS:
  - dull surface → out of temper
  - soft at room temp → undertempered
  - thick, won't flow → too cool
  - gray streaks → bloom (fat or sugar)

RECOVERY:
  IF out_of_temper:
    re-melt completely
    re-temper from scratch
    
  IF seized (water contact):
    add warm cream gradually → convert to ganache
    original temper use → TERMINAL
```

---

## 3.4 SUGAR STAGES

```
CONTEXT: Caramel, Italian meringue, candy, spun sugar

STAGE CHART:

THREAD (106-112°C):
  use = syrups, some sorbets
  test = drips in threads

SOFT BALL (112-116°C):
  use = fudge, fondant
  test = soft, pliable ball in water

FIRM BALL (118-120°C):
  use = Italian meringue, caramels
  test = firm ball, holds shape

HARD BALL (121-130°C):
  use = nougat, marshmallow
  test = hard ball, slightly pliable

SOFT CRACK (132-143°C):
  use = taffy, butterscotch
  test = bends, cracks

HARD CRACK (146-154°C):
  use = hard candy, spun sugar
  test = shatters

CARAMEL (160-177°C):
  light = 160-165°C (golden)
  medium = 166-171°C (amber)
  dark = 172-177°C (deep, bitter notes)

FAILURE SIGNALS:
  - crystallization → impurities, stirring, seed crystals
  - burned → exceeded 180°C
  - won't reach temp → humidity, altitude

RECOVERY:
  IF crystallized:
    add water, re-dissolve, restart
    
  IF burned:
    TERMINAL → discard
```

---

## 3.5 CUSTARD COAGULATION

```
CONTEXT: Crème anglaise, crème brûlée, quiche, flan

COAGULATION RANGES:

EGG YOLKS ALONE:
  begin = 65°C
  full_set = 70°C
  curdled = >85°C

WHOLE EGGS:
  begin = 62°C
  full_set = 68°C
  curdled = >80°C

STARCH-STABILIZED (pâtissière):
  target = 85-90°C (starch protects)
  must_reach = 85°C to deactivate amylase

BAKED CUSTARDS:
  internal_target = 77-82°C
  carryover = +3-5°C
  overbaked = >88°C (curdled texture)

FAILURE SIGNALS:
  - scrambled bits → overheated
  - thin, runny → undercooked
  - watery after cooling → overcooked, syneresis

RECOVERY:
  IF slightly_curdled:
    strain immediately
    blend with immersion blender
    texture partially restored
    
  IF fully_curdled:
    strain → use as sauce base
    original use → TERMINAL
```

---

## 3.6 CHILL / REST REQUIREMENTS

```
CONTEXT: Doughs, creams, finished desserts

MANDATORY REST PERIODS:

SHORTCRUST:
  minimum = 30 min at 4°C
  ideal = 60 min
  purpose = gluten relaxation, fat solidification

LAMINATED:
  between_folds = 30-60 min at 4°C
  before_shaping = 60+ min
  before_baking = 30 min (prevents shrinkage)

CHOUX:
  before_piping = 0 min (use immediately)
  after_baking = cool in oven (10 min, door ajar)

CUSTARDS:
  before_use = 2+ hours at 4°C
  surface_protection = plastic wrap contact

GANACHE:
  before_use = varies by type
  pourable = use warm
  soft = 2-4 hours at room temp
  firm = 4+ hours at 4°C
  whipped = 4+ hours at 4°C, then whip

FROZEN:
  before_service = -18°C storage
  tempering = -12°C for 15-30 min before serving

FAILURE SIGNALS:
  - dough springs back → insufficient rest
  - cream weeps → insufficient chill
  - ice cream too hard → not tempered

RECOVERY:
  IF insufficient_rest:
    return to chill, extend time
    
  IF frozen_too_hard:
    temper longer OR microwave 5 sec intervals
```

---

# 4. TEXTURE STACK REQUIREMENTS

---

## TEXTURE CLASSES

| Class | Definition | Examples |
|-------|------------|----------|
| CRISP | audible crunch, shatters | tuile, nougatine, caramelized sugar |
| CRUNCHY | firm bite, granular | streusel, nut brittle, cookie |
| CREAMY | smooth, coats mouth | custard, ganache, mousse |
| SOFT | yields easily | sponge, fruit, cream |
| CHEWY | resists bite | caramel, marshmallow, dried fruit |
| COLD/FROZEN | temperature-based contrast | ice cream, sorbet, granite |

---

## MINIMUM TEXTURE REQUIREMENTS

```
RULE: Every dessert must have AT LEAST 2 distinct texture classes

ACCEPTABLE COMBINATIONS:
  crisp + creamy (most common)
  crunchy + soft
  creamy + frozen
  crisp + soft + creamy (ideal)
  
REJECTED (one-note):
  creamy only
  soft only
  frozen only

VALIDATION:
  FOR EACH dessert:
    COUNT unique texture_classes
    IF count < 2:
      REJECT "TEXTURE_STACK_INSUFFICIENT"
```

---

## TEXTURE BY DESSERT ROLE

| Role | Minimum Textures | Required Classes |
|------|------------------|------------------|
| palate_reset | 2 | at least one of: crisp, cold |
| emotional_close | 2 | must include: soft or creamy |
| textural_play | 3+ | must include: crisp AND creamy |
| signature_memory | 2 | no restriction |

---

## SERVICE CONTEXT VALIDATION

```
CONTEXT: dine-in / delivery / hold

DINE-IN:
  all textures allowed
  crisp elements plated at service
  no texture compromise

DELIVERY (hold_time > 15 min):
  crisp MUST be packaged separately
  IF crisp_with_liquid → REJECT unless separated
  frozen ONLY with insulation

HOLD (buffet, catering):
  crisp degrades → plan for last-minute add
  creamy → must remain chilled
  frozen → limited to 10 min hold
```

---

## TEXTURE SURVIVAL MATRIX

| Texture | Max Hold (room temp) | Max Hold (chilled) | Delivery Safe |
|---------|---------------------|-------------------|---------------|
| crisp | 10 min | 20 min | SEPARATED ONLY |
| crunchy | 30 min | 60 min | YES |
| creamy | 60 min | 4 hours | YES (chilled) |
| soft | 2 hours | 4 hours | YES |
| chewy | 4 hours | 8 hours | YES |
| frozen | 0 min | N/A | INSULATED ONLY |

---

# 5. SWEETNESS GOVERNANCE

---

## SWEETNESS SCALE

```
SCALE: 0-10

0-2: barely sweet (savory desserts, cheese course)
3-4: lightly sweet (fruit-forward, refreshing)
5-6: balanced sweet (most desserts)
7-8: distinctly sweet (indulgent, rich)
9-10: intensely sweet (candy, confections)
```

---

## SWEETNESS CEILING BY ROLE

| Dessert Role | Maximum Sweetness | Notes |
|--------------|-------------------|-------|
| palate_reset | 4 | must refresh, not cloy |
| emotional_close | 6 | comfort without overwhelm |
| textural_play | 5 | texture is focus |
| signature_memory | 6 | restraint required |
| GLOBAL MAX | 6 | system-wide cap |

---

## MANDATORY COUNTERWEIGHTS

```
RULE: If sweetness > 4, counterweights REQUIRED

COUNTERWEIGHT CLASSES:

ACID (required):
  sources = citrus, berries, cultured dairy, fermented
  minimum = present in at least one component
  IF missing → REJECT "NO_ACID_SOURCE"

BITTER (optional but recommended):
  sources = cocoa, coffee, caramelized sugar, dark chocolate
  use_case = when sweetness 5-6
  
SALT (micro):
  amount = barely perceptible
  purpose = enhances sweetness perception
  IF detectable as salt → too much
```

---

## SWEETNESS REJECTION CONDITIONS

```
REJECT IF:

sweetness > 6:
  ERROR = "SWEETNESS_EXCEEDS_CEILING"
  FIX = reduce sugar, add acid

sweetness_is_only_dominant_axis:
  ERROR = "SWEETNESS_MONO_AXIS"
  FIX = add texture, acid, or aromatic complexity

acid_source IS NULL AND sweetness > 4:
  ERROR = "NO_ACID_COUNTERWEIGHT"
  FIX = add acid component

bitter IS NULL AND sweetness > 5 AND chocolate NOT present:
  WARNING = "CONSIDER_BITTER_ADDITION"
  severity = soft
```

---

## SWEETNESS × TEXTURE INTERACTION

```
RULE: High sweetness requires high texture contrast

IF sweetness >= 5:
  REQUIRE texture_classes >= 2
  PREFER crisp element present

IF sweetness >= 6:
  REQUIRE texture_classes >= 3
  REQUIRE crisp element
  REQUIRE acid element
```

---

# 6. PASTRY FIX DECISION TREE

---

## DIAGNOSIS ORDER (STRICT)

```
EVALUATION HIERARCHY:

1. STRUCTURE (ratio integrity)
2. RATIO (proportion violations)
3. TEMPERATURE (thermal failures)
4. TEXTURE (stack deficiencies)
5. SWEETNESS (balance failures)

RULE: A higher-tier failure BLOCKS lower-tier fixes.
RULE: Fix one tier at a time. Do not stack fixes.
```

---

## STAGE 1: STRUCTURE CHECK

```
ENTRY:
  IDENTIFY ratio_class
  LOAD structural_failure_triggers FOR ratio_class

IF structural_failure_detected:

  IF ratio_class == "choux":
    IF symptom == "collapsed":
      DIAGNOSIS = "structure_failure"
      ROOT_CAUSE = "oven_opened_early OR underbaked"
      PRIMARY_FIX = NULL
      RECOVERABLE = FALSE
      STOP
      
    IF symptom == "didn't_rise":
      DIAGNOSIS = "structure_failure"
      ROOT_CAUSE = "insufficient_eggs OR paste_not_dried"
      PRIMARY_FIX = NULL
      RECOVERABLE = FALSE
      STOP

  ELSE IF ratio_class == "meringue":
    IF symptom == "won't_whip":
      DIAGNOSIS = "structure_failure"
      ROOT_CAUSE = "fat_contamination"
      PRIMARY_FIX = {
        action: "restart",
        target: "clean_bowl_new_whites"
      }
      RECOVERABLE = FALSE
      STOP

  ELSE IF ratio_class == "sponge":
    IF symptom IN ["dense", "collapsed"]:
      DIAGNOSIS = "structure_failure"
      ROOT_CAUSE = "overmixed OR deflated"
      PRIMARY_FIX = NULL
      RECOVERABLE = FALSE
      STOP

  ELSE IF ratio_class == "laminated":
    IF symptom == "no_layers":
      DIAGNOSIS = "structure_failure"
      ROOT_CAUSE = "butter_melted_during_lamination"
      PRIMARY_FIX = NULL
      RECOVERABLE = FALSE
      STOP

ELSE:
  CONTINUE TO STAGE 2

FORBIDDEN_FIXES (Stage 1):
  - add_sugar
  - add_gelatin
  - continue_baking (if collapsed)
```

---

## STAGE 2: RATIO CHECK

```
ENTRY:
  LOAD ratio_tolerance_envelope FOR ratio_class
  COMPARE actual_ratio AGAINST tolerance

IF ratio_violation_detected:

  IF deviation_type == "excess_fat":
    DIAGNOSIS = "ratio_failure"
    ROOT_CAUSE = "fat_to_flour_ratio_exceeded"
    PRIMARY_FIX = NULL (cannot remove fat)
    RECOVERABLE = FALSE
    STOP

  IF deviation_type == "insufficient_liquid" AND ratio_class == "shortcrust":
    DIAGNOSIS = "ratio_failure"
    ROOT_CAUSE = "dry_crumbly_dough"
    PRIMARY_FIX = {
      action: "add_liquid",
      target: "ice_water",
      dosage: "1 tsp at a time"
    }
    RECOVERABLE = TRUE
    CONTINUE

  IF deviation_type == "excess_sugar" AND ratio_class == "meringue":
    DIAGNOSIS = "ratio_failure"
    ROOT_CAUSE = "sugar_not_dissolved"
    PRIMARY_FIX = NULL
    RECOVERABLE = FALSE
    STOP

  IF deviation_type == "insufficient_eggs" AND ratio_class == "choux":
    DIAGNOSIS = "ratio_failure"
    ROOT_CAUSE = "eggs_below_minimum"
    PRIMARY_FIX = {
      action: "add_egg",
      target: "beaten_egg",
      dosage: "small amounts, checking consistency"
    }
    RECOVERABLE = TRUE IF before_piping
    CONTINUE

ELSE:
  CONTINUE TO STAGE 3

FORBIDDEN_FIXES (Stage 2):
  - add_sugar_to_fix_ratio
  - add_flour_to_absorb_excess_liquid (changes structure)
  - add_fat_after_mixing_complete
```

---

## STAGE 3: TEMPERATURE CHECK

```
ENTRY:
  LOAD temperature_constraints FOR ratio_class
  EVALUATE symptom AGAINST thermal_failures

IF temperature_failure_detected:

  IF symptom == "seized" AND ratio_class == "ganache":
    DIAGNOSIS = "temperature_failure"
    ROOT_CAUSE = "water_contact OR temp_shock"
    PRIMARY_FIX = {
      action: "add",
      target: "warm_cream",
      dosage: "small amounts while whisking"
    }
    RECOVERABLE = TRUE
    STOP

  IF symptom == "curdled" AND ratio_class == "custard":
    DIAGNOSIS = "temperature_failure"
    ROOT_CAUSE = "exceeded_coagulation_temp"
    PRIMARY_FIX = {
      action: "strain_and_blend",
      target: "immersion_blender"
    }
    RECOVERABLE = PARTIAL
    STOP

  IF symptom == "butter_leaked" AND ratio_class == "laminated":
    DIAGNOSIS = "temperature_failure"
    ROOT_CAUSE = "butter_too_warm_during_lamination"
    PRIMARY_FIX = NULL
    RECOVERABLE = FALSE
    STOP

  IF symptom == "raw_center" AND ratio_class IN ["sponge", "choux"]:
    DIAGNOSIS = "temperature_failure"
    ROOT_CAUSE = "oven_too_hot_or_underbaked"
    PRIMARY_FIX = {
      action: "adjust_technique",
      target: "lower_temp_extend_time"
    }
    RECOVERABLE = TRUE IF not_collapsed
    CONTINUE

ELSE:
  CONTINUE TO STAGE 4

FORBIDDEN_FIXES (Stage 3):
  - add_gelatin_to_fix_custard_first
  - microwave_to_recover
  - increase_oven_temp_to_compensate
```

---

## STAGE 4: TEXTURE CHECK

```
ENTRY:
  COUNT texture_classes IN dessert
  EVALUATE texture_survival FOR service_context

IF texture_failure_detected:

  IF texture_count < 2:
    DIAGNOSIS = "texture_failure"
    ROOT_CAUSE = "insufficient_texture_stack"
    PRIMARY_FIX = {
      action: "add",
      target: "crisp_element",
      specific_options: ["tuile", "streusel", "caramelized_nuts"]
    }
    RECOVERABLE = TRUE
    CONTINUE

  IF symptom == "crisp_degraded":
    DIAGNOSIS = "texture_failure"
    ROOT_CAUSE = "hold_time_exceeded OR packaging_failure"
    PRIMARY_FIX = {
      action: "replace",
      target: "fresh_crisp_element"
    }
    RECOVERABLE = TRUE
    CONTINUE

  IF symptom == "frozen_too_hard":
    DIAGNOSIS = "texture_failure"
    ROOT_CAUSE = "insufficient_tempering"
    PRIMARY_FIX = {
      action: "temper",
      target: "raise_to_-12C",
      time: "15-30 min"
    }
    RECOVERABLE = TRUE
    CONTINUE

ELSE:
  CONTINUE TO STAGE 5

FORBIDDEN_FIXES (Stage 4):
  - add_sauce_to_mask_texture_failure
  - serve_without_texture_contrast
```

---

## STAGE 5: SWEETNESS CHECK

```
ENTRY:
  EVALUATE sweetness_level
  CHECK counterweight_presence

IF sweetness_failure_detected:

  IF sweetness > 6:
    DIAGNOSIS = "sweetness_failure"
    ROOT_CAUSE = "sweetness_exceeds_ceiling"
    PRIMARY_FIX = {
      action: "add",
      target: "acid",
      specific_options: ["citrus_coulis", "creme_fraiche", "berry_compote"]
    }
    SECONDARY_FIX = {
      action: "add",
      target: "salt",
      dosage: "micro"
    }
    RECOVERABLE = TRUE
    STOP

  IF acid_source IS NULL AND sweetness > 4:
    DIAGNOSIS = "sweetness_failure"
    ROOT_CAUSE = "no_acid_counterweight"
    PRIMARY_FIX = {
      action: "add",
      target: "acid_element"
    }
    RECOVERABLE = TRUE
    STOP

  IF sweetness_is_only_axis:
    DIAGNOSIS = "sweetness_failure"
    ROOT_CAUSE = "one_dimensional_dessert"
    PRIMARY_FIX = {
      action: "add",
      target: "texture_or_aromatic_complexity"
    }
    RECOVERABLE = TRUE
    STOP

ELSE:
  DIAGNOSIS = NULL
  DESSERT_VALID = TRUE

FORBIDDEN_FIXES (Stage 5):
  - add_more_sugar
  - add_whipped_cream_plain (increases sweetness)
  - mask_with_chocolate_sauce (increases sweetness)
```

---

## OUTPUT FORMAT

```json
{
  "diagnosis": {
    "stage": "integer (1-5)",
    "failure_type": "string",
    "root_cause": "string",
    "ratio_class": "string"
  },
  "primary_fix": {
    "action": "string",
    "target": "string",
    "dosage": "string | null",
    "specific_options": ["string"] | null
  },
  "secondary_fix": "FixAction | null",
  "forbidden_fixes": ["string"],
  "recoverable": "boolean",
  "terminal": "boolean"
}
```

---

# GLOBAL RULES

---

## PREFERENCE OVERRIDE PROHIBITION

```
RULE: User preference NEVER overrides ratio.

IF user_requests:
  "less sugar in meringue" → ALLOWED within tolerance
  "no eggs in choux" → REJECTED (structural requirement)
  "extra butter in laminated" → REJECTED if > tolerance
  "skip acid in dessert" → REJECTED (counterweight required)

RESPONSE PATTERN:
  "This ratio cannot be modified without structural failure.
   [Alternative approach if available]."
```

---

## SUGAR FIX PROHIBITION

```
RULE: Sugar is NEVER the first fix.

FORBIDDEN:
  - add_sugar to fix texture
  - add_sugar to fix structure
  - add_sugar to fix temperature failure
  - add_sugar to "balance" flavor

ALLOWED:
  - sugar AS PART OF acid counterweight (e.g., sweetened coulis)
  - sugar in designated sweetness_fix stage only
```

---

## GELATIN RESTRICTION

```
RULE: Gelatin is RESTRICTED, not default.

ALLOWED USES:
  - mousse stabilization (declared in ratio)
  - panna cotta (declared in ratio)
  - mirror glaze (required)

FORBIDDEN AS FIX:
  - "add gelatin" to fix loose custard FIRST
  - gelatin to salvage structural failure
  - gelatin without declared intention

IF gelatin_proposed:
  CHECK ratio_class.allows_gelatin
  IF FALSE → REJECT
  IF TRUE → ALLOW only after ratio/temp fixes exhausted
```

---

## REVERSIBILITY PRINCIPLE

```
RULE: Prefer reversible fixes.

PRIORITY:
  1. Fixes that don't add new ingredients
  2. Fixes that add small quantities
  3. Fixes that can be undone (chill, rest)
  4. Fixes that transform (ganache from seized chocolate)

AVOID:
  - Fixes that fundamentally change the dessert
  - Fixes that mask rather than correct
  - Fixes that compound the problem
```

---

## TERMINAL STATE DECLARATION

```
RULE: If structure fails irreversibly, mark as TERMINAL.

TERMINAL CONDITIONS:
  - collapsed sponge
  - melted butter in laminated dough
  - fat-contaminated meringue
  - fully curdled custard
  - burned caramel/sugar
  - overworked shortcrust

TERMINAL RESPONSE:
  {
    "recoverable": FALSE,
    "terminal": TRUE,
    "action": "restart_or_repurpose",
    "repurpose_options": ["list if applicable"]
  }

REPURPOSE EXAMPLES:
  - collapsed sponge → trifle layers
  - overworked shortcrust → crumble topping
  - curdled custard → sauce base
  - failed ganache → baking ingredient
```

---

**END OF PASTRY RATIO ENGINE**

Ratio Classes: 8  
Temperature Constraints: 6  
Texture Classes: 6  
Fix Stages: 5  
Global Rules: 5
