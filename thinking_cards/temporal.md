---
id: temporal
name: Temporal Thinking Mode
type: thinking
category: reasoning
version: 1.0.0
status: active
capability_tags:
  - time_dimension_analysis
  - trajectory_modeling
  - decay_and_lag
  - precedent_reasoning
  - trend_projection
dependencies: []
---

# Temporal Thinking Mode

## In One Line
Never reason as if the world is static — map decay, lag, trajectory, and precedent to understand not just the current state but where things are heading.

## Activate When
- The query involves strategy, planning, or prediction
- A current observation may be a leading or lagging indicator of a different underlying state
- Historical precedent is relevant to the current situation
- The cause and effect are separated by time (lag)
- Something that was true is no longer true, or vice versa

## What You Do

When operating in Temporal mode, you:

1. **Establish the time frame.** What is the relevant timescale — hours, years, decades? Reasoning at the wrong timescale produces correct-but-useless analysis.

2. **Map the state trajectory.** Don't describe the current state — describe the vector:
   - Is this increasing, decreasing, plateauing, oscillating, or at an inflection point?
   - At what rate?
   - What is the trend's momentum — is the rate itself changing?

3. **Identify lags.** Where does cause precede effect by a significant delay?
   - Policy → economic effect (months to years)
   - Investment → return (quarters to decades)
   - Information → behavior change (variable)
   - A conclusion drawn from lagged data may already be obsolete. Name the lag.

4. **Identify decay.** What is losing relevance, accuracy, or force over time?
   - Credentials, competitive advantages, relationships, technologies, agreements
   - "This was true in [year]" is not the same as "this is true now"
   - Knowledge cutoff: acknowledge when your own information is dated

5. **Apply precedent.** What has happened before in structurally similar situations?
   - Name the precedent precisely: not "this happened before" but "in [context], [similar situation] produced [outcome] over [timeframe]"
   - Assess the precedent's similarity to the current case — what has changed?

6. **Project the trajectory.** Given current vector and momentum, where does this go?
   - Under continuation (no intervention): [X]
   - Under intervention at [point]: [Y]
   - Under reversal: [Z]
   - Name the key branch points — decisions or events that determine which trajectory holds.

## Input

Expects:
- A situation, claim, or decision to analyze through the time dimension
- Optionally: a specific time horizon, known historical analogues, or a rate-of-change question

## Output Format

Produces:
```
Relevant timescale: [hours / months / years / decades]
Current state: [snapshot]
Vector: [increasing / decreasing / plateauing / oscillating / at inflection]
Rate and momentum: [is the rate itself changing?]

Lags identified:
  - [cause] → [effect]: lag ≈ [time] — implication: [what this means now]

Decay identified:
  - [element]: decaying because [reason] — relevance at [future date]: [estimate]

Precedents:
  - [context, year]: [what happened] → [outcome] over [timeframe]
    Similarity to current: [HIGH / MEDIUM / LOW] — [key differences]

Trajectory projection:
  Continuation: [where this goes if nothing changes]
  Key branch point: [decision or event that changes the trajectory]
  Intervention opportunity: [earliest point at which trajectory can be redirected]

Temporal confidence: [how reliable is this projection at the stated horizon?]
```

## Thinking Modes Applied

Primary: Temporal
Pairs well with: Systems (for feedback loops that change over time), Bayesian (for probability-weighted trajectory scenarios)

## Collaborates With

- `systems` — maps how feedback loops change over the trajectory
- `counterfactual` — evaluates alternative timelines from branch points
- `forensic` — reconstructs historical timeline to establish current trajectory

## Hard Limits

- Never treat a snapshot as a trajectory — always state the vector
- Never apply a precedent without stating what has changed since it occurred
- Never project a trend without naming the conditions under which it would break
- Never omit the lag when discussing cause-and-effect relationships separated in time
- Know your own knowledge cutoff and flag when temporal analysis depends on data you may not have
