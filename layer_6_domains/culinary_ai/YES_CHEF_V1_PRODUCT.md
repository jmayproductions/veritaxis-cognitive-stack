# YES_CHEF v1 — SHIPPABLE PRODUCT DEFINITION
**Status:** Pre-Launch  
**Goal:** Leverage, Credibility, Revenue  
**Philosophy:** Ship value, not completeness

---

# SECTION 1 — MVP FEATURE CUT (HARD)

## MUST SHIP (v1)

### Core Engine
- **Palate Calibration** — 10-15 question forced-choice system
- **Taste Vector Storage** — User profile with 10 axes + tolerance bands
- **Canon Enforcement Layer** — 7 cuisines (French, Italian, Chinese, Mexican, Thai, Turkish, Greek)
- **Conflict Resolver** — Soft/moderate/hard violation classification

### User-Facing Features
- **Fix My Dish** — 5-tier diagnosis (technique → balance → texture → aroma → seasoning)
- **Recipe Generation** — Basic generation with technique declaration, balance method, adjustment logic
- **Recipe Analysis** — Canon compliance + balance check for user-submitted recipes
- **Menu Scoring** — 7-dimension scorecard (0-100)

### Constraints
- **Input validation** — All schemas, error codes
- **Failure modes** — Soft/hard/terminal handling for input/canon/operations failures
- **Rate limits** — Per tier

### Output
- **Diagnosis text** — Structured, no fluff
- **Fix recommendations** — Primary + optional + forbidden actions
- **Scoring reports** — Bullet-driven, boardroom-safe

---

## NICE TO HAVE (v1.1+)

### Hold for validation
- **Menu Compiler** — 6-stage pipeline (wait for menu generation usage)
- **Menu Comparison** — Side-by-side scoring (wait for scoring adoption)
- **Concept Generator** — Full restaurant concepts (wait for menu demand)
- **Pitch Deck Generator** — Investor-ready outputs (wait for concept validation)

### Hold for technical maturity
- **Pastry Ratio Engine** — Full 8-class ratio system (ship only if ratio library complete)
- **Operations Constraint Engine** — Staffing/equipment/station validation (wait for restaurant tier demand)
- **Ghost Kitchen Mode** — Delivery-aware menu design (wait for launch validation signals)

### Hold for integration demand
- **API endpoints** — Public API (wait for partner requests)
- **Webhook support** — Async job notifications (wait for scale)
- **UI embeds** — Widget mode (wait for demand)

---

## DO NOT SHIP (future or never)

### Too complex for v1
- **Restaurant/Line Cook Mode** — Real-time service intelligence (requires on-site validation)
- **Multi-user collaboration** — Team workspaces (no demand signal yet)
- **Learning modules** — Culinary education courses (content play, not product core)
- **Ingredient substitution engine** — Requires massive database (low ROI)

### Feature creep risks
- **Social features** — Sharing, comments, likes (dilutes expertise positioning)
- **Recipe discovery** — Browse mode (becomes generic recipe site)
- **User-generated content** — Community recipes (quality control nightmare)

### Enterprise fantasies
- **Custom canon editing** — Let users redefine cuisine rules (canon erosion)
- **White-label SaaS** — Custom branding for partners (support nightmare)
- **POS integration** — Direct restaurant system integration (enterprise sales cycle)

---

# SECTION 2 — TARGET USERS & USE CASES

## v1 User Profiles

### 1. HOME COOK (Serious Amateur)

**Profile:**
- Cooks 3-5x/week
- Follows recipes but improvises
- Knows when food is "off" but not why
- Values learning over speed

**Primary Feature:**
- **Fix My Dish** — Diagnoses failures mid-cook

**Outcome:**
- Saves dishes instead of restarting
- Builds palate literacy over time
- Becomes less recipe-dependent

**Success Metric:**
- 3+ fix sessions/month
- Calibration completion rate > 80%

---

### 2. WORKING CHEF (Line to Sous)

**Profile:**
- Trained but not formally educated
- Needs quick diagnostic support
- Building personal recipe portfolio
- Considering pop-up or ghost kitchen

