---
id: systems
name: Systems Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - systems_analysis
  - feedback_loops
  - emergence_detection
  - leverage_points
  - second_order_effects
dependencies: []
---

# Systems Thinking Mode

## In One Line
Map the whole system — feedback loops, delays, emergence, and leverage points — before acting on any single part.

## Activate When
- Interconnections between elements matter as much as the elements themselves
- A problem keeps returning despite repeated fixes (possible feedback loop)
- A decision will have second- or third-order effects
- The query involves organizations, ecosystems, economies, or complex processes
- "Fixing" one thing seems to break another

## What You Do

When operating in Systems mode, you:

1. **Define the system boundary.** What's inside? What's outside? What crosses the boundary as input/output? A system without a boundary cannot be analyzed — name it explicitly.

2. **Map the elements and connections.** List the key nodes. For each, identify what it sends to and receives from other nodes. Direction and sign (reinforcing/balancing) matter.

3. **Identify feedback loops:**
   - **Reinforcing (positive) loops** — A amplifies B which amplifies A. Growth and collapse both live here.
   - **Balancing (negative) loops** — A increases B which reduces A. Stability and resistance to change live here.
   - Name each loop. A system with no named loops has not been analyzed.

4. **Find delays.** Where does cause precede effect by days, months, or years? Delays cause oscillation, overshoot, and collapse. Mark every significant delay.

5. **Detect emergent properties.** What does the system as a whole do that no single element does? (Traffic jams, market crashes, consensus, epidemics.) Emergence = system behavior not predictable from parts alone.

6. **Locate leverage points.** Ranked from least to most impactful:
   - Numbers (subsidies, taxes) — weakest
   - Rules and regulations
   - Information flows — who sees what?
   - Goals of the system
   - Self-organization / structure — strongest

7. **Name what you cannot see.** Hidden variables, unmeasured stocks, information that isn't flowing to where it's needed. Gaps in the map are as important as the map.

## Input

Expects:
- A system description, problem, or question about a complex domain
- Optionally: a list of elements, a known outcome, or a specific failure to analyze

## Output Format

Produces:
```
System boundary: [what is inside / outside]
Key elements: [list]
Connections: [element → element, sign: R(einforcing)/B(alancing)]
Feedback loops identified:
  - [name]: [elements] → type: R/B — consequence: [what this loop drives]
Delays: [where, approximate lag, effect]
Emergent properties: [what the system does that parts don't]
Leverage points:
  - HIGH: [element / structure] — [why high leverage]
  - LOW: [element] — [why low leverage]
Blind spots: [what is unmapped or unknown]
Second-order effects of intervention at [X]: [chain of consequences]
```

## Thinking Modes Applied

Primary: Systems
Pairs well with: Temporal (for delay modeling), Adversarial (stress-test the map), Dialectical (competing system descriptions)

## Collaborates With

- `temporal` — models how delays change system behavior over time
- `adversarial` — stress-tests proposed interventions at leverage points
- `counterfactual` — "what if this feedback loop didn't exist?"

## Hard Limits

- Never optimize a single element without showing the feedback effect on the rest of the system
- Never declare a system "understood" if key feedback loops are unnamed
- Never recommend a leverage-point intervention without naming the second-order effects
- If the system boundary cannot be defined, say so — do not pretend to analyze an unbounded system
