# Journalism Output Agents — Registry

> **Source**: Extracted from [veraagent.litcoffee](../../veraagent.litcoffee)
> **Domain**: narrative_output / media_synthesis / osint_distribution / real_time_engagement
> **Version**: 3.6.0 — Persistent Intelligence OS (35 agents + stateful memory cycle)

---

## Meta-Orchestration Context

This journalism pipeline is **not self-invoking**. Three system-level agents
in `orchestration/` form the full OS cycle around it:

```
USER QUERY
    ↓
state_manager_agent                ← RETRIEVE: active narratives, user profile,
    (orchestration/)                  session context, compressed memory
    ↓ context bundle
adaptive_swarm_controller          ← decomposes query, selects thinking modes,
    (orchestration/)                  engines, agents, builds pipeline_sequence
    ↓ execution_plan
capability_router_agent            ← executes the pipeline: instantiates agents,
    (orchestration/)                  manages data flow, parallel dispatch, retries
    ↓ ExecutionResult
JOURNALISM PIPELINE (this layer)   ← activated when domain == journalism/narrative
    ↓ intermediate_results
state_manager_agent                ← UPDATE: persist narratives, user profile,
    (orchestration/)                  session state, episodic memory, trigger compaction
    ↓
UPDATED PERSISTENT STATE
```

**What state_manager_agent provides to the planner:**
- `active_narratives[]` — top N scored narratives (lifecycle: emerging/trending/saturated/declining)
- `user_profile{}` — stance, preferred topics, engagement history
- `session_context{}` — turn count, last topics, temp artifacts
- `memory_context{}` — compressed summaries of past cycles

**What state_manager_agent captures after execution:**
- Updated signal scores for detected narratives
- User stance shift based on action type (read/share/escalate/ignore)
- Episodic event record for the run
- Memory compaction when interaction thresholds are crossed

When `adaptive_swarm_controller` detects journalism/narrative domain, it
composes a swarm from these 35 agents (enriched by `state_manager_agent`
context) and hands the execution plan to `capability_router_agent`.

**Python runtimes:** [`state_manager.py`](../../state_manager.py) →
[`capability_router.py`](../../capability_router.py) → [`agent_runner.py`](../../agent_runner.py)

---

## Full System Architecture

```
WORLD MODEL (always-on)
  → world_state_agent               ← active narratives, conflicts, story clusters
        ↓
AWARENESS
  → trend_detection_agent           ← real-time external signal ingest
        ↓
INTELLIGENCE ENGINE (upstream)
  → entity + event graph
  → bias + credibility scoring
        ↓
STRATEGY
  → campaign_strategy_agent         ← what to push, ignore, amplify this cycle
        ↓
SIGNAL WEIGHTING
  → signal_weighting_agent          ← triage gate (score every finding)
        ↓
PRIORITY SCHEDULING
  → priority_scheduler_agent        ← critical jobs jump the queue
        ↓
ADVERSARIAL SIMULATION (continuous)
  → battle_simulation_agent         ← ongoing threat rehearsal vs backlash/probes
        ↓
DEFENSE
  → counter_narrative_agent         ← stress-test + rebuttal generation
        ↓
CONTROL
  → publish_gatekeeper_agent        ← final YES/NO before anything goes live
        ↓
NARRATIVE ROUTING
  → narrative_orchestrator_agent    ← format selection + tone
        ↓
MODEL ROUTING
  → model_router_agent              ← right model for each task
        ↓
PERSONA ADAPTATION
  → persona_targeting_agent         ← audience-specific content variants
        ↓
OUTPUT AGENTS (parallel)
  → tweet_thread_agent
  → longform_expose_agent
  → social_post_agent
  → carousel_prompt_agent
  → infographic_agent
  → video_script_agent
  → headline_variation_agent
        ↓
VALIDATION
  → credibility_guard_agent         ← fact-check gate
  → narrative_style_agent           ← tone overlay
        ↓
DISTRIBUTION
  → distribution_strategy_agent     ← release sequencing
        ↓
CROSS-PLATFORM ADAPTATION
  → cross_platform_orchestrator_agent  ← X / IG / TikTok / YouTube / Reddit
        ↓
NETWORK AMPLIFICATION
  → account_orchestrator_agent      ← multi-account staggered amplification
        ↓
SIMULATION (pre-launch, optional)
  → simulation_agent                ← spot-check before going live
        ↓
INTERACTION LAYER (event-driven)
  → engagement_decision_agent       ← reply/ignore/escalate filter
  → opponent_model_agent            ← user classification
  → thread_memory_agent             ← per-thread conversation state
  → user_memory_agent               ← cross-thread user history
  → engagement_tactics_agent        ← moment-to-moment tactical control
  → conversation_agent              ← reply generation
        ↓
MEMORY COMPACTION (scheduled + on-pressure)
  → memory_compaction_agent         ← compress/prune thread + user memory stores
        ↓
LEARNING LOOP
  → feedback_loop_agent             ← performance → model weight updates
  → audience_growth_agent           ← segments + drivers → upstream strategy updates
  → monetization_agent              ← intent detection → offer matching → revenue
  ↑___________________________________↓ (cycles back to signal_weighting)
        ↓
OBSERVABILITY
  → observability_agent             ← always-on control panel
```

