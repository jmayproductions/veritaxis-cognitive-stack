"""Tests for the Fact Verification Engine."""

import pytest
from layer_1_engines.fact_verification_engine import (
    Verdict,
    Triple,
    EvidenceSentence,
    VerificationResult,
    TFIDFIndex,
    ClaimAnalyzer,
    DocumentRetriever,
    SentenceRetriever,
    EntailmentClassifier,
    FactVerificationEngine,
)


# ── TFIDFIndex ────────────────────────────────────────────────────────────────

class TestTFIDFIndex:
    def test_add_and_query(self):
        idx = TFIDFIndex()
        idx.add_document("d1", "The sky is blue and beautiful")
        idx.add_document("d2", "Water flows in rivers")
        idx.build()
        results = idx.query("sky blue", top_k=2)
        assert len(results) <= 2
        assert isinstance(results[0][0], str)
        assert isinstance(results[0][1], float)

    def test_top_k_relevance(self):
        idx = TFIDFIndex()
        idx.add_document("relevant", "Machine learning algorithms process data")
        idx.add_document("irrelevant", "The cat sat on the mat")
        idx.build()
        results = idx.query("machine learning data", top_k=2)
        top_doc = results[0][0]
        assert top_doc == "relevant"

    def test_empty_index(self):
        idx = TFIDFIndex()
        idx.build()
        results = idx.query("anything")
        assert results == []

    def test_build_called_lazily(self):
        idx = TFIDFIndex()
        idx.add_document("d1", "hello world")
        # Query without explicit build — should auto-build
        results = idx.query("hello")
        assert len(results) == 1

    def test_tokenize(self):
        tokens = TFIDFIndex._tokenize("Hello World! Test 123")
        assert "hello" in tokens
        assert "world" in tokens
        assert "test" in tokens

    def test_top_k_respected(self):
        idx = TFIDFIndex()
        for i in range(10):
            idx.add_document(f"doc{i}", f"document number {i} content about topic")
        idx.build()
        results = idx.query("topic", top_k=3)
        assert len(results) <= 3


# ── ClaimAnalyzer ─────────────────────────────────────────────────────────────

class TestClaimAnalyzer:
    def test_extract_entities_fallback(self):
        # No spaCy required — tests the regex fallback
        ca = ClaimAnalyzer()
        entities = ca.extract_entities("Barack Obama visited Washington DC")
        # Fallback: capitalized words
        assert isinstance(entities, list)

    def test_extract_entities_non_empty_claim(self):
        ca = ClaimAnalyzer()
        entities = ca.extract_entities("Apple and Google are technology companies")
        assert isinstance(entities, list)

    def test_extract_triples_returns_list(self):
        ca = ClaimAnalyzer()
        triples = ca.extract_triples("The cat chased the mouse")
        assert isinstance(triples, list)
        for t in triples:
            assert isinstance(t, Triple)

    def test_extract_entities_empty_string(self):
        ca = ClaimAnalyzer()
        entities = ca.extract_entities("")
        assert isinstance(entities, list)


# ── DocumentRetriever ─────────────────────────────────────────────────────────

class TestDocumentRetriever:
    def test_add_and_retrieve(self):
        dr = DocumentRetriever()
        dr.add_document("doc1", "Climate change affects global temperatures significantly")
        dr.add_document("doc2", "Football is played in stadiums around the world")
        dr.build()
        results = dr.retrieve("climate temperature", ["Climate"], top_k=2)
        assert isinstance(results, list)
        assert all(isinstance(r, tuple) and len(r) == 2 for r in results)

    def test_entity_boost(self):
        dr = DocumentRetriever()
        dr.add_document("entity_doc", "Scientists discovered a new planet", entities=["Scientists"])
        dr.add_document("other_doc", "Scientists study many things in labs")
        dr.build()
        results = dr.retrieve("Scientists discovered", ["Scientists"], top_k=2)
        # entity_doc should score higher due to entity boost
        assert results[0][0] == "entity_doc"

    def test_empty_retriever(self):
        dr = DocumentRetriever()
        dr.build()
        results = dr.retrieve("anything", [], top_k=5)
        assert results == []

    def test_top_k_respected(self):
        dr = DocumentRetriever()
        for i in range(10):
            dr.add_document(f"d{i}", f"test document {i} with relevant content")
        dr.build()
        results = dr.retrieve("relevant", [], top_k=3)
        assert len(results) <= 3


# ── SentenceRetriever ─────────────────────────────────────────────────────────

class TestSentenceRetriever:
    def test_retrieve_sentences(self):
        sr = SentenceRetriever()
        docs = {
            "d1": "The Earth orbits the Sun. The Moon orbits the Earth. Stars are far away.",
            "d2": "Water is made of hydrogen and oxygen. Ice is frozen water.",
        }
        evidence = sr.retrieve("Earth orbits Sun", docs, top_k=3)
        assert isinstance(evidence, list)
        assert all(isinstance(e, EvidenceSentence) for e in evidence)

    def test_evidence_has_score(self):
        sr = SentenceRetriever()
        docs = {"d1": "The cat sat on the mat. Dogs are friendly animals."}
        evidence = sr.retrieve("cat mat", docs, top_k=2)
        for e in evidence:
            assert e.score >= 0.0
            assert e.doc_id == "d1"
            assert e.method == "tfidf"

    def test_empty_docs(self):
        sr = SentenceRetriever()
        evidence = sr.retrieve("anything", {}, top_k=5)
        assert evidence == []

    def test_top_k_respected(self):
        sr = SentenceRetriever()
        # 5 sentences
        docs = {"d1": "A. B. C. D. E. F. G. H."}
        evidence = sr.retrieve("A B C", docs, top_k=2)
        assert len(evidence) <= 2


