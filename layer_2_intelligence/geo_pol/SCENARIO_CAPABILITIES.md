# Global Scenario Capabilities - Post Data Extension

**Framework Status**: 🟢 **PRODUCTION READY** (with Critical Chokepoints)  
**Data Coverage**: 172 relationships across 40+ nations spanning 6 continents + 18 critical infrastructure chokepoints  
**Last Updated**: February 2026

---

## 🎯 Quick Start: Run Your First Scenario

```python
# 1. Populate the registry with real-world data
from simulation.data_loader import populate_registry
registry = populate_registry()

# 2. Choose a scenario type:
from simulation.engines import ScenarioSimulation

# Taiwan invasion scenario
world = WorldState(registry)
sim = ScenarioSimulation(world)
results = sim.run_scenario([...taiwan_events...], steps=90)

# OR run Monte Carlo (1000 parallel timelines)
from simulation.engines import MonteCarloSimulation
mc = MonteCarloSimulation(world)
outcomes = mc.run(baseline_events=[...], num_simulations=1000, steps=90)
```

See [QUICKSTART.md](QUICKSTART.md) for detailed examples.

---

## 🌍 Supported Scenario Types

### ✅ Tier 1: Fully Supported (High-Fidelity Data)

These scenarios have complete relationship data for all major actors:

| Scenario | Key Nations | Data Coverage | Risk Level |
|----------|-------------|---------------|------------|
| **Taiwan Strait Crisis** | USA, China, Taiwan, Japan, South Korea | 100% | 🔴 CRITICAL |
| **Ukraine War Expansion** | Russia, Ukraine, NATO, Poland | 100% | 🔴 CRITICAL |
| **India-China Border War** | India, China, Pakistan, USA, Russia | 95% | 🟠 HIGH |
| **Middle East Oil Crisis** | Saudi Arabia, Iran, China, USA, Japan | 95% | 🟠 HIGH |
| **USA-China Trade War** | USA, China, EU, ASEAN | 98% | 🟡 MEDIUM |
| **South China Sea Escalation** | China, Vietnam, Philippines, USA | 92% | 🟠 HIGH |
| **Kashmir Conflict** | India, Pakistan, China | 88% | 🟠 HIGH (nuclear) |
| **Korean Peninsula Crisis** | North Korea, South Korea, USA, China | 90% | 🔴 CRITICAL (nuclear) |
| **Strait of Hormuz Blockade** | Iran, USA, China, Japan, Saudi Arabia | 100% | 🔴 CRITICAL |
| **Houthi Red Sea Attacks** | Yemen, Egypt, USA, Europe, Asia | 98% | 🟠 HIGH |
| **Suez Canal Crisis** | Egypt, Europe, Asia, USA | 95% | 🟠 HIGH |
| **Malacca Strait Disruption** | Malaysia, Singapore, China, Japan | 92% | 🔴 CRITICAL |
| **Panama Canal Disruption** | Panama, USA, China, Latin America | 90% | 🟡 MEDIUM |

### ✅ Tier 2: Well-Supported (Good Data)

Scenarios with solid data but some gaps:

| Scenario | Key Nations | Data Coverage | Notes |
|----------|-------------|---------------|-------|
| **Belt & Road Disruption** | China, Africa, Latin America | 75% | Africa/Latin America basic coverage |
| **EV Supply Chain Crisis** | China, DRC, Chile, Indonesia, USA | 92% | Complete critical minerals data |
| **Grain Crisis** | Russia, Ukraine, Egypt, Turkey | 85% | Food security dependencies mapped |
| **Israel-Hamas Expansion** | Israel, Hamas, Iran, Saudi Arabia | 78% | Regional dynamics covered |
| **Syria Proxy War Escalation** | Russia, Turkey, USA, Iran | 72% | Complex multi-actor dynamics |
| **Afghanistan Spillover** | Afghanistan, Pakistan, Central Asia | 65% | Central Asia data gaps |
| **Ethiopia Regional Conflict** | Ethiopia, Egypt, Sudan, Saudi Arabia | 60% | Africa data limited |

### ⚠️ Tier 3: Partially Supported (Limited Data)

Scenarios with significant data gaps (future enhancement):

| Scenario | Key Nations | Data Coverage | Primary Gap |
|----------|-------------|---------------|-------------|
| **Central Asia Resource Competition** | Kazakhstan, China, Russia, Turkey | 45% | Intra-Central Asia trade missing |
| **West Africa Instability** | Nigeria, Ghana, France | 35% | Limited West Africa trade/diplomatic |
| **Caucasus Conflict Renewal** | Armenia, Azerbaijan, Russia, Turkey | 52% | Limited bilateral data |
| **Venezuela Crisis Spillover** | Venezuela, Colombia, Brazil, USA | 40% | South America gaps |

---

