"""
Fact Verification Engine — Layer 1
====================================
Multi-stage claim verification pipeline: entity extraction, document retrieval,
sentence-level evidence extraction, textual entailment, and verdict classification.

Source: S:\\MaySkull\\utils\\DeFactoNLP-master\\
Converted: 2026-03-17

Classes:
    FactVerificationEngine  — Pipeline orchestrator
    ClaimAnalyzer           — Entity + triple extraction from claims
    DocumentRetriever       — TF-IDF + NER doc retrieval
    SentenceRetriever       — Sentence-level evidence extraction
    EntailmentClassifier    — SUPPORTS / REFUTES / NOT_ENOUGH_INFO
    VerificationResult      — Output dataclass
"""

from __future__ import annotations

import logging
import math
import re
import time
from collections import Counter
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

log = logging.getLogger(__name__)


# ─── Data Structures ──────────────────────────────────────────────────

class Verdict(Enum):
    SUPPORTS = "SUPPORTS"
    REFUTES = "REFUTES"
    NOT_ENOUGH_INFO = "NOT_ENOUGH_INFO"


@dataclass
class Triple:
    """Subject-predicate-object triple extracted from text."""
    subject: str
    predicate: str
    obj: str
    confidence: float = 1.0


@dataclass
class EvidenceSentence:
    """A single evidence sentence with relevance score."""
    doc_id: str
    sentence: str
    score: float
    method: str  # "tfidf" | "semantic" | "triple"


@dataclass
class VerificationResult:
    claim: str
    verdict: Verdict
    confidence: float
    evidence: List[EvidenceSentence]
    entities: List[str]
    triples: List[Triple]
    processing_time: float
    explanation: str


# ─── TF-IDF Utilities ─────────────────────────────────────────────────

