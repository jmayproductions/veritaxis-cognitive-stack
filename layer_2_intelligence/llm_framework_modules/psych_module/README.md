# PSYCH_MODULE - Comprehensive Psychological Intelligence System

A complete, standalone Python module for psychological operations, influence analysis, behavioral modeling, and intelligence tradecraft. Extracted and systematized from 72,459 lines of psychological operations research, intelligence literature, and behavioral science documentation.

## 🎯 Overview

PSYCH_MODULE provides 18 specialized submodules with 170+ classes covering the complete spectrum of psychological intelligence operations, from cognitive biases and behavioral finance to gaslighting detection and mega-identity construction.

## 📦 Module Structure

```
PSYCH_MODULE/
├── core/                    # Base classes, schemas, metrics (5 classes)
├── cognitive/               # Biases, decision-making, reasoning (8 classes)
├── behavioral/              # Finance psychology, habits, resilience (7 classes)
├── identity/                # Narrative systems, polarization (6 classes)
├── emotional/               # Emotion detection and processing (5 classes)
├── social/                  # Influence and social dynamics (6 classes)
├── integration/             # LLM integration layer (4 classes)
├── persuasion/              # Dark psychology, manipulation, Cialdini (20 classes)
├── tradecraft/              # HUMINT, social engineering (12 classes)
├── misinformation/          # Debunking, viral dynamics (8 classes)
├── diplomacy/               # Crisis management, influence ops (7 classes)
├── game/                    # Spook Chat profiling system (6 classes)
├── psychological_warfare/   # Stress, indoctrination, defection (9 classes)
├── corporate_espionage/     # Executive targeting, infiltration (8 classes)
├── surveillance/            # Counter-surveillance, covert comms (7 classes)
├── civic_virtue/            # Virtue engines, governance (6 classes)
├── virtue_simulation/       # Diffusion modeling, scenarios (5 classes)
├── digital_diplomacy/       # Diplomatic disruption, restoration (11 classes)
└── identity_engineering/    # MICE, NIRE, EBES, EFMR, manipulation (17 classes)
```

**Total**: 18 modules, 170+ classes, comprehensive psychological intelligence coverage

---

## 🧠 Core Systems

### Foundational Modules

