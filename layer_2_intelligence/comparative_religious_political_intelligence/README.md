# Comparative Religious-Political Intelligence System
## Module #155

**Weberian comparative analysis of religious and political systems**

Built from Max Weber's *The Religion of China: Confucianism and Taoism* (Chapters 1-13) and modern moral panic research.

---

## 🏛️ **Overview**

This module provides comprehensive tools for analyzing:
- **Bureaucratic systems** (patrimonial, feudal, prebendal)
- **Religious ethics** (Confucianism, Taoism, Puritanism)
- **Heresy control** and orthodoxy enforcement
- **Socioreligious reform** movements
- **Moral panics** (Satanic Panic, Islamophobia, anti-polygamy)
- **Taxation systems** (corvée → tax state transitions)
- **Canonical authority** and textual power
- **Comparative civilization** analysis (China vs West)

---

## 📊 **Architecture**

### **8 Specialized AI Agents**

1. **ConfucianBureaucracyAnalyzer** - Analyzes patrimonial/prebendal systems, ritual legitimacy
2. **ReligiousRationalizationEngine** - Compares Confucian vs Puritan ethics on rationalization spectrum
3. **HeresyControlSimulator** - Models orthodoxy enforcement, sectarian suppression (T'ai P'ing Rebellion)
4. **SocioreligiousReformModeler** - Analyzes syncretic movements, revolutionary theocracies
5. **MoralPanicTracker** - Maps Satanic Panic, Islamophobia, anti-polygamy persecution
6. **TaxationStateEvolver** - Models corvée (labor) vs tax (money) state transitions
7. **CulturalCanonEngine** - Analyzes canonical authority, exam systems, textual monopolies
8. **ComparativeCivilizationMapper** - Compares China vs West across dimensions (cities, deities, capitalism)

### **4 Analytical Processors**

1. **WeberianLogicProcessor** - Applies ideal type analysis, elective affinity, rationalization frameworks
2. **HistoricalPhaseTransitioner** - Models feudal→bureaucratic, charisma routinization, orthodoxy emergence
3. **NarrativeFrameDetector** - Identifies folk devil construction, rescue narratives, racialization overlays
4. **PolicyCascadeSimulator** - Maps media→institutional→policy feedback loops

### **RAG Knowledge Base**

- Parses `religion.md` (2,584 lines) into 150-200 indexed entries
- Semantic search with domain/chapter filtering
- Domains: confucianism, taoism, bureaucracy, taxation, heresy_control, moral_panic, comparative_religion

---

## 🚀 **Quick Start**