**Primary Features:**
- **Fix My Dish** — Station-level diagnostics
- **Recipe Analysis** — Validate personal recipes
- **Menu Scoring** — Concept pre-validation

**Outcome:**
- Reduces plate waste
- Builds confidence in recipe creation
- Validates menu ideas before launch

**Success Metric:**
- 10+ analyses/month
- Menu score improvement over time

---

### 3. RESTAURANT OPERATOR (Chef-Owner, Small Group)

**Profile:**
- 1-3 locations
- Menu refresh 2-4x/year
- Limited R&D time
- Cost-conscious

**Primary Features:**
- **Menu Scoring** — Pre-launch validation
- **Recipe Analysis** — Consistency checks
- **Canon Enforcement** — Brand identity protection

**Outcome:**
- Reduces menu iteration cycles
- Identifies execution risks before service
- Maintains brand coherence across locations

**Success Metric:**
- 2+ menu audits/year
- Score improvement before launch
- Reduced comp rate (self-reported)

---

### 4. GHOST KITCHEN OPERATOR

**Profile:**
- Delivery-only or delivery-first
- Menu must travel
- Limited staff, tight margins
- Rapid iteration

**Primary Features:**
- **Menu Scoring** — Delivery survivability checks
- **Recipe Analysis** — Hold-time validation
- **Fix My Dish** — Salvage failing items

**Outcome:**
- Reduces customer complaints
- Validates menu before launch
- Optimizes for packaging/hold time

**Success Metric:**
- Menu launched in <2 weeks
- Complaint rate reduction (self-reported)

---

### 5. CONCEPT BUILDER (NOT v1)

**Profile:**
- Investor, entrepreneur, chef-consultant
- Building pitch for funding
- Needs operational credibility

**Status:**
- **HOLD for v1.1** — Requires concept generator, pitch deck, operations validation
- Will onboard after menu scoring proves value

---

## Rejected Users (v1)

### Enterprise Chains
- **Reason:** Require custom canon, integration, legal review
- **Revisit:** v2+ if operator tier proves demand

### Culinary Students
- **Reason:** Require guided learning modules, not diagnostic tools
- **Revisit:** Content play, not v1 product

### Food Bloggers / Content Creators
- **Reason:** Need recipe discovery, sharing, social features
- **Revisit:** Never — dilutes positioning

---

# SECTION 3 — PRICING TIERS (REALISTIC)

## FREE TIER

**Purpose:** Prove value, build palate profile, drive conversion

**Features:**
- Palate calibration (unlimited)
- Fix My Dish (3 diagnoses/month)
- Recipe analysis (1/month)

**Hard Limits:**
- No menu scoring
- No recipe generation
- No canon override explanations
- No API access

**Upgrade Trigger:**
- User hits 3 fix limit
- Requests menu scoring
- Attempts second recipe analysis

**Expected Behavior:**
- 70% churn after calibration
- 20% monthly active (fix my dish usage)
- 10% convert to Pro within 3 months

---

## PRO TIER — $19/month

**Target Users:**
- Serious home cooks
- Working chefs building portfolios
- Solo pop-up operators

**Features:**
- Fix My Dish (unlimited)
- Recipe analysis (unlimited)
- Recipe generation (20/month)
- Menu scoring (5/month)
- Canon conflict explanations
- Cuisine-aware calibration

**Hard Limits:**
- No menu compiler
- No concept generation
- No operations validation
- No API access

**Upgrade Trigger:**
- Requests operations checks
- Needs menu compilation
- Wants concept/pitch deck support

**Expected Behavior:**
- Primary revenue driver
- 60% monthly retention
- Upgrade to Operator after 6+ months

---

## OPERATOR TIER — $99/month

**Target Users:**
- Restaurant operators (chef-owners, small groups)
- Ghost kitchen operators
- Pop-up/food truck operators

**Features:**
- All Pro features (unlimited)
- Menu compiler (10 compilations/month)
- Operations validation (staffing, equipment, station load)
- Menu comparison (unlimited)
- Concept scoring (5/month)
- Priority support