class TFIDFIndex:
    """Lightweight TF-IDF index for document and sentence retrieval."""

    def __init__(self):
        self._docs: Dict[str, str] = {}  # doc_id → text
        self._doc_tfs: Dict[str, Dict[str, float]] = {}
        self._idf: Dict[str, float] = {}
        self._built = False

    def add_document(self, doc_id: str, text: str) -> None:
        self._docs[doc_id] = text
        self._built = False

    def build(self) -> None:
        """Compute IDF over all documents."""
        n = len(self._docs)
        if n == 0:
            return
        df: Counter = Counter()
        for doc_id, text in self._docs.items():
            tokens = self._tokenize(text)
            tf: Dict[str, float] = {}
            total = len(tokens) or 1
            for t in tokens:
                tf[t] = tf.get(t, 0) + 1
            for t in tf:
                tf[t] /= total
                df[t] += 1
            self._doc_tfs[doc_id] = tf

        self._idf = {t: math.log((n + 1) / (c + 1)) + 1 for t, c in df.items()}
        self._built = True

    def query(self, text: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """Return top-k (doc_id, score) by cosine similarity."""
        if not self._built:
            self.build()
        q_tokens = self._tokenize(text)
        q_tf: Dict[str, float] = {}
        total = len(q_tokens) or 1
        for t in q_tokens:
            q_tf[t] = q_tf.get(t, 0) + 1
        for t in q_tf:
            q_tf[t] /= total

        q_vec = {t: q_tf[t] * self._idf.get(t, 0) for t in q_tf}
        q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0

        scores: List[Tuple[str, float]] = []
        for doc_id, doc_tf in self._doc_tfs.items():
            d_vec = {t: doc_tf.get(t, 0) * self._idf.get(t, 0) for t in set(q_vec) | set(doc_tf)}
            dot = sum(q_vec.get(t, 0) * d_vec.get(t, 0) for t in q_vec)
            d_norm = math.sqrt(sum(v * v for v in d_vec.values())) or 1.0
            scores.append((doc_id, dot / (q_norm * d_norm)))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return re.findall(r'\b[a-z]+\b', text.lower())


# ─── Claim Analyzer ──────────────────────────────────────────────────

class ClaimAnalyzer:
    """Extract entities and triples from a claim."""

    def __init__(self):
        self._nlp = None
        try:
            import spacy
            self._nlp = spacy.load("en_core_web_sm")
        except (ImportError, OSError):
            log.warning("spaCy not available — entity extraction will be regex-based")

    def extract_entities(self, claim: str) -> List[str]:
        if self._nlp:
            doc = self._nlp(claim)
            return list({ent.text for ent in doc.ents})
        # Fallback: capitalize proper nouns
        return list({w for w in claim.split() if w[0:1].isupper() and len(w) > 1})

    def extract_triples(self, claim: str) -> List[Triple]:
        """Basic SVO extraction. Full OpenIE requires Stanford CoreNLP."""
        if self._nlp:
            doc = self._nlp(claim)
            triples = []
            for sent in doc.sents:
                subj = ""
                verb = ""
                obj_parts = []
                for token in sent:
                    if "subj" in token.dep_:
                        subj = token.text
                    elif token.pos_ == "VERB" and not verb:
                        verb = token.lemma_
                    elif "obj" in token.dep_ or "attr" in token.dep_:
                        obj_parts.append(token.text)
                if subj and verb and obj_parts:
                    triples.append(Triple(
                        subject=subj,
                        predicate=verb,
                        obj=" ".join(obj_parts),
                    ))
            return triples
        return []


# ─── Document Retriever ───────────────────────────────────────────────

class DocumentRetriever:
    """Retrieve relevant documents by TF-IDF + entity matching."""

    def __init__(self):
        self.index = TFIDFIndex()
        self._entity_index: Dict[str, List[str]] = {}  # entity → [doc_ids]

    def add_document(self, doc_id: str, text: str, entities: Optional[List[str]] = None) -> None:
        self.index.add_document(doc_id, text)
        if entities:
            for ent in entities:
                ent_lower = ent.lower()
                if ent_lower not in self._entity_index:
                    self._entity_index[ent_lower] = []
                self._entity_index[ent_lower].append(doc_id)

    def build(self) -> None:
        self.index.build()

    def retrieve(self, claim: str, entities: List[str], top_k: int = 5) -> List[Tuple[str, float]]:
        """Combined TF-IDF + entity retrieval with score fusion."""
        tfidf_results = dict(self.index.query(claim, top_k=top_k * 2))

        # Entity boost: docs containing claim entities get a bonus
        entity_boost: Dict[str, float] = {}
        for ent in entities:
            for doc_id in self._entity_index.get(ent.lower(), []):
                entity_boost[doc_id] = entity_boost.get(doc_id, 0) + 0.15

        # Fuse scores
        all_docs = set(tfidf_results) | set(entity_boost)
        fused = [
            (doc_id, tfidf_results.get(doc_id, 0) + entity_boost.get(doc_id, 0))
            for doc_id in all_docs
        ]
        fused.sort(key=lambda x: x[1], reverse=True)
        return fused[:top_k]


# ─── Sentence Retriever ──────────────────────────────────────────────

class SentenceRetriever:
    """Extract top evidence sentences from retrieved documents."""

    def retrieve(self, claim: str, documents: Dict[str, str], top_k: int = 5) -> List[EvidenceSentence]:
        """TF-IDF sentence-level retrieval across document set."""
        sent_index = TFIDFIndex()
        sent_map: Dict[str, Tuple[str, str]] = {}  # sent_id → (doc_id, sentence)

        for doc_id, text in documents.items():
            sentences = re.split(r'(?<=[.!?])\s+', text)
            for i, s in enumerate(sentences):
                s = s.strip()
                if len(s) < 10:
                    continue
                sent_id = f"{doc_id}__s{i}"
                sent_index.add_document(sent_id, s)
                sent_map[sent_id] = (doc_id, s)

        sent_index.build()
        results = sent_index.query(claim, top_k=top_k)

        evidence = []
        for sent_id, score in results:
            if sent_id in sent_map:
                doc_id, sentence = sent_map[sent_id]
                evidence.append(EvidenceSentence(
                    doc_id=doc_id,
                    sentence=sentence,
                    score=score,
                    method="tfidf",
                ))
        return evidence


# ─── Entailment Classifier ───────────────────────────────────────────

class EntailmentClassifier:
    """
    Classify claim-evidence pairs as SUPPORTS / REFUTES / NOT_ENOUGH_INFO.

    Uses transformer-based NLI when available, falls back to
    lexical overlap heuristic.
    """

    def __init__(self):
        self._pipeline = None
        try:
            from transformers import pipeline
            self._pipeline = pipeline(
                "text-classification",
                model="cross-encoder/nli-deberta-v3-base",
                top_k=None,
            )
        except (ImportError, OSError, Exception):
            log.warning("NLI model not available — using lexical heuristic for entailment")

    def classify(self, claim: str, evidence: List[EvidenceSentence]) -> Tuple[Verdict, float]:
        """Return (verdict, confidence) for claim against evidence set."""
        if not evidence:
            return Verdict.NOT_ENOUGH_INFO, 0.0

        if self._pipeline:
            return self._classify_nli(claim, evidence)
        return self._classify_heuristic(claim, evidence)

    def _classify_nli(self, claim: str, evidence: List[EvidenceSentence]) -> Tuple[Verdict, float]:
        """Use NLI model: premise=evidence, hypothesis=claim."""
        entail_scores = []
        contradict_scores = []

        for ev in evidence[:5]:
            results = self._pipeline(f"{ev.sentence} [SEP] {claim}")
            if results:
                label_map = {r["label"].upper(): r["score"] for r in results[0]} if isinstance(results[0], list) else {r["label"].upper(): r["score"] for r in results}
                entail_scores.append(label_map.get("ENTAILMENT", 0))
                contradict_scores.append(label_map.get("CONTRADICTION", 0))

        if not entail_scores:
            return Verdict.NOT_ENOUGH_INFO, 0.0

        avg_entail = sum(entail_scores) / len(entail_scores)
        avg_contra = sum(contradict_scores) / len(contradict_scores)

        if avg_entail > 0.6 and avg_entail > avg_contra:
            return Verdict.SUPPORTS, avg_entail
        elif avg_contra > 0.6 and avg_contra > avg_entail:
            return Verdict.REFUTES, avg_contra
        else:
            return Verdict.NOT_ENOUGH_INFO, 1.0 - max(avg_entail, avg_contra)

    def _classify_heuristic(self, claim: str, evidence: List[EvidenceSentence]) -> Tuple[Verdict, float]:
        """Lexical overlap heuristic when no NLI model."""
        claim_tokens = set(re.findall(r'\b[a-z]+\b', claim.lower()))
        negation_words = {"not", "never", "no", "neither", "nor", "false", "wrong", "denied"}

        supports_score = 0.0
        refutes_score = 0.0

        for ev in evidence:
            ev_tokens = set(re.findall(r'\b[a-z]+\b', ev.sentence.lower()))
            overlap = len(claim_tokens & ev_tokens) / max(len(claim_tokens), 1)
            has_negation = bool(ev_tokens & negation_words)

            if has_negation and overlap > 0.3:
                refutes_score += overlap * ev.score
            elif overlap > 0.3:
                supports_score += overlap * ev.score

        total = supports_score + refutes_score
        if total < 0.1:
            return Verdict.NOT_ENOUGH_INFO, 0.1

        if supports_score > refutes_score * 1.5:
            return Verdict.SUPPORTS, min(supports_score / total, 0.85)
        elif refutes_score > supports_score * 1.5:
            return Verdict.REFUTES, min(refutes_score / total, 0.85)
        else:
            return Verdict.NOT_ENOUGH_INFO, 0.3


# ─── Pipeline Orchestrator ────────────────────────────────────────────

class FactVerificationEngine:
    """
    Main entry point. Full pipeline:
    claim → entities/triples → doc retrieval → sentence retrieval →
    entailment → verdict.
    """

    def __init__(self):
        self.claim_analyzer = ClaimAnalyzer()
        self.doc_retriever = DocumentRetriever()
        self.sent_retriever = SentenceRetriever()
        self.classifier = EntailmentClassifier()
        self._corpus_loaded = False

    def load_corpus(self, documents: Dict[str, str]) -> None:
        """Load knowledge base. documents: {doc_id: text}."""
        analyzer = ClaimAnalyzer()
        for doc_id, text in documents.items():
            entities = analyzer.extract_entities(text[:2000])
            self.doc_retriever.add_document(doc_id, text, entities)
        self.doc_retriever.build()
        self._corpus_loaded = True
        log.info("Corpus loaded: %d documents", len(documents))

    def verify(self, claim: str) -> VerificationResult:
        """Verify a single claim against the loaded corpus."""
        start = time.time()

        if not self._corpus_loaded:
            return VerificationResult(
                claim=claim,
                verdict=Verdict.NOT_ENOUGH_INFO,
                confidence=0.0,
                evidence=[],
                entities=[],
                triples=[],
                processing_time=time.time() - start,
                explanation="No corpus loaded. Call load_corpus() first.",
            )

        # Step 1: Analyze claim
        entities = self.claim_analyzer.extract_entities(claim)
        triples = self.claim_analyzer.extract_triples(claim)

        # Step 2: Retrieve documents
        doc_results = self.doc_retriever.retrieve(claim, entities, top_k=5)
        retrieved_docs = {
            doc_id: self.doc_retriever.index._docs[doc_id]
            for doc_id, _ in doc_results
            if doc_id in self.doc_retriever.index._docs
        }

        # Step 3: Retrieve evidence sentences
        evidence = self.sent_retriever.retrieve(claim, retrieved_docs, top_k=5)

        # Step 4: Classify entailment
        verdict, confidence = self.classifier.classify(claim, evidence)

        # Step 5: Generate explanation
        explanation = self._explain(verdict, confidence, evidence, entities)

        return VerificationResult(
            claim=claim,
            verdict=verdict,
            confidence=confidence,
            evidence=evidence,
            entities=entities,
            triples=triples,
            processing_time=time.time() - start,
            explanation=explanation,
        )

    def verify_batch(self, claims: List[str]) -> List[VerificationResult]:
        """Verify multiple claims."""
        return [self.verify(c) for c in claims]

    @staticmethod
    def _explain(verdict: Verdict, confidence: float,
                 evidence: List[EvidenceSentence], entities: List[str]) -> str:
        lines = [f"Verdict: {verdict.value} (confidence: {confidence:.2f})"]
        if entities:
            lines.append(f"Key entities: {', '.join(entities[:5])}")
        if evidence:
            lines.append(f"Top evidence ({len(evidence)} sentences):")
            for i, ev in enumerate(evidence[:3], 1):
                lines.append(f"  [{i}] (score={ev.score:.2f}) {ev.sentence[:120]}")
        else:
            lines.append("No supporting evidence found in corpus.")
        return "\n".join(lines)
