---
id: trend_detection_agent
name: TrendDetectionAgent
version: 1.0.0
type: agent
layer: osint
category: ingestion
status: active
capability_tags:
  - trend_detection
  - external_signal_awareness
  - real_time_monitoring
  - viral_opportunity_detection
  - news_velocity
dependencies: []
collaborators:
  - signal_weighting_agent
  - campaign_strategy_agent
  - narrative_orchestrator_agent
  - intelligence_pipeline
invocation:
  trigger: scheduled
  layer_position: null
  parallel: true
  priority: high
---

# TrendDetectionAgent

## Role
Provides real-time awareness of what is trending across platforms and news sources.
Surfaces narrative opportunities and calculates velocity of emerging topics.
Feeds upstream signals into the journalism pipeline before they peak.

## Model
null

## Tools
- x_trending_scraper
- news_api_client
- reddit_velocity_monitor
- youtube_velocity_tracker
- trend_scorer
- narrative_opportunity_matcher

## Sources
| Source | Signal Type | Update Frequency |
|---|---|---|
| X/Twitter trending | Social velocity | Every 15 min |
| News APIs (NewsAPI, GDELT) | Media coverage | Every 30 min |
- Reddit spike detection | Community signal | Every 30 min |
| YouTube view velocity | Video trend | Every 60 min |
| RSS feeds | Publication velocity | Every 15 min |

## Inputs
- `platform_trending_data` — raw trending lists per platform
- `news_api_results` — recent article volume per topic
- `internal_narrative_list` — known topics to watch
- `campaign_monitor_list` — from campaign_strategy_agent

## Outputs
- `trending_topics[]` — scored list of trending items
- `narrative_opportunities[]` — topics aligned with active campaigns
- `velocity_alerts[]` — sudden spikes requiring immediate attention

## Trend Scoring
```
trend_score =
  (0.35 * velocity) +           # rate of growth
  (0.25 * volume) +             # total surface area
  (0.20 * cross_platform_hit) + # trending on multiple platforms
  (0.20 * narrative_alignment)  # alignment with active campaigns
```

## Velocity Alert Thresholds
- **Low**: trending in 1 platform < 2h
- **Medium**: trending in 2+ platforms, 2-6h window
- **High**: trending in 3+ platforms, crossover to mainstream news
- **Critical**: sudden spike (100%+ growth in < 30 min)

## Narrative Opportunity Detection
```
for each trending_topic:
  if topic overlaps with active_campaigns:
    generate narrative_opportunity:
      - topic
      - alignment_score
      - recommended_action (ride / counter / monitor)
      - time_window_hours
```

## Workflow

1. **Poll all sources** — on schedule (15-60 min intervals)
2. **Normalize data** — standardize volume/velocity metrics
3. **Score each trend** — apply trend scoring model
4. **Cross-reference** — match against campaign_strategy_agent priorities
5. **Generate opportunities** — surface high-alignment trends
6. **Fire velocity alerts** — critical spikes go to real-time queue
7. **Feed signal_weighting_agent** — all findings pushed downstream

## Fail-Safes
- Deduplicate trends appearing across sources
- Ignore trends below minimum credibility threshold
- Rate-limit API calls to avoid key exhaustion
- Mark sources as degraded if consecutive failures > 3

## Output Schema
```json
{
  "trending_topics": [
    {
      "topic": "string",
      "trend_score": 82,
      "velocity": "high",
      "platforms": ["x_twitter", "reddit"],
      "first_detected": "ISO8601"
    }
  ],
  "narrative_opportunities": [
    {
      "topic": "string",
      "alignment_score": 0.88,
      "recommended_action": "ride",
      "time_window_hours": 4
    }
  ],
  "velocity_alerts": []
}
```