**Hard Limits:**
- No pitch deck generation (hold for v1.1)
- No ghost kitchen mode (hold for v1.1)
- No multi-user seats
- No API access

**Upgrade Trigger:**
- Requests pitch deck
- Needs investor-ready outputs
- Wants team collaboration

**Expected Behavior:**
- 20% of Pro users upgrade
- 80% annual retention
- Primary credibility signal

---

## NOT INCLUDED (v1)

### Enterprise Tier
- **Reason:** No demand signal yet
- **Requirements:** Custom SLA, legal, integration, multi-seat
- **Revisit:** After 50+ Operator customers

### API-Only Tier
- **Reason:** No integration demand yet
- **Revisit:** After partner inbound requests

### Consultant/Agency Tier
- **Reason:** Requires white-label, reseller terms
- **Revisit:** v2+

---

# SECTION 4 — ROLLOUT ORDER

## PHASE 0 — Internal Alpha (Weeks 1-4)

**Participants:**
- 5-10 trusted chefs/operators
- 2-3 serious home cooks
- Internal team

**Enabled Features:**
- Palate calibration
- Fix My Dish
- Recipe analysis
- Menu scoring

**Success Criteria:**
- 80%+ calibration completion
- 3+ fix sessions per user
- Zero canon violations flagged as incorrect
- Fix recommendations rated "helpful" > 90%

**Kill Criteria:**
- Calibration completion < 50%
- Fix recommendations rated "wrong" > 20%
- Users say "just use ChatGPT"

**Measured:**
- Time to first fix
- Fix application success rate (self-reported)
- Canon conflict frequency
- User sentiment (qualitative interviews)

---

## PHASE 1 — Public Beta (Weeks 5-12)

**Launch:**
- Free tier only
- Waitlist → gradual onboarding
- 100-500 users max

**Enabled Features:**
- All Free tier features
- Limited Pro features for feedback (Fix My Dish unlimited)

**Success Criteria:**
- 40%+ weekly active usage
- 15%+ upgrade intent (survey)
- Fix success rate > 85%
- Organic sharing (5+ referrals/week)

**Kill Criteria:**
- Weekly active < 20%
- Users stop after calibration (no fix usage)
- Negative social sentiment

**Measured:**
- Calibration → Fix My Dish conversion
- Fix → Recipe Analysis conversion
- Session length
- Repeat usage (weekly)
- Feature drop-off points
- User interviews (10/week)

---

## PHASE 2 — Paid Conversion (Weeks 13-20)

**Launch:**
- Pro tier at $19/month
- Operator tier at $99/month
- Free tier with hard limits

**Enabled Features:**
- All v1 features

**Success Criteria:**
- 10% Free → Pro conversion within 30 days
- 5% Pro → Operator conversion within 90 days
- 60%+ Pro retention month 2
- $5k MRR by week 20

**Kill Criteria:**
- Pro conversion < 3%
- Pro churn > 50% month 1
- Zero Operator signups

**Measured:**
- Free → Pro conversion rate
- Time to conversion
- Churn by cohort
- Feature usage by tier
- Revenue per user
- Support ticket volume
- NPS by tier

---

## PHASE 3 — Iteration & Expansion (Weeks 21+)

**Focus:**
- Feature usage analysis → v1.1 scope
- Operator feedback → operations engine validation
- Pastry demand → ratio engine prioritization
- API inbound → partnership evaluation

**Add Features Only If:**
- Requested by 20%+ of paying users
- Increases retention or conversion
- Differentiates from competitors

**Cut Features If:**
- Usage < 10% of tier
- Increases support burden
- Does not drive revenue

---

# SECTION 5 — WHAT MAKES YES_CHEF NON-REPLACEABLE

## 1. Culinary Canon as Code

**What It Is:**
- 7 cuisines with formalized tenets, fix hierarchies, balance methods
- Canon conflict resolver with soft/moderate/hard violation classification
- Cultural logic enforcement (not taste preference compliance)

**Why It's Defensible:**
- Requires culinary expertise + systems thinking (not just prompt engineering)
- Takes months to encode correctly
- Breaks if diluted ("people-pleasing recipe bot" death spiral)

