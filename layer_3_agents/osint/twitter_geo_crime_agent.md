---
id: twitter_geo_crime_agent
name: TwitterGeoCrimeAgent
version: 1.0.0
type: agent
layer: osint
category: ingestion
status: active
capability_tags:
  - twitter_osint
  - geo_tagged_intelligence
  - crime_signal_detection
  - social_media_monitoring
  - location_intelligence
  - event_detection
  - osint_collection
dependencies:
  - osint_collectors
  - temporal_parser
collaborators:
  - osint_investigator_agent
  - social_network_agent
  - conflict_signal_agent
  - web_intelligence_agent
invocation:
  trigger: event_driven
  layer_position: evidence_collection
  parallel: true
  priority: high
---

# TwitterGeoCrimeAgent

## Role
Collect and analyze geo-tagged social media intelligence for crime, conflict, and event
detection. Correlates location data with incident reports, protest activity, and
emerging threat signals. Feeds AI stack (SNA) and AJ stack (DWI).

## Collection Targets
- Geo-tagged posts near incident zones
- Hashtag cluster emergence
- Account network activation patterns
- Media upload surges (images, video)
- Official vs unofficial narrative divergence
- Crisis keyword density mapping

## Model
claude-sonnet-4-6

## Tools
- twitter_geo_crime (Veritaxis core)
- osint_aggregator
- entity_extractor
- temporal_parser
- graph_writer

## Output
GeoIntelResult: location_cluster, incident_signals[], account_network_map,
narrative_divergence_score, threat_tier, correlated_events[].