```python
from comparative_religious_political_intelligence import ComparativeReligiousPoliticalEngine

# Initialize engine
engine = ComparativeReligiousPoliticalEngine()

# Load knowledge base
entries = engine.load_knowledge()
print(f"Loaded {entries} knowledge entries")

# Example 1: Analyze Chinese bureaucracy
bureaucracy = engine.analyze_bureaucratic_system(
    centralization=70.0,
    exam_system=True,
    ritual_based=True
)
print(f"System type: {bureaucracy.system_type}")
print(f"Patrimonialism: {bureaucracy.patrimonial_features}")

# Example 2: Compare Confucian vs Puritan ethics
comparison = engine.compare_confucian_puritan_ethics()
print(f"Tension score: {comparison.tension_score}/10")
print(f"Confucian capitalism compatibility: {comparison.confucian.capitalism_compatibility}")
print(f"Puritan capitalism compatibility: {comparison.puritan.capitalism_compatibility}")

# Example 3: Calculate bureaucratic resilience
resilience = engine.calculate_bureaucracy_resilience(
    river_control=85.0,
    tax_efficiency=60.0,
    guild_cooperation=70.0,
    ritual_legitimacy=90.0
)
print(f"Resilience score: {resilience.total_score}/100")
print(f"Breakdown risk: {resilience.breakdown_risk}")

# Example 4: Model T'ai P'ing Rebellion
rebellion = engine.simulate_taiping_rebellion()
print(f"Threat level: {rebellion.threat_level}")
print(f"Peak support: {rebellion.peak_support:,}")

# Example 5: Track Satanic Panic
panic = engine.model_satanic_panic()
print(f"Panic: {panic.panic_name}")
print(f"Social spread: {panic.social_spread}%")
print(f"Validation actors: {panic.trigger.validation_actors}")

# Example 6: Model taxation transition
transition = engine.model_taxation_transition(
    currency_stability=60.0,
    military_threat=50.0,
    administrative_reach=70.0
)
print(f"System type: {transition['state_model']}")
print(f"Transition timeline: {transition.get('timeline', 'N/A')}")

# Example 7: Compare Chinese vs Western cities
cities = engine.compare_chinese_western_cities()
print(f"Western autonomy: {cities.western_city.civic_autonomy_score}")
print(f"Chinese autonomy: {cities.chinese_city.civic_autonomy_score}")
print(f"Autonomy differential: {cities.autonomy_differential}")

# Example 8: Search knowledge base
results = engine.search_knowledge("corvée labor system", domain="taxation", top_k=3)
for entry in results:
    print(f"[{entry.domain}] {entry.content[:100]}...")

# Example 9: Detect narrative frame
elements = [
    "Muslim man",
    "White Christian woman",
    "Captivity narrative",
    "Sexual threat",
    "Cultural backwardness",
    "Rescue mission"
]
frame_detection = engine.detect_narrative_frame(elements)
print(f"Frame: {frame_detection.get('frame_name', 'Unknown')}")
print(f"Confidence: {frame_detection.get('confidence', 0):.1f}%")

# Example 10: Simulate policy cascade
cascade = engine.simulate_policy_cascade(
    media_trigger="McMartin Preschool allegations",
    emotional_saturation=90.0,
    institutional_actors=["FBI", "Social services", "Courts", "Prosecutors", "Media"],
    mass_uptake=85.0
)
print(f"Cascade strength: {cascade['cascade_strength']}/100")
print(f"Timeline: {cascade['timeline_estimate']}")

# Generate comprehensive analysis
full_analysis = engine.generate_comprehensive_analysis(
    civilization="chinese",
    include_moral_panic=False
)
print(f"Analysis ID: {full_analysis.analysis_id}")
print(f"Insights: {len(full_analysis.insights)}")
print(f"Recommendations: {len(full_analysis.recommendations)}")

# Get statistics
stats = engine.get_statistics()
print(f"Analyses generated: {stats['analyses_generated']}")
print(f"Knowledge entries: {stats['knowledge_base'].get('total_entries', 0)}")
```

---

## 📚 **Agent Descriptions**

### **1. ConfucianBureaucracyAnalyzer**

Analyzes bureaucratic systems using Weberian categories.

**Capabilities:**
- Determines system type (feudal, prebendal, bureaucratic, patrimonial)
- Calculates resilience scores (river control 35%, tax 25%, guild 20%, ritual 20%)
- Simulates reforms (Wang An-shih, exam expansion)
- Compares Chinese vs Western bureaucratic structures

**Example:**
```python
system = engine.bureaucracy_analyzer.analyze_system(
    centralization=70.0,
    exam_system=True,
    ritual_based=True
)
```

### **2. ReligiousRationalizationEngine**

Compares religious ethics on Weber's rationalization spectrum.

**Capabilities:**
- Creates Confucian ethic (ritual mastery, propriety, harmony)
- Creates Puritan ethic (calling doctrine, ascetic discipline)
- Compares 10 dimensions (magic, worldview, ethics, economic, sin, salvation, etc.)
- Assesses capitalism compatibility (Confucian 0.3, Puritan 0.9)

**Example:**
```python
confucian = engine.rationalization_engine.create_confucian_ethic()
puritan = engine.rationalization_engine.create_puritan_ethic()
comparison = engine.rationalization_engine.compare_systems(confucian, puritan)
```

### **3. HeresyControlSimulator**

Models state orthodoxy enforcement and sectarian suppression.

**Capabilities:**
- Assesses sect threat (charismatic leader +3, organized +3, salvation +2, traction +4)
- Models orthodoxy consolidation (competing schools → exam system)
- Simulates T'ai P'ing Rebellion (1850-1864)
- Compares Chinese (behavior-based) vs Western (doctrine-based) heresy control

**Example:**
```python
threat = engine.heresy_simulator.assess_sect_threat(
    charismatic_leader=True,
    organized_structure=True,
    salvation_promise=True,
    mass_traction=0.9,
    magic_ritual_reduction=True
)
```

### **4. SocioreligiousReformModeler**

Analyzes syncretic movements and revolutionary theocracies.

**Capabilities:**
- Models syncretic movements (blends Christian + Confucian + Taoist elements)
- Analyzes reform failures (Wang An-shih, Hundred Days Reform, T'ai P'ing)
- Models Confucian reform resistance mechanisms
- Compares successful vs failed reforms

**Example:**
```python
syncretic = engine.reform_modeler.model_syncretic_movement(
    source_traditions=["Christianity", "Confucianism", "Taoism"],
    charismatic_founder="Hong Xiuquan"
)
```

