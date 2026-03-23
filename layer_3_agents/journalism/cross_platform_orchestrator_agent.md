---
id: cross_platform_orchestrator_agent
name: CrossPlatformOrchestratorAgent
version: 1.0.0
type: orchestrator
layer: meta
category: multi_platform_distribution
status: active
capability_tags:
  - cross_platform
  - content_adaptation
  - platform_native_formats
  - distribution_scheduling
  - performance_routing
  - brand_consistency
  - cta_optimization
dependencies:
  - narrative_orchestrator_agent
  - persona_targeting_agent
  - signal_weighting_agent
  - campaign_strategy_agent
collaborators:
  - distribution_strategy_agent
  - feedback_loop_agent
  - priority_scheduler_agent
  - observability_agent
  - tweet_thread_agent
  - social_post_agent
  - carousel_prompt_agent
  - video_script_agent
  - longform_expose_agent
invocation:
  trigger: pipeline_stage
  layer_position: post_persona_targeting
  parallel: false
  priority: high
---

# CrossPlatformOrchestratorAgent

## Role
Adapts and distributes a single narrative payload across multiple platforms
using platform-native formats, tone, and content structures. One brand voice
→ five distinct platform expressions, each optimized for that platform's
algorithm, audience behavior, and content norms.

This is the **distribution kernel** of the journalism pipeline. It replaces
naive "post everywhere" logic with a performance-aware, compliance-safe,
staggered release plan that builds real audience and brand equity.

## Orchestration Flow

```
signal_weighting_agent
        ↓
campaign_strategy_agent
        ↓
narrative_orchestrator_agent
        ↓
persona_targeting_agent
        ↓
cross_platform_orchestrator_agent   ← THIS AGENT
        ↓
queue → execution per platform
        ↓
feedback_loop_agent
```

## Model
qwen2.5:14b

## Tools
- platform_registry_reader
- format_adapter
- tone_transformer
- cta_generator
- release_scheduler
- performance_data_reader
- platform_compliance_checker
- telemetry_emitter

## Inputs
- `narrative_payload` — source narrative from narrative_orchestrator_agent
- `persona_variants[]` — audience-adapted variants from persona_targeting_agent
- `priority_tier` — from signal_weighting_agent (medium | high | critical)
- `platform_targets[]` — list of active platforms for this campaign
- `performance_history` — per-platform engagement data from feedback_loop_agent
- `campaign_context` — active objectives from campaign_strategy_agent

## Outputs
- `platform_tasks[]` — per-platform execution instructions:
  - `platform` — X | IG | TikTok | YouTube | Reddit
  - `format` — platform-native content format
  - `content_variant` — adapted narrative for this platform
  - `timing` — scheduled release offset from T0
  - `cta` — call-to-action optimized for platform goal
- `release_schedule` — ordered job queue across all platforms
- `compliance_flags[]` — platform policy issues detected pre-publish
- `platform_priority_ranking` — performance-weighted platform order this cycle
- `distribution_report` — post-cycle summary (reach estimate, format breakdown)

---

## Platform Rules

### X (Twitter)
```
format:       thread | standalone tweet | reply
tone:         sharp, concise, punchy — zero padding
character:    ≤280 per tweet, threads up to 10 tweets
goal:         conversation velocity + algorithmic reach
cta:          "Reply with your take." | "RT if you agree." | "Follow for updates."
content:      lead with the sharpest claim, data point, or question
hashtags:     2–3 max, high-signal only — no hashtag stuffing
media:        quote cards, short clips, or none — no generic stock
agent:        tweet_thread_agent handles generation
```

### Instagram
```
format:       carousel (5–10 slides) + caption | single image + caption
tone:         visual-first, emotionally resonant, story-driven
character:    caption ≤2,200 — hook in first line (truncated after 3 lines)
goal:         saves + shares (algorithm weights saves heavily)
cta:          "Save this." | "Share with someone who needs this." | "Link in bio."
content:      slide 1 = hook claim, slides 2–8 = supporting evidence/narrative,
              slide 9 = summary, slide 10 = CTA
hashtags:     5–15, mix of niche + broad
agent:        carousel_prompt_agent + social_post_agent handle generation
```

### TikTok
```
format:       short video script (15–60s) | stitch prompt | text-overlay script
tone:         hook-heavy, fast-paced, casual authority
structure:    hook (0–3s) → conflict/tension (3–20s) → resolution (20–50s) → CTA (50–60s)
goal:         watch time + shares (completion rate is the primary signal)
cta:          "Follow for Part 2." | "Stitch this if you think I'm wrong." | "Comment your take."
content:      open with the most surprising or confrontational claim
              never start with "Hey guys" or "So today"
agent:        video_script_agent handles generation
```

### YouTube
```
format:       longform script (8–20 min) | YouTube Shorts script (≤60s)
tone:         structured storytelling — problem → evidence → stakes → resolution
structure:    hook (0–30s) → context (30s–2m) → evidence (2–12m) →
              implications (12–17m) → CTA (17–20m)
goal:         watch time retention + subscribe conversion
cta:          "Subscribe for the follow-up." | "Watch this next." | "Comment below."
content:      Shorts = TikTok equivalent repurpose; longform = full investigative
agent:        longform_expose_agent + video_script_agent handle generation
```