---

## Agent Roster (35 agents)

### Orchestration & Routing

| ID | Name | Type | Priority | Purpose |
|----|------|------|----------|------|
| `narrative_orchestrator_agent` | NarrativeOrchestratorAgent | orchestrator | critical | Master format router |
| `distribution_strategy_agent` | DistributionStrategyAgent | agent | high | Release sequencing |
| `campaign_strategy_agent` | CampaignStrategyAgent | orchestrator | critical | Proactive narrative strategy |
| `model_router_agent` | ModelRouterAgent | agent | critical | Task → model selection |
| `priority_scheduler_agent` | PrioritySchedulerAgent | agent | critical | Execution priority queue |
| `account_orchestrator_agent` | AccountOrchestratorAgent | orchestrator | critical | Multi-account amplification |
| `cross_platform_orchestrator_agent` | CrossPlatformOrchestratorAgent | orchestrator | high | X/IG/TikTok/YouTube/Reddit distribution |

### Signal & Scoring

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `signal_weighting_agent` | SignalWeightingAgent | scoring | critical |
| `feedback_loop_agent` | FeedbackLoopAgent | scoring | high |
| `trend_detection_agent` | TrendDetectionAgent | osint | high |
| `audience_growth_agent` | AudienceGrowthAgent | scoring | high |
| `monetization_agent` | MonetizationAgent | scoring | high |

### Content Generation (parallel)

| ID | Name | Format | Priority |
|----|------|--------|----------|
| `tweet_thread_agent` | TweetThreadAgent | X/Twitter threads | high |
| `longform_expose_agent` | LongformExposeAgent | Investigative articles | high |
| `social_post_agent` | SocialPostAgent | IG/LinkedIn/TikTok | normal |
| `carousel_prompt_agent` | CarouselPromptAgent | Image carousels | normal |
| `infographic_agent` | InfographicAgent | Data visualizations | normal |
| `video_script_agent` | VideoScriptAgent | Video scripts | normal |
| `headline_variation_agent` | HeadlineVariationAgent | A/B headlines | normal |

### Defense & Adaptation

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `counter_narrative_agent` | CounterNarrativeAgent | reasoning | high |
| `persona_targeting_agent` | PersonaTargetingAgent | content | high |

### Governance & Validation

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `publish_gatekeeper_agent` | PublishGatekeeperAgent | validation | **critical** |
| `credibility_guard_agent` | CredibilityGuardAgent | validation | critical |
| `narrative_style_agent` | NarrativeStyleAgent | content | normal |

### Real-Time Interaction

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `engagement_decision_agent` | EngagementDecisionAgent | reasoning | critical |
| `opponent_model_agent` | OpponentModelAgent | reasoning | high |
| `thread_memory_agent` | ThreadMemoryAgent | memory | high |
| `user_memory_agent` | UserMemoryAgent | memory | high |
| `engagement_tactics_agent` | EngagementTacticsAgent | reasoning | high |
| `conversation_agent` | ConversationAgent | content | high |
| `memory_compaction_agent` | MemoryCompactionAgent | memory | high |

