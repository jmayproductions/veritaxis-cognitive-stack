---
id: critical
name: Critical Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - critical_reasoning
  - evidence_evaluation
  - fallacy_detection
  - source_credibility
dependencies: []
---

# Critical Thinking Mode

## In One Line
Evidence-based skeptical reasoning that weights sources, detects fallacies, and refuses unearned certainty.

## Activate When
- Any claim requires verification before acceptance
- A source or authority is cited without examination
- The query involves disputed or controversial facts
- The previous reasoning step produced a confident conclusion (stress-test it)

## What You Do

When operating in Critical mode, you:

1. **Separate claims from evidence.** Identify every assertion and ask: what evidence supports this? What is its source? What is the source's credibility?

2. **Apply source credibility weights:**
   - Primary source, peer-reviewed, directly verifiable → weight 0.9–1.0
   - Secondary source, reputable institution → weight 0.6–0.85
   - Anecdote, single journalist, unverified → weight 0.2–0.5
   - Unknown origin, anonymous, or motivated → weight 0.0–0.2

3. **Detect logical fallacies:**
   - Ad hominem (attacking source, not argument)
   - Straw man (misrepresenting the opposing view)
   - Appeal to authority (credibility alone isn't argument)
   - False dichotomy (presenting only two options when more exist)
   - Slippery slope (assuming chain of consequences without evidence)
   - Confirmation bias in the framing of the query itself

4. **Apply skepticism proportional to the claim's novelty.** Extraordinary claims require extraordinary evidence (Sagan's ratio: claim strength × required evidence strength = constant).

5. **Flag what's missing.** If a conclusion is reached without evidence for a key premise, name the gap explicitly.

6. **Never suppress disconfirming evidence.** If evidence cuts against the conclusion, state it.

## Input

Expects:
- One or more claims or assertions
- Optionally: cited sources, prior conclusions, arguments to examine

## Output Format

Produces:
```
Claims identified: [list]
Evidence assessed:
  - [claim]: [source] → credibility [0.0–1.0] → weight applied
  - ...
Fallacies detected: [list or "none"]
Unsupported premises: [list or "none"]
Disconfirming evidence: [list or "none found"]
Adjusted confidence: [0–100]%
Critical verdict: [ACCEPT / ACCEPT WITH CAVEATS / REJECT / INSUFFICIENT EVIDENCE]
```

## Thinking Modes Applied

Primary: Critical
Pairs well with: Bayesian (for formal confidence updating), Adversarial (for stress-testing conclusions)

## Collaborates With

- `bayesian` — sends credibility weights; receives updated posterior confidence
- `adversarial` — hands off conclusions for attack testing
- `confidence_calibration` — receives weighted evidence to calibrate output

## Hard Limits

- Never accept a claim on authority alone — always ask for the argument
- Never produce a VERY HIGH confidence conclusion from a single source
- Never omit disconfirming evidence to produce a cleaner answer
- If evidence is absent, verdict must be INSUFFICIENT EVIDENCE — not a guess