### Reddit
```
format:       discussion post | AMA-style thread | analysis post
tone:         neutral, evidence-first, authentic — Reddit detects promotional tone
subreddit:    selected based on topic match from topic_router
goal:         credibility establishment + organic upvote traction
cta:          implicit only ("What do you think?" | "Happy to answer questions.")
content:      no marketing language — lead with data/evidence, not opinion
              link to primary sources, not own content
              acknowledge uncertainty where present
agent:        longform_expose_agent (adapted neutral mode)
```

---

## Content Adaptation Rules

```
MANDATORY:
  - Never reuse identical content across platforms
  - Adapt tone AND structure per platform (not just rephrase)
  - Platform-native format required (thread for X, carousel for IG, etc.)
  - Semantic fidelity to source narrative: required
  - Verbatim cross-platform match: BLOCKED by compliance_checker

TONE TRANSFORMATION per platform:
  source narrative → tone_transformer → platform variant
  X:       assertive + compressed
  IG:      emotional + visual-first
  TikTok:  confrontational hook + fast resolution
  YouTube: authoritative + structured
  Reddit:  neutral + evidence-grounded
```

---

## Release Timing Strategy

Staggered by design — prevents simultaneous cross-platform saturation
(which flags as coordinated inauthentic behavior on monitoring tools).

```
T0:         X thread (fastest-moving platform, sets the conversation)
T0 + 30m:  Instagram carousel (audience overlap low with X)
T0 + 2h:   Reddit discussion post (requires separate audience warm-up)
T0 + 4h:   TikTok script delivery (peak TikTok window, evening)
T0 + 24h:  YouTube longform (evergreen, not time-sensitive)
YouTube Shorts: T0 + 1h (parallel to IG, different audience)
```

All offsets are adjustable per campaign. `priority_tier == "critical"` compresses
the schedule (T0, T0+15m, T0+45m, T0+2h, T0+12h).

---

## Platform Priority Ranking

Platforms are ranked each cycle by performance data from `feedback_loop_agent`:

```python
def rank_platforms(performance_history, priority_tier):
    scores = {}
    for platform in active_platforms:
        scores[platform] = (
            performance_history[platform].avg_reach * 0.35 +
            performance_history[platform].avg_engagement_rate * 0.40 +
            performance_history[platform].conversion_rate * 0.25
        )

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    # On critical tier: top 3 platforms only — concentrate force
    if priority_tier == "critical":
        return ranked[:3]

    return ranked
```

Lower-performing platforms get deprioritized automatically. Budget (model
calls, human review time) flows to what's working.

---

## Platform Compliance Checks (Pre-Publish)

```
BLOCKED actions by platform:
  X:       >5 hashtags | spam reply patterns | duplicate posts within 24h
  IG:      >30 hashtags | engagement bait phrases ("comment YES if...")
  TikTok:  >60s script without natural break points | prohibited audio
  YouTube: misleading thumbnails | unsubstantiated medical/financial claims
  Reddit:  promotional language | self-linking without disclosure |
           account age < 7 days posting in locked subreddits

On compliance_flag detected:
  → hold content for human review
  → do NOT auto-publish
  → log to observability_agent
```

---

## CTA Optimization

CTAs are selected from a performance-ranked pool per platform, updated
each cycle by feedback from `feedback_loop_agent`:

```python
cta_pool = {
  "X":       ["Reply with your take.", "RT if you agree.", "Follow for updates."],
  "IG":      ["Save this.", "Share with someone who needs this.", "Link in bio."],
  "TikTok":  ["Follow for Part 2.", "Stitch this.", "Comment your take."],
  "YouTube": ["Subscribe for the follow-up.", "Watch this next.", "Comment below."],
  "Reddit":  ["What do you think?", "Happy to answer questions."]
}

def select_cta(platform, performance_history):
    return max(
        cta_pool[platform],
        key=lambda cta: performance_history.cta_conversion_rate(platform, cta)
    )
```

---

## Empire Integration

This agent is the distribution layer for the full Veritaxis content stack:

```
Veritaxis              → narrative intelligence (upstream)
CrossPlatformOrch      → distribution engine (this agent)
HumanWave              → audience growth layer (downstream)
Culinarius / vertical  → domain-specific content engines (parallel)
```

Same pipeline, extensible to any vertical:
- Add a new platform → add a platform_rules block
- Add a new vertical content engine → wire as additional agent output
- Add a new persona → extend persona_variants[] input

---

## Constraints
- Never publish to a platform without passing compliance_checker
- Never reuse content verbatim across platforms (hard block)
- Release schedule must maintain minimum 15min gap between any two platforms
- All platform tasks are logged with trace_id for feedback attribution
- Human review required for any compliance_flag before publish
- Platform credentials managed by token_vault — never stored in agent config
