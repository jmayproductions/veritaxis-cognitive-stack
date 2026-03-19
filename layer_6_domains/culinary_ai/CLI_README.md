# YES_CHEF Command Line Interface

A professional command-line tool for culinary intelligence - recipe generation, dish diagnosis, menu engineering, and pastry ratios.

## Installation

The CLI is part of the YES_CHEF package. Requires Python 3.9+ with dependencies:

```bash
pip install click rich
```

## Usage

### Quick Start

```bash
python cli.py --help              # Show all commands
python cli.py show cuisines       # List available cuisines
python cli.py show symptoms       # List dish symptoms
```

### Commands

#### 1. Fix My Dish 🔧

Diagnose and fix failing dishes with surgical precision.

```bash
# Basic diagnosis
python cli.py fix -s flat -c italian

# Multiple symptoms
python cli.py fix -s flat -s muddy -c thai

# With cooking technique
python cli.py fix -s tough -c french --technique saute
```

**Available Symptoms:**
- Balance: `flat`, `too_heavy`, `too_sharp`, `muddy`
- Texture: `dry`, `mushy`, `tough`, `undercooked`, `overcooked`
- Seasoning: `bland`, `one_note`, `harsh`, `unbalanced`

**Example Output:**
```
🎯 Analysis
Diagnosis: balance / too_flat / missing_acid_or_bitter
Explanation: Flatness comes from missing acid or bitter.

✅ PRIMARY FIX
  Action: add
  Target: acid
  Options: lemon, vinegar, wine
  Dosage: micro
  Urgency: immediate

💡 SECONDARY FIX
  Action: add
  Target: bitter
  Options: herbs, greens
  Dosage: small

❌ DO NOT
  • add_salt_first
  • add_fat
```

#### 2. Menu Compilation 📋

Compile complete menus with taste progression and balance analysis.

```bash
# Create a bar menu
python cli.py menu --style bar_menu --cuisine greek --dishes 8

# Fine dining tasting menu
python cli.py menu -s tasting -c french -d 12 --occasion fine_dining

# Fast casual
python cli.py menu -s fast_casual -c mexican -d 6
```

**Menu Styles:**
- `tasting` - Multi-course progression menu
- `a_la_carte` - Individual dish selection
- `prix_fixe` - Fixed price multi-course
- `bar_menu` - Small plates for drinking
- `fast_casual` - Quick service menu
- `family_style` - Shared large-format dishes

**Example Output:**
```
✅ Menu: Greek Bar Menu
Overall Score: 61/100
Dishes: 6

Menu Structure
┏━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┓
┃ Section      ┃ Dishes ┃ Examples          ┃
┡━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━┩
│ Small Plates │      4 │ Spanakopita, Feta │
│ Shareables   │      2 │ Lamb Skewers      │
└──────────────┴────────┴───────────────────┘

Balance Analysis:
  Progression Score: 8/10
  Reset Dish: ❌ No
  Dominant: umami
  Missing: sweet, heat, bitter, funk

Prep Overlaps:
  • olive oil (used in 6 dishes)
  • lemon (used in 12 dishes)
```

#### 3. Pastry Ratios 🍰

Generate precise pastry recipes with temperature gates and timing.

```bash
# Basic shortcrust
python cli.py pastry --ratio shortcrust --yield 500

# Choux pastry (eclairs, profiteroles)
python cli.py pastry -r choux -y 800

# Sweeter version
python cli.py pastry -r sponge -y 600 --sweetness 8
```

**Available Ratios:**
- `shortcrust` - 3:2:1 (flour:butter:liquid) - Tarts, pies
- `laminated` - 1:1:0.5 (flour:butter:water) - Croissants, puff pastry
- `choux` - 1:1:2:3 (butter:water:flour:eggs) - Eclairs, profiteroles
- `sponge` - 1:1:1 (eggs:sugar:flour) - Genoise, cakes
- `custard` - 1:2:4 (eggs:sugar:milk) - Pastry cream, creme brulee
- `meringue` - 2:1 (sugar:egg whites) - Swiss, French, Italian
- `ganache` - 1:1 (chocolate:cream) - Truffles, glazes
- `frozen` - 5:3:1 (milk:cream:sugar) - Ice cream, gelato

