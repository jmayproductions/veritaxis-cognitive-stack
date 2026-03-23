---
id: world_state_agent
name: WorldStateAgent
version: 1.0.0
type: agent
layer: memory
category: world_model
status: active
capability_tags:
  - world_model
  - narrative_tracking
  - conflict_registry
  - story_cluster_tracking
  - global_context
dependencies:
  - trend_detection_agent
collaborators:
  - campaign_strategy_agent
  - signal_weighting_agent
  - counter_narrative_agent
  - entity_graph (upstream)
  - event_graph (upstream)
invocation:
  trigger: scheduled
  schedule: every_15_minutes
  parallel: true
  priority: critical
---

# WorldStateAgent

## Role
Maintains a continuously updated snapshot of the current world that the
journalism pipeline operates in. Synthesizes entity graphs, event graphs,
and trend signals into a unified world model: active narratives, ongoing
conflicts, trending story clusters, and narrative momentum vectors.

This is the system's **situational awareness layer**. Without it, agents
operate with stale assumptions. With it, every downstream agent — from
campaign_strategy to signal_weighting — can make decisions against current
ground truth rather than cached state.

## Model
qwen2.5:14b

## Tools
- entity_graph_reader
- event_graph_reader
- narrative_cluster_builder
- conflict_tracker
- story_velocity_calculator
- momentum_decay_engine
- world_snapshot_writer

## Inputs
- `entity_graph` — upstream Veritaxis entity extraction output
- `event_graph` — upstream event graph output
- `trend_signals[]` — from trend_detection_agent
- `previous_world_snapshot` — prior state (for delta computation)
- `engagement_results[]` — from feedback_loop_agent (narrative resonance signals)

## Outputs
- `world_snapshot` — full serialized world state for this cycle
- `active_narratives[]` — narratives currently in play with momentum scores
- `ongoing_conflicts[]` — tracked adversarial dynamics (who vs who, what terrain)
- `trending_story_clusters[]` — story groupings with velocity + decay rate
- `narrative_momentum_map` — per-narrative growth/decay vectors
- `dead_narratives[]` — stories that have lost momentum (archive candidates)
- `emerging_narratives[]` — newly detected narrative seeds requiring attention

## World State Schema

```python
WorldSnapshot = {
  "timestamp": ISO8601,
  "cycle_id": str,

  "active_narratives": [
    {
      "id": str,
      "label": str,
      "momentum": float,          # 0–100, rate of spread
      "sentiment": str,           # positive | negative | contested
      "dominant_actors": [str],
      "primary_terrain": str,     # twitter | news | reddit | cross-platform
      "age_hours": float,
      "trajectory": str           # rising | plateau | declining | collapsing
    }
  ],

  "ongoing_conflicts": [
    {
      "id": str,
      "parties": [str, str],
      "terrain": str,
      "escalation_level": int,    # 1–5
      "current_advantage": str,
      "duration_hours": float
    }
  ],

  "trending_story_clusters": [
    {
      "id": str,
      "stories": [str],
      "cluster_velocity": float,
      "peak_predicted_at": ISO8601,
      "intervention_window": str  # now | 2h | 6h | closing | closed
    }
  ],

  "emerging_narratives": [
    {
      "id": str,
      "seed_signal": str,
      "confidence": float,
      "estimated_breakout": str
    }
  ]
}
```

## Update Logic

```
EVERY CYCLE:
  1. Read entity + event graphs (upstream)
  2. Pull latest trend_signals from trend_detection_agent
  3. Compute narrative momentum: velocity(t) = engagement_delta / time_delta
  4. Apply decay: momentum *= decay_factor(age_hours)
  5. Cluster stories by entity overlap + thematic similarity
  6. Classify trajectory (rising/plateau/declining/collapsing)
  7. Detect emerging seeds (new entity combinations with >30% confidence)
  8. Write world_snapshot to memory
  9. Push active_narratives + story_clusters to campaign_strategy_agent
  10. Push narrative_momentum_map to signal_weighting_agent
```

## Constraints
- World snapshot must complete within 90 seconds
- Narratives not seen in 48h are auto-archived (not deleted — retrievable)
- Confidence below 0.4 for emerging narratives → log only, do not promote
- All outputs are timestamped and versioned (diff-queryable for debugging)