1. **cognitive/** - Cognitive biases, heuristics, reasoning systems
2. **behavioral/** - Behavioral economics, habits, decision fatigue
3. **identity/** - Narrative identity, polarization, belief ossification
4. **emotional/** - Emotion detection, regulation, contagion
5. **social/** - Social influence, network effects, group dynamics
6. **integration/** - LLM framework integration layer
7. **persuasion/** - Dark psychology + Cialdini's 7 Principles

### Advanced Intelligence Modules

8. **tradecraft/** - HUMINT, social engineering, OPSEC
9. **misinformation/** - Debunking, viral dynamics, narrative immunity
10. **diplomacy/** - Crisis management, influence operations
11. **game/** - Spook Chat psychological profiling system
12. **psychological_warfare/** - PSYOP, stress inoculation, defection
13. **corporate_espionage/** - Executive targeting, insider threats
14. **surveillance/** - Counter-surveillance, covert communications

### Specialized Systems

15. **civic_virtue/** - Virtue signaling, governance modeling
16. **virtue_simulation/** - Diffusion modeling, network contagion
17. **digital_diplomacy/** - DDDE, NNCS, PPRE (diplomatic systems)
18. **identity_engineering/** - MICE, NIRE, EBES, EFMR, manipulation detection

---

## 🔥 Featured Systems

### Cialdini's 7 Principles of Influence (New!)

Complete implementation of Robert Cialdini's foundational influence principles:

- **ReciprocityEngine** - Obligation and favor exchange dynamics
- **ScarcityEngine** - Scarcity-driven urgency and value perception
- **AuthorityEngine** - Authority-based compliance modeling
- **CommitmentConsistencyEngine** - Commitment escalation tracking
- **LikingEngine** - Rapport, attractiveness, mere exposure effects
- **SocialProofEngine** - Conformity, bandwagon, crowd behavior
- **UnityEngine** - Tribal/in-group influence dynamics
- **CialdiniInfluenceOrchestrator** - Combined multi-principle orchestration

### Identity Engineering Systems (New!)

**MICE - Mega-Identity Construction Engine:**
- Fuses identity strands into hardened partisan mega-identity
- IARM Algorithm: A = (M×S)/C
- Echo chamber simulation
- Media-narrative coherence modeling

**NIRE - Narrative Immunity Reversal Engine:**
- Reverses misinformation immunity through identity-affirming corrections
- DTH Algorithm: BRS = (H+V+S)×C
- Depolarization workflow
- Identity unbinding framework

**EBES - Emotional Belief Entrenchment System:**
- Models emotional feedback loops in belief performance
- BES Formula: E×√R×I
- Identity performance grid
- Emotional amplification tracking

**EFMR - Epistemic Framework of Motivated Reasoning:**
- Analyzes motivated reasoning through identity lens
- MBUM Model: BAS = (I×E)+(R×(1-T))
- 3-layered epistemic needs
- Polarization amplification

**Manipulation Detection:**
- GaslightingEngine, MirrorGaslighting
- StrategicVulnerability, ImpressionLoop
- RewardSubstitution, EmpathyInterrupt
- DoubleBindDetector, DissonanceResolver

**Institutional Systems:**
- **GPSE** - Gamified Politics Simulation Engine
- **IIFG** - Institutional Identity Feedback Grid
- **CNG** - Cultural Narrative Generator

---

## 🚀 Quick Start

### Installation

```python
import sys
sys.path.append("S:/Stack Template/Modules")

from PSYCH_MODULE import cognitive, persuasion, identity_engineering
```

### Example 1: Cialdini Influence Orchestration

```python
from PSYCH_MODULE.persuasion import CialdiniInfluenceOrchestrator, InfluencePrinciple

orchestrator = CialdiniInfluenceOrchestrator()

# Apply multiple influence principles
orchestrator.reciprocity.give_favor(value=2.0)
orchestrator.scarcity.reduce_stock(7)  # Only 3 left!
orchestrator.authority.increase_authority(0.3)
orchestrator.liking.increase_liking(0.4)

# Calculate combined influence with synergy effects
combined = orchestrator.calculate_combined_influence([
    InfluencePrinciple.RECIPROCITY,
    InfluencePrinciple.SCARCITY,
    InfluencePrinciple.AUTHORITY,
    InfluencePrinciple.LIKING
])

print(f"Combined influence score: {combined}")
# Output: ~0.82 (high compliance likelihood)
```

### Example 2: Gaslighting Detection

```python
from PSYCH_MODULE.identity_engineering import GaslightingEngine

engine = GaslightingEngine()

statements = [
    "I never said that",
    "You're imagining things",
    "You always make things up",
    "That didn't happen the way you remember"
]

signature = engine.analyze(statements)
print(f"Risk level: {signature.risk_level}")
print(f"Indicators: {signature.indicators}")
# Output: Risk level: HIGH
# Indicators: ['Reality denial (4 instances)', 'Contradictory statements']
```

### Example 3: MICE Mega-Identity Construction

```python
from PSYCH_MODULE.identity_engineering import MegaIdentityConstructionEngine

mice = MegaIdentityConstructionEngine()

# Fuse identity strands
identity_strands = [
    {"name": "partisan", "strength": 0.9},
    {"name": "religious", "strength": 0.8},
    {"name": "ethnic", "strength": 0.7}
]

mega_identity = mice.fuse_identity_strands(identity_strands)
print(f"Mega-identity resistance: {mega_identity['resistance_score']}")

# Simulate echo chamber reinforcement
echo_result = mice.simulate_echo_chamber(cycles=10, amplification=0.15)
print(f"Final entrenchment: {echo_result['final_entrenchment']}")
```

### Example 4: Institutional Identity Targeting

```python
from PSYCH_MODULE.identity_engineering import InstitutionalIdentityFeedbackGrid

iifg = InstitutionalIdentityFeedbackGrid()

# Segment audience into archetypes
demographics = {"age": "45-60", "location": "suburban"}
media_habits = ["fox_news", "outrage_media"]

archetype = iifg.segment_audience(demographics, media_habits)
print(f"Archetype: {archetype.name}")

# Calibrate message for maximum alignment
message_candidates = [
    "They're threatening our way of life",
    "We need common-sense solutions",
    "The data shows a different story"
]

best_message = iifg.calibrate_message(archetype, message_candidates)
print(f"Optimized message: {best_message}")
```

---

## 🔬 Key Algorithms

### Identity Engineering

**IARM (Identity Anchoring Resistance Model):**
```
A = (M×S)/C

A = Anchoring resistance
M = Media coherence
S = Social reinforcement
C = Cognitive flexibility
```

**DTH (Depolarization Through Humility):**
```
BRS = (H+V+S)×C

BRS = Belief revision susceptibility
H = Humility in correction
V = Value alignment
S = Shared identity cues
C = Contextual safety
```

**BES (Belief Entrenchment Score):**
```
BES = E×√R×I

E = Emotional intensity
R = Repetition count
I = Identity fusion coefficient
```

**MBUM (Motivated Belief Updating Model):**
```
BAS = (I×E)+(R×(1-T))

BAS = Belief acceptance score
I = Identity alignment
E = Emotional valence
R = Rational evidence strength
T = Threat level to identity
```

### Cialdini Influence Synergy

```
CI = μ(P) × (1 + (n-1) × 0.15)

CI = Combined influence
μ(P) = Mean of active principle scores
n = Number of active principles
0.15 = Synergy coefficient per additional principle
```

---

## 📊 Psychological Metrics

### Core Metrics

**Cognitive:**
- Bias amplification factor (0-10)
- Decision quality index (0-100)
- Rationality score (0-1)

**Emotional:**
- Emotional regulation capacity (0-100)
- Affect intensity (0-10)
- Contagion susceptibility (0-1)

**Identity:**
- Belief entrenchment score (0-100)
- Identity fusion coefficient (0-1)
- Polarization index (0-10)

**Social:**
- Influence receptivity (0-1)
- Status hierarchy position (0-100)
- Network centrality (0-1)

**Persuasion:**
- Manipulation resistance (0-100)
- Compliance probability (0-1)
- Influence susceptibility (0-10)

---

## 🛡️ Defensive Applications

### What This Module Is For ✅

- **Manipulation Detection**: Identify gaslighting, coercion, dark psychology tactics
- **Resistance Training**: Build psychological resilience against influence
- **Misinformation Defense**: Prebunking, inoculation, narrative immunity
- **Threat Assessment**: Insider threats, psychological warfare, corporate espionage defense
- **Research**: Academic study of psychological phenomena
- **Education**: Teaching critical thinking and influence awareness

### Prohibited Uses ❌

- **Manipulation**: Using tools to manipulate or coerce individuals
- **Deception Operations**: Unethical social engineering or fraud
- **Political Manipulation**: Voter manipulation, astroturfing
- **Cult Operations**: Creating or maintaining coercive groups
- **Psychological Harm**: Intentionally causing damage

**Use responsibly. Understand, don't exploit.**

---

## 📚 Research Foundations

### Source Material
- 72,459 lines of psychological operations research
- Intelligence community tradecraft documentation
- Behavioral economics (Kahneman, Tversky, Thaler, Ariely)
- Influence science (Cialdini)
- Political psychology (Dannagal Young - "Wrong")
- Digital diplomacy handbooks
- HUMINT and OPSEC manuals
- Misinformation/disinformation research
- Cult deprogramming literature

### Academic Foundations
- Prospect Theory (Kahneman & Tversky)
- Motivated Reasoning Theory
- Identity-Protective Cognition
- Affective Polarization Research
- Social Influence Models
- Conditioning & Behavioral Psychology
- Cognitive Dissonance Theory
- Narrative Psychology

---

## 🤝 Contributing

To extend PSYCH_MODULE:

1. **Inherit from PsychModel**:
```python
from PSYCH_MODULE.core import PsychModel

class MyNewAnalyzer(PsychModel):
    def __init__(self):
        super().__init__()
    
    def analyze(self, data):
        # Your analysis logic
        return results
```

2. **Implement Standard Methods**: analyze(), train(), export(), reset()
3. **Add to Appropriate Module**: Place in relevant submodule
4. **Update `__init__.py`**: Export your class

---

## 📝 Module Reference

| Module | Classes | Primary Use |
|--------|---------|-------------|
| cognitive | 8 | Cognitive biases, heuristics |
| behavioral | 7 | Behavioral economics, habits |
| identity | 6 | Narrative identity, polarization |
| emotional | 5 | Emotion detection, regulation |
| social | 6 | Social influence, networks |
| integration | 4 | LLM integration |
| persuasion | 20 | Dark psychology, Cialdini |
| tradecraft | 12 | HUMINT, social engineering |
| misinformation | 8 | Debunking, viral dynamics |
| diplomacy | 7 | Crisis management |
| game | 6 | Spook Chat profiling |
| psychological_warfare | 9 | PSYOP, stress inoculation |
| corporate_espionage | 8 | Executive targeting |
| surveillance | 7 | Counter-surveillance |
| civic_virtue | 6 | Virtue signaling, governance |
| virtue_simulation | 5 | Diffusion modeling |
| digital_diplomacy | 11 | DDDE, NNCS, PPRE |
| identity_engineering | 17 | MICE, NIRE, EBES, manipulation |

**Total: 170+ classes across 18 modules**

---

## 🎯 Status: ✅ SATURATED

All major systems from the 72,459-line source document have been extracted, systematized, and implemented. PSYCH_MODULE is feature-complete.

### Coverage Achieved:
- ✅ Cognitive biases and heuristics
- ✅ Behavioral economics models
- ✅ Identity and polarization systems
- ✅ Emotional processing engines
- ✅ Social influence dynamics
- ✅ LLM integration frameworks
- ✅ Cialdini's 7 Principles (complete)
- ✅ Dark psychology tactics
- ✅ HUMINT tradecraft
- ✅ Misinformation warfare
- ✅ Diplomatic systems (DDDE, NNCS, PPRE)
- ✅ Identity engineering (MICE, NIRE, EBES, EFMR)
- ✅ Manipulation detection (8 systems)
- ✅ Institutional targeting (GPSE, IIFG, CNG)
- ✅ Psychological warfare
- ✅ Corporate espionage
- ✅ Surveillance/countersurveillance
- ✅ Civic virtue modeling

---

## 📞 Documentation

For detailed module documentation:
- See individual module READMEs in each subdirectory
- Review source code docstrings for class-level documentation
- Check examples above for common usage patterns

---

**PSYCH_MODULE: Complete psychological intelligence in a standalone Python package.**

*"Understanding is defense."*

---

**Version**: 1.0.0-complete  
**Last Updated**: 2025  
**Total Systems**: 18 modules, 170+ classes  
**Source Lines**: Extracted from 72,459 lines of research
