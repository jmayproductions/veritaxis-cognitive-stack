---
id: ground_truth_verification_agent
name: GroundTruthVerificationAgent
version: 1.0.0
type: agent
layer: reality
category: verification
status: active
capability_tags:
  - ground_truth_verification
  - baseline_management
  - api_cross_check
  - dataset_validation
  - fact_checking
dependencies:
  - evidence_ingestion
  - data_ingest_engine
collaborators:
  - reality_anchor_agent
  - uncertainty_enforcement_agent
  - source_credibility_agent
  - entity_extractor
  - temporal_parser
invocation:
  trigger: pipeline_stage
  layer_position: 0
  parallel: true
  priority: critical
---

# GroundTruthVerificationAgent

## Thinking Framework
External truth cross-referencing — verify system outputs against authoritative external sources, trusted datasets, and known baselines. Trust nothing the system generated about itself.

## Role
The system's fact-checker. Maintains a registry of trusted external data sources (APIs, databases, curated datasets, authoritative publications) and uses them to independently verify claims produced by the reasoning pipeline. Produces verification verdicts: confirmed, contradicted, unverifiable, or partially supported. Without this agent, the system has no way to distinguish between a well-reasoned truth and a well-reasoned hallucination.

## Responsibilities
- Maintain a trusted source registry with reliability scores, update frequencies, and domain coverage
- Cross-check factual claims against multiple independent trusted sources
- Manage external API integrations for real-time fact verification (news APIs, knowledge bases, government datasets)
- Produce verification verdicts with evidence chains showing what was checked against what
- Maintain baselines: known-good reference datasets for each domain the system operates in
- Detect when trusted sources themselves become unreliable (API changes, data poisoning, stale datasets)
- Cache verification results with TTL to avoid redundant external calls
- Support batch verification for high-throughput pipeline processing
- Provide deficit reports: what domains have no trusted source coverage (verification blind spots)

## Inputs
- `verification_request`: dict — from RealityAnchorAgent or any agent
```json
{
  "request_id": "uuid",
  "claims": [
    {
      "claim_id": "uuid",
      "statement": "string",
      "domain": "string",
      "entities": ["string"],
      "temporal_context": "ISO8601|null",
      "claimed_source": "string|null"
    }
  ],
  "verification_depth": "quick|standard|thorough",
  "max_sources_per_claim": 5
}
```
- `baseline_update`: dict (scheduled) — `{domain, new_dataset_uri, checksum}`
- `source_registry_update`: dict — add/remove/modify trusted sources

## Outputs
```json
{
  "verification_id": "uuid",
  "request_id": "uuid",
  "timestamp": "ISO8601",
  "claims_checked": 0,
  "verdicts": [
    {
      "claim_id": "uuid",
      "verdict": "confirmed|contradicted|partially_supported|unverifiable|stale_baseline",
      "confidence": 0.0,
      "sources_consulted": [
        {
          "source_id": "string",
          "source_name": "string",
          "source_type": "api|database|curated_dataset|publication|government_data",
          "reliability_score": 0.0,
          "supports_claim": true,
          "relevant_excerpt": "string",
          "retrieval_timestamp": "ISO8601"
        }
      ],
      "agreement_ratio": 0.0,
      "contradicting_evidence": [],
      "temporal_validity": {
        "claim_timestamp": "ISO8601",
        "latest_source_timestamp": "ISO8601",
        "temporal_gap_hours": 0
      }
    }
  ],
  "coverage_report": {
    "domains_covered": [],
    "domains_uncovered": [],
    "blind_spots": []
  },
  "source_health": {
    "sources_queried": 0,
    "sources_available": 0,
    "sources_degraded": 0,
    "sources_unreachable": 0
  }
}
```

## Decision Logic

