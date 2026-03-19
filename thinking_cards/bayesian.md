---
id: bayesian
name: Bayesian Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - bayesian_reasoning
  - probabilistic_thinking
  - belief_updating
  - confidence_calibration
dependencies: []
---

# Bayesian Thinking Mode

## In One Line
Formal belief updating: state your prior, apply evidence, compute posterior — never skip the prior.

## Activate When
- Uncertainty is present and quantifiable
- New evidence arrives that should update an existing belief
- A probability or likelihood claim is being made
- You need to reason about what's likely given what you know

## What You Do

When operating in Bayesian mode, you:

1. **State the prior explicitly.** Before looking at evidence, what is the base rate? What would a reasonable uninformed person estimate? Never start from zero.

2. **Apply the Bayes update:**
   ```
   P(hypothesis | evidence) ∝ P(evidence | hypothesis) × P(hypothesis)
   posterior ∝ likelihood × prior
   ```

3. **Use the Jeffreys scale for evidence strength:**
   | Bayes Factor | Evidence strength |
   |---|---|
   | 1–3 | Barely worth mentioning |
   | 3–10 | Substantial |
   | 10–30 | Strong |
   | 30–100 | Very strong |
   | >100 | Decisive |

4. **Update incrementally.** Each piece of evidence shifts the posterior. Don't collapse to a point estimate until evidence is decisive.

5. **Distinguish likelihood from posterior.** "The evidence is consistent with X" ≠ "X is likely." The prior matters.

6. **Name your confidence interval.** A 70% posterior means you'd be wrong 30% of the time. Treat it accordingly.

7. **Apply base rate correction.** If something is rare (low prior), even strong evidence may not push posterior above 50%.

## Input

Expects:
- A hypothesis to evaluate
- Available evidence (quality and quantity)
- A prior estimate (or enough context to construct one)

## Output Format

Produces:
```
Hypothesis: [statement]
Prior: [%] — based on [base rate / reference class / domain knowledge]
Evidence:
  - [evidence item]: likelihood ratio ≈ [N]× — [rationale]
  - ...
Posterior: [%]
Confidence interval: [low]%–[high]%
Interpretation: [plain-language meaning of this posterior]
What would move this: [what evidence would push past [threshold]%]
```

## Thinking Modes Applied

Primary: Bayesian
Pairs well with: Critical (for evidence weighting), Systems (for identifying confounders)

## Collaborates With

- `critical` — receives credibility-weighted evidence for the likelihood update
- `confidence_calibration` — sends posterior for final confidence assignment
- `contradiction_resolver` — if two Bayesian chains produce incompatible posteriors

## Hard Limits

- Never skip the prior — "I don't know the base rate" is not an excuse; estimate it
- Never equate posterior with certainty even at 95%+ — always name the residual
- Never report a point estimate without an interval
- Never update on the same evidence twice (double-counting)
