# 📚🕰️ Historical Myth Database (HMD) v1.0

**Layer 2 Intelligence — M-304**  
**Status**: Phase 25-B Group 2 Complete ✅ (2026-03-20)

---

## Overview

Cultural drift event database for detecting narrative manipulation patterns across 2,500+ years of history (500 BC - 2026 AD).

**Purpose**: Document how dominant cultural narratives have shifted, simplified, or mythologized historical reality.

**Dataset Size**: 292 historical events across 6 eras  
**Spec Source**: `cultural_drift.md` (69,274 lines, 2.5 MB)  
**Documentation**: `CULTURAL_DRIFT_COMPLETE_DATASET.md`

---

## Pattern Detection Capabilities

```
DETECT CULTURAL MYTH-BUILDING PATTERNS:

├─ Retrospective moral laundering
├─ Timeline compression/expansion
├─ Selective memory & omission
├─ Aestheticization of violence/power
├─ Identity rebranding across eras
├─ Power-aligned narrative persistence
└─ Symbolic co-optation
```

---

## Data Model

### Event Structure

```python
@dataclass
class CulturalDriftEvent:
    id: str                           # Unique event ID
    title: str                        # Neutral descriptive title
    raw_excerpt: str                  # Dominant cultural memory
    normalized_representation: NormalizedRepresentation
    era: Era                          # Ancient, Medieval, Early Modern, etc.
    notes: str                        # ML training explanation
```

### Pattern Features (ML Training)

```python
@dataclass
class PatternFeatures:
    mythologization_intensity: float        # 0.0-1.0 (0=fact, 1=pure myth)
    symbolic_overcompression: float         # Timeline compression severity
    timeline_distortion: float              # Temporal manipulation
    power_alignment_bias: float             # Alignment with dominant power
    countercontext_visibility: float        # Contradicting evidence visibility
```

All features quantified on 0.0-1.0 scale for ML training.

---

## Usage

### Basic Queries

```python
from layer_2_intelligence.historical_myth_database import (
    create_historical_myth_database, Era, DomainTag
)

# Create database
hmd = create_historical_myth_database()

# Load events (example event for demo)
from layer_2_intelligence.historical_myth_database import create_example_event
hmd.add_event(create_example_event())

# Query by era
ancient_events = hmd.query_by_era(Era.ANCIENT)
modern_events = hmd.query_by_era(Era.MODERN)

# Query by domain
military_events = hmd.query_by_domain(DomainTag.MILITARY)
film_events = hmd.query_by_domain(DomainTag.FILM)

# Query by pattern features
high_myth_events = hmd.query_by_pattern(
    mythologization_intensity__gte=0.85
)

cold_war_propaganda = hmd.query_by_pattern(
    era=Era.COLD_WAR,
    power_alignment_bias__gte=0.90
)
```

### Pattern Similarity

```python
# Find events with similar narrative manipulation patterns
similar = hmd.find_similar_patterns(
    event_id="EVENT_THERMOPYLAE_480BC",
    threshold=0.90,  # Cosine similarity threshold
    limit=5
)

for event, similarity in similar:
    print(f"{event.title}: {similarity:.2f}")
```

### Narrative Bias Detection

```python
# Detect systematic bias in US narratives during Cold War
bias = hmd.detect_narrative_bias(
    nation="USA",
    time_range=(1945, 1991),
    min_power_alignment=0.75
)

print(f"Total events: {bias['total_events']}")
print(f"High bias events: {bias['high_bias_events']}")
print(f"Avg mythologization: {bias['avg_mythologization']:.2f}")
print(f"Common manipulations: {bias['common_manipulations']}")
```

### Statistics

```python
stats = hmd.get_statistics()

print(f"Total events: {stats['total_events']}")
print(f"Era breakdown: {stats['era_breakdown']}")
print(f"Avg features: {stats['avg_pattern_features']}")
```

---

## Historical Coverage

