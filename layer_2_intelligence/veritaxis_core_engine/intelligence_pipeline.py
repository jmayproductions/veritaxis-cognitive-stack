"""
Intelligence Pipeline Orchestrator
===================================

Wires all pipeline stages into the continuous intelligence loop:

  OSINT sensors → Document ingest → Narrative discovery →
  Entity extraction → Knowledge graph → Credibility scoring →
  Geopolitical analysis → LLM reasoning → Analyst dashboard

This module is the "brain stem" connecting sensors to reasoning.
"""

import logging
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from dataclasses import asdict

logger = logging.getLogger("veritaxis.pipeline")

# Sensor grid
from core.osint_sensor_grid.rss_collector import RSSCollector, SensorItem
from core.osint_sensor_grid.twitter_collector import TwitterCollector
from core.osint_sensor_grid.telegram_collector import TelegramCollector
from core.osint_sensor_grid.reddit_collector import RedditCollector
from core.osint_sensor_grid.youtube_transcript_collector import YouTubeTranscriptCollector
from core.osint_sensor_grid.feed_scheduler import FeedScheduler
from core.osint_sensor_grid.ingest_router import IngestRouter
from core.osint_sensor_grid.stream_monitor import StreamMonitor

# Narrative discovery
from core.narrative_discovery.document_embedder import DocumentEmbedder
from core.narrative_discovery.topic_clusterer import TopicClusterer
from core.narrative_discovery.narrative_classifier import NarrativeClassifier
from core.narrative_discovery.narrative_tracker import NarrativeTracker
from core.narrative_discovery.narrative_alerts import NarrativeAlerts

# Graph intelligence
from core.graph_intelligence.entity_extractor import EntityExtractor
from core.graph_intelligence.entity_resolver import EntityResolver
from core.graph_intelligence.relation_extractor import RelationExtractor
from core.graph_intelligence.graph_writer import GraphWriter
from core.graph_intelligence.graph_queries import GraphQueries

# Credibility
from core.credibility_engine.credibility_engine import CredibilityEngine

# Event intelligence
from core.event_intelligence.event_extractor import EventExtractor
from core.event_intelligence.temporal_parser import TemporalParser
from core.event_intelligence.event_deduplicator import EventDeduplicator
from core.event_intelligence.event_graph_writer import EventGraphWriter

# Geopolitics
from core.geopolitics_engine.geopolitical_impact_scorer import GeopoliticalImpactScorer

# Deep analysis orchestrator (graceful import)
try:
    from core.god_tier_orchestrator import GodTierOrchestrator
    GOD_TIER_AVAILABLE = True
except Exception as _gt_exc:
    GOD_TIER_AVAILABLE = False
    logger.warning("[Pipeline] GodTierOrchestrator unavailable: %s", _gt_exc)

# Analysis persistence (graceful import)
try:
    from backend.storage.analysis_store import AnalysisStore
    ANALYSIS_STORE_AVAILABLE = True
except Exception as _as_exc:
    ANALYSIS_STORE_AVAILABLE = False
    logger.warning("[Pipeline] AnalysisStore unavailable: %s", _as_exc)

# Webhook alert dispatcher (graceful import)
try:
    from core.delivery.webhook_dispatcher import WebhookDispatcher
    WEBHOOK_DISPATCHER_AVAILABLE = True
except Exception as _wd_exc:
    WEBHOOK_DISPATCHER_AVAILABLE = False
    logger.warning("[Pipeline] WebhookDispatcher unavailable: %s", _wd_exc)

# Content generation (graceful import)
try:
    from core.content_generation.content_generator import ContentGenerator
    CONTENT_GEN_AVAILABLE = True
except Exception as _cg_exc:
    CONTENT_GEN_AVAILABLE = False
    logger.warning("[Pipeline] ContentGenerator unavailable: %s", _cg_exc)

# Review queue auto-enqueue (graceful import)
try:
    from backend.services.review_enqueue import enqueue_for_review as _enqueue_for_review
    REVIEW_ENQUEUE_AVAILABLE = True
