"""
LLM-Enhanced Thinking Module Base Classes

This module provides base classes that enhance ThinkingModule with LLM capabilities,
allowing thinking modules to leverage large language models for reasoning.
"""

from abc import abstractmethod
from typing import Dict, List, Any, Optional, AsyncIterator
from dataclasses import dataclass, field
import asyncio
import sys
import os

# Add LLM_FRAMEWORK to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'LLM_FRAMEWORK'))

from ..core.base import ThinkingModule, ThinkingOutput, BeliefState, Contradiction

# Import LLM Framework components
try:
    from llm import LLMGateway, GatewayConfig, Message
    from llm.providers import LLMProvider
    from embeddings import EmbeddingManager, EmbeddingConfig
    from rag import RAGPipeline, RAGConfig
    from vectorstore import ChromaVectorStore
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False


@dataclass
class LLMThinkingConfig:
    """Configuration for LLM-enhanced thinking modules."""
    provider: str = "openai"
    model: str = "gpt-4o-mini"
    temperature: float = 0.7
    max_tokens: int = 1000
    enable_streaming: bool = False
    enable_rag: bool = False
    rag_collection: str = "thinking_knowledge"
    embedding_model: str = "all-MiniLM-L6-v2"
    system_prompt: Optional[str] = None


class LLMThinkingModule(ThinkingModule):
    """
    Base class for LLM-enhanced thinking modules.
    
    Extends ThinkingModule with:
    - LLM-powered reasoning
    - Embedding-based belief similarity
    - RAG for knowledge-grounded thinking
    - Streaming responses
    """
    
    def __init__(
        self,
        name: str,
        llm_config: Optional[LLMThinkingConfig] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize the LLM-enhanced thinking module.
        
        Args:
            name: Name of the thinking module
            llm_config: LLM-specific configuration
            config: General module configuration
        """
        super().__init__(name, config)
        
        if not LLM_AVAILABLE:
            raise ImportError(
                "LLM_FRAMEWORK not available. Please ensure it's installed."
            )
        
        self.llm_config = llm_config or LLMThinkingConfig()
        self._gateway: Optional[LLMGateway] = None
        self._embedding_manager: Optional[EmbeddingManager] = None
        self._rag_pipeline: Optional[RAGPipeline] = None
        self._context_buffer: List[str] = []
        self._conversation_history: List[Message] = []
        
    def _initialize_parameters(self) -> Dict[str, float]:
        """Initialize LLM-specific parameters."""
        return {
            "llm_confidence_weight": 0.7,
            "embedding_similarity_threshold": 0.75,
            "rag_context_weight": 0.5,
            "temperature_scaling": 1.0,
        }
    
    @property
    def gateway(self) -> LLMGateway:
        """Lazy-load LLM gateway."""
        if self._gateway is None:
            gateway_config = GatewayConfig(
                default_provider=self.llm_config.provider,
                default_model=self.llm_config.model,
                enable_caching=True,
                enable_cost_tracking=True,
            )
            self._gateway = LLMGateway(config=gateway_config)
        return self._gateway
    
    @property
    def embedding_manager(self) -> EmbeddingManager:
        """Lazy-load embedding manager."""
        if self._embedding_manager is None:
            embed_config = EmbeddingConfig(
                provider="sentence-transformers",
                model_name=self.llm_config.embedding_model,
                cache_enabled=True,
            )
            self._embedding_manager = EmbeddingManager(embed_config)
        return self._embedding_manager
    
    def _get_system_prompt(self) -> str:
        """Get the system prompt for this thinking module."""
        if self.llm_config.system_prompt:
            return self.llm_config.system_prompt
        
        return f"""You are a {self.name} reasoning system. Your task is to analyze 
information using {self.name.lower()} methodology and produce structured insights.

When reasoning:
1. Identify key claims and beliefs in the input
2. Analyze them through the lens of {self.name.lower()}
3. Detect contradictions or tensions
4. Generate confidence scores (0.0 to 1.0) for each belief
5. Provide clear, actionable insights

Always structure your reasoning clearly and cite evidence for your conclusions."""

    def ingest(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """
        Ingest input data using LLM for understanding.
        
        Args:
            input_data: The input to process (text, data, beliefs, etc.)
            context: Additional context information
        """
        # Convert input to text if needed
        if isinstance(input_data, str):
            text = input_data
        elif isinstance(input_data, dict):
            text = str(input_data)
        else:
            text = str(input_data)
        
        self._context_buffer.append(text)
        
        # Add context
        if context:
            for key, value in context.items():
                self._context_buffer.append(f"{key}: {value}")
        
        # Add to conversation history
        self._conversation_history.append(
            Message(role="user", content=text)
        )
    
    async def _llm_reason(self, prompt: str) -> str:
        """
        Use LLM for reasoning.
        
        Args:
            prompt: The reasoning prompt
            
        Returns:
            LLM response content
        """
        messages = [
            Message(role="system", content=self._get_system_prompt()),
            *self._conversation_history,
            Message(role="user", content=prompt),
        ]
        
        response = await self.gateway.complete(
            messages=messages,
            model=self.llm_config.model,
            temperature=self.llm_config.temperature,
            max_tokens=self.llm_config.max_tokens,
        )
        
        return response.content
    
    async def _llm_stream(self, prompt: str) -> AsyncIterator[str]:
        """
        Stream LLM reasoning.
        
        Args:
            prompt: The reasoning prompt
            
        Yields:
            Token chunks from the LLM
        """
        messages = [
            Message(role="system", content=self._get_system_prompt()),
            *self._conversation_history,
            Message(role="user", content=prompt),
        ]
        
        async for chunk in self.gateway.stream(
            messages=messages,
            model=self.llm_config.model,
            temperature=self.llm_config.temperature,
        ):
            yield chunk
    
    async def _compute_belief_similarity(
        self,
        belief1: str,
        belief2: str
    ) -> float:
        """
        Compute semantic similarity between two beliefs.
        
        Args:
            belief1: First belief text
            belief2: Second belief text
            
        Returns:
            Cosine similarity score
        """
        emb1 = await self.embedding_manager.embed(belief1)
        emb2 = await self.embedding_manager.embed(belief2)
        return self.embedding_manager.similarity(emb1, emb2)
    
    async def _detect_contradictions(
        self,
        beliefs: Dict[str, BeliefState]
    ) -> List[Contradiction]:
        """
        Use embeddings and LLM to detect contradictions.
        
        Args:
            beliefs: Dictionary of belief states
            
        Returns:
            List of detected contradictions
        """
        contradictions = []
        belief_list = list(beliefs.values())
        
        for i, belief_a in enumerate(belief_list):
            for belief_b in belief_list[i+1:]:
                # Quick similarity check
                similarity = await self._compute_belief_similarity(
                    belief_a.claim, belief_b.claim
                )
                
                # High similarity might indicate contradiction or agreement
                if similarity > 0.6:
                    # Use LLM to determine if it's a contradiction
                    prompt = f"""Analyze these two beliefs for contradiction:

Belief A: {belief_a.claim} (confidence: {belief_a.confidence})
Belief B: {belief_b.claim} (confidence: {belief_b.confidence})

Are these beliefs contradictory? If yes, rate severity 0.0-1.0.
Respond with JSON: {{"contradictory": true/false, "severity": 0.0-1.0, "explanation": "..."}}"""

                    response = await self._llm_reason(prompt)
                    
                    # Parse response (simplified)
                    if "true" in response.lower() and "contradictory" in response.lower():
                        # Extract severity (simplified parsing)
                        severity = 0.5  # Default
                        if "severity" in response:
                            try:
                                import re
                                match = re.search(r'"severity":\s*([\d.]+)', response)
                                if match:
                                    severity = float(match.group(1))
                            except:
                                pass
                        
                        contradictions.append(Contradiction(
                            belief_a=belief_a.claim,
                            belief_b=belief_b.claim,
                            severity=severity,
                            explanation=f"LLM-detected contradiction (similarity: {similarity:.2f})"
                        ))
        
        return contradictions
    
    @abstractmethod
    async def reason_async(self) -> ThinkingOutput:
        """
        Perform LLM-enhanced reasoning (async version).
        
        Subclasses must implement this to define their specific
        thinking methodology using LLM capabilities.
        
        Returns:
            ThinkingOutput containing belief updates, contradictions, and insights
        """
        pass
    
    def reason(self) -> ThinkingOutput:
        """
        Synchronous wrapper for async reasoning.
        
        Returns:
            ThinkingOutput containing belief updates, contradictions, and insights
        """
        return asyncio.run(self.reason_async())
    
    def clear_history(self) -> None:
        """Clear conversation history and context."""
        self._context_buffer.clear()
        self._conversation_history.clear()
    
    def export(self) -> Dict[str, Any]:
        """Export module state including LLM metadata."""
        base_export = super().export() if hasattr(super(), 'export') else {}
        return {
            **base_export,
            "name": self.name,
            "beliefs": {k: v.to_dict() for k, v in self.beliefs.items()},
            "parameters": self.parameters,
            "llm_config": {
                "provider": self.llm_config.provider,
                "model": self.llm_config.model,
                "temperature": self.llm_config.temperature,
            },
            "context_size": len(self._context_buffer),
            "conversation_turns": len(self._conversation_history),
        }


class RAGThinkingModule(LLMThinkingModule):
    """
    Thinking module enhanced with RAG (Retrieval-Augmented Generation).
    
    Uses a vector store of knowledge to ground reasoning in retrieved context.
    """
    
    def __init__(
        self,
        name: str,
        knowledge_base_path: Optional[str] = None,
        llm_config: Optional[LLMThinkingConfig] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize RAG-enhanced thinking module.
        
        Args:
            name: Module name
            knowledge_base_path: Path to knowledge base directory
            llm_config: LLM configuration
            config: General configuration
        """
        if llm_config is None:
            llm_config = LLMThinkingConfig(enable_rag=True)
        else:
            llm_config.enable_rag = True
            
        super().__init__(name, llm_config, config)
        
        self.knowledge_base_path = knowledge_base_path
        self._vector_store: Optional[ChromaVectorStore] = None
    
    @property
    def vector_store(self) -> ChromaVectorStore:
        """Lazy-load vector store."""
        if self._vector_store is None:
            self._vector_store = ChromaVectorStore(
                embedding_manager=self.embedding_manager,
                collection_name=self.llm_config.rag_collection,
                persist_directory=self.knowledge_base_path,
            )
        return self._vector_store
    
    @property
    def rag_pipeline(self) -> RAGPipeline:
        """Lazy-load RAG pipeline."""
        if self._rag_pipeline is None:
            rag_config = RAGConfig(
                chunk_size=500,
                chunk_overlap=50,
                top_k=5,
                include_sources=True,
            )
            self._rag_pipeline = RAGPipeline(
                embedding_manager=self.embedding_manager,
                vector_store=self.vector_store,
                llm_gateway=self.gateway,
                config=rag_config,
            )
        return self._rag_pipeline
    
    async def index_knowledge(self, documents: List[str]) -> int:
        """
        Index knowledge documents for RAG retrieval.
        
        Args:
            documents: List of document texts
            
        Returns:
            Number of chunks indexed
        """
        return await self.rag_pipeline.index_documents(documents)
    
    async def retrieve_context(self, query: str, top_k: int = 5) -> List[str]:
        """
        Retrieve relevant context for a query.
        
        Args:
            query: The query to retrieve context for
            top_k: Number of results to retrieve
            
        Returns:
            List of relevant document chunks
        """
        results = await self.vector_store.search(query, k=top_k)
        return [r.document.content for r in results]
    
    async def _llm_reason_with_rag(self, prompt: str) -> str:
        """
        Use RAG-enhanced LLM reasoning.
        
        Args:
            prompt: The reasoning prompt
            
        Returns:
            LLM response with RAG context
        """
        # Retrieve relevant context
        context_docs = await self.retrieve_context(prompt)
        
        # Build context string
        context_str = "\n\n".join([
            f"[Context {i+1}]: {doc}"
            for i, doc in enumerate(context_docs)
        ])
        
        # Enhanced prompt with context
        enhanced_prompt = f"""Use the following retrieved knowledge to inform your reasoning:

{context_str}

---

Now, apply {self.name} methodology to analyze:

{prompt}"""

        return await self._llm_reason(enhanced_prompt)
    
    @abstractmethod
    async def reason_async(self) -> ThinkingOutput:
        """Subclasses implement specific RAG-enhanced reasoning."""
        pass


class ComposableLLMModule(LLMThinkingModule):
    """
    An LLM thinking module that can be composed with other modules.
    
    Supports:
    - Chaining outputs to other modules
    - Parallel execution with result fusion
    - Dynamic module composition
    """
    
    def __init__(
        self,
        name: str,
        sub_modules: Optional[List[ThinkingModule]] = None,
        llm_config: Optional[LLMThinkingConfig] = None,
        config: Optional[Dict[str, Any]] = None
    ):
        """
        Initialize composable LLM module.
        
        Args:
            name: Module name
            sub_modules: List of sub-modules to compose
            llm_config: LLM configuration
            config: General configuration
        """
        super().__init__(name, llm_config, config)
        self.sub_modules = sub_modules or []
    
    def add_sub_module(self, module: ThinkingModule) -> None:
        """Add a sub-module for composition."""
        self.sub_modules.append(module)
    
    async def reason_composed(self) -> ThinkingOutput:
        """
        Perform composed reasoning across all sub-modules.
        
        Returns:
            Fused ThinkingOutput from all modules
        """
        # Gather outputs from all sub-modules
        sub_outputs: List[ThinkingOutput] = []
        
        for module in self.sub_modules:
            if isinstance(module, LLMThinkingModule):
                output = await module.reason_async()
            else:
                output = module.reason()
            sub_outputs.append(output)
        
        # Fuse outputs using LLM
        if sub_outputs:
            fusion_prompt = self._build_fusion_prompt(sub_outputs)
            fused_reasoning = await self._llm_reason(fusion_prompt)
            
            # Parse fused output
            return self._parse_fused_output(fused_reasoning, sub_outputs)
        
        # Fallback to own reasoning
        return await self.reason_async()
    
    def _build_fusion_prompt(self, outputs: List[ThinkingOutput]) -> str:
        """Build prompt for fusing multiple outputs."""
        output_summaries = []
        
        for output in outputs:
            summary = f"""
Module: {output.module_name}
Beliefs: {output.belief_updates}
Insights: {output.insights[:3] if output.insights else 'None'}
Contradictions: {len(output.contradictions)}
"""
            output_summaries.append(summary)
        
        return f"""Synthesize insights from these {len(outputs)} thinking modules:

{''.join(output_summaries)}

Provide a unified analysis that:
1. Identifies consensus beliefs (agreed by multiple modules)
2. Highlights disagreements and contradictions
3. Synthesizes insights into actionable conclusions
4. Assigns final confidence scores

Respond with structured JSON containing:
- belief_updates: dict of claim -> confidence
- insights: list of synthesized insights
- meta_analysis: overall assessment"""

    def _parse_fused_output(
        self,
        fused_reasoning: str,
        original_outputs: List[ThinkingOutput]
    ) -> ThinkingOutput:
        """Parse fused LLM output into ThinkingOutput."""
        # Combine all contradictions
        all_contradictions = []
        for output in original_outputs:
            all_contradictions.extend(output.contradictions)
        
        # Combine all belief updates (averaged)
        combined_beliefs: Dict[str, List[float]] = {}
        for output in original_outputs:
            for claim, confidence in output.belief_updates.items():
                if claim not in combined_beliefs:
                    combined_beliefs[claim] = []
                combined_beliefs[claim].append(confidence)
        
        averaged_beliefs = {
            claim: sum(scores) / len(scores)
            for claim, scores in combined_beliefs.items()
        }
        
        return ThinkingOutput(
            module_name=f"{self.name}_composed",
            belief_updates=averaged_beliefs,
            contradictions=all_contradictions,
            insights=[f"Fused from {len(original_outputs)} modules", fused_reasoning[:500]],
            metadata={
                "source_modules": [o.module_name for o in original_outputs],
                "fusion_method": "llm_synthesis",
            }
        )
    
    async def reason_async(self) -> ThinkingOutput:
        """Default reasoning for composable module."""
        return await self.reason_composed()
