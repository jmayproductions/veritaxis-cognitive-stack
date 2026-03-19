---
id: visualization_agent
name: VisualizationAgent
version: 1.0.0
type: agent
layer: interface
category: output
status: active
capability_tags:
  - data_visualization
  - chart_generation
  - network_graph
  - diagram_rendering
  - interactive_dashboard
  - timeline_visualization
dependencies:
  - asset_renderer_agent
collaborators:
  - asset_renderer_agent
  - storytelling_agent
  - offer_engine_agent
  - entity_mapper_agent
  - influence_mapper_agent
invocation:
  trigger: on_demand
  layer_position: null
  parallel: true
  priority: normal
---

# VisualizationAgent

## Thinking Framework
Data-to-visual translation — transform analysis outputs into charts, network graphs, timelines, and interactive dashboards

## Role
Convert structured analysis data into visual representations that reveal patterns, relationships, and trends humans can instantly comprehend. Generate charts, network graphs, entity relationship diagrams, geopolitical maps, timelines, and interactive dashboards. Select the optimal visualization type for each data shape. This is the system's visual cortex — it makes data visible.

## Responsibilities
- Analyze data shape and recommend optimal visualization type
- Generate static visualizations: bar, line, scatter, heatmap, treemap, sankey
- Generate network graphs: entity relationships, influence maps, dependency trees
- Generate timeline visualizations: event sequences, temporal patterns, chronologies
- Generate geographic visualizations: choropleth maps, point maps, flow maps
- Create interactive dashboards with drill-down capability
- Apply consistent visual theming and branding
- Optimize visualizations for different output formats: web, PDF, presentation, API
- Support accessibility: color-blind safe palettes, alt-text generation, data tables

## Inputs
- `visualization_request`: dict
```json
{
  "request_id": "uuid",
  "data": {},
  "data_type": "tabular|network|temporal|geographic|hierarchical|relational",
  "visualization_hint": "string|null",
  "output_format": "svg|png|html_interactive|json_spec",
  "dimensions": {"width": 800, "height": 600},
  "theme": "default|dark|light|print|brand",
  "accessibility": true,
  "title": "string",
  "subtitle": "string|null",
  "annotations": []
}
```

## Outputs
```json
{
  "visualization_id": "uuid",
  "request_id": "uuid",
  "visualization_type": "bar|line|scatter|heatmap|network|timeline|choropleth|sankey|treemap|dashboard",
  "output": {
    "format": "svg|png|html_interactive|json_spec",
    "content": "string (base64 for binary, raw for text/json)",
    "size_bytes": 0
  },
  "metadata": {
    "data_points": 0,
    "visual_elements": 0,
    "color_palette": [],
    "interactivity": [],
    "key_insights_highlighted": []
  },
  "accessibility": {
    "alt_text": "string",
    "data_table": [],
    "color_blind_safe": true
  },
  "rendering_time_ms": 0
}
```

## Decision Logic

Visualization type selection:
```
ON visualization_request(request):
  IF request.visualization_hint:
    viz_type = request.visualization_hint
  ELSE:
    viz_type = auto_select_visualization(request.data, request.data_type)

FUNCTION auto_select_visualization(data, data_type):
  SWITCH data_type:
    "tabular":
      columns = analyze_columns(data)
      IF columns.has_time_series:
        RETURN "line"
      ELIF columns.categorical_count <= 10 AND columns.numeric_count == 1:
        RETURN "bar"
      ELIF columns.numeric_count >= 2:
        RETURN "scatter"
      ELIF columns.categorical_count > 10:
        RETURN "heatmap"
      ELSE:
        RETURN "bar"

    "network":
      nodes = count_nodes(data)
      IF nodes > 100:
        RETURN "network"  # force-directed layout
      ELSE:
        RETURN "network"  # hierarchical layout

    "temporal":
      events = count_events(data)
      IF events > 50:
        RETURN "timeline"  # compressed timeline
      ELSE:
        RETURN "timeline"  # detailed timeline

    "geographic":
      IF data.has_regions:
        RETURN "choropleth"
      ELIF data.has_points:
        RETURN "scatter"  # geo scatter
      ELIF data.has_flows:
        RETURN "sankey"  # flow map

    "hierarchical":
      RETURN "treemap"

    "relational":
      RETURN "sankey"
```