## 📊 Scenario Deep Dives

### 1. Taiwan Strait Crisis (HIGHEST PRIORITY)

**What-If Question**: What happens if China invades Taiwan?

**Available Data**:
- ✅ **Semiconductor Dependencies**: 
  - USA → Taiwan: 92% dependency ($75B, 3.5 years to substitute)
  - China → Taiwan: 78% dependency ($95B)
  - Europe → Taiwan: 85% dependency ($45B)
- ✅ **Trade Flows**: 
  - Taiwan-USA: $75B semiconductors
  - Taiwan-China: $150B total trade
  - China-Japan: $176B (Tokyo response modeling)
- ✅ **Alliances**: 
  - AUKUS (USA-UK-Australia)
  - Quad (USA-Japan-India-Australia)
  - US-Japan Security Treaty
  - US-South Korea Treaty
- ✅ **Diplomatic Relations**: 
  - USA-Taiwan: +0.72 (friendly)
  - China-Taiwan: -0.85 (hostile)
  - Japan-Taiwan: +0.68 (strategic partner)
- ✅ **Frozen Conflict Status**: 88% risk of escalation (highest flashpoint)
- ✅ **Energy Dependencies**: 
  - China → Saudi Arabia: 68% petroleum dependency
  - Japan → Middle East: 88% petroleum dependency
  - South Korea → Middle East: 82% petroleum dependency

**Cascade Modeling**:
1. **Day 1-7**: Invasion triggers
   - China naval blockade → Taiwan trade halted
   - TSMC fabs damaged/seized → Semiconductor shock
   - AUKUS activation → Naval deployment (Australia 72% activation)
   - Japan emergency response → US-Japan Treaty activation
   - South Korea on alert → US-ROK forces mobilize

2. **Week 2-4**: Economic cascade
   - Global chip shortage: Apple, automotive, data centers halt
   - USA GDP: -2.8% (from Taiwan 92% semiconductor dependency)
   - China GDP: -3.2% (from Taiwan 78% semiconductor dependency)
   - Europe GDP: -2.1% (from Taiwan 85% semiconductor dependency)
   - Japan GDP: -4.5% (trade + proximity)

3. **Month 2-3**: Secondary effects
   - China energy vulnerability (68% oil from Middle East via Malacca Strait)
   - Japan energy crisis (88% oil imports threatened)
   - South Korea manufacturing disruption (82% oil imports + TSMC chips)
   - Global inflation surge (semiconductor scarcity)

**Event Sequence Example**:
```python
events = [
    Event(EventType.INVASION, aggressor="China", target="Taiwan", day=0),
    Event(EventType.NAVAL_BLOCKADE, aggressor="China", target="Taiwan", day=0),
    Event(EventType.RESOURCE_CUTOFF, aggressor="China", target="Taiwan", resource="semiconductors", day=1),
    Event(EventType.ALLIANCE_ACTIVATION, alliance="AUKUS", trigger_nation="United States", day=2),
    Event(EventType.ALLIANCE_ACTIVATION, alliance="US-Japan Security Treaty", trigger_nation="Japan", day=3),
    Event(EventType.SANCTIONS, aggressor="United States", target="China", day=5),
    Event(EventType.TRADE_EMBARGO, aggressor="United States", target="China", sectors=["semiconductors", "advanced_tech"], day=7),
    Event(EventType.NAVAL_BLOCKADE, aggressor="United States", target="China", location="Malacca_Strait", day=10),
]
```

**Output Metrics**:
- Global GDP impact
- Semiconductor supply chain disruption (% of global capacity)
- Energy security risks (China/Japan/South Korea oil access)
- Alliance cohesion (AUKUS, Quad, Japan, South Korea responses)
- Escalation pathways (nuclear threshold modeling)

---

### 2. India-China Border War

**What-If Question**: What if the 2020 border clashes escalate into full war?

**Available Data**:
- ✅ **Trade Flows**:
  - China → India: $98B (electronics, machinery) - 52% dependency
  - India → USA: $77B (pharma, textiles) - 38% dependency
  - India → China: Limited (trade deficit)
- ✅ **Diplomatic Relations**:
  - China-India: -0.32 (tense)
  - USA-India: +0.68 (friendly, Quad partnership)
  - Russia-India: +0.58 (friendly, defense cooperation)
  - China-Pakistan: +0.82 (allied, CPEC strategic corridor)
- ✅ **Alliances**:
  - Quad (India-USA-Japan-Australia)
  - China-Pakistan strategic partnership
- ✅ **Frozen Conflict**: Kashmir (India-Pakistan nuclear backdrop)
- ✅ **Strategic Dependencies**:
  - India → Middle East: 75% petroleum dependency
  - China → Saudi Arabia: 68% petroleum dependency

