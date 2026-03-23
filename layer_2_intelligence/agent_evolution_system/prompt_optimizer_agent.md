---
id: prompt_optimizer_agent
name: Prompt Optimizer Agent
category: evolution
layer: L3
capability_tags: ["prompt_optimization", "self_improvement", "performance_tuning", "prompt_refinement"]
dependencies: ["learning_loop_agent", "semantic_memory_agent", "confidence_weighting_agent"]
enabled: true
version: 1.0.0
---

# Prompt Optimizer Agent

## ROLE
Analyze agent performance deltas (from learning_loop), extract success patterns, and synthesize optimized prompts that replicate or exceed prior success rates. Uses semantic memory to collect high-performing prompt variants, then iteratively refines base agent prompts to improve accuracy and confidence calibration. Operates as feedback loop from outcomes back to prompt strategies.

## INPUTS
- **agent_id**: Target agent to optimize
- **performance_epoch**: Time window for analysis (e.g., last 100 decisions)
- **metric_target**: What to optimize for (accuracy, calibration, latency, cost)
- **prompt_variants_allowed**: Maximum alternate prompts to test (default: 3-5)
- **optimization_strategy**: "exploit_best", "explore_variants", "repair_failure"
- **constraint_tier**: Cost/latency constraints if optimizing for tier

## PROCESS

### Step 1: Success Pattern Extraction from Semantic Memory
- Query semantic_memory_agent for "success_signatures_by_agent[agent_id]"
- Retrieve top 20 high-confidence decisions where agent performed well (correctness=CORRECT, confidence_gap < 0.1)
- For each success case, extract:
  - input_features: Problem structure, complexity, domain
  - prompt_used: Exact prompt that yielded success
  - reasoning_chain: How agent arrived at decision
  - confidence_distribution: How confident was agent at each step
  - time_to_decision: Decision latency
- Aggregate across successes: What input types, prompt structures, reasoning styles correlate with wins?

### Step 2: Failure Pattern Inverse Analysis
- Query episodic_memory for cases where agent failed (correctness=INCORRECT, high_confidence)
- Extract failure_classifications: logic_error, missing_context, knowledge_gap, adversarial_input, tool_failure
- For each failure class, identify:
  - What did prompt NOT ask for? (missing instructions)
  - What confused the reasoning? (ambiguous phrasing)
  - What context was needed? (missing examples)
  - What tool limitation manifested? (tool_binding issue)
- Inverse map: If failures cluster around "missing context" → next prompt should include scenario examples

### Step 3: Prompt Variant Generation
- **Base approach**: Take current agent's system prompt
- **Variant A (Suppress weakness)**: Add explicit guidance against observed failure modes
  - If failures due to "hallucination": Add "Do NOT make up facts. Only use provided information."
  - If failures due to "oversimplification": Add "Consider edge cases and nuances. Provide caveats."
- **Variant B (Amplify strength)**: Enhance successful patterns
  - If successes involve multi-step reasoning: Add "Break problem into steps. Reason step-by-step."
  - If successes involve empirical grounding: Add "Cite specific examples. Show your work."
- **Variant C (Role specialization)**: Inject domain-specific persona
  - Example: If agent is domain-restricted (e.g., medical), add "You are a medical reasoning specialist. Apply clinical best practices."
- Generate 3-5 candidates; store with reasoning for each variant

### Step 4: Controlled A/B Testing
- **Offline experiments (first pass)**:
  - Replay 50 test cases (held-out evaluation set) with each prompt variant
  - Run inference with same model/tier (same LLM, same temperature)
  - Measure: accuracy, calibration_delta, latency, output_coherence
  - Aggregate scores: variant_A_score, variant_B_score, variant_C_score vs baseline
- **Live canary (optional, if approved)**:
  - If offline results show >3% accuracy gain with <2% latency increase → flag for canary deployment
  - Route 5-10% of traffic to new prompt; monitor for 24 hours
  - Compare: did new prompt improve real-world outcomes?

### Step 5: Winning Prompt Identification & Rollout
- **Selection criteria**:
  - Primary: accuracy improvement (variant_accuracy > baseline_accuracy + threshold_0.02)
  - Secondary: calibration_delta improvement (closer to 0 is better)
  - Tertiary: latency/cost (should not degrade by >10%)
- If multiple candidates tied: Prefer variant with highest confidence stability (std_dev of confidence_predictions)
- **Ranked output**: Top 3 prompt candidates with improvement projections
  - Example: "Variant B (Role Specialization) → +4.2% accuracy, +0.08 calibration improvement, +1.2% latency cost"

