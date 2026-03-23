"""
Hypothetical Document Embeddings (HyDE)
========================================

HyDE improves retrieval by generating hypothetical ideal documents that would
answer the query, then searching for real documents similar to these hypothetical ones.

This often retrieves more relevant results than searching with the query directly.
"""

from dataclasses import dataclass
from typing import List, Optional, Any, Protocol
from enum import Enum


class HyDEMode(Enum):
    """HyDE generation modes."""
    ZERO_SHOT = "zero_shot"  # Generate from query alone
    FEW_SHOT = "few_shot"  # Use examples
    STRUCTURED = "structured"  # Generate structured format
    MULTI_PERSPECTIVE = "multi_perspective"  # Multiple viewpoints


@dataclass
class HyDEConfig:
    """Configuration for HyDE."""
    mode: HyDEMode = HyDEMode.ZERO_SHOT
    num_samples: int = 3  # Number of hypothetical docs
    temperature: float = 0.7  # Generation temperature
    max_length: int = 200  # Max length of hypothetical doc
    diversity_penalty: float = 0.5  # Penalize similar generations


@dataclass
class HypotheticalDocument:
    """A generated hypothetical document."""
    content: str
    query: str
    generation_method: str
    confidence: float = 0.5


class LLMProvider(Protocol):
    """Protocol for LLM providers used in HyDE generation."""
    
    def generate(
        self,
        prompt: str,
        max_tokens: int,
        temperature: float
    ) -> str:
        """Generate text from prompt."""
        ...


class HyDEGenerator:
    """
    Generates hypothetical documents for improved retrieval.
    
    Example:
        ```python
        generator = HyDEGenerator()
        
        # Generate hypothetical documents
        hyp_docs = generator.generate(
            "What are the benefits of meditation?",
            num_samples=3
        )
        
        # Use hypothetical docs for retrieval
        for doc in hyp_docs:
            results = vector_store.search(doc.content, top_k=5)
        ```
    """
    
    def __init__(
        self,
        config: Optional[HyDEConfig] = None,
        llm: Optional[LLMProvider] = None
    ):
        self.config = config or HyDEConfig()
        self.llm = llm  # Optional LLM for generation
    
    def generate(
        self,
        query: str,
        num_samples: Optional[int] = None,
        mode: Optional[HyDEMode] = None
    ) -> List[HypotheticalDocument]:
        """
        Generate hypothetical documents.
        
        Args:
            query: User query
            num_samples: Number of hypothetical docs (overrides config)
            mode: Generation mode (overrides config)
            
        Returns:
            List of hypothetical documents
        """
        n = num_samples or self.config.num_samples
        m = mode or self.config.mode
        
        if self.llm is not None:
            return self._llm_generate(query, n, m)
        else:
            return self._template_generate(query, n, m)
    
    def _llm_generate(
        self,
        query: str,
        num_samples: int,
        mode: HyDEMode
    ) -> List[HypotheticalDocument]:
        """Generate using LLM."""
        hypotheticals = []
        
        for i in range(num_samples):
            prompt = self._create_prompt(query, mode, i)
            
            try:
                content = self.llm.generate(
                    prompt=prompt,
                    max_tokens=self.config.max_length,
                    temperature=self.config.temperature
                )
            except Exception:
                # Fallback to template if LLM fails
                content = self._template_generate_single(query, mode, i)
            
            hypotheticals.append(HypotheticalDocument(
                content=content,
                query=query,
                generation_method=f"llm_{mode.value}",
                confidence=0.8 - (i * 0.1)  # Decrease confidence for later samples
            ))
        
        return hypotheticals
    
    def _template_generate(
        self,
        query: str,
        num_samples: int,
        mode: HyDEMode
    ) -> List[HypotheticalDocument]:
        """Generate using templates (no LLM needed)."""
        return [
            HypotheticalDocument(
                content=self._template_generate_single(query, mode, i),
                query=query,
                generation_method=f"template_{mode.value}",
                confidence=0.6
            )
            for i in range(num_samples)
        ]
    
    def _template_generate_single(
        self,
        query: str,
        mode: HyDEMode,
        sample_idx: int
    ) -> str:
        """
        Generate single hypothetical document using templates.
        
        This is a fallback when no LLM is available.
        """
        if mode == HyDEMode.ZERO_SHOT:
            templates = [
                f"The answer to '{query}' is as follows: This document explains the key concepts and provides detailed information about {query}. The main points include the fundamental principles, practical applications, and important considerations.",
                f"Regarding '{query}', the most important aspects are: First, understanding the core principles. Second, examining the practical applications. Third, considering the implications and best practices.",
                f"To address '{query}', consider the following: The fundamental approach involves understanding the underlying mechanisms, their practical implementations, and the relevant considerations for effective application."
            ]
            return templates[sample_idx % len(templates)]
        
        elif mode == HyDEMode.STRUCTURED:
            return f"""Title: {query}

Overview:
This document provides comprehensive information about {query}.

Key Points:
1. Definition and context
2. Practical applications
3. Best practices and recommendations

Conclusion:
Understanding {query} requires examining multiple perspectives and considering practical implications.
"""
        
        elif mode == HyDEMode.MULTI_PERSPECTIVE:
            perspectives = [
                f"From a technical perspective, {query} involves...",
                f"From a practical standpoint, {query} requires...",
                f"Considering user experience, {query} should focus on..."
            ]
            return perspectives[sample_idx % len(perspectives)]
        
        else:
            return f"Document answering: {query}"
    
    def _create_prompt(
        self,
        query: str,
        mode: HyDEMode,
        sample_idx: int
    ) -> str:
        """Create LLM prompt for generation."""
        if mode == HyDEMode.ZERO_SHOT:
            return f"""Write a short passage that would answer this question:

Question: {query}

Passage:"""
        
        elif mode == HyDEMode.FEW_SHOT:
            return f"""Write a short passage that would answer this question, similar to these examples:

Example 1:
Question: What is machine learning?
Passage: Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed. It focuses on developing computer programs that can access data and use it to learn for themselves.

Example 2:
Question: How does photosynthesis work?
Passage: Photosynthesis is the process by which green plants convert light energy into chemical energy. During this process, plants use sunlight, water, and carbon dioxide to produce glucose and oxygen. This occurs primarily in the chloroplasts of plant cells.

Question: {query}
Passage:"""
        
        elif mode == HyDEMode.STRUCTURED:
            return f"""Write a structured document that would answer this question:

Question: {query}

Document (with title, overview, key points, and conclusion):"""
        
        elif mode == HyDEMode.MULTI_PERSPECTIVE:
            perspectives = ["technical", "practical", "user-focused"]
            perspective = perspectives[sample_idx % len(perspectives)]
            return f"""Write a passage answering this question from a {perspective} perspective:

Question: {query}

Passage:"""
        
        return f"Answer: {query}"


__all__ = ['HyDEGenerator', 'HypotheticalDocument', 'HyDEConfig', 'HyDEMode']
