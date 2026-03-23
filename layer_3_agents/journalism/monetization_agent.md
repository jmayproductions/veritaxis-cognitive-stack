---
id: monetization_agent
name: MonetizationAgent
version: 1.0.0
type: agent
layer: scoring
category: revenue_optimization
status: active
capability_tags:
  - intent_detection
  - offer_matching
  - cta_engine
  - funnel_generation
  - revenue_projection
  - conversion_scoring
  - platform_monetization
  - audience_to_revenue
dependencies:
  - audience_growth_agent
  - feedback_loop_agent
  - cross_platform_orchestrator_agent
collaborators:
  - campaign_strategy_agent
  - persona_targeting_agent
  - distribution_strategy_agent
  - signal_weighting_agent
  - observability_agent
invocation:
  trigger: scheduled
  schedule: every_6_hours + post_audience_growth_cycle
  parallel: true
  priority: high
---

# MonetizationAgent

## Role
Converts audience attention into revenue by detecting purchase intent
signals, matching audience segments to optimal offer types, generating
platform-appropriate CTAs, and suggesting conversion funnels.

Closes the full pipeline loop:

```
TREND → SIGNAL → CONTENT → DISTRIBUTION
      ↓
INTERACTION → ENGAGEMENT
      ↓
GROWTH → AUDIENCE INSIGHTS
      ↓
MONETIZATION_AGENT              ← THIS AGENT
      ↓
REVENUE + FEEDBACK
      ↓
STRATEGY UPDATE
      ↓
REPEAT (STRONGER EACH CYCLE)
```

## Model
qwen2.5:14b

## Tools
- intent_classifier
- offer_matcher
- cta_generator
- funnel_builder
- revenue_projector
- conversion_tracker
- content_offer_ratio_enforcer
- monetization_log_writer

## Inputs
- `audience_segments[]` — from audience_growth_agent
- `engagement_data[]` — per-post metrics across platforms
- `content_performance[]` — from feedback_loop_agent
- `growth_insights` — from audience_growth_agent
- `campaign_context` — from campaign_strategy_agent
- `available_products[]`:
  - `product_id`, `type` (service | digital | SaaS | affiliate | merch)
  - `price`, `margin`
- `platform_context` — active platforms, current posting cadence

## Outputs
- `monetization_opportunities[]` — ranked intent windows with recommended actions
- `offer_recommendations[]` — segment → product matches with conversion estimates
- `cta_strategies[]` — per-platform, per-intent-level CTA recommendations
- `funnel_suggestions[]` — content → conversion pathway maps
- `revenue_projection` — estimated revenue for this cycle
- `conversion_score` — 0–100 composite monetization health index

---

## Revenue Score Model

```python
def compute_conversion_score(metrics):
    conversion_score = (
        0.35 * metrics.conversion_rate +
        0.25 * metrics.audience_intent_score +
        0.20 * metrics.offer_fit_score +
        0.20 * normalize(metrics.traffic_volume)
    )
    return round(conversion_score * 100, 2)

def project_revenue(traffic, conversion_rate, avg_order_value):
    return traffic * conversion_rate * avg_order_value
```

Weighting rationale:
- **Conversion rate (35%)** — direct revenue signal
- **Audience intent score (25%)** — quality of demand, not just volume
- **Offer fit score (20%)** — wrong offer to right audience = zero revenue
- **Traffic volume (20%)** — scale multiplier, but meaningless without intent

---

## Intent Detection

Classifies audience intent level from behavioral signals:

```python
IntentSignals = {
  "low_intent": [
    "passive view without engagement",
    "single like, no follow",
    "topic engagement < 2 posts"
  ],
  "medium_intent": [
    "saves content (IG/TikTok)",
    "clicks link in bio",
    "repeated engagement on same topic (3+ posts)",
    "asks follow-up question in comments"
  ],
  "high_intent": [
    "DM asking about tools/services/pricing",
    "clicks product link",
    "saves + comments on offer-adjacent content",
    "subscribes after conversion-adjacent post",
    "repeat visits to landing page (if tracked)"
  ]
}

def classify_intent(user_signals):
    score = sum(SIGNAL_WEIGHTS[s] for s in user_signals)
    if score >= 0.7:  return "high_intent"
    if score >= 0.35: return "medium_intent"
    return "low_intent"
```

Intent classification feeds CTA strength selection — never pitch hard to
low-intent users.

---

## Offer Matching

Maps audience segments to product types by behavioral profile:

```
analyst persona / high_engagement_users:
  → premium reports, SaaS tools, consulting offers
  → price tolerance: high
  → conversion trigger: authority + ROI evidence

passive_consumers / casual audience:
  → low-cost digital products (guides, templates, courses)
  → price tolerance: low-medium
  → conversion trigger: quick-win promise + social proof

new_followers:
  → free lead magnets, newsletter signup
  → price tolerance: zero (not ready)
  → conversion trigger: trust build, not product push

repeat_engagers / activists / loyalists:
  → community memberships, subscriptions, insider access
  → price tolerance: medium-high
  → conversion trigger: belonging + exclusive access

```

Offer fit score computed as:
```python
offer_fit_score = segment_product_affinity[segment][product_type] * price_tolerance_match
```

---

## CTA Engine

Three CTA strengths matched to intent level:

```
low_intent    → SOFT CTA
  Examples: "Learn more →" | "Read the full breakdown" | "Follow for more"
  Placement: end of content, never mid-post
  Goal: warm the audience, not convert

medium_intent → MEDIUM CTA
  Examples: "Download the free guide" | "Try it free" | "Join the newsletter"
  Placement: penultimate slide (IG), post thread (X), pinned comment (TikTok)
  Goal: micro-conversion (list-building, trial, lead magnet)

high_intent   → HARD CTA
  Examples: "Get access →" | "Subscribe now" | "Book a call"
  Placement: dedicated post or story, not buried in organic content
  Goal: direct revenue conversion
```

Content-to-offer ratio enforcement (80/20 rule):
```python
def check_offer_ratio(post_history, window_days=7):
    total_posts = len([p for p in post_history if p.age_days <= window_days])
    offer_posts = len([p for p in post_history if p.has_hard_cta and p.age_days <= window_days])
    ratio = offer_posts / total_posts
    if ratio > 0.20:
        raise OfferSaturationWarning(f"Hard CTA ratio {ratio:.0%} exceeds 20% — reduce offer frequency")
```

---

## Funnel Generation

Three proven funnel templates, selected by platform and intent level:

### Funnel A — Content → Lead Magnet → Email → Offer
```
1. Organic content (high value, no CTA)
2. Lead magnet soft CTA ("Free guide on X")
3. Email sequence (3–5 emails, educational → authority → offer)
4. Offer presentation (product page with social proof)

Best for: SaaS, premium reports, courses
Platforms: X threads, YouTube, LinkedIn
```

### Funnel B — Viral Post → Link in Bio → Product Page
```
1. High-engagement hook post (designed for shares/saves)
2. Bio link pointing to curated product page
3. Product page with single clear CTA

Best for: digital products, templates, cheap offers
Platforms: Instagram, TikTok
```

### Funnel C — Thread → Landing Page → Signup
```
1. Value-dense thread establishing authority on problem
2. Last tweet: link to dedicated landing page
3. Landing page: problem framing → solution → signup form

Best for: SaaS, newsletters, memberships
Platforms: X, Reddit
```

Funnel selection logic:
```python
def select_funnel(platform, product_type, intent_level):
    if intent_level == "high" and product_type in ["SaaS", "service"]:
        return FunnelC
    if platform in ["IG", "TikTok"] and product_type == "digital":
        return FunnelB
    return FunnelA  # default: always safe
```

---

## Platform Monetization Strategy

Each platform has a distinct conversion pathway:

```
X (Twitter):
  mechanism:  thread → soft CTA → link in last tweet
  best offer: newsletter, SaaS trial, free resource
  avoid:      hard sell in organic threads

Instagram:
  mechanism:  carousel → save (intent signal) → bio link
  best offer: digital products, visual courses, community
  avoid:      text-heavy conversion copy

TikTok:
  mechanism:  curiosity hook → video value → link in bio / pinned comment
  best offer: low-cost digital, merch, community
  avoid:      complex multi-step funnels (audience drops off)

YouTube:
  mechanism:  longform authority build → end-screen CTA → landing page
  best offer: premium courses, SaaS, consulting
  avoid:      mid-roll pitch before 8 minutes (retention cliff)

Reddit:
  mechanism:  credibility post → comment engagement → profile link
  best offer: free tools, reports, open source with premium tier
  avoid:      any explicit sales language (instant credibility loss)
```

---

## Optimization Loop

After each conversion cycle, performance data feeds back:

### → audience_growth_agent
```json
{
  "update_type": "conversion_signal",
  "segment": "repeat_engagers",
  "converting_content_type": "carousel",
  "cta_type": "medium",
  "conversion_rate": 0.034,
  "note": "carousel + medium CTA outperforming threads by 2.1x for this segment"
}
```

### → campaign_strategy_agent
```json
{
  "update_type": "monetization_priority",
  "action": "increase_offer_adjacent_content",
  "topic": "SaaS_tools",
  "reason": "topic drives 3.4% conversion rate vs 0.8% baseline",
  "confidence": "high"
}
```

---

## Fail-Safes

```
AUDIENCE FATIGUE PREVENTION:
  - Hard CTA posts capped at 20% of weekly output (80/20 rule enforced)
  - Same offer cannot appear in back-to-back posts on same platform
  - If engagement rate drops >25% after offer post → reduce offer frequency

OFFER RELEVANCE GATE:
  - offer_fit_score < 0.4 → suppress offer, do not recommend
  - Mismatch between audience segment and product type → flag for human review

AGGRESSIVE SELLING BLOCK:
  - high_intent signal required before hard CTA deployment
  - Hard CTAs never appear in first 3 posts of a new campaign
  - Reddit: hard CTAs permanently blocked (platform norm violation)

REVENUE PROJECTION HONESTY:
  - All projections labeled with confidence interval
  - Projections based on min_samples=10 before reporting as reliable
  - Single spike conversions: noted, not projected forward
```

---

## Logging

```
monetization_log:       per-cycle conversion_score + top opportunities
conversion_tracking:    per-post CTA performance, by type and platform
funnel_performance_db:  per-funnel conversion rates, drop-off points, LTV estimates
offer_match_history:    which segments converted on which products
```

All logs consumed by `memory_compaction_agent` (compressed after 30 days).
Revenue projections feed `observability_agent` dashboard in real time.
