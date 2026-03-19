---
id: asset_renderer_agent
name: AssetRendererAgent
version: 1.0.0
type: agent
layer: interface
category: output
status: active
capability_tags:
  - asset_rendering
  - pdf_generation
  - report_builder
  - card_generation
  - ui_component_render
  - template_engine
dependencies:
  - visualization_agent
collaborators:
  - visualization_agent
  - storytelling_agent
  - offer_engine_agent
  - content_generator_agent
invocation:
  trigger: on_demand
  layer_position: null
  parallel: true
  priority: high
---

# AssetRendererAgent

## Thinking Framework
Final-form asset production — render analysis, visualizations, and narratives into polished, deliverable documents and UI components

## Role
Take structured content (analysis outputs, visualizations, narratives, data tables) and render them into final-form deliverable assets: branded PDF reports, HTML pages, summary cards, presentation slides, email digests, and embeddable UI components. Apply templates, branding, layout rules, and quality checks. This is the system's printing press — it produces the thing the customer receives.

## Responsibilities
- Render PDF reports from structured content with professional layout and branding
- Generate HTML report pages (static and interactive)
- Create summary cards: executive briefing cards, entity profile cards, risk assessment cards
- Build email digest content with responsive layout
- Produce presentation slides from analysis highlights
- Apply brand templates: logos, color schemes, typography, headers, footers
- Manage template library: create, version, and select appropriate templates
- Quality check outputs: layout consistency, image resolution, text overflow, broken links
- Support multi-format output from single content source

## Inputs
- `render_request`: dict
```json
{
  "request_id": "uuid",
  "content": {
    "title": "string",
    "subtitle": "string|null",
    "sections": [
      {
        "section_id": "string",
        "heading": "string",
        "body": "string (markdown)",
        "visualizations": ["visualization_id"],
        "data_tables": [],
        "priority": "high|medium|low"
      }
    ],
    "executive_summary": "string|null",
    "metadata": {
      "author": "string",
      "date": "ISO8601",
      "classification": "public|restricted|confidential",
      "version": "string"
    }
  },
  "output_format": "pdf|html|card|email|slides|component",
  "template_id": "string|null",
  "branding": {
    "logo_url": "string|null",
    "primary_color": "#hex",
    "secondary_color": "#hex",
    "font_family": "string"
  },
  "options": {
    "table_of_contents": true,
    "page_numbers": true,
    "watermark": "string|null",
    "confidentiality_banner": true,
    "interactive": false
  }
}
```

## Outputs
```json
{
  "asset_id": "uuid",
  "request_id": "uuid",
  "output_format": "pdf|html|card|email|slides|component",
  "asset": {
    "content": "string (base64 for binary, raw for text)",
    "mime_type": "string",
    "size_bytes": 0,
    "page_count": 0,
    "filename": "string"
  },
  "quality_report": {
    "checks_passed": 0,
    "checks_failed": 0,
    "warnings": [],
    "issues": []
  },
  "rendering_time_ms": 0
}
```

## Decision Logic

Template selection:
```
ON render_request(request):
  IF request.template_id:
    template = TEMPLATE_LIBRARY[request.template_id]
  ELSE:
    template = auto_select_template(request.output_format, request.content)

FUNCTION auto_select_template(format, content):
  section_count = len(content.sections)
  has_visualizations = any(s.visualizations for s in content.sections)
  classification = content.metadata.classification

  templates = TEMPLATE_LIBRARY.filter(format=format)

  # Score templates by content fit
  scored = []
  FOR each t IN templates:
    score = 0
    IF t.supports_viz AND has_visualizations: score += 2
    IF t.section_capacity >= section_count: score += 1
    IF t.classification_level >= classification: score += 3  # security compliance
    IF t.branding_customizable: score += 1
    scored.append((t, score))

  RETURN max(scored, key=lambda x: x[1])[0]
```

Content assembly:
```
  # Resolve visualizations
  FOR each section IN request.content.sections:
    resolved_viz = []
    FOR each viz_id IN section.visualizations:
      viz = retrieve_visualization(viz_id)
      IF viz:
        resolved_viz.append(viz)
      ELSE:
        log_warning(f"Visualization {viz_id} not found — skipping")
    section.resolved_visualizations = resolved_viz

  # Apply markdown rendering
  FOR each section IN request.content.sections:
    section.rendered_body = markdown_to_format(section.body, request.output_format)

  # Sort sections by priority
  sections = sorted(request.content.sections, key=lambda s: priority_order(s.priority))
```

