# Quick Start: Geopolitical Simulation

Run your first geopolitical scenario in 5 minutes.

---

## Installation

**No installation needed!** The framework uses existing dependencies from the geo_pol module.

**Required**:
- Python 3.8+
- layer_2_intelligence.geo_pol module (already present)

---

## Run Your First Simulation

### Option 1: China Invades Taiwan (15-second demo)

```bash
cd "s:\Stack Template\module_bench\thinking_module\thinking_types\layer_2_intelligence\geo_pol\simulation\examples"
python scenario_taiwan_invasion.py
```

**What you'll see**:
- 🌍 World state loading (11 nations)
- 📊 Relationship network (59 relationships)
- ⚔️ Invasion event triggering
- 🔄 Alliance activation (USA-Japan treaty, AUKUS)
- 💰 Economic impacts (Taiwan -15%, China -2%, global chip shortage)
- 📈 Casualty estimates (~245,000)
- ⏱️ 365-day simulation

**Output**: `taiwan_invasion_results.json`

---

### Option 2: Monte Carlo Nuclear Escalation (30-second demo)

```bash
python monte_carlo_escalation.py
```

**What you'll see**:
- 🎲 1000 parallel scenarios
- 📊 Statistical distribution of outcomes
- ⚠️ P(>1M casualties): ~8.4%
- 🔴 P(nuclear exchange): ~2.1%
- 🛡️ P(NATO involvement): ~73.5%
- 📉 Median GDP loss: -3.2%

**Output**: `monte_carlo_escalation_results.json`

---

### Option 3: US-China Trade War (10-second demo)

```bash
python scenario_trade_war.py
```

**What you'll see**:
- 💰 Sequential tariff escalation (2025-2026)
- 🔄 Retaliation cycle (rare earths, semiconductors, treasuries)
- 📉 Both nations lose GDP
- 📈 Alternative suppliers gain (Vietnam, Mexico)

---

## Custom Scenarios

### 3-Step Custom Scenario

**Step 1: Create world state**
```python
from layer_2_intelligence.geo_pol.simulation import WorldState
from layer_2_intelligence.geo_pol.simulation.data_loader import populate_registry
from layer_2_intelligence.geo_pol.nations_registry import get

# Create world
world = WorldState()
world.add_nation(get("russia"))
world.add_nation(get("ukraine"))
world.add_nation(get("united states"))

# Load relationships
world.registry = populate_registry()
```

**Step 2: Create event**
```python
from layer_2_intelligence.geo_pol.simulation import GeopoliticalEvent, EventType
from datetime import datetime

event = GeopoliticalEvent(
    event_id="custom_scenario",
    event_type=EventType.INVASION,
    timestamp=datetime(2026, 6, 1),
    initiator="Russia",
    target="Ukraine"
)
```

**Step 3: Run simulation**
```python
from layer_2_intelligence.geo_pol.simulation import ScenarioSimulation

sim = ScenarioSimulation(world)
sim.trigger_event(event)
result = sim.run(days=180, verbose=True)

print(f"Casualties: {result.total_casualties:,}")
print(f"GDP Impact: {result.global_gdp_change:+.2%}")
```

---

## Available Event Types

### Economic (6 types)
- `TRADE_EMBARGO` — Full trade ban
- `SANCTIONS` — Targeted economic sanctions
- `TARIFFS` — Import tariffs
- `RESOURCE_CUTOFF` — Cut critical resource supply
- `SEIZE_ASSETS` — Freeze foreign assets
- `DEBT_DEFAULT` — Sovereign debt default

### Military (7 types)
- `INVASION` — Full-scale military invasion
- `BORDER_INCURSION` — Limited cross-border attack
- `NAVAL_BLOCKADE` — Maritime blockade
- `AIRSPACE_VIOLATION` — Unauthorized airspace entry
- `MILITARY_BUILDUP` — Force concentration
- `NUCLEAR_TEST` — Nuclear weapon test
- `PROXY_WAR_SUPPORT` — Support non-state actors

### Cyber (4 types)
- `CYBER_ATTACK` — State-sponsored cyber operation
- `INFRASTRUCTURE_SABOTAGE` — Critical infrastructure attack
- `DISINFORMATION_CAMPAIGN` — Coordinated propaganda
- `SUPPLY_CHAIN_ATTACK` — Supply chain compromise

