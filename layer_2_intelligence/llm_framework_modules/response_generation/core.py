"""
Response Generation Core

Main orchestrator for generating responses from retrieved chunks.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime


class ResponseFormat(Enum):
    """Response format types"""
    PARAGRAPH = "paragraph"  # Prose paragraph
    BULLET_POINTS = "bullet_points"  # Bulleted list
    NUMBERED_LIST = "numbered_list"  # Numbered list
    CODE_BLOCK = "code_block"  # Code snippet
    TABLE = "table"  # Tabular format
    STEP_BY_STEP = "step_by_step"  # Sequential steps
    CONVERSATIONAL = "conversational"  # Natural conversation


class CitationStyle(Enum):
    """Citation formatting styles"""
    NUMERIC = "numeric"  # [1], [2]
    INLINE = "inline"  # (Source: ...)
    FOOTNOTE = "footnote"  # Footnotes at end
    APA = "apa"  # APA format
    MLA = "mla"  # MLA format
    NONE = "none"  # No citations


@dataclass
class GenerationConfig:
    """Configuration for response generation"""
    format: ResponseFormat = ResponseFormat.PARAGRAPH
    citation_style: CitationStyle = CitationStyle.NUMERIC
    max_length: int = 500  # Max response length in words
    include_sources: bool = True
    include_confidence: bool = True
    validate_quality: bool = True
    min_confidence: float = 0.5  # Minimum confidence to return answer
    fuse_sources: bool = True  # Combine multiple sources
    


@dataclass
class GeneratedResponse:
    """Complete generated response with metadata"""
    answer: str
    citations: List['Citation'] = field(default_factory=list)
    confidence: float = 0.0
    sources_used: List[str] = field(default_factory=list)
    
    # Quality metrics
    is_valid: bool = True
    quality_issues: List['QualityIssue'] = field(default_factory=list)
    
    # Metadata
    format: ResponseFormat = ResponseFormat.PARAGRAPH
    generated_at: datetime = field(default_factory=datetime.now)
    generation_time_ms: float = 0.0
    
    # Source fusion info
    num_sources: int = 0
    source_agreement: float = 1.0  # 0-1, how much sources agree
    
    def __str__(self) -> str:
        """String representation"""
        response = self.answer
        
        # Add citations if present
        if self.citations and self.citations[0].style != CitationStyle.NONE:
            response += "\n\n" + self._format_citations()
        
        # Add confidence if low
        if self.confidence < 0.7:
            response += f"\n\n⚠️ Confidence: {self.confidence:.1%}"
        
        return response
    
    def _format_citations(self) -> str:
        """Format citations for display"""
        if not self.citations:
            return ""
        
        lines = ["Sources:"]
        for i, citation in enumerate(self.citations, 1):
            lines.append(f"{i}. {citation.format()}")
        
        return "\n".join(lines)


class ResponseGenerator:
    """
    Main orchestrator for response generation.
    
    Generates answers from retrieved chunks with citations,
    confidence scoring, and quality validation.
    
    Example:
        generator = ResponseGenerator()
        
        chunks = retriever.search("What is Redis?")
        
        response = generator.generate(
            query="What is Redis?",
            chunks=chunks
        )
        
        print(response.answer)
        # "Redis is an in-memory data structure store..."
        
        print(f"Confidence: {response.confidence:.1%}")
        # Confidence: 92%
        
        for citation in response.citations:
            print(citation.format())
        # 1. Redis Documentation (redis.io/docs)
    """
    
    def __init__(self, config: Optional[GenerationConfig] = None):
        """
        Initialize response generator.
        
        Args:
            config: Generation configuration
        """
        self.config = config or GenerationConfig()
        
        # Lazy-load components
        self._citation_manager = None
        self._confidence_scorer = None
        self._answer_validator = None
        self._source_fusion = None
    
    @property
    def citation_manager(self):
        """Lazy-load citation manager"""
        if self._citation_manager is None:
            from .citation import CitationManager
            self._citation_manager = CitationManager(self.config.citation_style)
        return self._citation_manager
    
    @property
    def confidence_scorer(self):
        """Lazy-load confidence scorer"""
        if self._confidence_scorer is None:
            from .confidence import ConfidenceScorer
            self._confidence_scorer = ConfidenceScorer()
        return self._confidence_scorer
    
    @property
    def answer_validator(self):
        """Lazy-load answer validator"""
        if self._answer_validator is None:
            from .validation import AnswerValidator
            self._answer_validator = AnswerValidator()
        return self._answer_validator
    
    @property
    def source_fusion(self):
        """Lazy-load source fusion"""
        if self._source_fusion is None:
            from .fusion import SourceFusion
            self._source_fusion = SourceFusion()
        return self._source_fusion
    
    def generate(
        self,
        query: str,
        chunks: List[Any],
        conversation_context: Optional[List[Dict]] = None
    ) -> GeneratedResponse:
        """
        Generate response from retrieved chunks.
        
        Args:
            query: User query
            chunks: Retrieved chunks (from Module 110)
            conversation_context: Previous conversation turns
            
        Returns:
            Generated response with citations and metadata
        """
        import time
        start = time.time()
        
        # Step 1: Fuse sources if enabled
        if self.config.fuse_sources and len(chunks) > 1:
            fused = self.source_fusion.fuse(chunks, query)
            sources = fused.sources
            source_agreement = fused.agreement
        else:
            sources = chunks
            source_agreement = 1.0
        
        # Step 2: Generate answer from sources
        answer = self._generate_answer(query, sources, conversation_context)
        
        # Step 3: Add citations
        citations = []
        if self.config.include_sources:
            citations = self.citation_manager.create_citations(sources, answer)
            answer = self.citation_manager.insert_citations(answer, citations)
        
        # Step 4: Calculate confidence
        confidence = 0.0
        if self.config.include_confidence:
            confidence_score = self.confidence_scorer.score(
                query=query,
                answer=answer,
                sources=sources
            )
            confidence = confidence_score.overall
        
        # Step 5: Validate quality
        is_valid = True
        quality_issues = []
        if self.config.validate_quality:
            validation = self.answer_validator.validate(
                query=query,
                answer=answer,
                sources=sources
            )
            is_valid = validation.is_valid
            quality_issues = validation.issues
        
        # Build response
        response = GeneratedResponse(
            answer=answer,
            citations=citations,
            confidence=confidence,
            sources_used=[self._get_source_id(s) for s in sources],
            is_valid=is_valid,
            quality_issues=quality_issues,
            format=self.config.format,
            generation_time_ms=(time.time() - start) * 1000,
            num_sources=len(sources),
            source_agreement=source_agreement
        )
        
        # Check minimum confidence
        if confidence < self.config.min_confidence:
            response.answer = self._low_confidence_response(query, confidence)
        
        return response
    
    def _generate_answer(
        self,
        query: str,
        sources: List[Any],
        conversation_context: Optional[List[Dict]] = None
    ) -> str:
        """Generate answer from sources"""
        
        # In production, this would call an LLM
        # For now, simple extraction and formatting
        
        if not sources:
            return "I don't have enough information to answer that question."
        
        # Extract text from sources
        source_texts = []
        for source in sources[:3]:  # Use top 3 sources
            text = self._extract_text(source)
            if text:
                source_texts.append(text)
        
        if not source_texts:
            return "I couldn't extract relevant information from the sources."
        
        # Format based on configured format
        if self.config.format == ResponseFormat.BULLET_POINTS:
            return self._format_bullet_points(source_texts)
        elif self.config.format == ResponseFormat.NUMBERED_LIST:
            return self._format_numbered_list(source_texts)
        elif self.config.format == ResponseFormat.STEP_BY_STEP:
            return self._format_steps(source_texts)
        else:
            return self._format_paragraph(source_texts)
    
    def _extract_text(self, source: Any) -> str:
        """Extract text from source chunk"""
        # Handle different source types
        if isinstance(source, dict):
            return source.get('text', source.get('content', ''))
        elif hasattr(source, 'text'):
            return source.text
        elif hasattr(source, 'content'):
            return source.content
        else:
            return str(source)
    
    def _format_paragraph(self, texts: List[str]) -> str:
        """Format as paragraph"""
        # Combine texts intelligently
        combined = " ".join(texts)
        
        # Truncate to max length
        words = combined.split()
        if len(words) > self.config.max_length:
            words = words[:self.config.max_length]
            combined = " ".join(words) + "..."
        
        return combined
    
    def _format_bullet_points(self, texts: List[str]) -> str:
        """Format as bullet points"""
        points = []
        for text in texts:
            # Take first sentence or first 50 words
            sentences = text.split('. ')
            if sentences:
                point = sentences[0]
                if not point.endswith('.'):
                    point += '.'
                points.append(f"• {point}")
        
        return "\n".join(points)
    
    def _format_numbered_list(self, texts: List[str]) -> str:
        """Format as numbered list"""
        items = []
        for i, text in enumerate(texts, 1):
            sentences = text.split('. ')
            if sentences:
                item = sentences[0]
                if not item.endswith('.'):
                    item += '.'
                items.append(f"{i}. {item}")
        
        return "\n".join(items)
    
    def _format_steps(self, texts: List[str]) -> str:
        """Format as sequential steps"""
        steps = []
        step_words = ["First", "Second", "Third", "Fourth", "Finally"]
        
        for i, text in enumerate(texts):
            prefix = step_words[i] if i < len(step_words) else f"Step {i+1}"
            sentences = text.split('. ')
            if sentences:
                step = sentences[0]
                if not step.endswith('.'):
                    step += '.'
                steps.append(f"{prefix}: {step}")
        
        return "\n".join(steps)
    
    def _get_source_id(self, source: Any) -> str:
        """Get source identifier"""
        if isinstance(source, dict):
            return source.get('id', source.get('source', 'unknown'))
        elif hasattr(source, 'id'):
            return source.id
        elif hasattr(source, 'source'):
            return source.source
        else:
            return str(hash(str(source)))[:8]
    
    def _low_confidence_response(self, query: str, confidence: float) -> str:
        """Generate low confidence response"""
        return (
            f"I'm not very confident in my answer to this question "
            f"(confidence: {confidence:.1%}). "
            f"You may want to verify this information or ask a more specific question."
        )
    
    def set_format(self, format: ResponseFormat):
        """Change response format"""
        self.config.format = format
    
    def set_citation_style(self, style: CitationStyle):
        """Change citation style"""
        self.config.citation_style = style
        if self._citation_manager:
            self._citation_manager.style = style