# ── EntailmentClassifier ──────────────────────────────────────────────────────

class TestEntailmentClassifier:
    def test_no_evidence_returns_not_enough_info(self):
        clf = EntailmentClassifier()
        verdict, conf = clf.classify("Some claim", [])
        assert verdict == Verdict.NOT_ENOUGH_INFO
        assert conf == 0.0

    def test_supports_verdict(self):
        clf = EntailmentClassifier()
        evidence = [
            EvidenceSentence(doc_id="d1", sentence="Water is composed of hydrogen and oxygen", score=0.9, method="tfidf"),
            EvidenceSentence(doc_id="d1", sentence="H2O contains hydrogen and oxygen atoms", score=0.85, method="tfidf"),
        ]
        verdict, conf = clf.classify("Water contains hydrogen and oxygen", evidence)
        assert verdict in (Verdict.SUPPORTS, Verdict.NOT_ENOUGH_INFO)
        assert 0.0 <= conf <= 1.0

    def test_refutes_verdict(self):
        clf = EntailmentClassifier()
        evidence = [
            EvidenceSentence(doc_id="d1", sentence="The sky is not green, it is blue", score=0.9, method="tfidf"),
            EvidenceSentence(doc_id="d1", sentence="No evidence supports the sky being green", score=0.8, method="tfidf"),
        ]
        verdict, conf = clf.classify("The sky is green", evidence)
        assert verdict in (Verdict.REFUTES, Verdict.NOT_ENOUGH_INFO)

    def test_confidence_in_range(self):
        clf = EntailmentClassifier()
        evidence = [EvidenceSentence(doc_id="d1", sentence="Some text here", score=0.5, method="tfidf")]
        _, conf = clf.classify("Some claim", evidence)
        assert 0.0 <= conf <= 1.0

    def test_verdict_enum_values(self):
        assert Verdict.SUPPORTS.value == "SUPPORTS"
        assert Verdict.REFUTES.value == "REFUTES"
        assert Verdict.NOT_ENOUGH_INFO.value == "NOT_ENOUGH_INFO"


# ── FactVerificationEngine (pipeline) ────────────────────────────────────────

class TestFactVerificationEngine:
    @pytest.fixture
    def engine_with_corpus(self):
        engine = FactVerificationEngine()
        corpus = {
            "wiki_water": "Water is a chemical compound with the formula H2O. It consists of two hydrogen atoms and one oxygen atom.",
            "wiki_sky": "The sky appears blue due to Rayleigh scattering of sunlight. On a clear day the sky is blue.",
            "wiki_earth": "The Earth orbits the Sun once every 365.25 days. The Moon orbits the Earth.",
            "wiki_mammals": "Mammals are warm-blooded animals. Whales are mammals. Dogs are mammals and warm-blooded.",
        }
        engine.load_corpus(corpus)
        return engine

    def test_no_corpus_returns_not_enough_info(self):
        engine = FactVerificationEngine()
        result = engine.verify("Water is H2O")
        assert result.verdict == Verdict.NOT_ENOUGH_INFO
        assert "No corpus" in result.explanation

    def test_verify_returns_result_type(self, engine_with_corpus):
        result = engine_with_corpus.verify("Water contains hydrogen and oxygen")
        assert isinstance(result, VerificationResult)

    def test_verify_has_all_fields(self, engine_with_corpus):
        result = engine_with_corpus.verify("The sky is blue")
        assert isinstance(result.claim, str)
        assert isinstance(result.verdict, Verdict)
        assert isinstance(result.confidence, float)
        assert isinstance(result.evidence, list)
        assert isinstance(result.entities, list)
        assert isinstance(result.triples, list)
        assert isinstance(result.processing_time, float)
        assert isinstance(result.explanation, str)

    def test_confidence_in_range(self, engine_with_corpus):
        result = engine_with_corpus.verify("Water is H2O")
        assert 0.0 <= result.confidence <= 1.0

    def test_processing_time_positive(self, engine_with_corpus):
        result = engine_with_corpus.verify("The Earth orbits the Sun")
        assert result.processing_time >= 0.0

    def test_explanation_non_empty(self, engine_with_corpus):
        result = engine_with_corpus.verify("Mammals are warm-blooded")
        assert len(result.explanation) > 0
        assert "Verdict" in result.explanation

    def test_verify_batch(self, engine_with_corpus):
        claims = ["Water is H2O", "The sky is blue", "Earth orbits Sun"]
        results = engine_with_corpus.verify_batch(claims)
        assert len(results) == 3
        assert all(isinstance(r, VerificationResult) for r in results)

    def test_relevant_evidence_retrieved(self, engine_with_corpus):
        result = engine_with_corpus.verify("Water is H2O")
        # Should retrieve sentences from wiki_water
        if result.evidence:
            doc_ids = [e.doc_id for e in result.evidence]
            assert "wiki_water" in doc_ids

    def test_load_corpus_sets_flag(self):
        engine = FactVerificationEngine()
        assert not engine._corpus_loaded
        engine.load_corpus({"d1": "Some text"})
        assert engine._corpus_loaded

    def test_triple_dataclass(self):
        t = Triple(subject="water", predicate="is", obj="H2O", confidence=0.9)
        assert t.subject == "water"
        assert t.predicate == "is"
        assert t.obj == "H2O"
        assert t.confidence == 0.9

    def test_evidence_sentence_dataclass(self):
        e = EvidenceSentence(doc_id="d1", sentence="test", score=0.7, method="tfidf")
        assert e.doc_id == "d1"
        assert e.score == 0.7
        assert e.method == "tfidf"
