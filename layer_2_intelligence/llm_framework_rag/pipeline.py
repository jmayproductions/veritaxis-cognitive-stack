"""
RAG Pipeline - End-to-End Retrieval-Augmented Generation.

Provides a complete RAG pipeline with:
- Query processing
- Context retrieval
- Prompt construction
- LLM generation
- Citation tracking
- Response post-processing

Extracted from: llm_logic/pdf_rag_integration.py, llm_logic/retrieval_augmentation.py
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class RAGConfig:
    """Configuration for RAG pipeline."""
    
    # Retrieval settings
    retrieval_top_k: int = 5
    min_relevance_score: float = 0.3
    max_context_tokens: int = 4000
    
    # Prompt settings
    system_prompt: str = """You are a helpful assistant that answers questions based on the provided context.
Always cite your sources using [Source N] format when referencing information from the context.
If the context doesn't contain relevant information, say so clearly."""
    
    context_template: str = """Context:
{context}

Question: {question}

Answer:"""
    
    # Generation settings
    model: str = "gpt-4o-mini"
    temperature: float = 0.7
    max_tokens: int = 1024
    
    # Post-processing
    include_citations: bool = True
    include_sources: bool = True


@dataclass
class SourceCitation:
    """Citation reference for a source."""
    
    index: int
    source: str
    content_preview: str
    relevance_score: float
    chunk_index: Optional[int] = None


@dataclass
class RAGResponse:
    """Response from RAG pipeline."""
    
    answer: str
    sources: List[SourceCitation] = field(default_factory=list)
    
    # Metadata
    query: str = ""
    model: str = ""
    
    # Performance
    retrieval_time_ms: float = 0
    generation_time_ms: float = 0
    total_time_ms: float = 0
    
    # Context info
    context_tokens: int = 0
    retrieved_chunks: int = 0
    
    def get_sources_summary(self) -> str:
        """Get formatted sources summary."""
        if not self.sources:
            return "No sources cited."
        
        lines = ["Sources:"]
        for src in self.sources:
            lines.append(f"  [{src.index}] {src.source} (relevance: {src.relevance_score:.2f})")
        
        return "\n".join(lines)