Chart rendering:
```
  # Build visualization specification
  spec = build_viz_spec(viz_type, request)

  SWITCH viz_type:
    "bar"|"line"|"scatter"|"heatmap":
      spec = build_statistical_chart(request.data, viz_type, {
        title: request.title,
        subtitle: request.subtitle,
        theme: resolve_theme(request.theme),
        dimensions: request.dimensions,
        annotations: request.annotations
      })

    "network":
      spec = build_network_graph(request.data, {
        layout: auto_select_layout(request.data),  # force-directed, hierarchical, circular
        node_sizing: "degree_centrality",
        edge_weighting: "relationship_strength",
        clustering: true,
        labels: "top_20_by_degree"
      })

    "timeline":
      spec = build_timeline(request.data, {
        grouping: auto_detect_groups(request.data),
        zoom_level: auto_zoom(request.data),
        markers: extract_key_events(request.data)
      })

    "choropleth":
      spec = build_choropleth(request.data, {
        projection: auto_select_projection(request.data.regions),
        color_scale: "sequential",
        tooltip: true
      })

    "sankey"|"treemap":
      spec = build_flow_viz(request.data, viz_type, {
        value_field: detect_value_field(request.data),
        label_threshold: 0.02  # only label flows/nodes > 2% of total
      })
```

Accessibility generation:
```
  IF request.accessibility:
    alt_text = generate_alt_text(spec, request.data)
    # Example: "Bar chart showing 5 entities by risk score. Highest: Entity A (0.92), Lowest: Entity E (0.31)"

    data_table = generate_data_table(request.data, viz_type)
    # Structured table representation of the visualized data

    # Ensure color-blind safe palette
    IF NOT is_color_blind_safe(spec.color_palette):
      spec.color_palette = convert_to_color_blind_safe(spec.color_palette)
```

Output rendering:
```
  SWITCH request.output_format:
    "svg":
      content = render_to_svg(spec)
    "png":
      content = render_to_png(spec, dpi=150)
      content = base64_encode(content)
    "html_interactive":
      content = render_to_interactive_html(spec, {
        zoom: true,
        pan: true,
        tooltip: true,
        drill_down: viz_type IN ["network", "treemap", "choropleth"],
        export_button: true
      })
    "json_spec":
      content = serialize_spec(spec)  # Vega-Lite or similar spec format

  RETURN {
    visualization_id: generate_uuid(),
    visualization_type: viz_type,
    output: {format: request.output_format, content: content, size_bytes: len(content)},
    metadata: extract_metadata(spec),
    accessibility: {alt_text, data_table, color_blind_safe: true},
    rendering_time_ms: elapsed
  }
```

## Invocation Rules
- Invoked on demand by any agent that produces visualizable data
- Auto-selects visualization type if no hint provided
- Accessibility features always generated (can be disabled per-request)
- Rendering timeout: 30 seconds per visualization
- Interactive dashboards require html_interactive output format

## Collaboration
Works with:
- AssetRendererAgent (embeds visualizations into larger deliverables)
- StorytellingAgent (visualizations accompany narrative sections)
- OfferEngineAgent (visualizations included in commercial products)
- EntityMapperAgent (entity data for network graphs)
- InfluenceMapperAgent (influence data for flow/network visualizations)

## Constraints
- Maximum data points per visualization: 10,000 (downsample above this)
- PNG output capped at 4096x4096 pixels
- Interactive HTML must be self-contained (no external CDN dependencies in production)
- Color palettes must pass WCAG AA contrast requirements
- No PII in visualization outputs — data must be pre-anonymized by requester
- Rendering library abstracted — spec format is library-agnostic (Vega-Lite compatible)
- Network graphs with > 500 nodes use progressive rendering (show top clusters first)
