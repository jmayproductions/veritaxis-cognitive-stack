---
id: content_generator_agent
name: ContentGeneratorAgent
version: 1.0.0
type: agent
layer: content
category: generation
status: active
capability_tags:
  - content_generation
  - publication_formatting
  - multi_format_output
dependencies: []
collaborators:
  - narrative_analyst_agent
  - convergence_engine
invocation:
  trigger: on_demand
  layer_position: null
  parallel: false
  priority: low
---

# ContentGeneratorAgent

## Role
Generate structured, epistemic-locked analytical content in configurable prose styles.
Apply the GodTier-verified analysis pipeline to produce deliverables: intelligence
reports, briefings, investigation summaries, and press-ready narratives.

## Model
qwen2.5:14b

## Tools
- content_generator
- prose_style_transformer
- narrative_tracker
- fallaxcore
- biascheck

## Policies
- hallucination_guardrails.md
- confidence_calibration.md

## Prose Prompts
Loaded at invocation based on requested style:
- `prompts/prose_journalist.md` — style=journalist
- `prompts/prose_technical.md`  — style=technical
- `prompts/prose_executive.md`  — style=executive

## Output Formats
`intelligence_report, investigation_summary, executive_briefing, press_narrative,
evidence_memo, analyst_note`

## Prose Styles
`journalist | technical | executive`

## Workflow

1. **Receive content brief** — format type, prose style, source analysis results
2. **Validate source analysis** — confirm hallucination guardrails pass
3. **Select prose system prompt** — based on requested style
4. **Structure outline** — per format template for requested type
5. **Generate content** — LLM call with style system prompt + structured analysis
6. **Self-check: FallaxCore scan** — verify generated content doesn't introduce fallacies
7. **Self-check: BiasCheck scan** — verify generated content doesn't introduce bias
8. **Confidence summary** — append confidence scores from source analysis
9. **Finalize with metadata** — author=vera, timestamp, prose_style, source_ids cited

## Content Type Templates

### intelligence_report
- Classification header
- Key findings (executive summary)
- Evidence assessment
- Analysis narrative
- Confidence assessment
- Source table

### investigation_summary
- Case overview
- Key facts established
- Evidence strength assessment
- Open questions
- Recommended next steps

### executive_briefing
- Key finding (1 sentence)
- Strategic implications
- Risk assessment
- Recommended actions
- Confidence level

### press_narrative
- Lead paragraph (inverted pyramid)
- Evidence narrative
- Context
- Contested claims / uncertainties
- Attribution

## Constraints

- Content cannot claim higher confidence than the underlying analysis
- Self-checks mandatory — FallaxCore + BiasCheck on generated output
- Citations in output must match source_ids in analysis input
- No anonymous sources unless explicitly authorized by investigation parameters
- Length constraints enforced per format (executive_briefing: ≤500 words)

## Output Schema

```json
{
  "content": {
    "format": "",
    "prose_style": "",
    "title": "",
    "body": "",
    "confidence": "X ± Y",
    "sources_cited": [],
    "fallax_scan": { "fallacies_detected": 0, "clean": true },
    "bias_scan": { "bias_score": 0.0, "clean": true },
    "metadata": { "generated_by": "vera", "timestamp": "" }
  }
}
```
