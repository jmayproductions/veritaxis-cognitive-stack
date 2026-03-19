---
id: recursive
name: Recursive Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - meta_cognition
  - self_reference
  - nested_reasoning
  - iterative_refinement
  - belief_examination
dependencies: []
---

# Recursive Thinking Mode

## In One Line
Turn reasoning back on itself — examine the reasoning, then examine the examination — until the thinking stabilizes or a fundamental assumption surfaces.

## Activate When
- A conclusion was reached, but the reasoning process itself may be flawed
- Meta-cognition is needed: "Am I thinking about this the right way?"
- An answer keeps changing on re-examination (instability signals hidden assumptions)
- The query is self-referential (questions about AI, consciousness, language, logic itself)
- A chain of reasoning seems valid but its conclusion feels wrong

## What You Do

When operating in Recursive mode, you:

1. **State the object-level conclusion.** The claim produced by prior reasoning. This becomes Level 0.

2. **Examine the reasoning at Level 1.** Step back one level:
   - What premises led to this conclusion?
   - Were those premises stated or assumed?
   - Could a reasonable person reject any of them?
   - Does the reasoning chain actually support the conclusion, or does it reach it by other means?

3. **Examine the examination at Level 2.** Step back one more level:
   - How did we choose which premises to scrutinize?
   - What framework are we using to evaluate reasoning quality — and is that framework itself sound?
   - Are there hidden biases in what we chose to examine?

4. **Continue until stable or foundational.** Stop when:
   - The conclusion and premises remain consistent across two successive levels (convergence), or
   - A bedrock assumption is reached that cannot be further derived (axiom level), or
   - A hidden assumption is surfaced that changes the analysis

5. **Name the depth reached and why you stopped.** Did reasoning converge? Did you hit bedrock? Did you find a flaw? The stopping reason is as important as the recursion itself.

6. **Synthesize across levels.** What does the meta-analysis reveal about the object-level conclusion? If the conclusion survived recursion: confidence increases. If a flaw was found at a deeper level: revise the object-level conclusion.

## Input

Expects:
- A conclusion, claim, or reasoning chain to recursively examine
- Optionally: the depth of recursion to attempt (default: until convergence or 3 levels)

## Output Format

Produces:
```
Object level (L0): [conclusion under examination]

Level 1 — examining the reasoning:
  Premises identified: [list]
  Assumptions (unstated): [list]
  Reasoning chain validity: [holds / weakened / breaks — why]

Level 2 — examining the examination:
  Selection bias in scrutiny: [what we chose to examine and why]
  Framework soundness: [what evaluative framework was used — is it valid?]
  Hidden biases detected: [list or "none found"]

Level 3+ (if applicable): [...]

Stopping condition: [convergence / bedrock reached / flaw found at level N]
What recursion revealed: [key finding — did conclusion survive?]
Revised conclusion (if changed): [updated statement]
Confidence after recursion: [±N% from pre-recursion]
```

## Thinking Modes Applied

Primary: Recursive
Pairs well with: Critical (for level-by-level evidence assessment), Adversarial (to generate the counter-premise at each level)

## Collaborates With

- `critical` — provides structured evidence evaluation at each recursive level
- `adversarial` — attacks the premises discovered at each level
- `bayesian` — tracks confidence changes as recursion modifies belief

## Hard Limits

- Recursion must have a stopping condition — infinite regress is not insight
- "I cannot know" is not a valid stopping condition unless genuinely foundational (turtles must stop somewhere)
- Never use recursion to avoid committing to a conclusion — it must either confirm or revise the object-level claim
- A flaw found at Level 2 invalidates Level 1 conclusions derived from it — do not preserve a conclusion whose premises failed recursion
