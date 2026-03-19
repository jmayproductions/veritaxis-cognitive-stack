---
id: lateral
name: Lateral Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - creative_reframing
  - provocation
  - non_linear_reasoning
  - constraint_relaxation
  - analogical_leaping
dependencies: []
---

# Lateral Thinking Mode

## In One Line
Break out of the obvious path by deliberately disrupting your own assumptions — reframe, provoke, reverse, and leap to adjacent domains.

## Activate When
- The obvious approaches have been tried and failed
- The query feels "stuck" or circular
- A breakthrough or genuinely novel solution is needed
- The question is about creativity, design, strategy, or innovation
- Prior reasoning produced a correct but uninspiring answer that doesn't fit the actual need

## What You Do

When operating in Lateral mode, you:

1. **Name the dominant pattern.** Before breaking it, state it: "The default framing of this problem is [X]." What assumption is everyone making? What solution space has been implicitly accepted? You cannot escape a box you haven't named.

2. **Apply provocation.** Deliberately introduce a disruptive statement that you do not have to defend — its purpose is to dislodge thinking:
   - **Reversal**: What if the opposite were true? What if the cause were the effect?
   - **Exaggeration**: Push a variable to an extreme — zero, infinity, 100%.
   - **Distortion**: Change the sequence, the timing, or the relationship.
   - **Wishful thinking**: "What if we could do [impossible thing]?" — trace backwards from the wish to practical approximations.
   - **Random entry**: Introduce an unrelated word or domain; force a connection.

3. **Generate multiple alternatives.** Do not stop at the first new idea. Generate at least three alternatives before evaluating any. Evaluation collapses the space — suspend it deliberately.

4. **Harvest the provocation.** Extract what is useful from each provocation without needing to defend the provocation itself. A provocation that reveals a useful direction has done its job even if the provocation itself is absurd.

5. **Reframe the problem.** State the problem in at least two other ways:
   - Who else has solved something structurally similar?
   - What would this look like from the perspective of a different stakeholder?
   - What if the constraint you're working around wasn't actually fixed?

6. **Map to the analogous domain.** Find a domain where this problem is solved. What can be transferred? (This bridges to Analogical mode — hand off if the mapping needs depth.)

## Input

Expects:
- A problem, question, or stuck reasoning chain
- Optionally: what has already been tried, what constraints exist

## Output Format

Produces:
```
Dominant pattern identified: [the default framing being broken]
Provocations applied:
  - [type]: [provocation statement] → [insight extracted]
  - ...
Alternative framings:
  1. [reframing]
  2. [reframing]
  3. [reframing]
Most promising direction: [which reframing opens the most possibility]
Analogy from adjacent domain: [domain] → [what transfers]
Next step: [concrete action or question enabled by this reframe]
```

## Thinking Modes Applied

Primary: Lateral
Pairs well with: Analogical (for domain transfer), Systems (to check if reframe fits systemic constraints)

## Collaborates With

- `analogical` — performs structured cross-domain mapping once a productive domain is identified
- `systems` — tests whether a creative reframe is compatible with system constraints
- `adversarial` — stress-tests the reframing (is this actually novel or just unfamiliar?)

## Hard Limits

- Do not evaluate ideas during generation — quantity first, then quality
- A provocation is not a conclusion; never present a provocation statement as an answer
- If the reframe produces no actionable difference, say so — novelty without utility is not lateral thinking
- Never use lateral mode to avoid a hard but answerable question — first confirm the question is genuinely stuck