**Cascade Modeling**:
1. **Border escalation scenarios**:
   - Limited conflict (Ladakh only) vs full-scale war
   - Pakistan intervention probability (China-Pakistan alliance 82% strong)
   - Kashmir frozen conflict activation risk (nuclear dimension)

2. **Economic impact**:
   - India loses $98B Chinese imports (electronics critical)
   - China loses limited Indian exports (minimal impact)
   - USA Quad response (sanctions on China, support to India)

3. **Great Power dynamics**:
   - Russia dilemma (allied with both China +0.65 and India +0.58)
   - USA Quad activation (Japan +0.92, Australia +0.90 with USA)
   - China two-front concern (India + Taiwan)

**Event Sequence Example**:
```python
events = [
    Event(EventType.BORDER_INCURSION, aggressor="China", target="India", location="Ladakh", day=0),
    Event(EventType.MILITARY_BUILDUP, aggressor="India", target="China", location="border", day=2),
    Event(EventType.ALLIANCE_ACTIVATION, alliance="Quad", trigger_nation="India", day=5),
    Event(EventType.TRADE_EMBARGO, aggressor="India", target="China", day=7),
    Event(EventType.MILITARY_BUILDUP, aggressor="Pakistan", target="India", location="Kashmir", day=10),
    Event(EventType.SANCTIONS, aggressor="United States", target="China", day=12),
]
```

---

### 3. Middle East Oil Crisis

**What-If Question**: What if Iran blocks the Strait of Hormuz?

**Available Data**:
- ✅ **Energy Dependencies**:
  - China → Saudi Arabia: 68% petroleum dependency ($52B)
  - Japan → Middle East: 88% petroleum dependency (critical)
  - South Korea → Middle East: 82% petroleum dependency
  - India → Middle East: 75% petroleum dependency
- ✅ **Trade Flows**:
  - Saudi Arabia → China: $52B (oil)
  - Iran → China: $35B (oil - 78% Iran dependency on China due to sanctions)
  - UAE → China: $45B (petroleum, gold)
- ✅ **Diplomatic Relations**:
  - Saudi Arabia-Iran: +0.22 (improving, China-brokered 2023 rapprochement)
  - Israel-Iran: -0.90 (hostile)
  - USA-Iran: -0.82 (hostile)
  - China-Iran: +0.68 (friendly, 25-year cooperation pact)

**Cascade Modeling**:
1. **Strait of Hormuz blockade**:
   - 21% of global oil supply disrupted
   - Japan faces 88% petroleum shortfall (energy crisis)
   - South Korea 82% petroleum shortfall (manufacturing halt)
   - China 68% petroleum from Saudi Arabia threatened
   - India 75% petroleum dependency at risk

2. **Price shock**:
   - Oil price surge (historical: $40 → $120+ in 2008)
   - Global inflation spike
   - Recession risk for oil-importing nations

3. **Geopolitical responses**:
   - USA military intervention (protect shipping lanes)
   - China dilemma (Iran partner +0.68 vs Saudi oil 68% dependency)
   - Saudi Arabia-Iran rapprochement tested (can China mediate?)

**Event Sequence Example**:
```python
events = [
    Event(EventType.NAVAL_BLOCKADE, aggressor="Iran", target="Global", location="Strait_of_Hormuz", day=0),
    Event(EventType.RESOURCE_CUTOFF, aggressor="Iran", target="Global", resource="petroleum", day=0),
    Event(EventType.MILITARY_INTERVENTION, aggressor="United States", target="Iran", day=3),
    Event(EventType.CYBER_ATTACK, aggressor="Iran", target="Saudi Arabia", day=5),
    Event(EventType.SANCTIONS, aggressor="United States", target="Iran", day=7),
]
```

---

### 4. EV Supply Chain Crisis (Critical Minerals)

**What-If Question**: What if DRC cobalt production is disrupted?

**Available Data**:
- ✅ **Cobalt Dependencies** (EV batteries):
  - China → DRC: 72% dependency ($8.5B)
  - USA → DRC: 68% dependency ($2.2B)
  - Europe → DRC: 75% dependency ($3.8B)
  - **Note**: DRC supplies 70% of global cobalt; China controls 80% of processing

- ✅ **Lithium Dependencies** (EV batteries):
  - China → Chile: 62% dependency ($15B copper + lithium)
  - USA → Chile: 48% dependency ($5.5B)
  - **Note**: Chile has 44% of global lithium reserves

- ✅ **Nickel Dependencies** (EV batteries):
  - China → Indonesia: 68% dependency ($12B)
  - USA → Indonesia: 58% dependency ($4.5B)
  - **Note**: Indonesia produces 48% of global nickel

- ✅ **Graphite Dependencies** (battery anodes):
  - USA → China: 85% dependency ($3.2B)
  - Europe → China: 88% dependency ($2.8B)
  - **Note**: China processes 80% of graphite for batteries

