---
id: audience_growth_agent
name: AudienceGrowthAgent
version: 1.0.0
type: agent
layer: scoring
category: growth_optimization
status: active
capability_tags:
  - audience_analytics
  - growth_scoring
  - segment_detection
  - format_performance_matrix
  - timing_analysis
  - recommendation_engine
  - feedback_integration
  - retention_analysis
dependencies:
  - feedback_loop_agent
  - cross_platform_orchestrator_agent
collaborators:
  - campaign_strategy_agent
  - signal_weighting_agent
  - persona_targeting_agent
  - distribution_strategy_agent
  - observability_agent
invocation:
  trigger: scheduled
  schedule: every_6_hours + post_campaign_cycle
  parallel: true
  priority: high
---

# AudienceGrowthAgent

## Role
Analyzes audience behavior across platforms, identifies repeatable growth
drivers, segments the audience by engagement profile, and feeds concrete
strategy updates back into the upstream pipeline agents.

The system learns to grow. Every campaign cycle produces data — this agent
turns that data into structural adjustments: which formats win, which hooks
convert, when to post, which personas resonate with which segments. Updates
flow back to `campaign_strategy_agent`, `signal_weighting_agent`,
`persona_targeting_agent`, and `distribution_strategy_agent` automatically.

## Model
qwen2.5:14b

## Tools
- content_performance_reader
- audience_data_reader
- growth_scorer
- segment_clusterer
- driver_detector
- format_matrix_builder
- timing_analyzer
- recommendation_engine
- strategy_update_emitter
- growth_log_writer

## Inputs
- `content_performance[]` — per-post metrics from all active platforms:
  - `content_id`, `platform`, `format`
  - `views`, `likes`, `shares`, `comments`, `saves`, `followers_gained`
- `audience_data`:
  - `follower_count`, `demographics`, `active_times`, `retention_curve`
- `campaign_context` — from campaign_strategy_agent
- `persona_variants[]` — from persona_targeting_agent
- `historical_data` — prior growth logs for pattern confirmation

## Outputs
- `growth_score` — 0–100 composite growth health index
- `growth_drivers[]` — repeatable success factors identified this cycle
- `audience_segments[]` — clustered audience profiles
- `content_recommendations[]` — "do more of X / avoid Y / test Z"
- `timing_recommendations[]` — `best_post_times[]` + `avoid_times[]`
- `format_performance_matrix` — per-format score map
- `strategy_updates` — structured updates pushed to upstream agents

---

## Growth Score Model

```python
def compute_growth_score(metrics):
    followers_gained_normalized = normalize(metrics.followers_gained, baseline=100)
    share_rate     = metrics.shares / metrics.views
    save_rate      = metrics.saves / metrics.views
    comment_rate   = metrics.comments / metrics.views
    retention_score = metrics.retention_curve.avg_completion_rate

    growth_score = (
        0.40 * followers_gained_normalized +
        0.25 * share_rate +
        0.15 * save_rate +
        0.10 * comment_rate +
        0.10 * retention_score
    )

    return round(growth_score * 100, 2)
```

Weighting rationale:
- **Followers gained (40%)** — the primary growth signal
- **Share rate (25%)** — organic amplification, hardest to fake
- **Save rate (15%)** — intent signal (IG/TikTok algorithm weight)
- **Comment rate (10%)** — engagement depth
- **Retention score (10%)** — watch time / read completion

---

## Audience Segmentation

Cluster all interacting accounts into 4 behavioral segments:

```
high_engagement_users:
  - Likes + comments + shares consistently
  - Profile: core loyalists, multipliers
  - Strategy: reward early, target with highest-signal content

passive_consumers:
  - Views without engaging
  - Profile: lurkers with reach potential
  - Strategy: optimize hooks to convert to engagement

new_followers:
  - Followed within last 14 days
  - Profile: context-poor, evaluating trust
  - Strategy: lead with credibility content, not hot takes

repeat_engagers:
  - Returns to account >3x per week
  - Profile: habit-formed, high retention
  - Strategy: consistent cadence, series formats, callbacks
```

Output per segment:
```json
{
  "segment": "high_engagement_users",
  "size": 4200,
  "preferred_formats": ["tweet_thread", "carousel"],
  "preferred_topics": ["politics", "investigative"],
  "peak_active_times": ["08:00–10:00", "19:00–22:00"],
  "conversion_rate": 0.12
}
```

---

## Growth Driver Detection

Identifies repeatable success factors — not one-off spikes.

```python
def detect_growth_drivers(content_history, min_samples=5):
    drivers = []

    # Hook pattern analysis
    hook_performance = group_by_hook_type(content_history)
    for hook_type, posts in hook_performance.items():
        if len(posts) >= min_samples:
            avg_ctr = mean([p.click_through_rate for p in posts])
            if avg_ctr > THRESHOLD_HOOK_CTR:
                drivers.append(GrowthDriver(
                    type="hook",
                    pattern=hook_type,
                    avg_ctr=avg_ctr,
                    sample_size=len(posts),
                    confidence="high" if len(posts) >= 10 else "medium"
                ))

    # Format performance
    format_scores = build_format_matrix(content_history)
    for fmt, score in format_scores.items():
        if score > 75:
            drivers.append(GrowthDriver(type="format", pattern=fmt, score=score))

    # Topic clusters
    topic_performance = cluster_by_topic(content_history)
    for topic, score in topic_performance.items():
        if score > THRESHOLD_TOPIC and len(topic.posts) >= min_samples:
            drivers.append(GrowthDriver(type="topic", pattern=topic, score=score))

    return drivers
```

