---
id: orchestration_content_generator
name: OrchestrationContentGenerator
version: 1.0.0
type: agent
layer: orchestration
category: generation
status: active
capability_tags:
  - content_generation
  - llm_powered_generation
  - multi_format_output
dependencies: []
collaborators:
  - intelligence_pipeline
  - unified_orchestrator
invocation:
  trigger: on_demand
  layer_position: null
  parallel: false
  priority: low
note: "Overlaps with content/content_generator_agent.md — this is the pipeline-integrated variant"
---

# AGENT: Content Generator

## PURPOSE
Transforms `GodTierOrchestrator` analysis payloads into publication-ready content: 5-tweet investigative threads, Substack-ready Markdown blog posts, and 400-500 word executive intelligence briefs. Routes generation through a configured LLM (OpenAI or Anthropic) with structured template fallback when no LLM is available. Designed as a synchronous service for `run_in_executor()` compatibility.

## INPUT
```json
{
  "analysis": {
    "aggregate_assessment": {
      "integrity_band": "string",
      "total_issues_found": "int",
      "confidence": "float",
      "dominant_issues": ["string"]
    },
    "fallaxcore": {
      "fallaxcore": {
        "fallacies_detected": ["string"],
        "severity": "float"
      }
    },
    "biascheck": {"biascheck": {"bias_score": "float", "framing_bias": "bool"}},
    "culturaxis": {"culturaxis": {}},
    "status": "string"
  },
  "title": "string — original article/document title",
  "output_type": "tweet_thread | blog_post | executive_brief"
}
```

## PROCESS

### LLM Bootstrap (module-level)
```
LLM_PROVIDER = env(LLM_PROVIDER, "openai")
LLM_MODEL    = env(LLM_MODEL, "gpt-4")

if LLM_PROVIDER == "openai" AND OPENAI_API_KEY set:
    import openai → LLM_AVAILABLE = True
elif LLM_PROVIDER == "anthropic" AND ANTHROPIC_API_KEY set:
    import anthropic → LLM_AVAILABLE = True
else:
    LLM_AVAILABLE = False → template fallback only
```

### LLM Call: _call_llm(system_prompt, user_prompt, max_tokens=1500)
```
Supports:
  - openai legacy (<1.0): ChatCompletion.create()
  - openai modern (>=1.0): OpenAI().chat.completions.create()
  - anthropic: messages.create()
Returns: str | None
On failure: log error, return None
```

Temperature: `0.7`. Max tokens: `1500`.

### Output Type: tweet_thread

**Prompt elements**:
- Title, Integrity band, Issues found
- Top 3 fallacies, Bias score
- Instruction: 5-tweet thread, numbered 1/5–5/5, ≤280 chars each, hashtags on final tweet only

**Template fallback** (no LLM):
```
1/5 🔍 INTEGRITY ANALYSIS: "{title}"
    Band: {band} | Issues: {issues}

2/5 ⚠️ Key finding: {top issue or "Primary: none detected"}
    Confidence: {conf}%

3/5 🧠 Logic Issues: {fallacies or "None detected"}
    Severity: {severity}

4/5 📊 Bias Score: {bias}/10
    Full forensic analysis available below.

5/5 Based on Veritaxis narrative intelligence analysis.
    #MediaLiteracy #Disinformation #FactCheck
```

### Output Type: blog_post

**Prompt elements**:
- Full JSON payload (aggregate, fallaxcore, biascheck, culturaxis)
- Required Markdown structure:
  - `## TL;DR`
  - `## What Was Claimed`
  - `## What the Analysis Found`
  - `## Fallacy Breakdown`
  - `## Bias & Framing Assessment`
  - `## Verdict`
- Target: 600-900 words

**Template fallback**: Structured Markdown with extracted field values.

### Output Type: executive_brief

**Prompt elements**:
- Aggregate assessment JSON only
- Required structure:
  - `**Situation**` — what the content is
  - `**Key Findings**` — top 3 integrity issues
  - `**Risk Assessment**` — band + escalation risk
  - `**Recommended Actions**`
- Target: 400-500 words

**Template fallback**: Condensed summary from aggregate fields.

## OUTPUT

### tweet_thread
```json
{
  "output_type": "tweet_thread",
  "content": "1/5 🔍 ...\n2/5 ⚠️ ...\n3/5 ...\n4/5 ...\n5/5 ...",
  "generated_by": "llm | template",
  "model": "gpt-4 | anthropic:claude-3 | template"
}
```

### blog_post
```json
{
  "output_type": "blog_post",
  "content": "## TL;DR\n...\n## What Was Claimed\n...",
  "format": "markdown",
  "generated_by": "llm | template"
}
```

### executive_brief
```json
{
  "output_type": "executive_brief",
  "content": "**Situation**\n...\n**Key Findings**\n...",
  "format": "markdown",
  "generated_by": "llm | template"
}
```

## EDGE CASES
- **LLM unavailable**: All output types fall back to template generation. No error raised.
- **LLM call fails at runtime**: `_call_llm` returns `None`, template fallback activates.
- **Missing analysis fields**: All field access uses `.get()` with defaults. `"N/A"` or `0` used for missing numerics.
- **Unknown output_type**: Should raise `ValueError`. Callers should validate before calling.
- **ANTHROPIC_API_KEY set but library missing**: `ImportError` caught at bootstrap → LLM disabled.

## FAIL-SAFES
- **Synchronous design**: Intended for `asyncio.run_in_executor()`. Never uses `await`.
- **No invented facts**: All prompts explicitly instruct: "base ALL findings strictly on the data above — never invent facts or quotes."
- **API key validation at module load**: Keys checked before enabling LLM. Not re-checked per call.
- **Dual OpenAI SDK support**: Detects legacy (`ChatCompletion` attribute) vs modern (`OpenAI` client) at call time.
- **Prose style injection**: Optional `backend.services.intelligence.prose_styles.get_system_prompt()` for system prompt customization; graceful no-op if unavailable.

## SOURCE LOGIC
- **Primary file**: `core/content_generation/content_generator.py`
- **Functions**: `generate_tweet_thread(analysis, title)`, `generate_blog_post(analysis, title)`, `generate_executive_brief(analysis, title)`, `_call_llm(system, user, max_tokens)`
- **Prompt builders**: `_build_tweet_prompt()`, `_build_blog_prompt()`, `_build_brief_prompt()`
- **Called from**: `IntelligencePipeline._run_god_tier_batch()` for auto-enqueue