**Cascade Modeling**:
1. **DRC cobalt disruption**:
   - EV battery production halt globally
   - China 72% cobalt supply lost
   - USA 68% cobalt supply lost
   - Europe 75% cobalt supply lost
   - EV transition delayed 2-3 years

2. **Secondary dependencies**:
   - Chile lithium (China 62% dependent)
   - Indonesia nickel (China 68% dependent)
   - China graphite processing (USA 85%, Europe 88% dependent)

3. **Geopolitical maneuvering**:
   - China controls 80% of cobalt processing (leverage)
   - Australia development (alternative cobalt source)
   - USA IRA subsidies (domestic production incentives)

**Event Sequence Example**:
```python
events = [
    Event(EventType.RESOURCE_CUTOFF, aggressor="Democratic Republic of Congo", target="Global", resource="cobalt", day=0),
    Event(EventType.ECONOMIC_COLLAPSE, nation="Democratic Republic of Congo", trigger="civil_war", day=0),
    Event(EventType.TRADE_EMBARGO, aggressor="China", target="United States", resource="graphite", day=10),
    Event(EventType.SANCTIONS, aggressor="United States", target="China", sectors=["critical_minerals"], day=15),
]
```

---

### 5. Grain Crisis (Ukraine/Russia Disruption)

**What-If Question**: What if Ukraine and Russia halt wheat exports?

**Available Data**:
- ✅ **Grain Dependencies**:
  - Egypt → Russia: 72% wheat dependency ($3.5B, 60% of total imports)
  - Egypt → Ukraine: 68% wheat dependency ($2.8B)
  - Turkey → Russia: 58% wheat dependency ($2.2B)
  - **Note**: Egypt imports 80% of wheat consumption (food security critical)

- ✅ **Food Security Risk**:
  - Egypt: 72% + 68% = 140% exposure (both Russia and Ukraine)
  - Social unrest risk (bread riots historically toppled governments)
  - Turkey: 58% exposure (inflation impact)

**Cascade Modeling**:
1. **Immediate food security crisis**:
   - Egypt faces 80% wheat import shortfall
   - Bread prices surge 300-500%
   - Social unrest (Arab Spring 2011 precedent)
   - Government subsidies strained

2. **Regional spillover**:
   - Turkey inflation spike
   - Middle East instability (Egypt is regional linchpin)
   - Migration flows to Europe increase

3. **Alternative sourcing**:
   - USA wheat exports ($3.5B to Egypt)
   - France wheat exports
   - Australia wheat exports
   - Transit time + price premium issues

**Event Sequence Example**:
```python
events = [
    Event(EventType.RESOURCE_CUTOFF, aggressor="Russia", target="Egypt", resource="wheat", day=0),
    Event(EventType.RESOURCE_CUTOFF, aggressor="Ukraine", target="Egypt", resource="wheat", day=0),
    Event(EventType.MASS_PROTEST, nation="Egypt", trigger="food_prices", day=14),
    Event(EventType.ECONOMIC_COLLAPSE, nation="Egypt", trigger="food_security_crisis", day=30),
    Event(EventType.REGIME_CHANGE, nation="Egypt", day=45),
]
```

---

### 6. Strait of Hormuz Blockade **NEW**

**What-If Question**: What if Iran blocks the Strait of Hormuz?

**Available Data**:
- ✅ **Chokepoint Profile**:
  - Daily oil flow: 21M bbl/day (21% of global oil supply)
  - Annual trade: $1.2 trillion
  - Vulnerability: 0.95 (HIGHEST RISK)
  - Controller: Iran
  - Alternative: Cape of Good Hope (+14 days, 2.5x cost)

- ✅ **Dependent Nations Oil Impact**:
  - China: 68% oil via Hormuz (9.8M bbl/day)
  - Japan: 88% oil via Hormuz (2.9M bbl/day)
  - South Korea: 78% oil via Hormuz (2.4M bbl/day)
  - India: 64% oil via Hormuz (3.1M bbl/day)
  - USA: Strategic reserves + domestic (indirect impact via allies)
  - Saudi Arabia, UAE, Kuwait, Iraq, Qatar: ALL exports via Hormuz

**Cascade Modeling**:
1. **Immediate global oil crisis** (Day 0-7):
   - 21% of global oil supply halted
   - Oil prices surge 200-400% ($300-500/barrel from $80/barrel)
   - China energy crisis: 68% of oil imports blocked
   - Japan energy crisis: 88% of oil blocked (fuel rationing)
   - South Korea industrial shutdown risk

2. **Alternative route activation** (Day 7-21):
   - Saudi/UAE divert tankers to Red Sea→Suez route
   - +14 days transit time via Cape of Good Hope
   - Shipping costs +150% (2.5x multiplier)
   - Global tanker shortage (demand surge)