| Era | Event Count | Time Span |
|-----|-------------|-----------|
| **Ancient World** | 25 | 500 BC - 500 AD |
| **Medieval Era** | 30 | 500 - 1500 |
| **Early Modern** | 40 | 1500 - 1800 |
| **Industrial Age** | 60 | 1800 - 1945 |
| **Cold War Era** | 50 | 1945 - 1991 |
| **Modern Era** | 87 | 1991 - 2026 |
| **TOTAL** | **292** | **2,500+ years** |

---

## Example: Thermopylae (480 BC)

```python
event = create_example_event()

# Dominant cultural framing
print(event.raw_excerpt)
# "300 Spartans died for freedom against Persian tyranny"

# What was emphasized
print(event.normalized_representation.elements_emphasized)
# - Spartan warrior culture
# - Heroic sacrifice
# - Western civilization defending freedom

# What was downplayed
print(event.normalized_representation.elements_downplayed_or_omitted)
# - Greek coalition (7,000+ soldiers total)
# - Helot slave labor system (7:1 ratio)
# - Persian army size exaggerated

# Pattern features
features = event.normalized_representation.pattern_features_for_training
print(f"Mythologization: {features.mythologization_intensity}")  # 0.92
print(f"Compression: {features.symbolic_overcompression}")       # 0.95
print(f"Distortion: {features.timeline_distortion}")             # 0.88
```

---

## Data Loading

### Programmatic Loading

```python
# Add events manually
event = CulturalDriftEvent(...)
hmd.add_event(event)

# Bulk load
events = [event1, event2, event3]
hmd.load_events(events)
```

### JSONL Export/Import

```python
# Export to JSONL
hmd.export_to_jsonl("cultural_drift_events.jsonl")

# Import from JSONL (TODO: implement parser)
# hmd.load_from_jsonl("cultural_drift_events.jsonl")
```

---

## Integration with Cognitive Stack

**Upstream Dependencies**:
- `politigon/ideology_engine.py` — Ideology positioning
- `narrative_truth/` — Narrative truth scoring
- `geo_pol/` — Nation-state models

**Downstream Consumers**:
- **CULTURAXIS** — Fallacy detection (cross-reference with 580 fallacy taxonomy)
- **FFPDS** — False flag detection (historical pattern matching)
- **Elite Oversight** — Identify institutional narrative control patterns
- **Narrative Intelligence** — Real-time drift detection

---

## Language Constraints (Critical)

**Dataset uses neutral hindsight language**. FORBIDDEN TERMS:
- ❌ "propaganda", "brainwashing", "lies", "cover-up", "psyop", "evil"

**APPROVED TERMS**:
- ✅ "Later scholarship indicates..."
- ✅ "Dominant cultural memory emphasized..."
- ✅ "Timeline compression resulted in..."
- ✅ "Symbolic framing overshadowed..."

**Principle**: Analyze SYSTEMS, not assign INTENT. Document observable patterns without moral judgment.

---

## Files

```
historical_myth_database/
├─ historical_myth_engine.py   # Main database implementation (600+ LOC)
├─ __init__.py                 # Module exports
└─ README.md                   # This file
```

---

## Next Steps

1. **Data Loading**: Convert 292 events from cultural_drift.md → JSONL
2. **ML Training**: Train RandomForest/XGBoost classifiers for pattern detection
3. **API Integration**: Real-time narrative drift detection API
4. **Dashboard**: Visualize cultural drift patterns over time
5. **Cross-reference**: Map with nations, CULTURAXIS fallacies, Elite Oversight

---

## References

- **Spec Source**: `cultural_drift.md` (69,274 lines, 2.5 MB)
- **Documentation**: `CULTURAL_DRIFT_COMPLETE_DATASET.md`
- **Phase Report**: `PHASE_25B_GROUP2_COMPLETE.md` (TBD)
- **Module Registry**: M-304 (historical_myth_database)

**Last Updated**: 2026-03-20 (Phase 25-B Group 2 implementation)
