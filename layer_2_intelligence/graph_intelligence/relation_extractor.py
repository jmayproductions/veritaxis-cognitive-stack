"""
Relation Extractor
==================

Extracts typed relationships between resolved entities using
LLM-guided extraction + pattern-based rules.

Relation types:
  PROMOTES, AMPLIFIES, CONTRADICTS, FUNDS, COMMANDS,
  ALLIED_WITH, OPPOSES, LOCATED_IN, MEMBER_OF, SANCTIONS
"""

import logging
import re
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger("veritaxis.graph.relation_extractor")

from core.graph_intelligence.entity_extractor import ExtractedEntity, EntityType
from core.graph_intelligence.entity_resolver import ResolvedEntity


class RelationType(Enum):
    PROMOTES = "PROMOTES"
    AMPLIFIES = "AMPLIFIES"
    CONTRADICTS = "CONTRADICTS"
    FUNDS = "FUNDS"
    COMMANDS = "COMMANDS"
    ALLIED_WITH = "ALLIED_WITH"
    OPPOSES = "OPPOSES"
    LOCATED_IN = "LOCATED_IN"
    MEMBER_OF = "MEMBER_OF"
    SANCTIONS = "SANCTIONS"
    MENTIONED_WITH = "MENTIONED_WITH"
    ACCUSES = "ACCUSES"
    SUPPORTS = "SUPPORTS"


@dataclass
class ExtractedRelation:
    """A directed relationship between two entities."""
    source_entity_id: str
    target_entity_id: str
    relation_type: RelationType
    confidence: float
    evidence_text: str
    source_doc_id: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


# Verb/pattern mapping for rule-based extraction
_PATTERN_RULES: List[Tuple[str, RelationType]] = [
    (r"(?:promote|push|spread|propagat)", RelationType.PROMOTES),
    (r"(?:amplif|boost|echo|retweet|share)", RelationType.AMPLIFIES),
    (r"(?:contradict|deny|refute|counter)", RelationType.CONTRADICTS),
    (r"(?:fund|financ|sponsor|bankroll)", RelationType.FUNDS),
    (r"(?:command|order|direct|instruct)", RelationType.COMMANDS),
    (r"(?:ally|alliance|partner|coalition)", RelationType.ALLIED_WITH),
    (r"(?:oppose|resist|fight|combat|confront)", RelationType.OPPOSES),
    (r"(?:locat|based in|headquarter|situate)", RelationType.LOCATED_IN),
    (r"(?:member|part of|belong|affiliate)", RelationType.MEMBER_OF),
    (r"(?:sanction|embargo|restrict|ban)", RelationType.SANCTIONS),
    (r"(?:accus|blam|charg|indict)", RelationType.ACCUSES),
    (r"(?:support|back|endors|defend)", RelationType.SUPPORTS),
]


class RelationExtractor:
    """
    Extracts relations between entities using:
    1. Pattern-based verb matching (fast, deterministic)
    2. Co-occurrence in same sentence (fallback)
    """

    def __init__(self):
        logger.info("RelationExtractor initialised")

    def extract_from_text(
        self,
        text: str,
        entities: List[ResolvedEntity],
        doc_id: str = "",
    ) -> List[ExtractedRelation]:
        """Extract relations from a text given its resolved entities."""
        # Build entity position map
        entity_mentions = self._find_mentions(text, entities)
        relations: List[ExtractedRelation] = []

        # Split into sentences
        sentences = self._split_sentences(text)

        for sent in sentences:
            sent_lower = sent.lower()
            # Find which entities appear in this sentence
            present = [
                (eid, ent) for eid, ent in entity_mentions
                if ent.canonical_name.lower() in sent_lower
                or any(a.lower() in sent_lower for a in ent.aliases)
            ]

            if len(present) < 2:
                continue

            # Try pattern rules for each entity pair
            for i, (eid_a, ent_a) in enumerate(present):
                for eid_b, ent_b in present[i+1:]:
                    rel = self._match_pattern(sent_lower, eid_a, eid_b, sent, doc_id)
                    if rel:
                        relations.append(rel)
                    else:
                        # Fallback: co-occurrence = MENTIONED_WITH
                        relations.append(ExtractedRelation(
                            source_entity_id=eid_a,
                            target_entity_id=eid_b,
                            relation_type=RelationType.MENTIONED_WITH,
                            confidence=0.40,
                            evidence_text=sent[:300],
                            source_doc_id=doc_id,
                        ))

        return relations

    def extract_batch(
        self,
        texts: List[str],
        entities: List[ResolvedEntity],
        doc_ids: Optional[List[str]] = None,
    ) -> List[ExtractedRelation]:
        ids = doc_ids or [f"doc-{i}" for i in range(len(texts))]
        all_rels: List[ExtractedRelation] = []
        for text, did in zip(texts, ids):
            all_rels.extend(self.extract_from_text(text, entities, did))
        return all_rels

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _find_mentions(
        self, text: str, entities: List[ResolvedEntity]
    ) -> List[Tuple[str, ResolvedEntity]]:
        text_lower = text.lower()
        found: List[Tuple[str, ResolvedEntity]] = []
        for ent in entities:
            names = [ent.canonical_name.lower()] + [a.lower() for a in ent.aliases]
            for name in names:
                if name in text_lower:
                    found.append((ent.canonical_id, ent))
                    break
        return found

    def _match_pattern(
        self, sent_lower: str, eid_a: str, eid_b: str, original_sent: str, doc_id: str
    ) -> Optional[ExtractedRelation]:
        for pattern, rel_type in _PATTERN_RULES:
            if re.search(pattern, sent_lower):
                return ExtractedRelation(
                    source_entity_id=eid_a,
                    target_entity_id=eid_b,
                    relation_type=rel_type,
                    confidence=0.70,
                    evidence_text=original_sent[:300],
                    source_doc_id=doc_id,
                )
        return None

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        # Simple sentence splitter
        parts = re.split(r'(?<=[.!?])\s+', text)
        return [p.strip() for p in parts if len(p.strip()) > 10]
