# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - RAG Pipeline
# ═══════════════════════════════════════════════════════════════════════════════
# Complete RAG pipeline combining retrieval and generation.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseModule,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreException,
)
from ..providers import BaseProvider, ChatRequest, Message
from .indexer import DocumentIndexer, Document, Chunk
from .retriever import Retriever, RetrievalConfig, RetrievalResult


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class RAGConfig:
    """Configuration for RAG pipeline."""
    retrieval_config: RetrievalConfig = field(default_factory=RetrievalConfig)
    include_sources: bool = True
    max_context_length: int = 4000  # tokens
    system_prompt: str = """You are a helpful AI assistant. Answer questions based on the provided context.

Context:
{context}

If the context doesn't contain relevant information, say so clearly.
Always cite your sources when referencing specific information from the context."""
    
    model: Optional[str] = None
    temperature: float = 0.3


@dataclass
class RAGResponse:
    """Response from RAG pipeline."""
    answer: str
    sources: List[Dict[str, Any]]
    context_used: str
    retrieval_results: List[RetrievalResult]


# ═══════════════════════════════════════════════════════════════════════════════
# RAG PIPELINE
# ═══════════════════════════════════════════════════════════════════════════════

class RAGPipeline(BaseModule[str, RAGResponse]):
    """
    Complete RAG pipeline.
    
    Combines:
    - Document indexing
    - Semantic retrieval
    - Context synthesis
    - LLM generation
    
    Example:
        pipeline = RAGPipeline(
            provider=openai_provider,
            embedder=embedding_func,
        )
        
        async with pipeline.lifecycle() as rag:
            # Index documents
            await rag.index_document(Document.create(
                content="Machine learning is...",
                title="ML Guide"
            ))
            
            # Query
            response = await rag.query("What is machine learning?")
            print(response.answer)
    """
    
    MODULE_NAME: ClassVar[str] = "RAGPipeline"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"rag", "pipeline"}
    
    def __init__(
        self,
        provider: BaseProvider,
        embedder: Optional[Any] = None,
        config: Optional[RAGConfig] = None,
        **kwargs,
    ):
        """
        Initialize the RAG pipeline.
        
        Args:
            provider: LLM provider for generation
            embedder: Embedding function
            config: RAG configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._provider = provider
        self._embedder = embedder
        self._config = config or RAGConfig()
        
        # Initialize components
        self._indexer = DocumentIndexer(embedder=embedder)
        self._retriever = Retriever(
            embedder=embedder,
            config=self._config.retrieval_config,
        )
    
    def set_embedder(self, embedder: Any) -> None:
        """Set the embedding function for all components."""
        self._embedder = embedder
        self._indexer.set_embedder(embedder)
        self._retriever.set_embedder(embedder)
    
    async def _on_initialize(self) -> None:
        """Initialize components."""
        await self._indexer.initialize()
        await self._retriever.initialize()
        
        if hasattr(self._provider, 'initialize'):
            await self._provider.initialize()
    
    async def _on_shutdown(self) -> None:
        """Shutdown components."""
        await self._indexer.shutdown()
        await self._retriever.shutdown()
        
        if hasattr(self._provider, 'shutdown'):
            await self._provider.shutdown()
    
    async def index_document(
        self,
        document: Document,
    ) -> Result[List[Chunk], Exception]:
        """
        Index a document for retrieval.
        
        Args:
            document: Document to index
            
        Returns:
            Result containing chunks or error
        """
        result = await self._indexer.process(document)
        
        if result.is_ok():
            self._retriever.add_chunks(result.value)
        
        return result
    
    async def index_documents(
        self,
        documents: List[Document],
    ) -> Result[int, Exception]:
        """
        Index multiple documents.
        
        Args:
            documents: Documents to index
            
        Returns:
            Result containing count of indexed documents
        """
        count = 0
        for doc in documents:
            result = await self.index_document(doc)
            if result.is_ok():
                count += 1
        
        return Ok(count)
    
    async def query(
        self,
        question: str,
        config: Optional[RAGConfig] = None,
    ) -> Result[RAGResponse, Exception]:
        """
        Query the RAG system.
        
        Args:
            question: User question
            config: Optional override config
            
        Returns:
            Result containing RAG response or error
        """
        cfg = config or self._config
        
        try:
            # Retrieve relevant context
            retrieval_result = await self._retriever.search(
                question,
                cfg.retrieval_config,
            )
            
            if retrieval_result.is_err():
                return Err(retrieval_result.error)
            
            results = retrieval_result.value
            
            # Build context
            context_parts = []
            sources = []
            total_tokens = 0
            
            for result in results:
                chunk_tokens = len(result.chunk.content) // 4  # Rough estimate
                
                if total_tokens + chunk_tokens > cfg.max_context_length:
                    break
                
                context_parts.append(
                    f"[Source {len(sources) + 1}]: {result.chunk.content}"
                )
                
                sources.append({
                    "chunk_id": result.chunk.id,
                    "document_id": result.chunk.document_id,
                    "score": result.score,
                    "content_preview": result.chunk.content[:200] + "...",
                    **result.chunk.metadata,
                })
                
                total_tokens += chunk_tokens
            
            context = "\n\n".join(context_parts)
            
            # Generate response
            system_prompt = cfg.system_prompt.format(context=context)
            
            messages = [
                Message(role="system", content=system_prompt),
                Message(role="user", content=question),
            ]
            
            request = ChatRequest(
                messages=messages,
                model=cfg.model,
                temperature=cfg.temperature,
            )
            
            chat_result = await self._provider.chat(request)
            
            if chat_result.is_err():
                return Err(chat_result.error)
            
            answer = chat_result.value.content
            
            # Build response
            response = RAGResponse(
                answer=answer,
                sources=sources if cfg.include_sources else [],
                context_used=context,
                retrieval_results=results,
            )
            
            await self._emit_event("rag_query_completed", {
                "question_length": len(question),
                "sources_used": len(sources),
                "answer_length": len(answer),
            })
            
            return Ok(response)
            
        except Exception as e:
            return Err(CoreException(f"RAG query failed: {e}", cause=e))
    
    async def _execute(
        self,
        input: str,
        context: ExecutionContext,
    ) -> Result[RAGResponse, Exception]:
        """Execute via BaseModule interface."""
        return await self.query(input)