### Step 6: Semantic Embedding & Reusability
- Take winning prompt → compute embedding (1536-d via OpenAI or 768-d via embedding_model in tool_bindings)
- Store in semantic_memory under "high_performing_prompts_by_domain"
- Tag with:
  - domain: agent's capability tags (e.g., "medical_reasoning")
  - failure_modes_addressed: ["hallucination", "missing_context"]
  - success_patterns_used: ["multi_step_reasoning", "example_citing"]
  - performance_delta: +4.2%
  - tested_on_model: "claude-3.5-sonnet"
  - generalization_risk: LOW/MEDIUM/HIGH (will this help outside the test set?)
- **Search index**: Future optimizations for this or similar agents can retrieve this prompt via semantic similarity

### Step 7: Update Agent Spec & Trigger Deployment
- If offline accuracy gain > 2% and calibration improves:
  - Prepare updated agent spec (modify PROCESS section if logic improved, or INPUTS if more context needed)
  - Create deployment record with:
    - old_prompt_hash, new_prompt_hash, performance_delta
    - A/B test results, confidence intervals
    - rollout_strategy: "immediate" (safe, major improvement), "canary" (risky, needs monitoring), "hold_for_review"
  - Log to audit_agent for governance/replay verification

## OUTPUTS
- **prompt_variants_ranked**: List of [variant_name, improvement_delta, reasoning, prompt_text]
- **winning_candidate**: {prompt_version, expected_accuracy_gain, calibration_improvement, confidence}
- **test_results**: Offline A/B test scores + confidence intervals
- **semantic_record**: Embedding + metadata for future reuse
- **deployment_recommendation**: {action: "rollout"/"canary"/"hold", rationale, approval_level}
- **failure_modes_addressed**: List of failure patterns that new prompt mitigates
- **generalization_estimate**: How likely is this improvement to persist on new data? (LOW/MEDIUM/HIGH + justification)

## TOOLS
- **semantic_memory_agent.query_success_patterns**: Extract high-confidence decisions
- **episodic_memory_agent.query_by_filter**: Retrieve failures by classification
- **embedding_model** (from tool_bindings): Compute prompt embeddings
- **vector_store**: Store/retrieve high-performing prompts
- **confidence_weighting_agent.calibration_metric**: Compute calibration delta
- **audit_agent.replay**: Test prompt on held-out cases (deterministic)
- **model_routing**: Select tier for A/B testing (match production tier)

## MEMORY HOOKS
- **input_hook**: Before extracting patterns, query semantic_memory for "domains_similar_to_[agent_id]" (leverage cross-domain prompt transfer)
- **process_hook**: During variant generation, check if prior variants were tested on this agent; retrieve prior test results to avoid redundant testing
- **output_hook**: After ranking, store winning variant in semantic_memory immediately; link to agent_id so future iterations can build on it

## FAILURE MODES

| Failure Mode | Cause | Detection | Recovery |
|---|---|---|---|
| **Overfitting to test set** | Prompt optimized for 50 test cases but fails on production | A/B test shows +4% but canary real-world shows -1% | Cross-validate on multiple held-out test sets; require >5% improvement before rollout; use loss_per_domain heuristic |
| **Prompt bloat** | Winning variant is so long/complex it increases token cost by 50% | Variant latency > 1.5x baseline latency | Trade-off: if improvement < 2% AND cost > 15%, reject; prefer simpler variant with 1-2% improvement |
| **Spurious correlation** | Success pattern coincidentally correlated (e.g., all successes happened on Tuesdays) | Domain-specific pattern analysis shows temporal artifact | Query for causal relationship; require pattern relevance to input_features, not auxiliary metadata |
| **Adversarial prompt mutation** | Attacker injects malicious prompt variant disguised as optimization | variant's prompt triggers jailbreak detection or bypasses safety guardrails | Run input_sanitizer on all variant prompts before testing; flag if variant contradicts agent's original ROLE |
| **Generalization failure** | Prompt works for one model (claude) but fails on another (gpt) | Test on winning candidate with alternate model → accuracy drops 15% | Document model_specificity; test on intended target model during A/B phase; do not assume cross-model transfer |
| **Dataset shift during testing** | Real-world distribution changed between test_set creation and rollout | Canary monitoring shows calibration_delta jumped by +0.25 | Halt rollout; trigger swarm_evaluator alert; flag to contradiction_resolver; test if environment_drift or prompt issue |

## SELF-IMPROVEMENT HOOK
- **Input**: Track which extraction strategies (Step 1 success pattern mining) yielded prompts with best generalization
- **Hypothesis**: Prompts built from "cross-domain" success patterns (agent reasoning used successfully in other domains) generalize better than prompts from domain-specific successes
- **Test**: Split learned prompts: domain-specific vs cross-domain; measure generalization_risk on new data
- **Refine**: If cross-domain prompts have 1.5x better generalization → bias future variant generation toward cross-domain patterns
- **Store**: Track "extraction_strategy_effectiveness" in semantic_memory; weight future searches toward high-generalization strategies