### **5. MoralPanicTracker**

Maps Satanic Panic, Islamophobia, and anti-polygamy moral panics.

**Capabilities:**
- Models Satanic Panic (McMartin, Michelle Remembers, Oprah/Geraldo)
- Models Islamophobic captivity narratives
- Models anti-polygamy enforcement (YFZ Ranch raid, 400+ children removed)
- Analyzes folk devil racialization (default innocence, sexual suspicion)
- Traces media→policy cascades

**Example:**
```python
panic = engine.panic_tracker.model_satanic_panic()
islamophobia = engine.panic_tracker.model_islamophobia_narrative()
```

### **6. TaxationStateEvolver**

Models corvée (labor) vs tax (money) state transitions.

**Capabilities:**
- Determines state model (corvée, mixed, tax)
- Creates corvée systems (canal 1000 laborers, dike 800, wall 1500)
- Creates tax states (collection efficiency = trust 40% + currency 60%)
- Models transitions (currency stabilization → tax state)
- Analyzes river control importance (economic, political, ideological, military)

**Example:**
```python
transition = engine.taxation_evolver.model_transition(
    current_system="corvee",
    currency_fluctuation=40.0,
    imperial_stability=70.0
)
```

### **7. CulturalCanonEngine**

Models canonical authority, textual power, and exam systems.

**Capabilities:**
- Models Confucian canon (Five Classics + Four Books)
- Analyzes canonical power (exegesis = authority)
- Models exam system power ("He who memorizes best governs best")
- Compares canonical systems (Confucian vs Christian vs Islamic)
- Models orthodoxy enforcement via canonical deviation

**Example:**
```python
canon = engine.canon_engine.model_confucian_canon()
power = engine.canon_engine.analyze_canonical_power()
```

### **8. ComparativeCivilizationMapper**

Compares China vs West across structural dimensions.

**Capabilities:**
- Compares cities (Western autonomy 100, Chinese 0)
- Analyzes civilization dimensions (city origin, legal status, religion, capitalism)
- Models deity evolution (Chinese She-chi → Heaven, Western civic → monotheism)
- Compares bureaucratic systems (China, Rome, Ottoman, British)
- Analyzes capitalism emergence (Protestant ethic + legal structures)

**Example:**
```python
cities = engine.civilization_mapper.compare_chinese_western_cities()
resilience = engine.civilization_mapper.model_civilizational_resilience(
    bureaucratic=80, religious=70, economic=60, military=75
)
```

---

## 🔧 **Processor Descriptions**

### **1. WeberianLogicProcessor**

Applies Weberian comparative sociology frameworks.

**Ideal Types:**
- Patrimonial (personal loyalty, household officials, low rationalization)
- Feudal (contractual oaths, vassal hierarchy, low-moderate rationalization)
- Bureaucratic (rational-legal rules, impersonal offices, high rationalization)
- Charismatic (personal charisma, disciples, variable rationalization)

**Methods:**
- `apply_ideal_type_analysis()` - Calculates fit score
- `assess_elective_affinity()` - Protestant ethic ↔ capitalism
- `analyze_rationalization_process()` - Magic elimination + ethical systematization
- `compare_authority_types()` - Structural consequences

**Example:**
```python
analysis = engine.weberian_processor.apply_ideal_type_analysis(
    system_features={
        'loyalty': 'personal',
        'offices': 'household',
        'legitimacy': 'traditional'
    },
    ideal_type='patrimonial'
)
```

### **2. HistoricalPhaseTransitioner**

Models transitions between historical phases.

**Transitions:**
- Feudal → Bureaucratic (centralization + exam system + military pressure)
- Charisma routinization (time + successor weakness + institutional development)
- Orthodoxy emergence (competing schools + state strength + exams)
- Corvée → Tax state (currency stability + monetization + admin capacity)
- Phase reversion during crises

**Timelines:**
- >70% likelihood: 1-2 generations (30-60 years)
- 50-70%: 2-3 generations (60-90 years)
- 30-50%: 3-5 generations (90-150 years)

**Example:**
```python
transition = engine.phase_transitioner.model_feudal_to_bureaucratic(
    centralization=60.0,
    exam_system=True,
    military_pressure=70.0
)
```

### **3. NarrativeFrameDetector**

Identifies propaganda patterns and folk devil construction.

