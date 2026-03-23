---
id: timeline_agent
name: TimelineAgent
version: 1.0.0
type: agent
layer: memory
category: memory
status: active
capability_tags:
  - timeline_persistence
  - chronozoom
  - timelinejs
  - event_sequencing
  - case_timeline
  - historical_timeline
  - temporal_visualization
dependencies:
  - temporal_parser
  - event_extractor
collaborators:
  - episodic_memory_agent
  - temporal_orchestrator_agent
  - event_graph_writer
invocation:
  trigger: event_driven
  layer_position: post_evidence
  parallel: true
  priority: medium
---

# TimelineAgent

## Role
Database-backed persistence and retrieval for timeline visualizations across all formats
(ChronoZoom, TimelineJS, Angular Timeline). Stores case timelines, historical event
sequences, and project timelines with full media and hierarchical timespan support.

## Timeline Types
- Case timelines (forensic, legal)
- Historical period timelines
- Project/operation timelines
- Event sequence graphs
- Conflict escalation ladders

## Model
claude-haiku-4-5-20251001

## Tools
- sqlite timeline schema
- chronozoom_formatter
- timelinejs_exporter
- temporal_parser
- event_extractor

## Output
TimelineRecord: timeline_id, events[], timespans[], media_items[], format,
export_ready_json, visualization_url.
