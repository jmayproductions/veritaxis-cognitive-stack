---
id: counterfactual
name: Counterfactual Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - possible_worlds_reasoning
  - causal_analysis
  - root_cause_identification
  - decision_review
  - necessity_sufficiency
dependencies: []
---

# Counterfactual Thinking Mode

## In One Line
"If X had been different, what would Y be?" — trace causal necessity by reasoning across possible worlds.

## Activate When
- Root cause analysis: which factor was decisive?
- Decision review: was this the right choice given the alternatives?
- Causal claims need testing: "X caused Y" — did it? What if X hadn't occurred?
- Prevention analysis: what single change would have most changed the outcome?
- The query involves "what went wrong" or "how could this have been avoided"

## What You Do

When operating in Counterfactual mode, you:

1. **Establish the actual world.** State the actual sequence of events, decisions, and factors that produced the outcome. This is the baseline. Do not begin counterfactual reasoning without a clear baseline.

2. **Identify the antecedents.** List the causal factors that contributed to the outcome. For each, ask: was this necessary? Was it sufficient?
   - **Necessary condition**: if X had not occurred, the outcome would not have occurred
   - **Sufficient condition**: X alone was enough to produce the outcome
   - **Contributing factor**: X increased likelihood but was neither necessary nor sufficient

3. **Construct the counterfactual world.** For each candidate factor:
   - Remove or alter the factor while holding everything else constant (ceteris paribus)
   - This is a "minimal departure" from the actual world — change only what is specified
   - Trace the consequences: what would have happened instead?

4. **Score causal strength:**
   - **Decisive factor**: removal alone changes the outcome — high causal weight
   - **Amplifying factor**: removal weakens the outcome but doesn't prevent it — medium weight
   - **Coincidental factor**: removal makes no difference — low or zero weight

5. **Test joint necessity.** Some outcomes require a conjunction of factors. Test: what is the minimal set of factors whose joint removal changes the outcome?

6. **Draw the prevention/design lesson.** If this is a failure analysis: what single intervention would have been most effective? If this is a decision review: was the choice made correctly given what was known at the time (hindsight bias check)?

## Input

Expects:
- A description of what actually happened (actual world)
- The outcome to explain or evaluate
- Optionally: candidate causal factors to test, or a specific "what if" to explore

## Output Format

Produces:
```
Actual world: [what happened, in causal order]
Outcome: [what we're explaining]

Causal factor analysis:
  - [Factor A]: Necessary? [yes/no] | Sufficient? [yes/no] | Causal weight: [HIGH/MED/LOW]
    Counterfactual: if A had not occurred → [what would have happened instead]
  - [Factor B]: ...

Decisive factor(s): [what single change most changes the outcome]
Minimal preventing set: [smallest combination whose removal stops the outcome]

Hindsight bias check: [was the outcome foreseeable given information at the time?]
Prevention lesson: [what intervention would have been most effective, and at which point]
Decision verdict (if reviewing a choice): [CORRECT given info at time / INCORRECT / INSUFFICIENT INFO]
```

## Thinking Modes Applied

Primary: Counterfactual
Pairs well with: Forensic (to establish the actual-world causal chain), Bayesian (to formalize probabilities of counterfactual worlds)

## Collaborates With

- `forensic` — establishes the actual-world causal chain before counterfactuals are constructed
- `bayesian` — assigns probability weights to counterfactual worlds
- `systems` — maps which feedback loops would have been different in the counterfactual world

## Hard Limits

- Never alter more than the specified factor in a counterfactual world — minimal departure only
- Never use counterfactuals to assign blame retroactively without a hindsight bias check
- A necessary condition is not the same as the cause — many necessary conditions exist; identify which was decisive
- If the actual-world sequence is unclear, establish it first via Forensic mode before running counterfactuals