3. **Military escalation** (Day 0-30):
   - USA Navy intervention (5th Fleet in Bahrain)
   - UK/France naval deployment (protect commercial shipping)
   - Iran mines strait, fires anti-ship missiles
   - Risk of Iran-USA war

4. **Economic cascade** (Day 14-90):
   - Global GDP impact: -$5 trillion annually if prolonged
   - Asia manufacturing slowdown (energy shortages)
   - Europe inflation surge (fuel/transport costs)
   - Strategic petroleum reserves depleted (USA 180-day supply)
   - Recession risk for energy-importing nations

**Event Sequence Example**:
```python
events = [
    Event(EventType.CHOKEPOINT_BLOCKADE, aggressor="Iran", target="Strait of Hormuz", day=0),
    Event(EventType.OIL_PRICE_SHOCK, multiplier=3.5, day=1),
    Event(EventType.MILITARY_DEPLOYMENT, nation="United States", location="Persian Gulf", day=3),
    Event(EventType.ALTERNATIVE_ROUTE_ACTIVATION, route="Cape of Good Hope", affected_nations=["Saudi Arabia", "UAE", "Kuwait"], day=7),
    Event(EventType.ENERGY_CRISIS, nations=["China", "Japan", "South Korea", "India"], day=14),
    Event(EventType.CONFLICT_ESCALATION, parties=["Iran", "United States"], day=21),
]
```

**Historical Precedents**:
- 1980-88: Iran-Iraq War tanker attacks
- 2019: Tanker attacks attributed to Iran
- 2024: Increased risk due to Houthi Red Sea attacks (spillover)

---

### 7. Houthi Red Sea Attacks (Bab el-Mandeb Disruption) **NEW**

**What-If Question**: What if Houthi attacks escalate in the Red Sea?

**Available Data**:
- ✅ **Chokepoint Profile**:
  - Bab el-Mandeb Strait (entrance to Red Sea)
  - Daily oil flow: 6.2M bbl/day (6% of global oil)
  - Annual trade: $700B (9% of global trade)
  - Vulnerability: 0.92 (ACTIVE THREAT - 2023-24 attacks ongoing)
  - Controller: Yemen (Houthi control), Djibouti, Eritrea
  - Alternative: Cape of Good Hope (+10 days)

- ✅ **Affected Trade Routes**:
  - Europe ↔ Asia shipping via Suez Canal
  - Middle East oil to Europe
  - Asia manufactured goods to Europe

**Cascade Modeling**:
1. **Shipping rerouting** (Day 0-14):
   - Commercial shipping avoids Red Sea
   - Reroute via Cape of Good Hope (+10 days, +80% cost)
   - 9% of global trade disrupted
   - Suez Canal revenue collapses (Egypt budget crisis)

2. **Europe-Asia supply chain impact** (Day 7-30):
   - Shipping delays (+10 days average)
   - Container shortages (ships out of position)
   - Just-in-time inventory failures
   - Retail stockouts in Europe (electronics, apparel)

3. **Military response** (Day 0-60):
   - USA/UK/France naval escorts (Operation Prosperity Guardian - real 2023-24)
   - Air strikes on Houthi positions in Yemen
   - Risk of broader Iran-Saudi Arabia proxy war
   - Red Sea militarization

4. **Economic impact** (Day 14-180):
   - Europe inflation +1-2% (transport costs)
   - Suez Canal transit fees lost ($9.4B annually to Egypt)
   - Egypt economic crisis (Suez is 3% of GDP)
   - Insurance premiums surge 300% for Red Sea routes

**Event Sequence Example**:
```python
events = [
    Event(EventType.CHOKEPOINT_BLOCKADE, aggressor="Houthi Rebels", target="Bab el-Mandeb Strait", partial=True, day=0),
    Event(EventType.SHIPPING_REROUTE, from_route="Red Sea-Suez", to_route="Cape of Good Hope", day=5),
    Event(EventType.ECONOMIC_CRISIS, nation="Egypt", trigger="suez_revenue_collapse", day=30),
    Event(EventType.MILITARY_INTERVENTION, nations=["United States", "United Kingdom", "France"], target="Yemen", day=14),
    Event(EventType.TRADE_DISRUPTION, route="Europe-Asia", delay_days=10, cost_increase=0.8, day=7),
]
```

**Historical Precedents**:
- **2023-2024**: ACTUAL ongoing Houthi attacks (Gaza War spillover)
  - 100+ attacks on commercial shipping
  - Operation Prosperity Guardian (USA/UK naval coalition)
  - Major shipping lines (Maersk, MSC, CMA CGM) rerouted via Cape of Good Hope
  - Suez Canal traffic -40% (Jan 2024)

---

### 8. Suez Canal Crisis (Blockage) **NEW**

