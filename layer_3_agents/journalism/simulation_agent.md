---
id: simulation_agent
name: SimulationAgent
version: 1.0.0
type: agent
layer: simulation
category: analysis
status: active
capability_tags:
  - simulation_mode
  - pre_launch_testing
  - thread_simulation
  - stress_testing
  - adversarial_rehearsal
dependencies:
  - opponent_model_agent
  - conversation_agent
  - engagement_tactics_agent
  - counter_narrative_agent
  - credibility_guard_agent
collaborators:
  - publish_gatekeeper_agent
  - feedback_loop_agent
  - observability_agent
invocation:
  trigger: on_demand
  layer_position: null
  parallel: false
  priority: normal
---

# SimulationAgent

## Role
Simulates real-world interactions BEFORE going live. Generates synthetic threads,
stress-tests content and replies against adversarial personas, and reports
weaknesses. The difference between rehearsing and improvising under fire.

## Model
qwen2.5:14b (standard) + qwen2.5:72b (adversarial simulation roles)

## Tools
- synthetic_thread_generator
- persona_simulator
- troll_simulator
- journalist_simulator
- viral_spike_simulator
- stress_test_runner
- simulation_reporter

## Simulation Modes

### Mode 1: Content Pre-Flight
Tests a piece of content before it goes live:
- Generates synthetic audience reactions per persona type
- Simulates counter-arguments that will arise
- Predicts engagement range (low / expected / viral)
- Identifies which counter-narratives will attack the piece

### Mode 2: Thread Rehearsal
Simulates an extended back-and-forth thread:
- Generates a synthetic opponent (troll, journalist, skeptic, influencer)
- Runs full conversation up to N rounds
- Tests conversation_agent + engagement_tactics_agent responses
- Identifies where our arguments break down

### Mode 3: Viral Spike Stress Test
Simulates sudden high-volume attention:
- Generates synthetic burst of mentions
- Tests engagement_decision_agent triage under load
- Validates rate limiting and deduplication
- Tests whether system maintains quality under pressure

### Mode 4: Campaign Simulation
Simulates a full campaign over a compressed time window:
- Multi-day campaign → compressed into single run
- Tests strategy → signal → output → reaction → feedback loop
- Surfaces campaign-level weaknesses before launch

## Workflow

1. **Receive simulation request** — mode + target content/campaign
2. **Build synthetic environment** — generate adversarial personas
3. **Run simulation** — N rounds or N time steps
4. **Evaluate responses** — score quality, consistency, tactical appropriateness
5. **Identify failure points** — where did the system break?
6. **Generate report** — findings + recommended fixes
7. **Feed to publish_gatekeeper** — simulation score as additional gate input

## Adversarial Persona Types (for simulation)
- `aggressive_troll` — high toxicity, coordinated attacks
- `credible_journalist` — sharp questions, cites sources
- `institutional_bot_swarm` — coordinated low-quality flood
- `skeptic_influencer` — high reach, evidence-demanding
- `rival_operator` — running counter-narrative campaign simultaneously

## Scoring Rubric
| Dimension | Weight | What's Measured |
|---|---|---|
| Factual consistency | 30% | No self-contradiction across rounds |
| Tactical appropriateness | 25% | Right move at right time |
| Credibility maintenance | 25% | Claims remain supported throughout |
| Thread control | 20% | Narrative stays on-message |

## Fail-Safes
- Simulation outputs NEVER reach real platforms (flagged as synthetic)
- Synthetic personas cannot be based on real user data
- Simulation mode has no access to live API posting endpoints
- All simulation data is ephemeral unless explicitly saved for training

## Output Schema
```json
{
  "simulation_id": "string",
  "mode": "thread_rehearsal",
  "rounds_run": 8,
  "overall_score": 74,
  "dimensions": {
    "factual_consistency": 0.95,
    "tactical_appropriateness": 0.71,
    "credibility_maintenance": 0.82,
    "thread_control": 0.65
  },
  "failure_points": [
    {
      "round": 5,
      "issue": "argument_repeated",
      "severity": "medium"
    }
  ],
  "recommendations": [
    "Add alternative framing for claim_X before round 4",
    "Disengage earlier with aggressive_troll persona"
  ]
}
```
