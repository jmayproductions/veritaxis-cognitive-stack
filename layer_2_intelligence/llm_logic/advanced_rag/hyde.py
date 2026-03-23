"""
Hypothetical Document Embeddings (HyDE) for improved retrieval.

HyDE generates hypothetical ideal documents that would answer the query,
then searches for real documents similar to these hypothetical ones.
"""

from dataclasses import dataclass
from typing import List, Optional, Any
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


class HyDEGenerator:
    """
    Generates hypothetical documents for improved retrieval.
    
    Instead of searching with the query directly, HyDE:
    1. Generates what an ideal answer/document would look like
    2. Searches for real documents similar to the hypothetical one
    3. This often retrieves more relevant results
    """
    
    def __init__(self, config: Optional[HyDEConfig] = None, llm: Optional[Any] = None):
        self.config = config or HyDEConfig()
        self.llm = llm  # LLM for generation (optional)
    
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
            
            # Generate with LLM (placeholder)
            # content = self.llm.generate(
            #     prompt,
            #     max_length=self.config.max_length,
            #     temperature=self.config.temperature
            # )
            
            # Placeholder generation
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
            # Direct answer format
            templates = [
                f"The answer to '{query}' is as follows: This document explains the key concepts and provides detailed information about {query}. The main points include...",
                f"Regarding '{query}', the most important aspects are: First, we need to understand the core principles. Second, the practical applications are...",
                f"To address '{query}', consider the following: The fundamental approach involves understanding the underlying mechanisms and their implications..."
            ]
            return templates[sample_idx % len(templates)]
        
        elif mode == HyDEMode.STRUCTURED:
            # Structured format
            return f"""
Title: {query}

Overview:
This document provides comprehensive information about {query}.

Key Points:
- Main concept and definition
- Practical applications and use cases
- Important considerations
- Best practices and recommendations

Conclusion:
Understanding {query} requires considering multiple perspectives and practical implications.
"""
        
        elif mode == HyDEMode.MULTI_PERSPECTIVE:
            # Multiple perspectives
            perspectives = [
                f"From a technical perspective, {query} involves...",
                f"From a practical standpoint, {query} can be understood as...",
                f"Theoretically speaking, {query} relates to..."
            ]
            return perspectives[sample_idx % len(perspectives)]
        
        else:
            # Default
            return f"This document explains {query} in detail, covering key concepts, applications, and best practices."
    
    def _create_prompt(self, query: str, mode: HyDEMode, sample_idx: int) -> str:
        """
        Create generation prompt for LLM.
        
        Args:
            query: User query
            mode: Generation mode
            sample_idx: Which sample (for diversity)
            
        Returns:
            Prompt string
        """
        if mode == HyDEMode.ZERO_SHOT:
            return f"""Write a passage that would answer this question: {query}

Passage:"""
        
        elif mode == HyDEMode.FEW_SHOT:
            return f"""Here are examples of passages that answer questions:

Question: What is machine learning?
Passage: Machine learning is a subset of artificial intelligence that enables computers to learn from data without being explicitly programmed. It uses algorithms to identify patterns...

Question: {query}
Passage:"""
        
        elif mode == HyDEMode.STRUCTURED:
            return f"""Write a structured document that answers: {query}

Include:
- Title
- Overview
- Key points
- Examples
- Conclusion

Document:"""
        
        elif mode == HyDEMode.MULTI_PERSPECTIVE:
            perspectives = ["technical", "practical", "theoretical"]
            perspective = perspectives[sample_idx % len(perspectives)]
            
            return f"""From a {perspective} perspective, write a passage about: {query}

Passage:"""
        
        else:
            return f"Write a detailed passage about: {query}\n\nPassage:"
    
    def generate_with_examples(
        self,
        query: str,
        examples: List[str],
        num_samples: int = 3
    ) -> List[HypotheticalDocument]:
        """
        Generate with few-shot examples.
        
        Args:
            query: User query
            examples: Example documents
            num_samples: Number to generate
            
        Returns:
            Hypothetical documents
        """
        hypotheticals = []
        
        for i in range(num_samples):
            # Use examples to guide generation
            prompt = self._create_few_shot_prompt(query, examples, i)
            
            # Generate (placeholder)
            content = self._template_generate_single(query, HyDEMode.FEW_SHOT, i)
            
            hypotheticals.append(HypotheticalDocument(
                content=content,
                query=query,
                generation_method="few_shot_examples",
                confidence=0.7
            ))
        
        return hypotheticals
    
    def _create_few_shot_prompt(
        self,
        query: str,
        examples: List[str],
        sample_idx: int
    ) -> str:
        """Create few-shot prompt with examples."""
        prompt_parts = ["Here are example documents:\n"]
        
        # Add up to 3 examples
        for i, example in enumerate(examples[:3]):
            prompt_parts.append(f"Example {i+1}: {example[:200]}...\n")
        
        prompt_parts.append(f"\nNow write a similar document for: {query}\n\nDocument:")
        
        return "\n".join(prompt_parts)