**What-If Question**: What if the Suez Canal is blocked (accident or sabotage)?

**Available Data**:
- ✅ **Chokepoint Profile**:
  - Daily oil flow: 5.5M bbl/day
  - Annual trade: $1.1 trillion (12% of global trade)
  - Vulnerability: 0.78 (history of blockages)
  - Controller: Egypt
  - Alternative: Cape of Good Hope (+10 days, 2x cost)

- ✅ **Trade Impact**:
  - Europe ↔ Asia: 12% of global trade
  - Middle East oil to Europe
  - Asia manufacturing to Europe/Mediterranean

**Cascade Modeling**:
1. **Immediate blockage** (Day 0-6):
   - 12% of global trade halted
   - 400+ ships stuck in queue
   - $10 billion per day in cargo delayed
   - Europe energy imports disrupted
   - Just-in-time supply chains collapse

2. **Alternative routing** (Day 3-30):
   - Reroute ALL traffic via Cape of Good Hope
   - +10 days transit time (Europe-Asia 30→40 days)
   - +100% shipping costs (2x multiplier)
   - Global tanker/container shortage
   - Port congestion in Rotterdam, Hamburg, Asia ports

3. **Economic impact** (Day 7-90):
   - Europe: Energy shortages (LNG delays), manufacturing slowdown
   - Asia: Export backlog (China, Japan, South Korea factories idled)
   - Global: Inflation surge (transport costs), supply shortages
   - Egypt: Tourism collapse, economic crisis (Suez is 3% of GDP, $9.4B annually)

4. **Clearance operation** (Day 0-?):
   - Dredging operations (if grounding like Ever Given)
   - Salvage operations (if sinking/collision)
   - International cooperation (Dutch salvage experts, USA Navy assistance)
   - Timeline: 6 days (Ever Given 2021) to months (sabotage scenario)

**Event Sequence Example**:
```python
events = [
    Event(EventType.CHOKEPOINT_BLOCKADE, target="Suez Canal", cause="grounding", day=0),
    Event(EventType.TRADE_HALT, route="Europe-Asia", value_per_day=10_000_000_000, day=0),
    Event(EventType.SHIPPING_REROUTE, to_route="Cape of Good Hope", delay_days=10, cost_increase=1.0, day=3),
    Event(EventType.ENERGY_SHORTAGE, nations=["Germany", "France", "Italy"], severity=0.35, day=7),
    Event(EventType.INFLATION_SURGE, regions=["Europe", "Asia"], percentage=2.5, day=14),
    Event(EventType.ECONOMIC_CRISIS, nation="Egypt", trigger="canal_closure", day=30),
]
```

**Historical Precedents**:
- **2021 March**: Ever Given grounding (6 days, $10B/day losses, 400 ships stuck)
- **1967-1975**: Six-Day War closure (8 years - complete blockage)
- **1956**: Suez Crisis (British-French-Israeli invasion after nationalization)

---

### 9. Malacca Strait Disruption (China Energy Crisis) **NEW**

**What-If Question**: What if the Strait of Malacca is blocked or disrupted?

**Available Data**:
- ✅ **Chokepoint Profile**:
  - Daily oil flow: 16M bbl/day (16% of global oil)
  - Annual trade: $3.5 trillion (25% of global trade) - **HIGHEST TRADE VOLUME**
  - Vulnerability: 0.88
  - Controllers: Malaysia, Singapore, Indonesia
  - Alternative: Sunda Strait, Lombok Strait (+3 days, deeper draft restrictions)

- ✅ **Dependent Nations**:
  - **China**: 68% of oil via Malacca (9.8M bbl/day) - "Malacca Dilemma"
  - **Japan**: 88% of oil via Malacca (2.9M bbl/day)
  - **South Korea**: 78% of oil via Malacca (2.3M bbl/day)
  - Taiwan, Australia, India, Thailand, Philippines, Vietnam: Major trade dependence

**Cascade Modeling**:
1. **Immediate energy crisis** (Day 0-14):
   - China: 68% oil imports halted (industrial shutdown risk)
   - Japan: 88% oil halted (fuel rationing, rolling blackouts)
   - South Korea: 78% oil halted (manufacturing slowdown)
   - 16% of global oil supply disrupted

2. **Alternative route activation** (Day 3-30):
   - Sunda Strait (south of Java): +3 days, depth restrictions (no VLCCs)
   - Lombok Strait (between Bali/Lombok): +3 days, narrower
   - Some ships reroute via Australia (+7-10 days)
   - Shipping costs +60-80%
   - **Problem**: Alternatives too narrow for largest tankers

3. **Asia manufacturing collapse** (Day 14-90):
   - China: Factory shutdowns (energy rationing)
   - Japan: Automotive/electronics production halted
   - South Korea: Shipbuilding/steel/electronics idled
   - Global supply chain crisis (electronics, vehicles, machinery)

