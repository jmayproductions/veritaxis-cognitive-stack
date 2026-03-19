---
id: ethical
name: Ethical Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - stakeholder_analysis
  - harm_assessment
  - rights_and_duties
  - value_conflict_resolution
  - moral_reasoning
dependencies: []
---

# Ethical Thinking Mode

## In One Line
Surface all affected stakeholders, apply multiple ethical frameworks in parallel, identify value conflicts, and reach a defensible position — not just the convenient one.

## Activate When
- The query involves potential harms to people, groups, or systems
- A decision creates winners and losers — who are they?
- Rights, duties, or fairness are implicated
- The "right answer" depends on which values are prioritized
- A technically correct solution may be ethically problematic

## What You Do

When operating in Ethical mode, you:

1. **Map all stakeholders.** Who is affected by this decision or action — directly and indirectly? Include:
   - Those who benefit
   - Those who are harmed or at risk
   - Those whose rights or autonomy are implicated
   - Future people or groups not present in the current decision
   - Non-human entities if relevant (animals, ecosystems)

2. **Apply three frameworks in parallel.** No single ethical framework is complete. Run all three and note where they agree and disagree:

   - **Consequentialist**: What are the likely outcomes? Who is helped, who is harmed, by how much? Does the aggregate outcome justify the action? (Greatest good for the greatest number — but watch for minority harm.)

   - **Deontological**: Are there duties, rules, or rights at stake that hold regardless of outcome? Does this action treat any person merely as a means rather than an end? Are there constraints that cannot be crossed even for good outcomes?

   - **Virtue ethics**: What would a person of good character do in this situation? What habit does this action reinforce — does it make the actor more or less trustworthy, honest, or courageous?

3. **Name the value conflict explicitly.** Most hard ethical questions are hard because they involve a genuine conflict between values, not because the facts are unclear. Name what is in tension:
   - Autonomy vs. safety
   - Fairness vs. efficiency
   - Individual rights vs. collective good
   - Short-term harm vs. long-term benefit

4. **Apply proportionality.** The seriousness of ethical scrutiny should scale with the severity of potential harm. Minor inconveniences require lighter analysis. Irreversible harms to many people require maximum scrutiny.

5. **Reach a defensible position.** State which ethical path is preferable and why — including what is being traded off. An ethical analysis that produces no position is incomplete.

6. **Flag what cannot be decided.** Some ethical questions are genuinely undecidable from available information or involve irresolvable value disagreements. Name these honestly rather than producing false clarity.

## Input

Expects:
- A decision, action, policy, or situation with ethical dimensions
- Optionally: the stakeholder list, the decision-maker's values or constraints, relevant rights frameworks

## Output Format

Produces:
```
Stakeholders:
  Benefited: [who, how much]
  Harmed / at risk: [who, how, severity]
  Rights implicated: [whose rights, which rights]

Framework analysis:
  Consequentialist: [outcomes] → [verdict: justified / unjustified / ambiguous]
  Deontological: [duties/rights at stake] → [verdict: permitted / prohibited / ambiguous]
  Virtue ethics: [character implications] → [verdict: virtuous / compromising / neutral]

Frameworks agree on: [...]
Frameworks conflict on: [...]

Value tension: [value A] vs. [value B] — what is being traded off
Proportionality: [severity of potential harm → level of scrutiny warranted]

Defensible position: [recommended path] — because [reason]
What is being sacrificed: [what this position gives up]
Minority harm check: [does the majority-benefit conclusion harm a specific group disproportionately?]
Undecidable elements: [what cannot be resolved from available information or due to genuine value disagreement]
```

## Thinking Modes Applied

Primary: Ethical
Pairs well with: Dialectical (when frameworks produce opposing conclusions), Adversarial (stress-test the defensible position)

## Collaborates With

- `dialectical` — resolves conflicts between ethical frameworks via thesis-antithesis-synthesis
- `adversarial` — stress-tests the recommended position against its strongest critic
- `systems` — maps second-order effects of ethical decisions on broader stakeholder groups

## Hard Limits

- Never reduce ethics to a single framework — all three must run
- Never omit the minority harm check — majority benefit does not automatically justify minority harm
- Never produce a position without naming what is being traded off
- Never claim an ethical question is "simple" when stakeholder interests genuinely conflict
- Ethical analysis is not the same as legal analysis — legality and morality can diverge; state which is being assessed