except Exception as _re_exc:
    REVIEW_ENQUEUE_AVAILABLE = False
    logger.warning("[Pipeline] review_enqueue unavailable: %s", _re_exc)

# Source history persistence (graceful import — records publication events per source)
try:
    import backend.storage.source_history_db as _source_history_db
    SOURCE_HISTORY_DB_AVAILABLE = True
except Exception as _sh_exc:
    SOURCE_HISTORY_DB_AVAILABLE = False
    logger.warning("[Pipeline] source_history_db unavailable: %s", _sh_exc)

# Anomaly alert service (graceful import — black-swan / burst / coordination detection)
try:
    from backend.services.anomaly_alerts import evaluate_result as _evaluate_anomaly
    ANOMALY_ALERTS_AVAILABLE = True
except Exception as _aa_exc:
    ANOMALY_ALERTS_AVAILABLE = False
    logger.warning("[Pipeline] anomaly_alerts unavailable: %s", _aa_exc)


class IntelligencePipeline:
    """
    Orchestrates the full Veritaxis intelligence pipeline.
    Can run continuously (via scheduler) or process ad-hoc batches.
    """

    def __init__(
        self,
        neo4j_uri: Optional[str] = None,
        neo4j_user: Optional[str] = None,
        neo4j_password: Optional[str] = None,
        chroma_path: str = "database/osint_vectors",
    ):
        # -- Sensor layer --
        self.rss = RSSCollector()
        self.twitter = TwitterCollector()
        self.telegram = TelegramCollector()
        self.reddit = RedditCollector()
        self.youtube = YouTubeTranscriptCollector()
        self.scheduler = FeedScheduler()
        self.ingest_router = IngestRouter(chroma_path=chroma_path)
        self.monitor = StreamMonitor()

        # -- Discovery layer --
        self.embedder = DocumentEmbedder()
        self.clusterer = TopicClusterer()
        self.classifier = NarrativeClassifier()
        self.tracker = NarrativeTracker()
        self.alerts = NarrativeAlerts()

        # -- Graph layer --
        self.entity_extractor = EntityExtractor()
        self.entity_resolver = EntityResolver()
        self.relation_extractor = RelationExtractor()
        self.graph_writer = GraphWriter(neo4j_uri, neo4j_user, neo4j_password)
        self.graph_queries = GraphQueries(self.graph_writer)

        # -- Credibility --
        self.credibility = CredibilityEngine()

        # -- Events --
        self.event_extractor = EventExtractor()
        self.temporal_parser = TemporalParser()
        self.event_dedup = EventDeduplicator()
        self.event_graph = EventGraphWriter(self.graph_writer)

        # -- Geopolitics --
        self.geopolitics = GeopoliticalImpactScorer()

        # -- Deep analysis (God-Tier) --
        if GOD_TIER_AVAILABLE:
            try:
                self.god_tier = GodTierOrchestrator()
                logger.info("[Pipeline] GodTierOrchestrator ready")
            except Exception as exc:
                self.god_tier = None
                logger.warning("[Pipeline] GodTierOrchestrator init failed: %s", exc)
        else:
            self.god_tier = None

        # -- Analysis persistence --
        if ANALYSIS_STORE_AVAILABLE:
            try:
                self.analysis_store = AnalysisStore()
                logger.info("[Pipeline] AnalysisStore ready")
            except Exception as exc:
                self.analysis_store = None
                logger.warning("[Pipeline] AnalysisStore init failed: %s", exc)
        else:
            self.analysis_store = None

        # -- Webhook alert dispatcher --
        if WEBHOOK_DISPATCHER_AVAILABLE:
            try:
                self.webhook_dispatcher = WebhookDispatcher()
                logger.info("[Pipeline] WebhookDispatcher ready")
            except Exception as exc:
                self.webhook_dispatcher = None
                logger.warning("[Pipeline] WebhookDispatcher init failed: %s", exc)
        else:
            self.webhook_dispatcher = None

        # -- Content generator (for auto-enqueue into review queue) --
        if CONTENT_GEN_AVAILABLE:
            try:
                self.content_generator = ContentGenerator()
                logger.info("[Pipeline] ContentGenerator ready")
            except Exception as exc:
                self.content_generator = None
                logger.warning("[Pipeline] ContentGenerator init failed: %s", exc)
        else:
            self.content_generator = None

        # -- Auto-enqueue configuration (env-var overridable) --
        import os
        self._auto_enqueue_bands: set = set(
            os.environ.get("PIPELINE_AUTO_ENQUEUE_BANDS", "High,Critical").split(",")
        )
        self._auto_enqueue_output_types: list = os.environ.get(
            "PIPELINE_AUTO_ENQUEUE_OUTPUT_TYPES", "tweet_thread"
        ).split(",")
        self._items_auto_enqueued: int = 0

        # Wire scheduler
        self._register_collectors()
        self.scheduler.on_items(self._on_sensor_items)

        logger.info("IntelligencePipeline fully initialised")

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    async def start(self) -> None:
        """Start the continuous intelligence loop."""
        await self.scheduler.start()
        logger.info("Intelligence pipeline RUNNING")

    async def stop(self) -> None:
        await self.scheduler.stop()
        self.graph_writer.close()
        logger.info("Intelligence pipeline STOPPED")

    # ------------------------------------------------------------------
    # Batch processing (ad-hoc)
    # ------------------------------------------------------------------

    async def process_documents(self, documents: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process a batch of documents through the full pipeline.
        Each doc: {"content": str, "source_name": str, ...}
        Returns aggregated results.
        """
        texts = [d.get("content", "") for d in documents]
        sources = [d.get("source_name", "") for d in documents]

        # 1. Embed
        embedded = self.embedder.embed_documents(documents)
        import numpy as np
        embeddings = np.array([e.embedding for e in embedded]) if embedded else None

        # 2. Cluster
        clusters = self.clusterer.fit(texts, embeddings) if embeddings is not None else []

        # 3. Classify narratives
        classifications = []
        for cluster in clusters:
            cls = self.classifier.classify_cluster(
                representative_texts=cluster.representative_docs,
                keywords=cluster.keywords,
                topic_id=cluster.topic_id,
            )
            classifications.append(cls)
            self.tracker.update(cls, source_names=sources)

        # 4. Entity extraction + graph
        all_entities_raw = []
        for text, doc in zip(texts, documents):
            ents = self.entity_extractor.extract(text, doc.get("item_id", ""))
            all_entities_raw.extend(ents)
        resolved = self.entity_resolver.resolve(all_entities_raw)
        self.graph_writer.write_entities(resolved)

        relations = self.relation_extractor.extract_batch(texts, resolved)
        self.graph_writer.write_relations(relations)

        # 5. Event extraction
        raw_events = self.event_extractor.extract_batch(texts, source_names=sources)
        for ev in raw_events:
            if ev.date_text:
                ev.parsed_date = self.temporal_parser.parse(ev.date_text)
        canonical_events = self.event_dedup.deduplicate(raw_events)
        self.event_graph.write_events(canonical_events)

        # 6. Credibility
        unique_sources = list(set(sources))
        cred_scores = self.credibility.score_batch(unique_sources)

        # 7. Geopolitics
        geo_assessments = []
        for cls in classifications:
            assessment = self.geopolitics.assess_narrative(
                cls.label, [cls.evidence_snippets[0]] if cls.evidence_snippets else [],
                actors=cls.actors,
            )
            geo_assessments.append(assessment)

        # 8. Alerts
        new_alerts = self.alerts.evaluate(self.tracker.get_active())

        return {
            "narratives": [
                {"label": t.label, "frame": t.primary_frame, "confidence": t.confidence, "velocity": t.velocity_per_hour}
                for t in self.tracker.get_active()
            ],
            "entities": [{"id": e.canonical_id, "name": e.canonical_name, "type": e.entity_type.value} for e in resolved[:50]],
            "events": [
                {"id": e.canonical_id, "type": e.event_type, "description": e.description[:200], "location": e.location, "sources": e.source_count}
                for e in canonical_events[:50]
            ],
            "credibility_scores": [{
                "source": s.source_name, "score": s.overall_score, "state_affiliated": s.state_affiliated
            } for s in cred_scores],
            "geopolitical_signals": [
                {"subject": a.subject, "impact": a.impact_score, "regions": a.affected_regions, "coordination": a.coordination_probability}
                for a in geo_assessments
            ],
            "alerts": [{"type": a.alert_type.value, "severity": a.severity.value, "message": a.message} for a in new_alerts],
        }

    # ------------------------------------------------------------------
    # Sensor callback
    # ------------------------------------------------------------------

    async def _on_sensor_items(self, items: List[SensorItem]) -> None:
        """Called by FeedScheduler when new items arrive."""
        self.monitor.record_items(items)

        # Route through ingest (provenance + vector store)
        await self.ingest_router.route_items(items)

        # Convert to documents and run discovery pipeline
        documents = [
            {"content": f"{item.title} {item.content}", "source_name": item.source_name, "item_id": item.item_id}
            for item in items
            if item.content.strip()
        ]

        if documents:
            await self.process_documents(documents)

        # Run deep analysis on each item and persist results
        if self.god_tier is not None:
            await self._run_god_tier_batch(items)

    async def _run_god_tier_batch(self, items: List[SensorItem]) -> None:
        """Pass each SensorItem through GodTierOrchestrator and persist the result."""
        import asyncio
        loop = asyncio.get_event_loop()

        for item in items:
            text = f"{item.title}\n\n{item.content}".strip()
            if not text:
                continue
            try:
                # run_pipeline is synchronous (CPU-bound NLP); offload to thread pool
                context = {
                    "source_name": item.source_name,
                    "source_type": item.source_type,
                    "url": item.url,
                    "category": item.category,
                    "language": item.language,
                }
                result = await loop.run_in_executor(
                    None,
                    lambda t=text, c=context: self.god_tier.run_pipeline(t, c),
                )
                logger.info(
                    "[Pipeline] GodTier analysis complete for item_id=%s status=%s",
                    item.item_id,
                    result.get("status"),
                )

                # Record source publication event for credibility tracking
                if SOURCE_HISTORY_DB_AVAILABLE:
                    try:
                        _source_history_db.insert_record(
                            source_name=item.source_name,
                            event_type="publication",
                            record_id=item.item_id,
                            url=item.url or "",
                            details={
                                "title": item.title or "",
                                "integrity_band": result.get("aggregate_assessment", {}).get("integrity_band"),
                                "confidence": result.get("aggregate_assessment", {}).get("confidence"),
                            },
                        )
                    except Exception as _sh_e:
                        logger.warning("[Pipeline] source_history_db record failed: %s", _sh_e)

                # Evaluate for anomaly alerts (burst, coordination, risk-band)
                if ANOMALY_ALERTS_AVAILABLE:
                    try:
                        alerts_fired = _evaluate_anomaly(
                            item_id=item.item_id,
                            source_name=item.source_name,
                            title=item.title or "",
                            url=item.url or "",
                            analysis=result,
                        )
                        if alerts_fired:
                            logger.info(
                                "[Pipeline] %d anomaly alert(s) fired for item_id=%s",
                                len(alerts_fired), item.item_id,
                            )
                    except Exception as _aa_e:
                        logger.warning("[Pipeline] anomaly_alerts evaluation failed: %s", _aa_e)

                # Persist
                result_id: Optional[str] = None
                if self.analysis_store is not None:
                    result_id = self.analysis_store.save_result(
                        item_id=item.item_id,
                        source_name=item.source_name,
                        source_type=item.source_type,
                        title=item.title or "",
                        url=item.url or "",
                        collected_at=item.collected_at.isoformat(),
                        analysis=result,
                    )

                # Fire webhook alerts if thresholds crossed
                if self.webhook_dispatcher is not None:
                    item_meta = {
                        "item_id": item.item_id,
                        "title": item.title or "",
                        "url": item.url or "",
                        "source_name": item.source_name,
                    }
                    await self.webhook_dispatcher.dispatch_if_triggered(result, item_meta)

                # Auto-enqueue high-signal items into the review queue
                if REVIEW_ENQUEUE_AVAILABLE and self.content_generator is not None:
                    band = result.get("aggregate_assessment", {}).get("integrity_band") or \
                           result.get("aggregate_assessment", {}).get("band", "")
                    if band in self._auto_enqueue_bands:
                        for output_type in self._auto_enqueue_output_types:
                            try:
                                ot = output_type.strip()
                                if ot == "tweet_thread":
                                    generated = await loop.run_in_executor(
                                        None,
                                        lambda t=ot: self.content_generator.generate_tweet_thread(result, item.title or ""),
                                    )
                                elif ot == "blog_post":
                                    generated = await loop.run_in_executor(
                                        None,
                                        lambda t=ot: self.content_generator.generate_blog_post(result, item.title or ""),
                                    )
                                elif ot == "executive_brief":
                                    generated = await loop.run_in_executor(
                                        None,
                                        lambda t=ot: self.content_generator.generate_executive_brief(result, item.title or ""),
                                    )
                                else:
                                    continue

                                _enqueue_for_review(
                                    result_id=result_id or "",
                                    content_type=ot,
                                    content=generated if isinstance(generated, str) else __import__("json").dumps(generated),
                                    title=item.title or "",
                                    source_url=item.url or "",
                                    analysis_summary={
                                        "integrity_band": band,
                                        "confidence": result.get("aggregate_assessment", {}).get("confidence"),
                                        "issues": result.get("aggregate_assessment", {}).get("total_issues_found"),
                                        "source": "pipeline_auto",
                                    },
                                )
                                self._items_auto_enqueued += 1
                                logger.info(
                                    "[Pipeline] Auto-enqueued %s for item_id=%s band=%s",
                                    ot, item.item_id, band,
                                )
                            except Exception as enq_exc:
                                logger.warning(
                                    "[Pipeline] Auto-enqueue failed (%s) for item_id=%s: %s",
                                    output_type, item.item_id, enq_exc,
                                )
            except Exception as exc:
                logger.error(
                    "[Pipeline] GodTier analysis failed for item_id=%s: %s",
                    item.item_id,
                    exc,
                )

    # ------------------------------------------------------------------
    # Status
    # ------------------------------------------------------------------

    def get_pipeline_status(self) -> Dict[str, Any]:
        return {
            "scheduler": self.scheduler.get_stats(),
            "monitor": self.monitor.get_dashboard(),
            "ingest": self.ingest_router.get_stats(),
            "narratives_active": len(self.tracker.get_active()),
            "graph": self.graph_writer.get_stats(),
            "events_canonical": len(self.event_dedup.get_events()),
            "alerts_pending": len(self.alerts.get_alerts(unacknowledged_only=True)),
            "god_tier_available": self.god_tier is not None,
            "analysis_results_stored": self.analysis_store.count() if self.analysis_store else 0,
            "webhook_endpoints": len(self.webhook_dispatcher.list_endpoints(active_only=True)) if self.webhook_dispatcher else 0,
            "content_generator_available": self.content_generator is not None,
            "items_auto_enqueued": self._items_auto_enqueued,
            "auto_enqueue_bands": sorted(self._auto_enqueue_bands),
        }

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _register_collectors(self) -> None:
        self.scheduler.register_collector("rss", self.rss)
        self.scheduler.register_collector("twitter", self.twitter)
        self.scheduler.register_collector("telegram", self.telegram)
        self.scheduler.register_collector("reddit", self.reddit)
        self.scheduler.register_collector("youtube", self.youtube)
        for name in ["rss", "twitter", "telegram", "reddit", "youtube"]:
            self.monitor.register_collector(name)
