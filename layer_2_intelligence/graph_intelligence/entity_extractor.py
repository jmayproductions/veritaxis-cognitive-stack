"""
Entity Extractor
================

spaCy NER + custom pattern rules to extract named entities
(persons, organisations, countries, locations, narratives)
from text.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger("veritaxis.graph.entity_extractor")

try:
    import spacy
    SPACY_AVAILABLE = True
except ImportError:
    SPACY_AVAILABLE = False
    logger.warning("spaCy not installed — entity extraction limited")


class EntityType(Enum):
    PERSON = "PERSON"
    ORGANIZATION = "ORGANIZATION"
    COUNTRY = "COUNTRY"
    LOCATION = "LOCATION"
    EVENT = "EVENT"
    NARRATIVE = "NARRATIVE"
    MEDIA_OUTLET = "MEDIA_OUTLET"
    MILITARY_UNIT = "MILITARY_UNIT"
    UNKNOWN = "UNKNOWN"


# Map spaCy labels to our types
_SPACY_MAP: Dict[str, EntityType] = {
    "PERSON": EntityType.PERSON,
    "PER": EntityType.PERSON,
    "ORG": EntityType.ORGANIZATION,
    "GPE": EntityType.COUNTRY,
    "LOC": EntityType.LOCATION,
    "FAC": EntityType.LOCATION,
    "EVENT": EntityType.EVENT,
    "NORP": EntityType.ORGANIZATION,
}


@dataclass
class ExtractedEntity:
    """A named entity extracted from text."""
    text: str
    entity_type: EntityType
    start_char: int
    end_char: int
    confidence: float
    source_doc_id: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


class EntityExtractor:
    """
    Extracts named entities using spaCy with fallback regex patterns.
    """

    def __init__(self, model_name: str = "en_core_web_sm"):
        self._nlp: Optional[Any] = None
        self._model_name = model_name

        if SPACY_AVAILABLE:
            try:
                self._nlp = spacy.load(model_name)
                logger.info(f"EntityExtractor loaded: {model_name}")
            except OSError:
                logger.warning(f"spaCy model '{model_name}' not found, trying download")
                try:
                    spacy.cli.download(model_name)
                    self._nlp = spacy.load(model_name)
                except Exception as exc:
                    logger.error(f"Could not load spaCy model: {exc}")

    def extract(self, text: str, doc_id: str = "") -> List[ExtractedEntity]:
        """Extract entities from a single text."""
        if not self._nlp:
            return self._fallback_extract(text, doc_id)

        doc = self._nlp(text[:100000])  # cap length for safety
        entities: List[ExtractedEntity] = []
        seen: set = set()

        for ent in doc.ents:
            key = (ent.text.strip(), ent.label_)
            if key in seen:
                continue
            seen.add(key)

            etype = _SPACY_MAP.get(ent.label_, EntityType.UNKNOWN)
            entities.append(ExtractedEntity(
                text=ent.text.strip(),
                entity_type=etype,
                start_char=ent.start_char,
                end_char=ent.end_char,
                confidence=0.85,
                source_doc_id=doc_id,
            ))

        return entities

    def extract_batch(self, texts: List[str], doc_ids: Optional[List[str]] = None) -> List[List[ExtractedEntity]]:
        """Extract entities from multiple texts."""
        ids = doc_ids or [f"doc-{i}" for i in range(len(texts))]
        return [self.extract(t, d) for t, d in zip(texts, ids)]

    # ------------------------------------------------------------------
    # Fallback when spaCy unavailable
    # ------------------------------------------------------------------

    _KNOWN_ENTITIES: Dict[str, EntityType] = {
        "Russia": EntityType.COUNTRY,
        "Ukraine": EntityType.COUNTRY,
        "China": EntityType.COUNTRY,
        "NATO": EntityType.ORGANIZATION,
        "EU": EntityType.ORGANIZATION,
        "United States": EntityType.COUNTRY,
        "RT": EntityType.MEDIA_OUTLET,
        "BBC": EntityType.MEDIA_OUTLET,
        "CNN": EntityType.MEDIA_OUTLET,
        "Al Jazeera": EntityType.MEDIA_OUTLET,
        "Xinhua": EntityType.MEDIA_OUTLET,
        "Global Times": EntityType.MEDIA_OUTLET,
        "TASS": EntityType.MEDIA_OUTLET,
    }

    def _fallback_extract(self, text: str, doc_id: str) -> List[ExtractedEntity]:
        results: List[ExtractedEntity] = []
        for name, etype in self._KNOWN_ENTITIES.items():
            idx = text.find(name)
            if idx >= 0:
                results.append(ExtractedEntity(
                    text=name,
                    entity_type=etype,
                    start_char=idx,
                    end_char=idx + len(name),
                    confidence=0.60,
                    source_doc_id=doc_id,
                ))
        return results
