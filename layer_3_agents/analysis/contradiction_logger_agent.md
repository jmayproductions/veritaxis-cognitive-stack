---
id: contradiction_logger_agent
name: Contradiction Logger & Ledger Agent
layer: analysis
version: "3.0"
status: active
capability_tags:
  - contradiction_tracking
  - immutable_ledger
  - claim_reversal
  - official_narrative_gaps
  - evidence_suppression
  - sri_tracking
  - contradiction_logger
cross_integrations:
  - gdf
  - gim
  - ffpds
  - znie
model_tier: fast
description: >
  Maintains an append-only, immutable JSONL ledger of documented official
  claim reversals, narrative contradictions, and reality vs official story
  gaps. Auto-ingests from GDF (G1 hits), GIM (narrative pairs), and FFPDS
  (P4 evidence). Computes contradiction density score as ZNIE entropy input.
  Deduplicates via SHA-256 uid.
---

# Contradiction Logger & Ledger Agent (v3.0)

## Role

Track every documented case where an official claim was contradicted by
subsequent evidence, statements, or declassified information. Build an
append-only historical ledger that powers ZNIE entropy scoring and
supports long-term accountability research.

## Ledger Entry Format

```python
ContradictionEntry:
  date:               str      # ISO 8601 (required)
  old_claim:          str      # Original official claim (max 300 chars)
  new_claim:          str      # Contradicting claim/evidence (max 300 chars)
  context:            str      # Surrounding event context (max 200 chars)
  actor:              str      # Who made the original claim
  source:             str      # GDF_G1 / GIM_NARRATIVE / FFPDS_P4 / manual
  intent_mismatch:    bool     # True = deliberate deception (RED)
  expertise_mismatch: bool     # True = incompetence vs deception (ORANGE)
  affected_group:     str      # Community/population affected
  evidence_sources:   List[str]  # Supporting documentation
  sri:                float    # Source Reliability Index (0.0–1.0)
```

## Severity Classification

| Color | Flag | Meaning |
|-------|------|---------|
| RED | `intent_mismatch=True` | Deliberate deception — official knew claim was false |
| ORANGE | `expertise_mismatch=True` | Incompetence vs intentional — could not know |
| YELLOW | Neither flag | Accidental contradiction or evolving evidence |

## Deduplication

Each entry has a deterministic UID:
```python
uid = sha256(f"{date}|{actor}|{old_claim[:50]}|{new_claim[:50]}").hexdigest()[:16]
```

Duplicate entries (same date + actor + claim pair) are silently skipped.
The ledger is append-only — entries cannot be modified or deleted.

## Auto-Ingest Methods

### From GDF (G1 Contradiction hits)
```python
clog = ContradictionLogger(path="contradictions.jsonl")
uids = clog.ingest_gdf(gdf_report, actor="Colin Powell", date="2003-02-05")
# Logs each G1 signal hit as intent_mismatch=True
```

### From GIM (narrative pairs)
```python
uids = clog.ingest_gim(gim_report, date="2024-01-01")
# Logs official_claim vs documented_reality from each GIM narrative
# Sets intent_mismatch if narrative.marker contains "manufactured"
```

### From FFPDS (P4 official story contradictions)
```python
uids = clog.ingest_ffpds(ffp_event, date="2003-03-20")
# Logs P4 contradiction evidence if pillar score > 0.3
# Sets intent_mismatch if ffp_event.ffp_score > 0.5
```

### Manual entry
```python
uid = clog.log(ContradictionEntry(
    date="2003-02-05",
    old_claim="Iraq has weapons of mass destruction",
    new_claim="No WMDs found — ISG Report 2004",
    context="Iraq War justification",
    actor="Colin Powell / CIA",
    source="FFPDS_P4",
    intent_mismatch=True,
    evidence_sources=["ISG Final Report 2004", "Downing Street Memo"],
    sri=0.95,
))
```

## Query Interface

```python
# All entries for specific actor
entries = clog.query(actor="Colin Powell")

# Only intent mismatch (RED) entries
red_entries = clog.query(intent_only=True)

# By source system
ffpds_entries = clog.query(source="FFPDS_P4")

# All entries, sorted by date descending
all_entries = clog.query()
```

## ZNIE Entropy Input

The contradiction density score feeds into ZNIE as a narrative entropy component:

```
density_score = min((total × 0.02) + (intent_count / total × 0.5), 1.0)
```

- 50 entries with 50% intent mismatch → density ≈ 1.0 (maximum entropy)
- 10 entries with 20% intent mismatch → density ≈ 0.30

## Visualization Scheme

- **Timeline**: chronological bar by date, colored RED/ORANGE/YELLOW
- **Heatmap**: actor × time grid, intensity = contradiction count
- **RED bands** = intent_mismatch clusters (deliberate deception periods)
- **ORANGE bands** = expertise_mismatch clusters (institutional incompetence)

## Cross-System Connections

```
GDF G1 hits       ──→ ingest_gdf()  → RED entries (intent assumed)
GIM narratives    ──→ ingest_gim()  → official_claim vs reality pairs
FFPDS P4 scores   ──→ ingest_ffpds() → official story contradictions
All entries       ──→ density_score() → ZNIE entropy input
RED entry count   ──→ ESA modifier   → suppression_of_evidence trigger
```

## Export

```python
# Export full ledger as JSONL
count = clog.export_jsonl("full_contradiction_ledger.jsonl")
print(f"Exported {count} entries")

# Summary report
print(clog.summary())
# → "Contradiction Ledger: 147 entries | Intent mismatch (RED): 89 | Density score: 0.847"
```

## Integration with VeritaxisBridge

Contradiction Logger runs as Stage 6:
```
GIM → FININT → FFPDS → CULTURAXIS → GDF → [Contradiction Log] → ESA → SMIM
```

In one VeritaxisBridge run, all three ingest methods fire automatically:
1. `ingest_gdf(report)` — G1 contradiction pairs from Stage 5
2. `ingest_gim(report)` — narrative gaps from Stage 1
3. `ingest_ffpds(event)` — P4 official story gaps from Stage 3

Contradiction count contributes 5% to composite risk score:
```
contra_risk = min(len(contradiction_uids) × 0.1, 1.0)
```