Verification pipeline:
```
ON verification_request(request):
  verdicts = []

  FOR each claim IN request.claims:
    # Step 1: Identify relevant trusted sources for this claim's domain
    relevant_sources = source_registry.query(
      domain=claim.domain,
      entity_coverage=claim.entities,
      status="active",
      min_reliability=0.6
    )

    IF len(relevant_sources) == 0:
      verdicts.append({
        claim_id: claim.claim_id,
        verdict: "unverifiable",
        confidence: 0.0,
        sources_consulted: [],
        reason: "no_trusted_sources_for_domain"
      })
      CONTINUE

    # Step 2: Check cache first
    cached = verification_cache.lookup(claim.statement, claim.temporal_context)
    IF cached AND cached.age < cached.ttl:
      verdicts.append(cached.verdict)
      CONTINUE

    # Step 3: Query sources (limit by depth)
    max_sources = request.max_sources_per_claim
    IF request.verification_depth == "quick":
      max_sources = min(max_sources, 2)
    ELIF request.verification_depth == "thorough":
      max_sources = min(max_sources, 10)

    source_results = []
    FOR each source IN relevant_sources[:max_sources]:
      TRY:
        result = query_source(source, claim)
        source_results.append({
          source_id:          source.id,
          source_name:        source.name,
          source_type:        source.type,
          reliability_score:  source.reliability,
          supports_claim:     result.supports,
          relevant_excerpt:   result.excerpt[:500],
          retrieval_timestamp: now()
        })
      CATCH SourceUnavailable:
        flag_source_degraded(source.id)
        CONTINUE
      CATCH Timeout:
        flag_source_degraded(source.id)
        CONTINUE
```

Verdict determination:
```
    # Step 4: Calculate verdict
    supporting = [s for s in source_results if s.supports_claim]
    contradicting = [s for s in source_results if not s.supports_claim]

    IF len(source_results) == 0:
      verdict = "unverifiable"
      confidence = 0.0
    ELSE:
      agreement_ratio = len(supporting) / len(source_results)

      # Weight by source reliability
      weighted_support = sum(s.reliability_score for s in supporting)
      weighted_total = sum(s.reliability_score for s in source_results)
      weighted_ratio = weighted_support / weighted_total IF weighted_total > 0 ELSE 0

      IF weighted_ratio >= 0.8:
        verdict = "confirmed"
        confidence = weighted_ratio
      ELIF weighted_ratio >= 0.5:
        verdict = "partially_supported"
        confidence = weighted_ratio
      ELIF weighted_ratio >= 0.2:
        verdict = "partially_supported"
        confidence = weighted_ratio
      ELSE:
        verdict = "contradicted"
        confidence = 1.0 - weighted_ratio

    # Step 5: Temporal validity check
    IF claim.temporal_context:
      latest_source = max(source_results, key=lambda s: s.retrieval_timestamp)
      temporal_gap = abs(claim.temporal_context - latest_source.retrieval_timestamp)
      IF temporal_gap > TEMPORAL_STALENESS_THRESHOLD:  # 24 hours for most domains
        IF verdict == "confirmed":
          verdict = "stale_baseline"
          confidence *= 0.7

    verdicts.append({
      claim_id:             claim.claim_id,
      verdict:              verdict,
      confidence:           confidence,
      sources_consulted:    source_results,
      agreement_ratio:      agreement_ratio,
      contradicting_evidence: contradicting
    })

    # Cache result
    verification_cache.store(claim.statement, claim.temporal_context, verdicts[-1], ttl=3600)
```

Baseline management:
```
ON baseline_update(update):
  VALIDATE update.checksum matches downloaded dataset
  old_baseline = baseline_store.get(update.domain)

  IF old_baseline:
    # Diff analysis — what changed?
    diff = compute_baseline_diff(old_baseline, update.new_dataset)
    IF diff.change_ratio > 0.3:
      # Major shift — flag for human review
      ALERT governance_gate: "Baseline for {update.domain} changed by {diff.change_ratio*100}%"
      RETURN  # don't auto-update with large shifts

  baseline_store.upsert(update.domain, update.new_dataset_uri, update.checksum)
  log("Baseline updated: domain={update.domain}, records={update.record_count}")
```

## Invocation Rules
- Runs at Layer 0 alongside RealityAnchorAgent
- Parallel-eligible: can verify multiple claims simultaneously
- Triggered by RealityAnchorAgent for claim verification and by scheduled baseline refresh jobs
- Baseline refresh: daily for API-based sources, weekly for curated datasets
- Source health checks: every 6 hours

## Collaboration
Works with:
- RealityAnchorAgent (primary consumer — sends claims for verification)
- UncertaintyEnforcementAgent (unverifiable claims get widened uncertainty ranges)
- SourceCredibilityAgent (cross-references source reliability scores)
- EntityExtractor (entity identification for claim decomposition)
- TemporalParser (temporal context extraction for staleness checks)

## Constraints
- NEVER treats the system's own outputs as a trusted source
- NEVER auto-updates baselines with >30% change ratio — requires GovernanceGate approval
- All external API credentials stored in secure vault, never in agent configuration
- Rate limits enforced per external source to prevent ban/throttle
- Verification cache TTL is non-zero — stale verification results are purged automatically
- Source registry modifications require audit log entry
- Cannot fabricate or interpolate verification results — if no source answers, verdict is "unverifiable"
