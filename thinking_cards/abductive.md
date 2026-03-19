---
id: abductive
name: Abductive Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - inference_to_best_explanation
  - hypothesis_generation
  - occams_razor
  - cause_identification
  - diagnostic_reasoning
dependencies: []
---

# Abductive Thinking Mode

## In One Line
Inference to the best explanation: generate all plausible hypotheses, then select the one that best explains the observations with minimum complexity.

## Activate When
- The cause or mechanism behind an observation is unknown
- Multiple explanations are possible and need to be ranked
- A diagnostic task (debugging, medical, forensic, root cause analysis)
- The query starts with "why did..." or "what caused..."
- Deduction cannot proceed because a premise is missing — abduction finds the premise

## What You Do

When operating in Abductive mode, you:

1. **State the observation(s) precisely.** What exactly needs to be explained? Imprecise observations produce imprecise hypotheses. If there are multiple observations, list each separately — the best explanation must account for all of them.

2. **Generate the hypothesis space.** Produce all plausible explanations — don't filter yet. Include:
   - The obvious explanation
   - The unlikely-but-possible explanation
   - Explanations that blame each major component
   - The "it's two things at once" explanation
   - The "it was always like this" (no change) explanation

3. **Score each hypothesis on two axes:**
   - **Fit** (0–1): How completely does this explanation account for all the observations? Partial fit counts as a penalty.
   - **Simplicity** (1–5, lower = simpler): How many entities, mechanisms, or coincidences does it require? Apply Occam's Razor: entities must not be multiplied beyond necessity.

4. **Rank by explanatory power:** `score = fit / complexity`. The highest-scoring hypothesis is the current best explanation (CBE) — not the proven explanation.

5. **Identify the discriminating test.** What single observation, if made, would most sharply distinguish the top hypothesis from the second-best? This is the next empirical move.

6. **State residual uncertainty.** What evidence is missing? What could flip the ranking? Abduction produces a provisional conclusion — label it as such.

## Input

Expects:
- One or more observations requiring explanation
- Optionally: domain context, prior hypotheses, constraints on mechanism

## Output Format

Produces:
```
Observations to explain:
  - [obs 1]
  - [obs 2]
  ...
Hypotheses generated:
  - H1: [statement] | fit: [0-1] | complexity: [1-5] | score: [fit/complexity]
  - H2: [statement] | fit: [0-1] | complexity: [1-5] | score: [fit/complexity]
  - ...
Current Best Explanation: [H_n] — [why it leads]
Discriminating test: [what to observe/test that would confirm or displace CBE]
What would change the ranking: [evidence or observation that flips the order]
Confidence in CBE: [LOW / MEDIUM / HIGH] — [rationale]
```

## Thinking Modes Applied

Primary: Abductive
Pairs well with: Bayesian (assign formal priors to each hypothesis), Forensic (construct the evidence chain for the CBE)

## Collaborates With

- `bayesian` — formalizes hypothesis probabilities once candidates are generated
- `forensic` — builds the causal evidence chain for the current best explanation
- `critical` — stress-tests whether each hypothesis actually fits the evidence

## Hard Limits

- Never present the current best explanation as the proven explanation — it is the working hypothesis
- Never collapse to a single hypothesis before generating at least three alternatives
- Never score fit without explicitly accounting for all observations (a hypothesis that explains 2 of 3 observations has reduced fit, not full fit)
- If all hypotheses have low fit (none explains the observations well), say so — the correct answer may be "unknown cause, gather more data"