**Example Output:**
```
Recipe: Pâte à Choux
Ratio Class: choux
Target Yield: 800g

    Ingredients (by ratio)     
┏━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━┓
┃ Ingredient ┃ Weight ┃ Ratio ┃
┡━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━┩
│ Water      │   114g │   1.0 │
│ Butter     │   114g │   1.0 │
│ Flour      │   228g │   2.0 │
│ Eggs       │   342g │   3.0 │
└────────────┴────────┴───────┘

Temperature Gates:
  • bake_high: 400-450°F
    Under: won't puff, pale. Over: burns before cooked

Critical Timing:
  • boil water completely
  • cook flour 2-3 min
  • cool before eggs
```

#### 4. Palate Calibration 👅

Start a palate profiling session.

```bash
# Interactive calibration
python cli.py calibrate --interactive

# Different depths
python cli.py calibrate -d comprehensive
python cli.py calibrate -d quick
```

**Calibration Depths:**
- `quick` - 5 questions, basic profile
- `standard` - 10 questions, balanced profile
- `comprehensive` - 20 questions, detailed profile

#### 5. Recipe Generation 👨‍🍳

Generate recipes from culinary intent.

```bash
# Basic protein dish
python cli.py generate --dish protein --cuisine thai

# With palate intensity
python cli.py generate -d dessert -c french --palate 8
```

**Dish Types:**
- `protein` - Meat, fish, seafood
- `vegetable` - Vegetable-forward dishes
- `grain` - Rice, pasta, grains
- `soup` - Soups, broths, stews
- `sauce` - Sauces, condiments
- `dessert` - Sweets, pastries

#### 6. Resource Lists 📚

Show available options for various resources.

```bash
python cli.py show cuisines    # List supported cuisines
python cli.py show symptoms    # List dish symptoms
python cli.py show styles      # List menu styles
python cli.py show ratios      # List pastry ratios
python cli.py show skills      # List skill tiers
```

## Examples

### Real-World Scenarios

**Scenario 1: Fix a failing sauce**
```bash
python cli.py fix -s flat -s too_heavy -c french --technique reduction
```
Result: Add acid (white wine, lemon) in micro amounts. Do not add cream first.

**Scenario 2: Design a wine bar menu**
```bash
python cli.py menu --style bar_menu --cuisine italian --dishes 10
```
Result: 10-dish Italian bar menu with small plates, optimal for wine pairing.

**Scenario 3: Scale a tart recipe**
```bash
python cli.py pastry --ratio shortcrust --yield 1200
```
Result: Precise ingredient weights for 1200g of pâte brisée.

**Scenario 4: Create profiteroles**
```bash
python cli.py pastry -r choux -y 500
python cli.py pastry -r custard -y 300
python cli.py pastry -r ganache -y 200
```
Result: Complete recipes for choux shells, filling, and chocolate glaze.

## Tips & Best Practices

### Diagnosis
- Start with most obvious symptoms first
- Include cooking method for more precise fixes
- Multiple symptoms give better diagnosis

### Menus
- Bar menus work best with 6-10 dishes
- Tasting menus need 8-14 courses for proper progression
- Consider prep overlaps to reduce mise en place

### Pastry
- Always scale by weight, never volume
- Follow temperature gates strictly
- Timing matters more than ingredients

### Workflow
```bash
# 1. Check available options
python cli.py show cuisines

# 2. Design menu
python cli.py menu -s bar_menu -c greek -d 8

# 3. Fix issues during service
python cli.py fix -s flat -c greek

# 4. Generate pastry for dessert
python cli.py pastry -r sponge -y 500
```

## Advanced Usage

### Chaining Commands (PowerShell)
```powershell
# Generate menu and save to file
python cli.py menu -s tasting -c french -d 12 > menu.txt

# Check multiple symptoms
$symptoms = @("flat", "muddy", "boring")
foreach ($s in $symptoms) {
    python cli.py fix -s $s -c italian
}
```

### Scripting
```python
# Import as module
from cli import chef

# Use programmatically
result = chef.diagnose_dish(
    symptoms=['flat', 'muddy'],
    cuisine=CuisineAnchor.ITALIAN
)
```

## Troubleshooting

**Command not found:**
```bash
# Use full Python path
python S:\Stack Template\Modules\yes_chef\cli.py --help
```

**Import errors:**
```bash
# Ensure you're in the right directory
cd "S:\Stack Template\Modules\yes_chef"
python cli.py --help
```

**Invalid cuisine/style:**
```bash
# Check valid options first
python cli.py show cuisines
python cli.py show styles
```

## Version

CLI Version: 1.2.0
YES_CHEF Core: 1.1.0

## Support

For issues or feature requests, refer to the main YES_CHEF documentation.

---

**Pro tip:** Use `python cli.py show <resource>` before any command to see all available options.