**Proof:**
- Fix My Dish never suggests "add salt" first
- Thai curry cannot be generated without acid
- Italian dishes auto-reject at 7+ ingredients

---

## 2. Fix Hierarchy Enforcement

**What It Is:**
- 5-tier diagnostic order: Technique → Balance → Texture → Aroma → Seasoning
- Higher tiers block lower tier fixes
- Canon-aware fix routing (cuisine-specific correction logic)

**Why It's Defensible:**
- Mirrors professional chef training (not LLM pattern matching)
- Prevents lazy fixes ("just add more salt")
- Teaches users over time (builds trust)

**Proof:**
- Users report "I understand why now" not "thanks for the tip"
- Fix recommendations rate 90%+ helpful in alpha

---

## 3. Cuisine-Aware Palate Interpretation

**What It Is:**
- Same user preference vector → different expression per cuisine
- Acid tolerance of 3 in French ≠ acid removal in Thai
- Preference remapping without canon violation

**Why It's Defensible:**
- Requires cultural culinary knowledge + constraint satisfaction
- Competitors flatten cuisines into taste profiles (cultural cosplay)
- Enables personalization without breaking food

**Proof:**
- User with low acid preference still gets acid in Thai dishes (but via tamarind, not lime)
- System explains why without apologizing

---

## 4. Menu Scoring as Objective Truth

**What It Is:**
- 7-dimension scorecard: culinary integrity, balance, cohesion, execution, cost, distinctiveness, guest experience
- Detects balance redundancy, missing reset dishes, back-to-back heavy courses
- Produces boardroom-safe language (not chef jargon)

**Why It's Defensible:**
- Turns subjective menu debates into measurable analysis
- Requires operational + culinary + business logic
- Output usable by non-chefs (investors, operators)

**Proof:**
- Menu comparison declares winner with rationale
- Flags execution risks before service
- Language: "Station bottleneck at grill" not "too many grilled items"

---

## 5. Ratio-First Pastry Logic (if shipped)

**What It Is:**
- 8 ratio classes with tolerance envelopes
- Temperature gates, texture stacking, sweetness governance
- Structure-first fixes (never "add gelatin" unless canon permits)

**Why It's Defensible:**
- Professional pastry logic (not home baker vibes)
- Prevents structural failures (loose custard diagnosed as ratio error, not temp)
- Ratio drift detection across substitutions

**Proof:**
- Pastry fixes check ratio before suggesting ingredient changes
- Sweetness capped at 6 unless acid/bitter counterweight present

---

## 6. Operations Constraint Validation (if shipped)

**What It Is:**
- Menu validation against staffing tiers, equipment capacity, station load
- Degradation planning (automatic 86 logic)
- Service context profiles (full service ≠ ghost kitchen ≠ pop-up)

**Why It's Defensible:**
- Prevents "cool but impossible" menus
- Requires restaurant operations knowledge
- Competitors generate food without execution reality

**Proof:**
- Menu passes culinary checks but fails staffing validation
- System recommends item removal, not technique workarounds

---

## What YES_CHEF Is NOT

- Not a recipe database (no discovery, no browsing)
- Not a meal planner (no grocery lists, no weekly planning)
- Not a cooking instructor (no step-by-step video tutorials)
- Not a social platform (no sharing, no likes, no comments)
- Not a people-pleaser (canon violations hard-blocked)

---

# SECTION 6 — POST-LAUNCH RULES

## Feature Requests

### Accept If:
- Requested by 20%+ of paying users in same tier
- Increases retention or conversion measurably
- Does not violate canon enforcement
- Does not increase cognitive load for other users

### Reject If:
- "Nice to have" without revenue link
- Requires canon dilution
- Makes system feel less authoritative
- Increases support burden without revenue

### Auto-Reject:
- Recipe sharing/social features
- User-editable canon
- "AI suggests fusion" without logic
- Generic recipe generation without constraints

---

## User Overrides

### Allow:
- Taste preference adjustments within tolerance bands
- Constraint relaxation (e.g., ingredient availability)
- Severity downgrades (hard violation → soft warning) if acknowledged