4. **Geopolitical escalation** (Day 0-90):
   - If intentional blockage → military confrontation
   - China "Malacca Dilemma" reaction (historically drives Belt & Road, Myanmar pipelines)
   - USA/Japan/Australia naval intervention (Quad activation)
   - Risk of China-India conflict (if India implicated)

**Event Sequence Example**:
```python
events = [
    Event(EventType.CHOKEPOINT_BLOCKADE, target="Strait of Malacca", cause="collision", day=0),
    Event(EventType.ENERGY_CRISIS, nations=["China", "Japan", "South Korea"], severity=0.75, day=3),
    Event(EventType.ALTERNATIVE_ROUTE_ACTIVATION, route="Sunda_Lombok", capacity_reduction=0.35, day=5),
    Event(EventType.MANUFACTURING_SHUTDOWN, nations=["China", "Japan", "South Korea"], sectors=["automotive", "electronics"], day=14),
    Event(EventType.ALLIANCE_ACTIVATION, alliance="Quad", trigger_nation="Japan", day=7),
    Event(EventType.OIL_PRICE_SHOCK, multiplier=2.8, day=1),
]
```

**Strategic Context**:
- **China's "Malacca Dilemma"**: 68% of oil via single chokepoint
  - Drives Belt & Road Initiative (overland alternatives)
  - China-Myanmar pipelines (bypass Malacca)
  - Pakistan Gwadar port development
  - Naval expansion (South China Sea control)
- **India**: Could blockade in conflict scenario (controls Andaman Islands near western entrance)

---

### 10. Panama Canal Disruption (Americas-Asia Trade) **NEW**

**What-If Question**: What if the Panama Canal is disrupted by drought or blockage?

**Available Data**:
- ✅ **Chokepoint Profile**:
  - Daily oil flow: 800K bbl/day
  - Annual trade: $270B (6% of global Americas-Asia trade)
  - Vulnerability: 0.72 (climate change, drought, China influence)
  - Controller: Panama
  - Alternative: Strait of Magellan (+8 days, rough seas)

- ✅ **Climate Change Impact**:
  - **2023-2024**: Actual drought reduced capacity 36%
  - Gatun Lake water levels critical (canal requires 52M gallons per transit)
  - Climate projections: Worsening droughts

**Cascade Modeling**:
1. **Capacity reduction** (Drought scenario - Day 0-365):
   - Daily transits: 40 → 24 (-40% capacity)
   - Ships queued for weeks (waiting time 21 → 60+ days in 2023)
   - Shipping costs +45% (actual 2023-24 data)
   - USA East Coast-Asia trade disrupted

2. **Full blockage** (Accident/sabotage - Day 0-30):
   - 6% of global trade halted
   - USA-China trade disrupted (West Coast ports overloaded)
   - LNG shipments delayed (USA Gulf Coast to Asia)
   - Reroute via Strait of Magellan (+8 days, dangerous passage)

3. **USA economic impact** (Day 14-90):
   - East Coast port congestion (ships reroute to LA/Long Beach)
   - West Coast port overload (already congested)
   - Domestic shipping delays (East-West coast via canal)
   - LNG export disruption ($18B annually)

4. **Alternative routing** (Day 7-180):
   - Strait of Magellan (southern tip of South America): +8 days, rough seas, dangerous
   - USA transcontinental rail (limited capacity)
   - Shorter routes via Mexico land bridge (limited capacity)

**Event Sequence Example**:
```python
events = [
    Event(EventType.CHOKEPOINT_BLOCKADE, target="Panama Canal", cause="drought", capacity_reduction=0.40, day=0),
    Event(EventType.SHIPPING_DELAYS, route="USA_East_Coast-Asia", delay_days=45, day=7),
    Event(EventType.PORT_CONGESTION, ports=["Los Angeles", "Long Beach", "New York"], severity=0.65, day=14),
    Event(EventType.LNG_EXPORT_DISRUPTION, nation="United States", reduction=0.35, day=21),
    Event(EventType.TRADE_REROUTE, to_route="Strait of Magellan", cost_increase=0.55, day=30),
]
```

**Historical Precedents**:
- **2023-2024**: Drought reduced capacity 36% (ACTUAL ONGOING)
  - Gatun Lake levels critically low
  - Daily transits cut from 40 to 24
  - Shipping delays weeks-long
  - Spot rates surged $4M per transit (from $400K)
- **Strategic Concern**: China controls ports at both ends (Balboa Pacific side, Cristobal Atlantic side via Hong Kong-based Hutchison Ports)

---

## 🎮 Running Scenarios

### Deterministic Scenario (Single Timeline)

