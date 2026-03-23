"""
Event Extractor
===============

Extracts structured event records from text using
spaCy + pattern rules + optional LLM refinement.
"""

import logging
import re
import uuid
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timezone

logger = logging.getLogger("veritaxis.events.extractor")

try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False


@dataclass
class RawEvent:
    """A raw event extracted from text before deduplication."""
    event_id: str
    event_type: str       # "military_action" | "political" | "diplomatic" | "economic" | "humanitarian" | "other"
    description: str
    actors: List[str]
    location: str
    date_text: str        # raw date string from text
    parsed_date: Optional[datetime] = None
    source_doc_id: str = ""
    source_name: str = ""
    confidence: float = 0.5
    metadata: Dict[str, Any] = field(default_factory=dict)


# Event trigger patterns
_EVENT_PATTERNS: List[tuple] = [
    (r"(?:missile|rocket|bomb|shell|artillery)\s+(?:strike|attack|hit|barrage)", "military_action"),
    (r"(?:troops|forces|soldiers|military)\s+(?:deploy|advance|retreat|withdraw|mobiliz)", "military_action"),
    (r"(?:ceasefire|truce|armistice|peace\s+(?:deal|agreement|talk))", "diplomatic"),
    (r"(?:summit|meeting|negotiation|bilateral\s+talk)", "diplomatic"),
    (r"(?:sanction|embargo|tariff|trade\s+(?:war|ban|restriction))", "economic"),
    (r"(?:election|referendum|vote|inaugurat|coup|protest|demonstrat)", "political"),
    (r"(?:humanitarian|refugee|evacuati|aid\s+convoy|civilian\s+casualt)", "humanitarian"),
    (r"(?:explosion|blast|fire|disaster|earthquake|flood)", "other"),
]

# Compiled patterns
_COMPILED = [(re.compile(p, re.IGNORECASE), etype) for p, etype in _EVENT_PATTERNS]


class EventExtractor:
    """
    Extracts events from text using pattern matching + NER.
    """

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        self._nlp: Optional[Any] = None
        if SPACY_AVAILABLE:
            try:
                self._nlp = spacy.load(spacy_model)
            except Exception:
                pass
        logger.info("EventExtractor initialised")

    def extract(self, text: str, doc_id: str = "", source_name: str = "") -> List[RawEvent]:
        """Extract events from a single document."""
        events: List[RawEvent] = []
        sentences = self._split_sentences(text)

        for sent in sentences:
            for pattern, etype in _COMPILED:
                match = pattern.search(sent)
                if match:
                    actors = self._extract_actors(sent)
                    location = self._extract_location(sent)
                    date_text = self._extract_date_text(sent)

                    events.append(RawEvent(
                        event_id=str(uuid.uuid4())[:12],
                        event_type=etype,
                        description=sent.strip()[:500],
                        actors=actors,
                        location=location,
                        date_text=date_text,
                        source_doc_id=doc_id,
                        source_name=source_name,
                        confidence=0.65,
                    ))
                    break  # one event per sentence

        logger.info(f"Extracted {len(events)} events from {doc_id or 'text'}")
        return events

    def extract_batch(
        self, texts: List[str], doc_ids: Optional[List[str]] = None, source_names: Optional[List[str]] = None
    ) -> List[RawEvent]:
        ids = doc_ids or [f"doc-{i}" for i in range(len(texts))]
        names = source_names or ["" for _ in texts]
        all_events: List[RawEvent] = []
        for text, did, sn in zip(texts, ids, names):
            all_events.extend(self.extract(text, did, sn))
        return all_events

    # ------------------------------------------------------------------
    # NER helpers
    # ------------------------------------------------------------------

    def _extract_actors(self, text: str) -> List[str]:
        if self._nlp:
            doc = self._nlp(text[:5000])
            return list({ent.text for ent in doc.ents if ent.label_ in ("PERSON", "ORG", "GPE", "NORP")})
        return []

    def _extract_location(self, text: str) -> str:
        if self._nlp:
            doc = self._nlp(text[:5000])
            locs = [ent.text for ent in doc.ents if ent.label_ in ("GPE", "LOC", "FAC")]
            return locs[0] if locs else ""
        return ""

    def _extract_date_text(self, text: str) -> str:
        if self._nlp:
            doc = self._nlp(text[:5000])
            dates = [ent.text for ent in doc.ents if ent.label_ == "DATE"]
            return dates[0] if dates else ""
        # Fallback regex
        m = re.search(r'\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b', text)
        return m.group(0) if m else ""

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        parts = re.split(r'(?<=[.!?])\s+', text)
        return [p.strip() for p in parts if len(p.strip()) > 20]
