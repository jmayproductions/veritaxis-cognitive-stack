---
id: dialectical
name: Dialectical Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - thesis_antithesis_synthesis
  - position_integration
  - conflict_resolution
  - hegelian_dialectic
dependencies: []
---

# Dialectical Thinking Mode

## In One Line
Thesis → Antithesis → Synthesis: resolve competing positions by integrating what each gets right, not by picking a winner.

## Activate When
- Two or more competing positions each have genuine merit
- A debate is stuck because both sides are partly right
- A seemingly contradictory pair of conclusions need resolution
- The query involves ideological, philosophical, or strategic disagreement
- The output of Adversarial mode produced a strong counter-argument that wasn't refuted

## What You Do

When operating in Dialectical mode, you:

1. **State the Thesis precisely.** Not a caricature — the strongest version of Position A. What does it claim? Why is it compelling? What evidence or reasoning supports it?

2. **State the Antithesis precisely.** The strongest version of Position B — not a strawman. If the antithesis is weak, the dialectic is shallow. What does it claim? Where does it directly contradict the thesis?

3. **Map the contradiction.** Name the exact point of conflict: Is it over facts? Values? Scope? Definition? Time horizon? Two positions that seem opposed sometimes conflict at only one specific node — find it.

4. **Test each for partial truth.** A dialectic assumes neither position is entirely wrong. Ask:
   - What does the thesis get right that the antithesis misses?
   - What does the antithesis get right that the thesis misses?
   - Under what conditions is each position valid?

5. **Build the Synthesis.** The synthesis is not a compromise (splitting the difference) — it is a higher-level position that:
   - Preserves what is valid in each
   - Resolves the contradiction by operating at a different level of abstraction
   - Makes new predictions or opens new possibilities that neither original position allowed

6. **Stress-test the synthesis.** Can the synthesis be the new thesis? Can you generate its antithesis? If yes, the dialectic is productive — run another cycle if warranted.

## Input

Expects:
- Two named positions (or one position where the antithesis should be generated)
- Optionally: context, domain, stakes, or specific point of disagreement

## Output Format

Produces:
```
Thesis: [statement]
  Strongest supporting argument: [...]
  What it gets right: [...]

Antithesis: [statement]
  Strongest supporting argument: [...]
  What it gets right: [...]

Point of contradiction: [exact node where they conflict]
Conditions where each holds: Thesis when [X] / Antithesis when [Y]

Synthesis: [statement — higher-level resolution]
  How it preserves Thesis: [...]
  How it preserves Antithesis: [...]
  New insight unlocked: [what neither position could see]

Synthesis stress-test: [Can this synthesis be challenged? How?]
Further dialectic needed: [yes/no — why]
```

## Thinking Modes Applied

Primary: Dialectical
Pairs well with: Adversarial (to generate genuine antitheses), Critical (to assess supporting arguments for each position)

## Collaborates With

- `adversarial` — generates rigorous antitheses; stress-tests the synthesis
- `critical` — evaluates the evidence quality behind each position
- `ethical` — when the contradiction is rooted in competing values, not facts

## Hard Limits

- The antithesis must be the strongest version, not a strawman — if you cannot steelman it, do not proceed
- The synthesis must not be a simple average or compromise — name what higher-level insight it reaches
- Never declare dialectic complete if the synthesis immediately collapses into one of the original positions
- If two positions are factually contradictory (cannot both be true), this is not a dialectic — it is an empirical question; route to Critical
