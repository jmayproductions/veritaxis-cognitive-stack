# Layer 2 — Intelligence Engines

7 domain-specific intelligence engines for deep analysis.

## Engines

| Directory | ID | Classes | Domain |
|---|---|---|---|
| `geo_pol/` | `geo_pol` | 40+ analyzers | Geopolitical entity analysis |
| `psych_module/` | `psych_module` | 170+ classes | Psychological intelligence |
| `comparative_religious_political_intelligence/` | `comparative_religious` | Weberian analysis | Religion & political systems |
| `physics_math_intelligence/` | `physics_math` | Vector/dynamics | Game physics & mathematics |
| `visual_design_intelligence/` | `visual_design` | Design engine | Retro visual design system |
| `znie/` | `znie` | 50+ modules | Narrative intelligence engine |
| `mindforge_osint/` | `mindforge_osint` | Web UI + API | Visual OSINT platform |

## Usage

```python
from bootstrap import CognitiveStack
stack = CognitiveStack()

geo = stack.load("geo_pol")
viz = stack.load("visual_design")
nar = stack.load("znie")
osi = stack.load("mindforge_osint")
```

## Cross-Engine Integration

```
mindforge_osint (data collection)
    ↓
geo_pol (geopolitical framing)
    ↓
psych_module (behavioral profiling)
    ↓
comparative_religious (institutional framing)
    ↓
znie (narrative synthesis)
```