class RAGPipeline:
    """
    End-to-end RAG pipeline.
    
    Combines retrieval and generation into a single, easy-to-use interface.
    Handles context construction, prompt formatting, and citation tracking.
    
    Example:
        pipeline = RAGPipeline(
            retriever=retriever,
            llm_gateway=gateway,
            config=RAGConfig(retrieval_top_k=5),
        )
        
        response = await pipeline.query("What are the benefits of RAG?")
        
        print(response.answer)
        print(response.get_sources_summary())
    """
    
    def __init__(
        self,
        retriever: Any,  # Retriever
        llm_gateway: Any,  # LLMGateway
        config: Optional[RAGConfig] = None,
        pre_processor: Optional[Callable[[str], str]] = None,
        post_processor: Optional[Callable[[str], str]] = None,
    ):
        self.retriever = retriever
        self.llm_gateway = llm_gateway
        self.config = config or RAGConfig()
        self.pre_processor = pre_processor
        self.post_processor = post_processor
        
        logger.info("RAG pipeline initialized")
    
    async def query(
        self,
        question: str,
        filter: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> RAGResponse:
        """
        Execute RAG query.
        
        Args:
            question: User's question
            filter: Metadata filter for retrieval
            **kwargs: Additional generation options
        
        Returns:
            RAGResponse with answer and sources
        """
        import time
        start_time = time.time()
        
        # Pre-process question
        if self.pre_processor:
            question = self.pre_processor(question)
        
        # 1. Retrieve relevant documents
        retrieval_start = time.time()
        retrieval_results = await self.retriever.retrieve(
            query=question,
            top_k=self.config.retrieval_top_k,
            filter=filter,
        )
        retrieval_time = (time.time() - retrieval_start) * 1000
        
        # Filter by relevance score
        relevant_results = [
            r for r in retrieval_results
            if r.score >= self.config.min_relevance_score
        ]
        
        if not relevant_results:
            return RAGResponse(
                answer="I couldn't find any relevant information to answer your question.",
                query=question,
                retrieval_time_ms=retrieval_time,
                total_time_ms=(time.time() - start_time) * 1000,
            )
        
        # 2. Build context
        context, sources = self._build_context(relevant_results)
        
        # 3. Construct prompt
        user_prompt = self.config.context_template.format(
            context=context,
            question=question,
        )
        
        # 4. Generate response
        generation_start = time.time()
        
        messages = [
            {"role": "system", "content": self.config.system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        
        response = await self.llm_gateway.complete(
            messages=messages,
            model=kwargs.get("model", self.config.model),
            temperature=kwargs.get("temperature", self.config.temperature),
            max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
        )
        
        generation_time = (time.time() - generation_start) * 1000
        
        # 5. Post-process answer
        answer = response.content
        if self.post_processor:
            answer = self.post_processor(answer)
        
        total_time = (time.time() - start_time) * 1000
        
        return RAGResponse(
            answer=answer,
            sources=sources,
            query=question,
            model=response.model,
            retrieval_time_ms=retrieval_time,
            generation_time_ms=generation_time,
            total_time_ms=total_time,
            context_tokens=response.prompt_tokens,
            retrieved_chunks=len(relevant_results),
        )
    
    def _build_context(
        self,
        results: List[Any],  # List[RetrievalResult]
    ) -> tuple[str, List[SourceCitation]]:
        """
        Build context string and source citations from retrieval results.
        
        Returns:
            Tuple of (context_string, source_citations)
        """
        context_parts = []
        sources = []
        char_count = 0
        max_chars = self.config.max_context_tokens * 4  # Rough char estimate
        
        for i, result in enumerate(results, 1):
            content = result.content
            
            # Check if adding this would exceed limit
            if char_count + len(content) > max_chars:
                # Truncate or skip
                remaining = max_chars - char_count
                if remaining > 200:  # Worth including truncated
                    content = content[:remaining] + "..."
                else:
                    break
            
            # Add to context with source marker
            source_marker = f"[Source {i}]"
            context_parts.append(f"{source_marker}\n{content}\n")
            
            # Create citation
            source_name = result.source or f"Document {i}"
            sources.append(SourceCitation(
                index=i,
                source=source_name,
                content_preview=content[:150] + "..." if len(content) > 150 else content,
                relevance_score=result.score,
                chunk_index=result.chunk_index,
            ))
            
            char_count += len(content)
        
        context = "\n".join(context_parts)
        
        return context, sources
    
    async def query_with_history(
        self,
        question: str,
        history: List[Dict[str, str]],
        filter: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> RAGResponse:
        """
        Execute RAG query with conversation history.
        
        Args:
            question: Current question
            history: List of {"role": "user/assistant", "content": "..."} dicts
            filter: Metadata filter for retrieval
            **kwargs: Additional generation options
        
        Returns:
            RAGResponse with answer and sources
        """
        import time
        start_time = time.time()
        
        # Retrieve with current question
        retrieval_start = time.time()
        retrieval_results = await self.retriever.retrieve(
            query=question,
            top_k=self.config.retrieval_top_k,
            filter=filter,
        )
        retrieval_time = (time.time() - retrieval_start) * 1000
        
        # Filter by relevance
        relevant_results = [
            r for r in retrieval_results
            if r.score >= self.config.min_relevance_score
        ]
        
        # Build context
        if relevant_results:
            context, sources = self._build_context(relevant_results)
            context_message = f"Context from knowledge base:\n{context}"
        else:
            context_message = "No relevant context found in the knowledge base."
            sources = []
        
        # Build messages with history
        messages = [
            {"role": "system", "content": self.config.system_prompt},
        ]
        
        # Add conversation history
        for msg in history:
            messages.append(msg)
        
        # Add current question with context
        user_message = f"{context_message}\n\nQuestion: {question}"
        messages.append({"role": "user", "content": user_message})
        
        # Generate response
        generation_start = time.time()
        response = await self.llm_gateway.complete(
            messages=messages,
            model=kwargs.get("model", self.config.model),
            temperature=kwargs.get("temperature", self.config.temperature),
            max_tokens=kwargs.get("max_tokens", self.config.max_tokens),
        )
        generation_time = (time.time() - generation_start) * 1000
        
        return RAGResponse(
            answer=response.content,
            sources=sources,
            query=question,
            model=response.model,
            retrieval_time_ms=retrieval_time,
            generation_time_ms=generation_time,
            total_time_ms=(time.time() - start_time) * 1000,
            retrieved_chunks=len(relevant_results),
        )
    
    async def index_documents(
        self,
        documents: List[Dict[str, Any]],
        chunker: Any,  # TextChunker
        content_key: str = "content",
    ) -> int:
        """
        Index documents into the retrieval system.
        
        Args:
            documents: List of document dictionaries
            chunker: TextChunker instance
            content_key: Key for content in documents
        
        Returns:
            Number of chunks indexed
        """
        # Chunk documents
        chunks = chunker.chunk_documents(documents, content_key=content_key)
        
        # Convert to vector store format
        texts = [chunk.content for chunk in chunks]
        metadatas = [
            {
                "source": chunk.source,
                "chunk_index": chunk.index,
                **chunk.metadata,
            }
            for chunk in chunks
        ]
        ids = [f"chunk_{chunk.source}_{chunk.index}" for chunk in chunks]
        
        # Index in vector store
        await self.retriever.vector_store.add_texts(
            texts=texts,
            embedding_manager=self.retriever.embedding_manager,
            ids=ids,
            metadata=metadatas,
        )
        
        logger.info(f"Indexed {len(chunks)} chunks from {len(documents)} documents")
        return len(chunks)


class ConversationalRAG:
    """
    Conversational RAG with memory and context management.
    
    Maintains conversation state and intelligently manages
    context window across turns.
    """
    
    def __init__(
        self,
        pipeline: RAGPipeline,
        max_history_turns: int = 10,
    ):
        self.pipeline = pipeline
        self.max_history_turns = max_history_turns
        self.history: List[Dict[str, str]] = []
    
    async def chat(
        self,
        message: str,
        filter: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> RAGResponse:
        """
        Send a chat message and get RAG-augmented response.
        
        Args:
            message: User message
            filter: Metadata filter for retrieval
            **kwargs: Additional options
        
        Returns:
            RAGResponse with answer and sources
        """
        # Query with history
        response = await self.pipeline.query_with_history(
            question=message,
            history=self.history,
            filter=filter,
            **kwargs,
        )
        
        # Update history
        self.history.append({"role": "user", "content": message})
        self.history.append({"role": "assistant", "content": response.answer})
        
        # Trim history if too long
        if len(self.history) > self.max_history_turns * 2:
            self.history = self.history[-(self.max_history_turns * 2):]
        
        return response
    
    def clear_history(self) -> None:
        """Clear conversation history."""
        self.history.clear()
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get current conversation history."""
        return self.history.copy()


__all__ = [
    "RAGPipeline",
    "ConversationalRAG",
    "RAGConfig",
    "RAGResponse",
    "SourceCitation",
]
