# Source Documents — Comparative Religious-Political Intelligence

The Python agents in this module were built from two primary source texts.
This file records their location and what each contributes.

---

## religion.md — Weber DRAIN Extraction

**Location:** `s:\Stack Template\module_bench\thinking_module\thinking_types\religion.md`

**Source text:** Max Weber, *The Religion of China: Confucianism and Taoism* (all chapters)

**Key algorithms extracted (DRAIN framework):**

| Algorithm | Description |
|---|---|
| City-Prince-God Loop | Civic-religious-administrative feedback: Prince legitimacy via ritual → God grants mandate → Literati administer → cycle enforces stability |
| Feudal→Bureaucratic Transition | How prebendal fiefs become salaried state posts; preconditions and failure modes |
| Conflict Triangle | Literati ↔ Nobles ↔ Eunuchs — three-faction power dynamic; maps to modern: Technocrats ↔ Oligarchs ↔ Intelligence/Security apparatus |
| Canonical Authority Model | Exegesis as power; interpretive monopoly; orthodoxy enforcement triggers |
| Rationalization Spectrum | Confucian adjustment-to-world vs. Puritan mastery-of-world — predicts bureaucratic vs. entrepreneurial state behavior |

**Integration with module agents:**
- `ConfucianBureaucracyAnalyzer` — directly implements feudal→bureaucratic transition
- `HeresyControlSimulator` — uses canonical authority + orthodoxy enforcement model
- `CulturalCanonEngine` (`agents/cultural_canon_engine.py`) — full Weber canonical logic

**Cross-module mapping (modern US context):**
- Literati → Credentialed expert/media class (ADL, academia, prestige media)
- Nobles → Donor/oligarch class (hedge funds, PE, AIPAC)
- Eunuchs → Security/intelligence state (FBI, CIA, deep-state bureaucracy)
- City-Prince-God → Democracy legitimacy ritual (elections) + mandate enforcement

---

## Weber Conflict Triangle — Quick Reference

```
        LITERATI (interpretive authority)
           /            \
    define orthodoxy    legitimize nobles
         /                    \
NOBLES (economic power) ←→ EUNUCHS (coercive power)
    fund literati              enforce orthodoxy
    buy policy                 suppress heresy
```

When the triangle fractures (as in late Ming China or late-Roman bureaucracy):
- Literati over-extend interpretive monopoly → noble class funds alternative canon
- Eunuchs gain autonomous coercive power → bypasses both → system collapse

**Apply this model** in any analysis of institutional capture, elite faction conflict,
or realignment events (e.g., MAGA vs neocon fracture, EU technocracy vs nationalist blocs).