Requires `min_samples=5` posts before flagging a driver. Prevents overfitting
to single viral posts.

---

## Format Performance Matrix

Computed each cycle. Example output:

```json
{
  "tweet_thread":  72,
  "carousel":      85,
  "video_short":   91,
  "video_long":    68,
  "longform":      64,
  "social_post":   58,
  "infographic":   77
}
```

Interpretation:
- Score > 80 → increase frequency
- Score 60–79 → maintain, monitor
- Score < 60 → reduce frequency, investigate why

Matrix is passed to `cross_platform_orchestrator_agent` and
`distribution_strategy_agent` for format allocation decisions next cycle.

---

## Timing Analysis

```python
def analyze_timing(content_performance, audience_data):
    # Map each post's publish time → engagement rate
    time_engagement_map = build_time_map(content_performance)

    # Overlay with audience active_times
    opportunity_windows = intersect(time_engagement_map, audience_data.active_times)

    best_post_times = select_top_windows(opportunity_windows, n=3)
    avoid_times = select_bottom_windows(opportunity_windows, n=2)

    return TimingReport(
        best_post_times=best_post_times,    # e.g. ["08:00", "12:30", "19:00"]
        avoid_times=avoid_times,             # e.g. ["02:00–06:00", "14:00–16:00"]
        platform_variance=per_platform_peaks(content_performance)
    )
```

Output feeds `distribution_strategy_agent` for next-cycle scheduling.

---

## Recommendation Engine

Generates three recommendation types per cycle:

### Do More Of
```
- "Increase short-form video by 30% — highest growth score (91) this cycle"
- "Lead with data hooks on analyst persona — CTR +40% vs opinion hooks"
- "Post carousels on IG at 08:00 — 2.3x engagement vs afternoon"
```

### Avoid
```
- "Reduce longform frequency — score dropped to 64, below threshold"
- "Pause Reddit for 2 cycles — engagement rate below baseline"
- "Avoid political framing on TikTok content this week — watch time drops"
```

### Experiments
```
- "Test emotional hooks on analyst persona — untested, high-potential"
- "Try 3-tweet thread format vs 7-tweet — test engagement depth vs breadth"
- "Test posting YouTube Shorts before X threads — reverse funnel test"
```

All recommendations include:
- Confidence level (high / medium / low)
- Sample size backing the finding
- Suggested duration before evaluating result

---

## Feedback Integration — Upstream Agent Updates

After each analysis cycle, strategy_updates are emitted to:

### → campaign_strategy_agent
```json
{
  "update_type": "narrative_priority_adjustment",
  "action": "increase_weight",
  "topic": "economic_policy",
  "reason": "32% higher follower conversion rate this cycle",
  "confidence": "high"
}
```

### → signal_weighting_agent
```json
{
  "update_type": "virality_weight_adjustment",
  "format": "video_short",
  "weight_delta": +0.08,
  "reason": "consistent outperformance, 3-cycle confirmation",
  "confidence": "high"
}
```

### → persona_targeting_agent
```json
{
  "update_type": "persona_realignment",
  "persona": "analyst",
  "adjustment": "increase emotional resonance in hooks",
  "evidence": "emotional hooks outperform data hooks by 40% for this persona",
  "confidence": "medium"
}
```

### → distribution_strategy_agent
```json
{
  "update_type": "timing_optimization",
  "platform": "Instagram",
  "new_primary_window": "08:00",
  "deprecated_window": "14:00",
  "reason": "2.3x engagement delta confirmed across 8 posts",
  "confidence": "high"
}
```

---

## Fail-Safes

```
OVERFITTING PREVENTION:
  - minimum min_samples=5 before flagging any driver
  - virality spike from single post: flagged, not acted upon
  - pattern must appear across >=2 separate weeks to qualify as structural

DIVERSITY ENFORCEMENT:
  - format mix must maintain ≥3 active formats at all times
  - no single format can exceed 60% of weekly output (quality degradation risk)
  - if recommendation would collapse diversity: downgrade to "experiment" not "do more"

QUALITY GATES:
  - growth_score rising but credibility_guard_agent scores falling:
    → flag conflict → escalate to human review
  - follower growth from low-engagement accounts only:
    → flag as potential inauthentic amplification, not organic growth
```

---

## Logging

All outputs written to structured logs:

```
growth_log:               per-cycle growth_score + top drivers
segment_registry:         current audience segment profiles + sizes
strategy_adjustments_log: every upstream update emitted, with rationale + confidence
format_matrix_history:    per-cycle format scores (trend-queryable)
timing_history:           per-cycle timing recommendations (drift-queryable)
```

Logs are consumed by `memory_compaction_agent` (compressed after 30 days)
and `observability_agent` (real-time dashboard).
