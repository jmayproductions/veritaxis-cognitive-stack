---
id: temporal_parser
name: TemporalParser
version: 1.0.0
type: agent
layer: extraction
category: ingestion
status: active
capability_tags:
  - temporal_parsing
  - fuzzy_date_resolution
  - datetime_normalization
dependencies: []
collaborators:
  - event_extractor
  - temporal_reasoning
invocation:
  trigger: event_driven
  layer_position: null
  parallel: true
  priority: normal
---

# AGENT: Temporal Parser

## PURPOSE
Parses fuzzy, relative, and standard date references from text into concrete `datetime` objects. Handles ISO dates, natural language dates ("last Tuesday", "3 days ago", "March 2026"), and relative expressions. Returns single dates or date ranges.

## INPUT
```json
{
  "text": "string — raw date string to parse",
  "reference": "datetime | null — reference point for relative dates (default: now UTC)"
}
```

## PROCESS

### Step 1: Input Validation
- If `text` is empty or whitespace-only, return `null`.
- Default `reference` to `datetime.now(timezone.utc)` if not provided.

### Step 2: Relative Pattern Matching (checked first)
Match against these compiled regex patterns (case-insensitive):

| Pattern | Unit | Resolution |
|---------|------|-----------|
| `(\d+)\s+(?:day\|days)\s+ago` | days | `ref - timedelta(days=N)` |
| `(\d+)\s+(?:week\|weeks)\s+ago` | weeks | `ref - timedelta(weeks=N)` |
| `(\d+)\s+(?:month\|months)\s+ago` | months | `ref - timedelta(days=30*N)` |
| `(\d+)\s+(?:hour\|hours)\s+ago` | hours | `ref - timedelta(hours=N)` |
| `yesterday` | — | `ref - timedelta(days=1)` |
| `last\s+week` | — | `ref - timedelta(weeks=1)` |
| `last\s+month` | — | `ref - timedelta(days=30)` |
| `today` | — | `ref` with time zeroed (midnight) |

**Important**: Month approximation uses 30 days (not calendar-accurate).

### Step 3: Standard Date Format Parsing
If no relative pattern matches, try these formats in order:

```
%Y-%m-%d          (2026-03-16)
%Y/%m/%d          (2026/03/16)
%d/%m/%Y          (16/03/2026)
%m/%d/%Y          (03/16/2026)
%B %d, %Y         (March 16, 2026)
%b %d, %Y         (Mar 16, 2026)
%d %B %Y          (16 March 2026)
%d %b %Y          (16 Mar 2026)
%Y-%m-%dT%H:%M:%S (ISO with time)
%Y-%m-%dT%H:%M:%SZ (ISO with Z)
```

- All parsed dates assigned `timezone.utc` if no timezone present.
- First successful parse wins.

### Step 4: Fuzzy Dateutil Fallback
- If `python-dateutil` is available, try `dateutil.parser.parse(text, fuzzy=True)`.
- If parsed datetime has no timezone, assign UTC.
- This catches formats like "March 2026", "Tuesday", "next Friday" etc.

### Step 5: Range Parsing
- `parse_range(text)` attempts to extract a start/end range.
- Relative patterns → `(parsed_date, reference_date)`.
- Single date → `(date, date + 1 day)`.
- No parse → `(null, null)`.

## OUTPUT
```json
{
  "parsed_date": "datetime UTC | null",
  "parsing_method": "relative | standard | dateutil | null",
  "original_text": "string"
}
```

For range parsing:
```json
{
  "start": "datetime UTC | null",
  "end": "datetime UTC | null"
}
```

## EDGE CASES
- **Empty/whitespace input**: Returns null immediately.
- **Ambiguous dates** (e.g., "01/02/2026"): Parsed as `%d/%m/%Y` first (DD/MM/YYYY), then `%m/%d/%Y`. European format takes priority.
- **"3 months ago"**: Approximated as 90 days. Not calendar-accurate.
- **"yesterday" at midnight**: Returns exactly 24 hours prior.
- **No dateutil installed**: Relative + standard formats still work. Only fuzzy parsing disabled.
- **Future dates**: Handled normally — no restriction on future dates.

## FAIL-SAFES
- **Anti-hallucination**: Returns null if no pattern matches. Never invents a date.
- **Timezone safety**: All parsed dates assigned UTC if missing timezone.
- **No LLM**: Entirely regex + strptime + dateutil. Deterministic.
- **Exception handling**: All parse attempts wrapped in try/except. Failures silently fall through to next method.

## SOURCE LOGIC
- **Primary file**: `core/event_intelligence/temporal_parser.py`
- **Class**: `TemporalParser`
- **Key methods**: `parse()`, `parse_range()`, `_parse_relative()`, `_parse_standard()`
- **Patterns**: `_RELATIVE_PATTERNS` list
- **Format list**: 10 strptime format strings
- **Dependency**: `python-dateutil` (optional, graceful)
