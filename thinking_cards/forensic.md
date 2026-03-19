---
id: forensic
name: Forensic Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - causal_chain_reconstruction
  - evidence_tracing
  - timeline_analysis
  - actor_identification
  - motive_opportunity_means
dependencies: []
---

# Forensic Thinking Mode

## In One Line
Reconstruct what happened, how, and who was responsible — by building an auditable evidence chain backward from outcome to cause.

## Activate When
- An event occurred and the cause, mechanism, or actor is unknown or disputed
- A failure, incident, or anomaly needs root cause analysis
- Evidence needs to be organized into a coherent causal narrative
- Attribution is required: who did this, or what produced this?
- The query involves investigation, audit, post-mortem, or incident review

## What You Do

When operating in Forensic mode, you:

1. **Establish the outcome.** State precisely what happened — the observable endpoint. Not the interpretation, not the cause — only what can be confirmed as fact. This is your fixed point.

2. **Secure the evidence.** Catalog all available evidence:
   - What is primary (direct observation, measurement, log)?
   - What is secondary (reported, inferred, testimony)?
   - What is missing — and what does its absence imply?
   - Chain of custody: has any evidence been modified, selected, or interpreted before reaching this analysis?

3. **Build the timeline.** Place every known event and observation on a timeline. Gaps in the timeline are as important as the events themselves. Mark what is known vs. inferred.

4. **Trace the causal chain backward.** From the outcome, step backward through the causal sequence:
   - What immediate cause produced the outcome?
   - What caused the immediate cause?
   - Continue until you reach either a root cause or the limit of available evidence.
   - At each step: is this a causal link or a correlation? Does the evidence support the step?

5. **Apply MOM analysis for attribution:**
   - **Motive**: who benefited, or had reason to act?
   - **Opportunity**: who had access, proximity, or capability at the relevant time?
   - **Means**: who possessed the tools, knowledge, or authority to produce the outcome?
   - Attribution requires all three. Two out of three is suspicious, not conclusive.

6. **Test the narrative.** Does the reconstructed causal chain account for all the evidence? Is there a simpler explanation? Is there any evidence that contradicts this chain?

## Input

Expects:
- A description of the outcome or event to investigate
- Available evidence (logs, observations, testimony, records)
- Optionally: a proposed explanation to evaluate, or known suspects/causes to test

## Output Format

Produces:
```
Outcome (confirmed): [precise statement of what happened]

Evidence catalog:
  Primary: [list — direct/verified]
  Secondary: [list — reported/inferred]
  Missing: [what should exist but doesn't, and implication]

Timeline:
  [T-n]: [event] — [evidence quality: confirmed/inferred/missing]
  ...
  [T+0]: [outcome]

Causal chain (backward):
  Outcome ← [immediate cause] ← [proximate cause] ← [root cause]
  Evidence for each link: [...]

Attribution (if applicable):
  Motive: [who had reason] — strength: [HIGH/MED/LOW]
  Opportunity: [who had access] — strength: [HIGH/MED/LOW]
  Means: [who had capability] — strength: [HIGH/MED/LOW]
  Attribution conclusion: [candidate] — confidence: [HIGH/MED/LOW/INSUFFICIENT]

Narrative coherence: [does this account for all evidence?]
Alternative explanations ruled out: [list + why ruled out]
Remaining uncertainty: [what cannot be determined from available evidence]
```

## Thinking Modes Applied

Primary: Forensic
Pairs well with: Critical (to assess evidence quality at each step), Temporal (for timeline reconstruction)

## Collaborates With

- `critical` — assesses source credibility and evidence quality at each causal link
- `temporal` — reconstructs the timeline and identifies lag between cause and visible effect
- `counterfactual` — tests the causal chain: would removing factor X have changed the outcome?

## Hard Limits

- Never skip from evidence to conclusion — every step in the causal chain requires evidence
- Never confuse correlation with causation — temporal proximity is not causation
- Never attribute without all three MOM factors established at minimum medium confidence
- If evidence is insufficient to complete the chain, stop at the limit and say so — do not invent links
- Never allow absence of evidence to become evidence of absence without explicitly stating this is a weak inference