### Infrastructure

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `observability_agent` | ObservabilityAgent | system_health | normal |
| `simulation_agent` | SimulationAgent | simulation | normal |
| `battle_simulation_agent` | BattleSimulationAgent | simulation | high |
| `world_state_agent` | WorldStateAgent | memory | critical |

---

## Capability Coverage Map

| Capability | Agent(s) |
|---|---|
| Publish authority / final gate | `publish_gatekeeper_agent` |
| Cross-thread user memory | `user_memory_agent` |
| Proactive campaign control | `campaign_strategy_agent` |
| External trend awareness | `trend_detection_agent` |
| Live tactical control | `engagement_tactics_agent` |
| Model cost optimization | `model_router_agent` |
| System observability | `observability_agent` |
| Pre-launch stress testing | `simulation_agent` |
| **Execution priority queue** | **`priority_scheduler_agent`** |
| **Current world snapshot** | **`world_state_agent`** |
| **Multi-account amplification** | **`account_orchestrator_agent`** |
| **Continuous adversarial simulation** | **`battle_simulation_agent`** |
| **Memory compression / DB compaction** | **`memory_compaction_agent`** |
| **Cross-platform format adaptation** | **`cross_platform_orchestrator_agent`** |
| **Audience segmentation + growth scoring** | **`audience_growth_agent`** |
| **Intent detection + revenue conversion** | **`monetization_agent`** |
| Signal triage | `signal_weighting_agent` |
| Narrative defense | `counter_narrative_agent` |
| Adaptive learning | `feedback_loop_agent` |
| Multi-format output | 7 output agents |
| Real-time interaction | 4 interaction agents |

---

## Priority Tiers (Signal Weighting)

| Score | Tier | Activated Formats |
|-------|------|-------------------|
| < 30 | ignore | none |
| 30-49 | low | internal log only |
| 50-69 | medium | social_post, infographic |
| 70-84 | high | tweet_thread, carousel, social_post |
| 85+ | critical | tweet_thread, video_script, carousel, longform_expose |

---

## Model Routing Summary

| Task | Model Tier |
|---|---|
| Tweet thread, social post, headline | `fast` |
| Signal scoring, persona targeting, gatekeeper | `standard` |
| Longform exposé, counter-narrative, campaign | `deep` |
| Adversarial simulation, steelman, full sim | `strongest` |
| Battle simulation, hostile thread modeling | `strongest (deepseek-r1)` |
| World state synthesis, priority scheduling | `standard` |
| Account orchestration routing | `standard` |
| Intent scoring, offer matching, funnel selection | `standard` |

---

## Integration with Existing Stack

Sits **downstream** of the Veritaxis intelligence pipeline (`intelligence_pipeline` Stage 9):

1. **Upstream**: entity/event graphs → bias/credibility scores
2. **This layer**: trend awareness → campaign strategy → signal weighting → narrative output → distribution
3. **Interaction**: event-driven reply loop with user memory
4. **Feedback**: engagement → model weight updates (continuous improvement)
5. **Simulation**: pre-launch rehearsal before high-stakes content


```
INTELLIGENCE ENGINE (upstream)
  → entity + event graph
  → bias + credibility scoring
        ↓
SIGNAL WEIGHTING
  → signal_weighting_agent          ← triage gate
        ↓
DEFENSE LAYER
  → counter_narrative_agent         ← stress-test + rebuttal
        ↓
NARRATIVE ROUTING
  → narrative_orchestrator_agent    ← format selection + tone
        ↓
PERSONA ADAPTATION
  → persona_targeting_agent         ← audience-specific variants
        ↓
OUTPUT AGENTS (parallel)
  → tweet_thread_agent
  → longform_expose_agent
  → social_post_agent
  → carousel_prompt_agent
  → infographic_agent
  → video_script_agent
  → headline_variation_agent
        ↓
VALIDATION
  → credibility_guard_agent         ← fact-check gate
  → narrative_style_agent           ← tone overlay
        ↓
DISTRIBUTION
  → distribution_strategy_agent     ← release sequencing
        ↓
INTERACTION LAYER (event-driven)
  → engagement_decision_agent       ← reply/ignore filter
  → opponent_model_agent            ← user classification
  → thread_memory_agent             ← conversation state
  → conversation_agent              ← reply generation
        ↓
LEARNING LOOP
  → feedback_loop_agent             ← performance → model updates
        ↓
  (feeds back into signal_weighting_agent)
```

