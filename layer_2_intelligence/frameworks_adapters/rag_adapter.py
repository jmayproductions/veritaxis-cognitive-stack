"""
RAG Pipeline Integration Adapter

Wires S_TIER_LLM_CORE RAG pipeline into agent workflows for
context-aware, retrieval-augmented generation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Protocol, TYPE_CHECKING
from functools import wraps
import asyncio

if TYPE_CHECKING:
    from S_TIER_LLM_CORE.rag.rag_pipeline import RAGPipeline, RAGConfig, RAGResponse
    from S_TIER_LLM_CORE.rag.indexer import Document
    from S_TIER_LLM_CORE.agents.base import BaseAgent


# ═══════════════════════════════════════════════════════════════════════════════
# PROTOCOLS
# ═══════════════════════════════════════════════════════════════════════════════

class RAGCapable(Protocol):
    """Protocol for RAG-capable components."""
    async def query(self, question: str) -> Any: ...
    async def index_document(self, document: Any) -> None: ...


class AgentProtocol(Protocol):
    """Protocol for agents."""
    async def process(self, input: Any) -> Any: ...


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class RAGContext:
    """Context from RAG retrieval."""
    retrieved_chunks: List[Dict[str, Any]]
    relevance_scores: List[float]
    sources: List[str]
    context_text: str
    query: str
    
    @property
    def has_context(self) -> bool:
        return len(self.retrieved_chunks) > 0
    
    @property
    def top_source(self) -> Optional[str]:
        return self.sources[0] if self.sources else None


@dataclass
class RAGConfig:
    """Configuration for RAG integration."""
    auto_retrieve: bool = True
    min_relevance: float = 0.5
    max_chunks: int = 5
    include_sources: bool = True
    fallback_on_no_results: bool = True
    context_injection_mode: str = "prepend"  # prepend, append, replace
    cache_results: bool = True
    cache_ttl_seconds: int = 300


@dataclass
class EnhancedResponse:
    """Agent response enhanced with RAG context."""
    original_response: Any
    rag_context: Optional[RAGContext]
    sources_used: List[str]
    retrieval_time_ms: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "response": self.original_response,
            "sources": self.sources_used,
            "context": self.rag_context.context_text if self.rag_context else None,
            "retrieval_time_ms": self.retrieval_time_ms,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# RAG ADAPTER
# ═══════════════════════════════════════════════════════════════════════════════

class RAGAdapter:
    """
    Adapts RAG pipeline for seamless agent integration.
    
    Features:
    - Automatic context retrieval
    - Source tracking
    - Multi-index support
    - Caching
    
    Example:
        adapter = RAGAdapter(rag_pipeline)
        enhanced_agent = adapter.wrap(base_agent)
        response = await enhanced_agent.process("What is X?")
    """
    
    def __init__(
        self,
        rag_pipeline: Optional[RAGCapable] = None,
        config: Optional[RAGConfig] = None,
    ):
        self._pipeline = rag_pipeline
        self._config = config or RAGConfig()
        self._cache: Dict[str, RAGContext] = {}
        self._indexes: Dict[str, RAGCapable] = {}
        
        if rag_pipeline:
            self._indexes["default"] = rag_pipeline
    
    def add_index(self, name: str, pipeline: RAGCapable) -> None:
        """Add a named index for multi-source retrieval."""
        self._indexes[name] = pipeline
    
    async def retrieve(
        self,
        query: str,
        index_name: str = "default",
    ) -> RAGContext:
        """
        Retrieve relevant context for a query.
        
        Args:
            query: The user's question
            index_name: Which index to search
            
        Returns:
            RAGContext with retrieved information
        """
        import time
        start = time.perf_counter()
        
        # Check cache
        cache_key = f"{index_name}:{query}"
        if self._config.cache_results and cache_key in self._cache:
            return self._cache[cache_key]
        
        pipeline = self._indexes.get(index_name)
        if not pipeline:
            return RAGContext(
                retrieved_chunks=[],
                relevance_scores=[],
                sources=[],
                context_text="",
                query=query,
            )
        
        try:
            response = await pipeline.query(query)
            
            # Extract from response
            chunks = []
            scores = []
            sources = []
            
            if hasattr(response, 'retrieval_results'):
                for result in response.retrieval_results:
                    if hasattr(result, 'score') and result.score >= self._config.min_relevance:
                        chunks.append({
                            "content": getattr(result, 'content', str(result)),
                            "source": getattr(result, 'source', "unknown"),
                            "score": result.score,
                        })
                        scores.append(result.score)
                        if hasattr(result, 'source'):
                            sources.append(result.source)
            
            context = RAGContext(
                retrieved_chunks=chunks[:self._config.max_chunks],
                relevance_scores=scores[:self._config.max_chunks],
                sources=list(set(sources)),
                context_text=getattr(response, 'context_used', ''),
                query=query,
            )
            
            # Cache
            if self._config.cache_results:
                self._cache[cache_key] = context
            
            return context
            
        except Exception as e:
            return RAGContext(
                retrieved_chunks=[],
                relevance_scores=[],
                sources=[],
                context_text="",
                query=query,
            )
    
    async def index_document(
        self,
        document: Any,
        index_name: str = "default",
    ) -> bool:
        """Add a document to an index."""
        pipeline = self._indexes.get(index_name)
        if not pipeline:
            return False
        
        try:
            await pipeline.index_document(document)
            return True
        except Exception:
            return False
    
    def wrap(
        self,
        agent: AgentProtocol,
        config: Optional[RAGConfig] = None,
    ) -> "RAGEnhancedAgent":
        """
        Wrap an agent with automatic RAG context retrieval.
        
        Args:
            agent: The base agent to enhance
            config: Optional override config
            
        Returns:
            RAGEnhancedAgent with retrieval capabilities
        """
        return RAGEnhancedAgent(
            base_agent=agent,
            adapter=self,
            config=config or self._config,
        )
    
    def clear_cache(self) -> None:
        """Clear the retrieval cache."""
        self._cache.clear()


# ═══════════════════════════════════════════════════════════════════════════════
# RAG ENHANCED AGENT
# ═══════════════════════════════════════════════════════════════════════════════

class RAGEnhancedAgent:
    """
    Agent enhanced with automatic RAG context retrieval.
    
    Before processing, automatically retrieves relevant context
    and injects it into the agent's input.
    """
    
    def __init__(
        self,
        base_agent: AgentProtocol,
        adapter: RAGAdapter,
        config: RAGConfig,
    ):
        self._agent = base_agent
        self._adapter = adapter
        self._config = config
        self._last_context: Optional[RAGContext] = None
    
    async def process(
        self,
        input: Any,
        skip_rag: bool = False,
        index_name: str = "default",
    ) -> EnhancedResponse:
        """
        Process input with automatic RAG enhancement.
        
        Args:
            input: The user's input/query
            skip_rag: If True, bypass retrieval
            index_name: Which index to use
            
        Returns:
            EnhancedResponse with context and sources
        """
        import time
        
        start = time.perf_counter()
        rag_context = None
        
        if not skip_rag and self._config.auto_retrieve:
            # Extract query from input
            query = self._extract_query(input)
            rag_context = await self._adapter.retrieve(query, index_name)
            self._last_context = rag_context
            
            # Inject context if found
            if rag_context.has_context:
                input = self._inject_context(input, rag_context)
        
        retrieval_time = (time.perf_counter() - start) * 1000
        
        # Process with enhanced input
        response = await self._agent.process(input)
        
        return EnhancedResponse(
            original_response=response,
            rag_context=rag_context,
            sources_used=rag_context.sources if rag_context else [],
            retrieval_time_ms=retrieval_time,
        )
    
    def _extract_query(self, input: Any) -> str:
        """Extract query string from input."""
        if isinstance(input, str):
            return input
        if isinstance(input, dict):
            return input.get("query", input.get("message", str(input)))
        return str(input)
    
    def _inject_context(self, input: Any, context: RAGContext) -> Any:
        """Inject RAG context into input."""
        context_block = f"\n\n[Retrieved Context]\n{context.context_text}\n[End Context]\n\n"
        
        if self._config.context_injection_mode == "prepend":
            if isinstance(input, str):
                return context_block + input
            elif isinstance(input, dict):
                input["_rag_context"] = context.context_text
                return input
        
        elif self._config.context_injection_mode == "append":
            if isinstance(input, str):
                return input + context_block
            elif isinstance(input, dict):
                input["_rag_context"] = context.context_text
                return input
        
        return input
    
    @property
    def last_context(self) -> Optional[RAGContext]:
        """Get the last retrieved context."""
        return self._last_context
    
    async def index_document(
        self,
        document: Any,
        index_name: str = "default",
    ) -> bool:
        """Convenience method to index documents."""
        return await self._adapter.index_document(document, index_name)


# ═══════════════════════════════════════════════════════════════════════════════
# DECORATORS
# ═══════════════════════════════════════════════════════════════════════════════

def with_rag(
    adapter: RAGAdapter,
    index_name: str = "default",
):
    """
    Decorator to add RAG context to any async function.
    
    Example:
        @with_rag(rag_adapter)
        async def answer(query: str, rag_context: RAGContext = None):
            # rag_context is automatically injected
            return generate_answer(query, rag_context.context_text)
    """
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract query from first positional arg or 'query' kwarg
            query = kwargs.get("query") or (args[0] if args else "")
            context = await adapter.retrieve(str(query), index_name)
            kwargs["rag_context"] = context
            return await func(*args, **kwargs)
        return wrapper
    return decorator


# ═══════════════════════════════════════════════════════════════════════════════
# FACTORY
# ═══════════════════════════════════════════════════════════════════════════════

def create_rag_agent(
    base_agent: AgentProtocol,
    rag_pipeline: RAGCapable,
    auto_retrieve: bool = True,
    max_chunks: int = 5,
) -> RAGEnhancedAgent:
    """
    Quick factory for creating RAG-enhanced agents.
    
    Args:
        base_agent: The agent to enhance
        rag_pipeline: The RAG pipeline to use
        auto_retrieve: Auto-retrieve on every query
        max_chunks: Maximum context chunks
        
    Returns:
        RAGEnhancedAgent ready to use
    """
    config = RAGConfig(
        auto_retrieve=auto_retrieve,
        max_chunks=max_chunks,
    )
    adapter = RAGAdapter(rag_pipeline, config)
    return adapter.wrap(base_agent)


__all__ = [
    "RAGAdapter",
    "RAGEnhancedAgent",
    "RAGConfig",
    "RAGContext",
    "EnhancedResponse",
    "with_rag",
    "create_rag_agent",
]
