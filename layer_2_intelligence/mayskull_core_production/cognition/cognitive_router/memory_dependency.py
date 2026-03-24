#!/usr/bin/env python3
"""
CognitiveRouter - Memory Dependency Analyzer
============================================

Analyzes memory and context requirements for tasks.

Determines:
- Memory dependency type (stateless, short_term, long_term, etc.)
- Context window requirements
- Retrieval needs
- Conversation history dependencies
"""

from typing import List, Dict, Any

from .schemas import (
    CognitiveClass,
    MemoryDependency,
    MemoryRequirements,
)


class MemoryDependencyAnalyzer:
    """
    Memory and context dependency analysis engine.
    
    Determines what contextual memory is required for task execution.
    """
    
    # Memory keywords for detection
    MEMORY_KEYWORDS = {
        "remember", "recall", "earlier", "previous", "before",
        "mentioned", "said", "discussed", "talked about", "above",
        "context", "history", "conversation", "we", "our",
    }
    
    KNOWLEDGE_KEYWORDS = {
        "know", "knowledge", "information", "data", "facts",
        "database", "search", "lookup", "find", "retrieve",
    }
    
    def analyze(
        self,
        messages: List[Dict[str, Any]],
        cognitive_class: CognitiveClass
    ) -> MemoryRequirements:
        """
        Analyze memory requirements for a request.
        
        Args:
            messages: Message history
            cognitive_class: Cognitive classification
            
        Returns:
            Memory requirements analysis
        """
        # Analyze message history depth
        conversation_length = len(messages)
        
        # Extract text content
        text_content = " ".join(
            msg.get("content", "")
            for msg in messages
        ).lower()
        
        # Determine memory dependency type
        dependency = self._classify_memory_dependency(
            text_content,
            conversation_length,
            cognitive_class
        )
        
        # Determine context window needs
        context_window_tokens = self._estimate_context_window(
            dependency,
            conversation_length
        )
        
        # Check for specific memory requirements
        requires_conversation_history = dependency in [
            MemoryDependency.SHORT_TERM,
            MemoryDependency.LONG_TERM,
            MemoryDependency.EPISODIC,
        ]
        
        requires_knowledge_base = dependency == MemoryDependency.SEMANTIC or \
            any(kw in text_content for kw in self.KNOWLEDGE_KEYWORDS)
        
        requires_episodic_memory = dependency == MemoryDependency.EPISODIC
        
        # Identify retrieval queries
        retrieval_queries = self._identify_retrieval_queries(text_content)
        
        # Determine minimum context relevance
        min_context_relevance = self._determine_min_relevance(dependency)
        
        # Confidence based on clarity of memory signals
        confidence = self._compute_confidence(text_content, conversation_length)
        
        return MemoryRequirements(
            dependency=dependency,
            context_window_tokens=context_window_tokens,
            requires_conversation_history=requires_conversation_history,
            requires_knowledge_base=requires_knowledge_base,
            requires_episodic_memory=requires_episodic_memory,
            retrieval_queries=retrieval_queries,
            min_context_relevance=min_context_relevance,
            confidence=confidence,
        )
    
    def _classify_memory_dependency(
        self,
        text: str,
        conversation_length: int,
        cognitive_class: CognitiveClass
    ) -> MemoryDependency:
        """
        Classify memory dependency type.
        
        Returns:
            Memory dependency classification
        """
        # Check for explicit memory references
        memory_signal_count = sum(
            1 for kw in self.MEMORY_KEYWORDS
            if kw in text
        )
        
        # Episodic: Explicit recall of specific events
        if memory_signal_count >= 2 or "what did i" in text or "earlier you" in text:
            return MemoryDependency.EPISODIC
        
        # Semantic: Knowledge base queries
        if cognitive_class == CognitiveClass.MEMORY or \
           any(kw in text for kw in self.KNOWLEDGE_KEYWORDS):
            return MemoryDependency.SEMANTIC
        
        # Long-term: Multi-conversation context
        if conversation_length > 20:
            return MemoryDependency.LONG_TERM
        
        # Short-term: Single conversation context
        if memory_signal_count > 0 or conversation_length > 3:
            return MemoryDependency.SHORT_TERM
        
        # Stateless: No context needed
        return MemoryDependency.STATELESS
    
    def _estimate_context_window(
        self,
        dependency: MemoryDependency,
        conversation_length: int
    ) -> int:
        """
        Estimate required context window size.
        
        Returns:
            Context window in tokens
        """
        # Base window by dependency type
        base_windows = {
            MemoryDependency.STATELESS: 2048,
            MemoryDependency.SHORT_TERM: 8192,
            MemoryDependency.LONG_TERM: 32768,
            MemoryDependency.EPISODIC: 16384,
            MemoryDependency.SEMANTIC: 4096,
        }
        
        base = base_windows.get(dependency, 8192)
        
        # Adjust by conversation length
        # Assume ~200 tokens per message
        conversation_tokens = conversation_length * 200
        
        return max(base, conversation_tokens)
    
    def _identify_retrieval_queries(self, text: str) -> List[str]:
        """
        Identify specific retrieval needs from text.
        
        Returns:
            List of retrieval query hints
        """
        queries = []
        
        # Look for explicit questions about past information
        if "what did" in text:
            queries.append("Recall previous statements")
        
        if "when did" in text:
            queries.append("Retrieve temporal information")
        
        if "earlier" in text or "previous" in text or "before" in text:
            queries.append("Access conversation history")
        
        if any(kw in text for kw in ["data", "information", "facts", "knowledge"]):
            queries.append("Knowledge base lookup")
        
        return queries
    
    def _determine_min_relevance(self, dependency: MemoryDependency) -> float:
        """
        Determine minimum context relevance threshold.
        
        Returns:
            Minimum relevance (0.0 - 1.0)
        """
        # Higher memory dependency = higher relevance needed
        relevance_thresholds = {
            MemoryDependency.STATELESS: 0.0,
            MemoryDependency.SHORT_TERM: 0.6,
            MemoryDependency.LONG_TERM: 0.7,
            MemoryDependency.EPISODIC: 0.8,
            MemoryDependency.SEMANTIC: 0.75,
        }
        
        return relevance_thresholds.get(dependency, 0.6)
    
    def _compute_confidence(self, text: str, conversation_length: int) -> float:
        """
        Compute memory dependency confidence.
        
        Returns:
            Confidence (0.0 - 1.0)
        """
        # Clear memory signals = higher confidence
        memory_signal_count = sum(
            1 for kw in self.MEMORY_KEYWORDS
            if kw in text
        )
        
        if memory_signal_count >= 3:
            return 0.90
        elif memory_signal_count >= 1:
            return 0.85
        elif conversation_length > 5:
            return 0.80
        else:
            return 0.75


__all__ = ["MemoryDependencyAnalyzer"]