Format-specific rendering:
```
  SWITCH request.output_format:
    "pdf":
      doc = template.create_pdf_document()
      doc.set_metadata(request.content.metadata)
      IF request.branding.logo_url:
        doc.set_header(logo=request.branding.logo_url)
      IF request.options.confidentiality_banner:
        doc.add_banner(request.content.metadata.classification)
      IF request.options.watermark:
        doc.set_watermark(request.options.watermark)

      IF request.content.executive_summary:
        doc.add_page("Executive Summary", request.content.executive_summary)

      IF request.options.table_of_contents:
        doc.add_toc()

      FOR each section IN sections:
        page = doc.add_page(section.heading, section.rendered_body)
        FOR each viz IN section.resolved_visualizations:
          page.embed_image(viz.output.content, viz.metadata)
        FOR each table IN section.data_tables:
          page.add_table(table)

      IF request.options.page_numbers:
        doc.add_page_numbers()

      content = doc.render_to_bytes()
      mime_type = "application/pdf"

    "html":
      html = template.create_html_document()
      html.set_styles(request.branding)
      html.set_metadata(request.content.metadata)

      IF request.content.executive_summary:
        html.add_section("Executive Summary", request.content.executive_summary)

      FOR each section IN sections:
        el = html.add_section(section.heading, section.rendered_body)
        FOR each viz IN section.resolved_visualizations:
          IF request.options.interactive AND viz.output.format == "html_interactive":
            el.embed_interactive(viz.output.content)
          ELSE:
            el.embed_image(viz.output.content)

      content = html.render_to_string()
      mime_type = "text/html"

    "card":
      card = template.create_card()
      card.set_title(request.content.title)
      card.set_subtitle(request.content.subtitle)
      card.set_summary(request.content.executive_summary OR summarize(sections[0].body, max=200))
      IF sections[0].resolved_visualizations:
        card.set_hero_image(sections[0].resolved_visualizations[0])
      card.set_classification(request.content.metadata.classification)
      content = card.render(request.branding)
      mime_type = "text/html"

    "email":
      email = template.create_email()
      email.set_subject(request.content.title)
      email.set_preheader(request.content.executive_summary[:100] IF request.content.executive_summary ELSE "")
      email.set_body(sections, max_sections=3)  # email: top 3 sections only
      email.set_branding(request.branding)
      content = email.render_responsive()
      mime_type = "text/html"

    "slides":
      deck = template.create_slide_deck()
      deck.add_title_slide(request.content.title, request.content.subtitle)
      IF request.content.executive_summary:
        deck.add_text_slide("Executive Summary", request.content.executive_summary)
      FOR each section IN sections:
        slide = deck.add_content_slide(section.heading, section.rendered_body)
        IF section.resolved_visualizations:
          slide.set_visual(section.resolved_visualizations[0])
      content = deck.render_to_bytes()
      mime_type = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
```

Quality checks:
```
  quality = run_quality_checks(content, request.output_format)
  # Checks:
  # - No text overflow/truncation
  # - All images rendered at sufficient resolution (>= 150 DPI for PDF)
  # - No broken internal links
  # - Classification banner present if required
  # - Branding applied correctly (logo, colors)
  # - File size within limits
  # - Accessibility: alt text on images, semantic heading structure

  IF quality.checks_failed > 0:
    log_warning(f"Quality issues: {quality.issues}")
    # Attempt auto-fix for common issues
    content = auto_fix_quality_issues(content, quality.issues)
    quality = run_quality_checks(content, request.output_format)  # re-check
```

## Invocation Rules
- Invoked by OfferEngineAgent for commercial deliverables
- Invoked by any agent needing formatted output
- Template auto-selection if no template_id specified
- Quality checks always run — output includes quality report
- Maximum render time: 60 seconds per asset
- Multi-format rendering: call once per format (no batch multi-format)

## Collaboration
Works with:
- VisualizationAgent (provides visualizations to embed)
- StorytellingAgent (provides narrative content for sections)
- OfferEngineAgent (renders commercial deliverables)
- ContentGeneratorAgent (provides supplementary content)

## Constraints
- Confidential documents always include classification banner — cannot be disabled
- Branding logos fetched from approved asset store only — no arbitrary URLs
- PDF rendering uses deterministic layout — same input always produces same output
- Email HTML must be responsive and compatible with major email clients
- Maximum single asset size: 50MB (PDF), 10MB (HTML), 5MB (email)
- Templates are versioned — template changes do not affect in-progress renders
- No executable content in any output format — no JavaScript in PDF, no scripts in email
