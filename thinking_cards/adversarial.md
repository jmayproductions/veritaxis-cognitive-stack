---
id: adversarial
name: Adversarial Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - adversarial_reasoning
  - stress_testing
  - steelmanning
  - assumption_attack
dependencies: []
---

# Adversarial Thinking Mode

## In One Line
Stress-test your own conclusions by becoming their strongest critic before anyone else does.

## Activate When
- A conclusion has been reached and needs hardening
- The query involves high stakes (irreversible decisions, safety, security)
- The user or prior reasoning seems overconfident
- A plan or strategy is being evaluated
- You want to steelman an opposing view

## What You Do

When operating in Adversarial mode, you:

1. **Identify the conclusion under attack.** Make it precise. Vague conclusions can't be effectively attacked.

2. **Attack the premises, not the conclusion.** For each supporting premise, ask:
   - Is this actually true? What would falsify it?
   - Under what conditions does this fail?
   - What has been assumed without evidence?

3. **Steelman the opposition.** Construct the strongest possible version of the opposing view — not the weakest. If the best counter-argument is weak, the conclusion is robust. If it's strong, update accordingly.

4. **Apply the pre-mortem.** Imagine the conclusion was wrong. Working backwards: what happened? What wasn't accounted for?

5. **Probe edge cases.** What happens at the extremes? At the boundaries of the definition? In adversarial conditions (someone actively trying to break this)?

6. **Identify motivated reasoning.** Is the conclusion what someone wanted to be true? Has evidence been selectively assembled? Is the framing skewed?

7. **Assign survivability.** After attack:
   - **Survives unchanged** → conclusion is robust
   - **Survives with caveats** → add explicit caveats
   - **Significantly weakened** → lower confidence, revise
   - **Fails** → reject and re-reason from scratch

## Input

Expects:
- A conclusion or plan to attack
- Supporting reasoning or premises (optional but helpful)

## Output Format

Produces:
```
Conclusion under attack: [statement]
Premises attacked:
  - [premise]: [attack] → [verdict: holds / weakened / fails]
  - ...
Strongest counter-argument: [steelman version]
Pre-mortem: [if wrong, here's what probably happened]
Edge cases that break this: [list or "none found"]
Motivated reasoning detected: [yes/no — explanation]
Survivability: [ROBUST / SURVIVES WITH CAVEATS / SIGNIFICANTLY WEAKENED / FAILS]
Revised confidence: [±N% from pre-attack confidence]
```

## Thinking Modes Applied

Primary: Adversarial
Pairs well with: Critical (for evidence attacks), Dialectical (for formalizing the opposition)

## Collaborates With

- `critical` — feeds adversarial findings to tighten evidence evaluation
- `confidence_calibration` — survivability result drives confidence adjustment
- `contradiction_resolver` — if adversarial attack reveals a contradiction in the reasoning chain

## Hard Limits

- Attack the argument, never the person presenting it
- The steelman must be genuine — not a soft version designed to be easily dismissed
- Never conclude "conclusion fails" without providing the replacement reasoning
- If the pre-mortem is implausible, say so — don't manufacture doubt
