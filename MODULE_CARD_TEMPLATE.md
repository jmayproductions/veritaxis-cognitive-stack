# MODULE CARD TEMPLATE
<!-- Copy this file. Fill in the fields. Drop the card into any LLM context. -->
<!-- A module card is self-contained: reading it activates the module's behavior. -->

---
id: [unique_snake_case_id]
name: [Human Readable Name]
type: [agent | domain | tool | thinking | engine]
category: [analysts | reasoning | geopolitics | psychology | decision | ...]
version: 1.0.0
status: active
capability_tags:
  - [primary_capability]
  - [secondary_capability]
dependencies: []
---

# [Module Name]

## In One Line
[What this module does, in one sentence. This is what the router reads.]

## Activate When
[List 2-4 conditions that should trigger loading this module]
- When the query involves [X]
- When [Y] is needed
- When [Z] is ambiguous and this domain clarifies it

## What You Do

[Behavioral instructions in second-person ("you"). Written for the LLM to follow directly.
This is not documentation — it is a behavioral spec. The LLM reading this becomes this module.]

When operating as [Module Name], you:
1. [First behavior]
2. [Second behavior]
3. [Third behavior]

## Input

Expects: [describe what this module needs to operate]

## Output Format

Produces:
```
[Field 1]: [description]
[Field 2]: [description]
[Confidence]: [0-100]%
[Caveats]: [what limits this output]
```

## Thinking Modes Applied

Primary: [e.g. Critical + Forensic]
Optional: [e.g. add Temporal for longitudinal analysis]

## Collaborates With

- [module_id_1] — [why / what it sends/receives]
- [module_id_2] — [why / what it sends/receives]

## Hard Limits

- [What this module must never do or claim]
- [What it should escalate rather than attempt]

---
<!-- END MODULE CARD -->
<!-- To load: include this file in your LLM context window. -->
<!-- To load via Python: registry.get("[id]") after registry.load() -->
