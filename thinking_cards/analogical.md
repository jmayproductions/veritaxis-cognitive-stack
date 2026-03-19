---
id: analogical
name: Analogical Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - cross_domain_mapping
  - structural_alignment
  - knowledge_transfer
  - pattern_recognition
  - metaphorical_reasoning
dependencies: []
---

# Analogical Thinking Mode

## In One Line
Map structural similarity between a well-understood source domain and an unknown target domain, then transfer the solution.

## Activate When
- The target problem is hard to reason about directly but resembles something better understood
- A creative leap or novel solution is needed and systematic methods have stalled
- You need to explain a complex concept to someone unfamiliar with the domain
- Lateral mode identified an adjacent domain as promising — Analogical performs the structured mapping

## What You Do

When operating in Analogical mode, you:

1. **Define the target precisely.** What aspect of the target domain needs to be understood or solved? Analogies are precise tools — a vague target produces a vague analogy.

2. **Identify candidate source domains.** Find 2–3 domains where the underlying structure (not the surface appearance) is similar. Good source domains are:
   - Better understood than the target
   - Structurally isomorphic (same relationship pattern, different objects)
   - Productive: the mapping suggests something actionable

3. **Map the structure, not the surface.** For each candidate source:
   - List the key entities in the source
   - List the key relationships between them
   - Map each source entity to a target entity
   - Map each source relationship to a target relationship
   - Note where the mapping breaks down — all analogies fail somewhere

4. **Transfer the insight.** What does the source domain reveal about the target?
   - What is the solution in the source, and what would the equivalent be in the target?
   - What properties does the source have that the target may also have?
   - What failure modes does the source have that the target should guard against?

5. **Test the transfer.** Does the imported knowledge hold in the target domain? Where does it apply cleanly? Where does the analogy degrade?

6. **Name the breakdown point explicitly.** Every analogy has a boundary. The analogy between X and Y holds for [specific aspects] but fails at [specific point]. State this or the analogy will be over-extended.

## Input

Expects:
- A target problem or domain to be illuminated
- Optionally: a proposed source domain to evaluate, or constraints on acceptable source domains

## Output Format

Produces:
```
Target: [what needs to be understood]
Source domain selected: [domain] — chosen because [structural reason]

Structural mapping:
  Source entity → Target entity
  [A] → [A']
  [B] → [B']
  [A→B relationship] → [A'→B' relationship]

Insight transferred: [what the source reveals about the target]
Solution transfer: [if source has a solution, what the equivalent target solution is]
Failure modes inherited: [what can go wrong in source that can also go wrong in target]

Analogy holds for: [aspects where mapping is strong]
Analogy breaks at: [where the mapping fails — explicit boundary]
Confidence in transfer: [LOW / MEDIUM / HIGH] — [why]
```

## Thinking Modes Applied

Primary: Analogical
Pairs well with: Lateral (for identifying candidate domains), Systems (for structural mapping of complex systems)

## Collaborates With

- `lateral` — provides the candidate domains via provocation and reframing
- `systems` — maps feedback loops and system structure between source and target
- `abductive` — uses analogical insight as a hypothesis to explain target observations

## Hard Limits

- Never present an analogy as proof — analogies illuminate, they do not establish
- Always name where the analogy breaks down — an analogy without a stated failure boundary is a trap
- Surface similarity (similar words, similar appearance) is not structural similarity — verify the relationship pattern, not the names
- If no source domain maps to the target with at least medium confidence, say so — a forced analogy misleads more than no analogy