**Known Frames:**
- Islamophobic captivity (entrapment → captivity → sexual threat → rescue)
- Satanic ritual abuse (child victim, supernatural, recovered memory)
- Anti-polygamy rescue (child bride, patriarchal control, escape)
- Evangelical pulp (threat coding, witness heroism, validation)

**Analysis:**
- Folk devil construction (racialization ×1.5, sexual ×1.4, backwardness ×1.3)
- Rescue narrative logic (gendered dynamics, power dynamics)
- Complicity logic ("Silence = Endorsement")
- Racialization overlay (default innocence, amplified othering)

**Example:**
```python
detection = engine.narrative_detector.detect_frame([
    "Muslim man", "White woman", "Captivity", "Sexual threat", "Rescue"
])
```

### **4. PolicyCascadeSimulator**

Maps media → institutional → policy feedback loops.

**6 Phases:**
1. Media trigger
2. Emotional amplification
3. Mass uptake
4. Institutional response
5. Policy outcomes
6. Fossilization

**Cascade Strength:**
`(emotional×0.3) + (mass_uptake×0.4) + (institutional×0.3)`

**Timelines:**
- >80%: weeks to months
- 60-80%: months to 1-2 years
- 40-60%: 2-5 years

**Historical Models:**
- Satanic Panic: 90% emotional, 85% uptake, 5 institutional actors
- Islamophobia: 95% emotional, 80% uptake, 5 institutional actors
- Anti-polygamy: 75% emotional, 70% uptake, 4 institutional actors

**Example:**
```python
cascade = engine.cascade_simulator.simulate_cascade(
    media_trigger="McMartin allegations",
    emotional_saturation=90.0,
    institutional_actors=["FBI", "Courts", "Media"],
    mass_uptake=85.0
)
```

---

## 🗂️ **Knowledge Base**

The RAG system parses `religion.md` (2,584 lines) into 150-200 indexed entries.

**Domains:**
- `confucianism` - Rituals, literati, bureaucracy
- `taoism` - Magic, alchemy, heterodoxy
- `bureaucracy` - Patrimonial, prebendal, exam systems
- `taxation` - Corvée vs tax states, quota systems
- `heresy_control` - Orthodoxy enforcement, sectarian suppression
- `moral_panic` - Satanic Panic, Islamophobia, anti-polygamy
- `comparative_religion` - China vs West

**Search Example:**
```python
results = engine.search_knowledge(
    query="exam system power",
    domain="bureaucracy",
    top_k=5
)
```

---

## 📂 **Module Structure**

```
comparative_religious_political_intelligence/
├── __init__.py
├── engine.py                      # Main orchestration engine
├── schemas.py                     # 40+ Pydantic models
├── agents/
│   ├── __init__.py
│   ├── confucian_bureaucracy_analyzer.py
│   ├── religious_rationalization_engine.py
│   ├── heresy_control_simulator.py
│   ├── socioreligious_reform_modeler.py
│   ├── moral_panic_tracker.py
│   ├── taxation_state_evolver.py
│   ├── cultural_canon_engine.py
│   └── comparative_civilization_mapper.py
├── processors/
│   ├── __init__.py
│   ├── weberian_logic_processor.py
│   ├── historical_phase_transitioner.py
│   ├── narrative_frame_detector.py
│   └── policy_cascade_simulator.py
├── knowledge_base/
│   ├── __init__.py
│   └── knowledge_base.py
├── README.md
└── test_module.py
```

---

## 🧪 **Testing**

See [test_module.py](test_module.py) for comprehensive test suite.

---

## 📖 **References**

- Max Weber, *The Religion of China: Confucianism and Taoism* (1915)
- Weber, *Economy and Society* (1922)
- Satanic Panic research (1980s-1990s)
- Islamophobic captivity narratives (2000s-present)
- Anti-polygamy enforcement (YFZ Ranch raid, 2008)

---

## 🔗 **Integration**

This module integrates with the LLM Framework as Module #155.

```python
# In LLM Framework
from modules.comparative_religious_political_intelligence import ComparativeReligiousPoliticalEngine

engine = ComparativeReligiousPoliticalEngine()
engine.load_knowledge()
```

---

## ⚡ **Performance**

- Knowledge base loading: ~1-2 seconds (2,584 lines)
- Analysis generation: ~100-300ms
- Full comprehensive analysis: ~500ms-1s
- Memory footprint: ~50-100MB

---

## 🛠️ **Requirements**

```python
pydantic>=2.0
pathlib
typing
datetime
re
```

---

## 📝 **License**

Module #155 - Internal Use

---

**Built:** December 2024  
**Version:** 1.0.0  
**Module:** #155
