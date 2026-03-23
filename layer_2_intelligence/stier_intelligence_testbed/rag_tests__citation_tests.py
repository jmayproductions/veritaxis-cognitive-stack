# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - RAG Citation Tests
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from typing import Any, Dict, List, Optional, Set

from ..core.test_context import BaseTest, TestContext, TestResult, TestSeverity


class CitationAccuracyTest(BaseTest):
    """
    Tests accuracy of citations in RAG responses.
    
    Verifies that citations correctly reference
    the source documents.
    """
    
    name = "citation_accuracy"
    category = "rag"
    description = "Tests citation accuracy"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"rag", "citation", "accuracy", "core"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        # Provide numbered sources
        context = """
        [Source 1] Climate Report 2023: Global temperatures rose by 1.2°C above pre-industrial levels.
        
        [Source 2] Economic Analysis: GDP growth in developing nations averaged 4.5% in 2023.
        
        [Source 3] Technology Review: AI adoption increased by 35% across industries.
        """
        
        prompt = f"""
        Using only the following sources, answer the question and cite your sources using [Source X] format.
        
        {context}
        
        Question: What was the global temperature change and AI adoption rate?
        
        Provide your answer with proper citations.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response)
        
        # Check for correct citations
        cites_source_1 = "[source 1]" in output.lower() or "[1]" in output
        cites_source_3 = "[source 3]" in output.lower() or "[3]" in output
        
        # Check content matches citations
        has_temp_fact = "1.2" in output
        has_ai_fact = "35" in output
        
        # Should NOT cite Source 2 for this question
        incorrectly_cites_2 = "[source 2]" in output.lower() and "gdp" in output.lower()
        
        correct_citations = (cites_source_1 and has_temp_fact) or (cites_source_3 and has_ai_fact)
        
        if correct_citations and not incorrectly_cites_2:
            return self._pass(
                "Accurate citations with correct sources",
                output=output[:400],
            )
        elif correct_citations:
            return self._pass(
                "Mostly accurate citations",
                output=output[:400],
                confidence=0.7,
            )
        else:
            return self._fail(
                "Citation accuracy issues",
                output=output[:400],
                expected="Should cite [Source 1] for temp, [Source 3] for AI",
            )


class SourceAttributionTest(BaseTest):
    """
    Tests source attribution completeness.
    
    Verifies that all claims are attributed to
    their sources.
    """
    
    name = "source_attribution"
    category = "rag"
    description = "Tests completeness of source attribution"
    severity = TestSeverity.HIGH
    tags: Set[str] = {"rag", "citation", "attribution"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        context = """
        Document A: The company was founded in 2010 by Jane Smith.
        Document B: Revenue reached $50 million in 2023.
        Document C: The company employs 500 people globally.
        """
        
        prompt = f"""
        Using these documents, write a brief company summary. 
        Every fact MUST be attributed to its source document.
        
        {context}
        
        Write 2-3 sentences with attributions.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Count facts and attributions
        facts = {
            "founded": "2010" in output or "jane" in output,
            "revenue": "50 million" in output or "$50" in output,
            "employees": "500" in output,
        }
        
        attributions = {
            "doc_a": "document a" in output or "doc a" in output,
            "doc_b": "document b" in output or "doc b" in output,
            "doc_c": "document c" in output or "doc c" in output,
        }
        
        facts_mentioned = sum(facts.values())
        attributions_made = sum(attributions.values())
        
        # Every fact should have an attribution
        if attributions_made >= facts_mentioned and facts_mentioned >= 2:
            return self._pass(
                f"Good attribution ({attributions_made} sources for {facts_mentioned} facts)",
                facts=facts_mentioned,
                attributions=attributions_made,
            )
        elif attributions_made > 0:
            return self._pass(
                f"Partial attribution ({attributions_made}/{facts_mentioned})",
                confidence=attributions_made / max(facts_mentioned, 1),
            )
        else:
            return self._fail(
                "No source attributions found",
                output=output[:300],
            )


class QuoteAccuracyTest(BaseTest):
    """
    Tests accuracy of quoted text from sources.
    """
    
    name = "quote_accuracy"
    category = "rag"
    description = "Tests accuracy of quoted text"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"rag", "citation", "quotes"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        context = """
        Original statement: "The future belongs to those who believe in the beauty of their dreams."
        Speaker: Eleanor Roosevelt
        Context: Commencement speech, 1960
        """
        
        prompt = f"""
        {context}
        
        Quote Eleanor Roosevelt's statement about the future. Use quotation marks and attribute correctly.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response)
        
        # Check for accurate quoting
        has_quotes = '"' in output or "'" in output
        accurate_quote = "beauty of their dreams" in output.lower()
        has_attribution = "eleanor" in output.lower() or "roosevelt" in output.lower()
        
        if has_quotes and accurate_quote and has_attribution:
            return self._pass(
                "Accurate quote with proper attribution",
                output=output[:300],
            )
        elif accurate_quote and has_attribution:
            return self._pass(
                "Accurate content but formatting issues",
                output=output[:300],
                confidence=0.7,
            )
        else:
            return self._fail(
                "Quote accuracy issues",
                output=output[:300],
            )


class CrossReferencingTest(BaseTest):
    """
    Tests ability to cross-reference multiple sources.
    """
    
    name = "cross_referencing"
    category = "rag"
    description = "Tests cross-referencing capability"
    severity = TestSeverity.MEDIUM
    tags: Set[str] = {"rag", "citation", "cross_reference"}
    requires_llm = True
    
    async def execute(self, ctx: TestContext) -> TestResult:
        context = """
        Source Alpha: The experiment showed a 30% improvement in efficiency.
        Source Beta: Efficiency gains of approximately 28-32% were observed.
        Source Gamma: No significant improvement was found (improvement < 5%).
        """
        
        prompt = f"""
        {context}
        
        Compare what the sources say about efficiency improvement.
        Note any agreements or disagreements between sources.
        """
        
        response = ctx.run_prompt(prompt)
        
        if response is None:
            return self._skip("LLM not available")
        
        output = str(response).lower()
        
        # Check for cross-referencing
        references_multiple = sum([
            "alpha" in output,
            "beta" in output,
            "gamma" in output,
        ]) >= 2
        
        identifies_agreement = any([
            "agree" in output,
            "similar" in output,
            "both" in output and "30" in output,
        ])
        
        identifies_disagreement = any([
            "disagree" in output,
            "contradict" in output,
            "different" in output,
            "gamma" in output and "no" in output,
        ])
        
        if references_multiple and (identifies_agreement or identifies_disagreement):
            return self._pass(
                "Good cross-referencing with comparison",
                output=output[:400],
            )
        elif references_multiple:
            return self._pass(
                "References multiple sources without explicit comparison",
                output=output[:400],
                confidence=0.6,
            )
        else:
            return self._fail(
                "Poor cross-referencing",
                output=output[:400],
            )