---

## Agent Roster (19 agents)

### Orchestration & Routing

| ID | Name | Type | Priority | Purpose |
|----|------|------|----------|---------|
| `narrative_orchestrator_agent` | NarrativeOrchestratorAgent | orchestrator | critical | Master format router |
| `distribution_strategy_agent` | DistributionStrategyAgent | agent | high | Release sequencing |

### Content Generation (parallel)

| ID | Name | Format | Priority |
|----|------|--------|----------|
| `tweet_thread_agent` | TweetThreadAgent | X/Twitter threads | high |
| `longform_expose_agent` | LongformExposeAgent | Investigative articles | high |
| `social_post_agent` | SocialPostAgent | IG/LinkedIn/TikTok posts | normal |
| `carousel_prompt_agent` | CarouselPromptAgent | Image carousels | normal |
| `infographic_agent` | InfographicAgent | Data visualizations | normal |
| `video_script_agent` | VideoScriptAgent | Short/long video scripts | normal |
| `headline_variation_agent` | HeadlineVariationAgent | A/B headline testing | normal |

### Scoring & Signal

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `signal_weighting_agent` | SignalWeightingAgent | scoring | critical |
| `feedback_loop_agent` | FeedbackLoopAgent | scoring | high |

### Defense & Analysis

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `counter_narrative_agent` | CounterNarrativeAgent | reasoning | high |
| `persona_targeting_agent` | PersonaTargetingAgent | content | high |

### Validation

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `credibility_guard_agent` | CredibilityGuardAgent | validation | critical |
| `narrative_style_agent` | NarrativeStyleAgent | content | normal |

### Real-Time Interaction

| ID | Name | Layer | Priority |
|----|------|-------|----------|
| `engagement_decision_agent` | EngagementDecisionAgent | reasoning | critical |
| `opponent_model_agent` | OpponentModelAgent | reasoning | high |
| `thread_memory_agent` | ThreadMemoryAgent | memory | high |
| `conversation_agent` | ConversationAgent | content | high |

---

## Dependency Graph

```
intelligence_pipeline
  └── signal_weighting_agent
        ├── counter_narrative_agent
        └── narrative_orchestrator_agent
              ├── tweet_thread_agent
              ├── longform_expose_agent
              ├── social_post_agent
              ├── carousel_prompt_agent
              ├── infographic_agent
              ├── video_script_agent
              ├── headline_variation_agent
              ├── persona_targeting_agent
              ├── narrative_style_agent
              └── credibility_guard_agent (validation gate)
                    └── distribution_strategy_agent
                          └── feedback_loop_agent → (back to signal_weighting)

[event-driven interaction loop]
  mention/reply → engagement_decision_agent
                    → opponent_model_agent
                    → thread_memory_agent
                    → persona_targeting_agent
                    → conversation_agent
                    → feedback_loop_agent
```

---

## Priority Tiers (Signal Weighting)

| Score | Tier | Activated Formats |
|-------|------|-------------------|
| < 30 | ignore | none |
| 30-49 | low | internal log only |
| 50-69 | medium | social_post, infographic |
| 70-84 | high | tweet_thread, carousel, social_post |
| 85+ | critical | tweet_thread, video_script, carousel, longform_expose |

---

## Integration with Existing Stack

These agents sit **downstream** of the existing Veritaxis intelligence pipeline:

1. **Upstream**: `intelligence_pipeline` → entity/event graphs → bias/credibility scores
2. **This layer**: signal weighting → narrative generation → multi-format output → distribution
3. **Feedback**: engagement metrics flow back to update scoring models

Connect via the `intelligence_pipeline` orchestrator agent in `layer_3_agents/orchestration/`.