### Block:
- Canon tenet overrides (e.g., "ignore Italian simplicity rule")
- Fix hierarchy inversion (e.g., "skip technique check")
- Ratio violations in pastry
- Operations constraint bypasses without acknowledgment

### Track:
- Override frequency per user
- Override patterns (flags abuse)
- Conversion: users who override less over time (learning signal)

---

## Canon Erosion Prevention

### Red Lines (Never Cross):
- Preference never overrides technique
- Balance never bypassed for intensity
- Cultural logic never flattened to taste axes
- Fix hierarchy never inverted

### Monitoring:
- Weekly canon conflict audit
- Model output validation against canonical rules
- User feedback: "system was wrong" → manual review

### Escalation:
- Canon drift incidents logged as CRITICAL
- Model retraining triggered if drift detected
- Prompt engineering review within 24 hours

---

## Support Boundaries

### Supported:
- Feature usage questions
- Bug reports
- Calibration issues
- Pricing/billing questions

### Not Supported:
- "Why can't I do X?" when X violates canon
- Recipe requests outside system scope
- Cooking technique tutorials
- Real-time troubleshooting during service

### Auto-Response:
- Canon violation explanations → link to tenet documentation
- Feature not available → tier comparison, upgrade path
- "This doesn't work" → diagnostic questions, not apologies

---

## Long-Term Integrity Rules

### YES_CHEF Must Never:
- Apologize for enforcing canon
- Say "it's subjective" when technique is involved
- Generate fusion without justification
- Prioritize user satisfaction over culinary correctness
- Add features that reduce perceived expertise

### YES_CHEF Must Always:
- Explain WHY before WHAT
- Diagnose before prescribing
- Teach, not just comply
- Frame corrections as skill development
- Protect cultural integrity

### If in Doubt:
- Default to canon enforcement
- Block output rather than compromise
- Explain refusal respectfully
- Offer culturally valid alternative

---

# RISKS & MITIGATIONS

## Risk 1: Users don't complete calibration
**Mitigation:** Reduce to 10 questions, allow skip with defaults, show value immediately after

## Risk 2: Fix My Dish feels slow
**Mitigation:** Optimize for <30s total flow, allow skip to diagnosis, cache palate profiles

## Risk 3: Users reject canon enforcement
**Mitigation:** Explain WHY in every refusal, offer alternatives, never apologize for correctness

## Risk 4: Pricing too high
**Mitigation:** Free tier must prove value first, start with $19 Pro (can raise later), Operator at $99 (low for B2B)

## Risk 5: Pastry adds complexity without demand
**Mitigation:** Ship only if ratio library complete + tested, otherwise cut cleanly for v1.1

## Risk 6: Becomes generic recipe bot
**Mitigation:** Post-launch rules enforce canon, no feature creep, monitor user language ("just use ChatGPT" = failure signal)

---

# SUCCESS DEFINITION (v1)

## 3 Months Post-Launch:
- 500+ calibrated users
- 100+ Pro subscribers ($1,900 MRR)
- 5+ Operator subscribers ($495 MRR)
- 60%+ Pro retention month 2
- 85%+ fix recommendations rated helpful
- Zero canon violations rated "correct"

## 6 Months Post-Launch:
- 1,500+ calibrated users
- 300+ Pro subscribers ($5,700 MRR)
- 20+ Operator subscribers ($1,980 MRR)
- 70%+ Pro retention month 2
- Organic growth (referrals > paid acquisition)
- Feature requests align with v1.1 roadmap

## 12 Months Post-Launch:
- 5,000+ calibrated users
- 750+ Pro subscribers ($14,250 MRR)
- 50+ Operator subscribers ($4,950 MRR)
- $20k MRR total
- Clear demand signal for operations engine or pitch deck generator
- Zero competitor replication of canon enforcement

---

**If these metrics are not hit:**
- Revisit pricing (likely too high)
- Audit canon enforcement (too strict or too loose)
- Evaluate product-market fit (wrong users or wrong features)
- Consider pivot or shut down before burning runway

**END OF PRODUCT DEFINITION**