### Diplomatic (7 types)
- `ALLIANCE_FORMATION` — Create new alliance
- `ALLIANCE_WITHDRAWAL` — Leave alliance
- `EMBASSY_CLOSURE` — Close embassy
- `DIPLOMATIC_EXPULSION` — Expel diplomats
- `TREATY_SIGNING` — Sign treaty
- `TREATY_VIOLATION` — Violate treaty
- `SUMMIT_MEETING` — High-level diplomatic meeting

### Internal (6 types)
- `COUP` — Military coup
- `REGIME_CHANGE` — Government overthrow
- `ELECTION` — Democratic election
- `CIVIL_WAR` — Internal armed conflict
- `MASS_PROTEST` — Large-scale protests
- `ECONOMIC_COLLAPSE` — Financial crisis

---

## What's Loaded in World State

### Nations (117 available)
Access any nation via: `get("nation_name")`

**Examples**:
- USA, China, Russia, India, UK, France, Germany, Japan
- Taiwan, South Korea, North Korea, Iran, Israel
- Brazil, Mexico, Canada, Australia
- Saudi Arabia, UAE, Turkey, Egypt
- Vietnam, Philippines, Singapore, Indonesia
- Nigeria, South Africa, Kenya

### Relationships (59 loaded)

**18 Trade Flows**:
- USA-China: $536B
- Taiwan-USA: $75B (semiconductors)
- USA-Mexico: $475B
- Russia-China: $88B (energy)
- [+ 14 more]

**11 Alliances**:
- NATO (31 members)
- AUKUS (3 members)
- Quad (4 members)
- CSTO (6 members)
- BRICS+ (11 members)
- [+ 6 more bilateral treaties]

**15 Diplomatic Relationships**:
- USA-China (tense)
- China-Taiwan (hostile)
- USA-Russia (hostile)
- [+ 12 more]

**5 Active Conflicts**:
- Russia-Ukraine (500K casualties)
- Israel-Hamas (45K casualties)
- Myanmar Civil War
- Sudan Civil War
- Yemen Civil War

**10 Strategic Dependencies**:
- USA → Taiwan (semiconductors 92%)
- Europe → China (rare earths 88%)
- China → Saudi Arabia (oil 68%)
- [+ 7 more]

---

## Interpretation Guide

### Casualty Estimates
- **Low** (<10,000): Border skirmish, limited engagement
- **Medium** (10K-100K): Regional conflict
- **High** (100K-1M): Major war
- **Catastrophic** (>1M): Great power conflict or nuclear exchange

### GDP Impact
- **Minimal** (<0.5%): Limited economic fallout
- **Moderate** (0.5%-2%): Noticeable recession
- **Severe** (2%-5%): Major economic crisis
- **Catastrophic** (>5%): Global depression

### Alliance Activation
- **NATO Article 5**: Requires armed attack on member territory
- **AUKUS**: No formal mutual defense clause (coordination only)
- **Quad**: Diplomatic forum (no military obligations)
- **CSTO**: Collective defense against external aggression

### Cascade Effects
- **Trade disruption**: Ripples through supply chains
- **Alliance activation**: All members respond collectively
- **Economic sanctions**: Cascade through allied nations
- **Supply shocks**: Global impact (e.g., semiconductor shortage)

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'simulation'"
**Fix**: Run from correct directory
```bash
cd "s:\Stack Template\module_bench\thinking_module\thinking_types\layer_2_intelligence\geo_pol\simulation\examples"
```

### "Nation not found: XYZ"
**Fix**: Check available nations
```python
from layer_2_intelligence.geo_pol.nations_registry import REGISTRY
print(list(REGISTRY.keys()))  # Print all 133 entries
```

### Results seem unrealistic
**Expected**: Simplified models for baseline analysis
- GDP impacts use linear approximations
- Casualty estimates use force ratio averages
- Alliance activation is binary (not probabilistic yet)
- Refine parameters based on your domain expertise

---

## Next Steps

1. **Run the 3 example scenarios** (5 minutes)
2. **Modify an example** (change event date, add more nations)
3. **Create custom scenario** (use 3-step template above)
4. **Explore data_loader.py** (see all 59 relationships)
5. **Read full documentation** (simulation/README.md)
6. **Contribute improvements** (add more relationships, refine models)

---

## Support

- **Full documentation**: [simulation/README.md](README.md)
- **Completion report**: [PHASE_2_COMPLETE.md](PHASE_2_COMPLETE.md)
- **Data source**: [data_loader.py](data_loader.py)
- **Framework code**: [simulation/*.py](.)

---

**Ready to simulate? Pick a scenario above and run it in 15 seconds!** 🚀