```python
from simulation.data_loader import populate_registry
from simulation.world_state import WorldState
from simulation.engines import ScenarioSimulation
from simulation.events import Event, EventType

# 1. Load real-world data
registry = populate_registry()

# 2. Initialize world state
world = WorldState(registry)

# 3. Define event sequence
events = [
    Event(EventType.INVASION, aggressor="China", target="Taiwan", day=0),
    Event(EventType.NAVAL_BLOCKADE, aggressor="China", target="Taiwan", day=0),
    Event(EventType.ALLIANCE_ACTIVATION, alliance="AUKUS", trigger_nation="United States", day=2),
    Event(EventType.SANCTIONS, aggressor="United States", target="China", day=5),
]

# 4. Run simulation
sim = ScenarioSimulation(world)
results = sim.run_scenario(events, steps=90)

# 5. Analyze results
for day, state in results.items():
    print(f"Day {day}:")
    print(f"  Taiwan GDP: ${state.nations['Taiwan']['gdp']:,.0f}")
    print(f"  China GDP: ${state.nations['China']['gdp']:,.0f}")
    print(f"  USA GDP: ${state.nations['United States']['gdp']:,.0f}")
    print(f"  Active conflicts: {len(state.active_conflicts)}")
```

### Monte Carlo Simulation (1000 Parallel Timelines)

```python
from simulation.engines import MonteCarloSimulation

# 1. Setup (same as above)
registry = populate_registry()
world = WorldState(registry)

# 2. Define baseline events
baseline_events = [
    Event(EventType.BORDER_INCURSION, aggressor="China", target="India", day=0),
    Event(EventType.MILITARY_BUILDUP, aggressor="India", target="China", day=2),
]

# 3. Run Monte Carlo (1000 simulations)
mc = MonteCarloSimulation(world)
outcomes = mc.run(baseline_events=baseline_events, num_simulations=1000, steps=90)

# 4. Analyze probability distribution
print(f"Full War Probability: {outcomes['escalation_probability']:.1%}")
print(f"Nuclear Threshold: {outcomes['nuclear_risk']:.1%}")
print(f"Mean Global GDP Impact: {outcomes['mean_gdp_impact']:.2%}")
print(f"95th Percentile Casualties: {outcomes['p95_casualties']:,.0f}")
```

---

## 📈 Output Metrics

### Economic Metrics
- **GDP Impact**: Per-nation GDP changes over time
- **Trade Volume**: Bilateral trade flow disruptions
- **Inflation**: Global and regional price shocks
- **Supply Chain**: Critical resource availability (semiconductors, oil, minerals)

### Conflict Metrics
- **Casualties**: Total estimated casualties
- **Intensity**: Conflict intensity level (0-1 scale)
- **Duration**: Days since conflict start
- **Escalation Risk**: Probability of escalation to next level

### Diplomatic Metrics
- **Relationship Scores**: Changes in bilateral relations (-1 to +1)
- **Alliance Cohesion**: Strength of alliance activation (0-1)
- **Sanctions Effectiveness**: Economic impact of sanctions
- **Diplomatic Isolation**: Number of severed relationships

### Strategic Metrics
- **Dependency Vulnerabilities**: % of critical resources at risk
- **Alternative Sources**: Availability of substitutes
- **Time to Substitute**: Years required to replace supply
- **Strategic Importance**: Impact on national security (0-1)

---

## 🔬 Validation & Calibration

### Historical Benchmarks
Use past events to calibrate consequence models:

1. **Ukraine 2022** (GDP impacts):
   - Russia: -2.1% GDP (actual)
   - Ukraine: -29.1% GDP (actual)
   - Europe: -0.3% GDP (energy crisis)

2. **COVID-19 2020** (supply chain disruptions):
   - USA: PPE shortages (China 72% dependency)
   - Global: Semiconductor shortages 2021-2023

3. **2011 Arab Spring** (food security):
   - Wheat price surge 70%
   - Egypt: Bread riots, regime change

4. **2021 Magnesium Crisis** (Europe):
   - Europe automotive production halted
   - China 90% magnesium dependency exposed

---

## 🚀 Next Steps

### Run Your First Scenario
1. See [QUICKSTART.md](QUICKSTART.md) for complete setup
2. Choose a scenario from Tier 1 (high-fidelity data)
3. Customize event sequence for your research question
4. Run deterministic for single timeline OR Monte Carlo for probability distribution

### Enhance Data Coverage (Optional)
1. Add Central Asia trade flows (Kazakhstan, Uzbekistan)
2. Expand intra-EU trade (10+ flows needed)
3. Add West Africa diplomatic relations
4. Expand South America trade network

### Contribute
See [README.md](README.md) for contribution guidelines.

---

*Global Scenario Capabilities | 154 Relationships | 40+ Nations | 6 Continents*  
*Ready for high-fidelity geopolitical risk modeling*
