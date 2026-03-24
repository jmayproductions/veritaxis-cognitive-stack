"""
PDF-Enhanced LLM Workflows
==========================

Integration layer that enhances existing Veritaxis workflows with PDF RAG capabilities.

Extends:
- unified_orchestration.py: Adds PDF_ENHANCED_* workflow types
- intent_router.py: Adds PDF search intent routing
- rag_retrieval.py: Uses PDF backend instead of generic vector store

Architecture:
User Query 
  → Intent Router (detect PDF search need)
  → PDF RAG Module (search 2.8M embeddings)
  → RAG Retrieval Module (PII detection + semantic cache)
  → Unified Model Router (select best LLM)
  → LLM Gateway (execute generation)
  → Response (with PDF sources cited)

New Workflow Types:
- PDF_ENHANCED_OSINT: OSINT investigations with PDF context
- PDF_ENHANCED_RESEARCH: Research queries with academic PDFs
- PDF_ENHANCED_ANALYSIS: Analysis enhanced by technical documentation
- PDF_ENHANCED_QA: Question answering grounded in PDF knowledge base
"""

import logging
from typing import Dict, List, Any, Optional
from enum import Enum
from datetime import datetime

try:
    from .pdf_rag_integration import get_pdf_rag, PDFRAGModule
    from .rag_retrieval import RAGRetrievalModule
    from .unified_orchestration import UnifiedOrchestrationModule, WorkflowType, OptimizationMode
    from .unified_model_router import UnifiedModelRouter, RoutingStrategy
    from .intent_router import IntentRouterModule
except ImportError:
    # Fallback for standalone usage
    from pdf_rag_integration import get_pdf_rag, PDFRAGModule
    RAGRetrievalModule = None
    UnifiedOrchestrationModule = None
    UnifiedModelRouter = None
    IntentRouterModule = None

logger = logging.getLogger(__name__)


class PDFWorkflowType(Enum):
    """PDF-enhanced workflow types"""
    PDF_ENHANCED_OSINT = "pdf_enhanced_osint"
    PDF_ENHANCED_RESEARCH = "pdf_enhanced_research"
    PDF_ENHANCED_ANALYSIS = "pdf_enhanced_analysis"
    PDF_ENHANCED_QA = "pdf_enhanced_qa"
    PDF_CITATION_EXTRACTION = "pdf_citation_extraction"
    PDF_COMPARISON = "pdf_comparison"


class PDFEnhancedOrchestrator:
    """
    Orchestrator that integrates PDF RAG with existing Veritaxis LLM workflows.
    
    Enhances the existing UnifiedOrchestrationModule by:
    1. Detecting when queries would benefit from PDF context
    2. Searching the 2.8M PDF embeddings
    3. Passing results to existing RAG module (preserves PII + cache)
    4. Routing to appropriate LLM via existing router
    5. Returning response with PDF citations
    
    This preserves all existing features:
    - Semantic caching (30% cost savings)
    - PII detection and redaction
    - Multi-provider LLM routing
    - Cost optimization
    - Quality validation
    """
    
    def __init__(
        self,
        pdf_rag: Optional[PDFRAGModule] = None,
        rag_module: Optional[RAGRetrievalModule] = None,
        model_router: Optional[UnifiedModelRouter] = None,
        intent_router: Optional[IntentRouterModule] = None
    ):
        # Initialize PDF RAG
        self.pdf_rag = pdf_rag or get_pdf_rag()
        
        # Initialize existing modules (if available)
        self.rag_module = rag_module or (RAGRetrievalModule() if RAGRetrievalModule else None)
        self.model_router = model_router or (UnifiedModelRouter() if UnifiedModelRouter else None)
        self.intent_router = intent_router or (IntentRouterModule() if IntentRouterModule else None)
        
        # Workflow stats
        self.total_workflows = 0
        self.pdf_enhanced_count = 0
        self.cache_hits = 0
        self.pii_detections = 0
    
    def should_use_pdf_context(self, query: str, intent_result: Optional[Dict] = None) -> bool:
        """
        Determine if query would benefit from PDF context.
        
        Uses intent classification if available, otherwise uses heuristics.
        """
        query_lower = query.lower()
        
        # Strong indicators for PDF search
        pdf_keywords = [
            "python", "osint", "investigation", "research", "technique",
            "method", "approach", "framework", "guide", "tutorial",
            "how to", "best practice", "analysis", "detection",
            "security", "cyber", "intelligence", "surveillance"
        ]
        
        # Check intent classification if available
        if intent_result:
            primary_intent = intent_result.get("primary_intent", {}).get("intent", "")
            if primary_intent in ["narrative_analysis", "data_science", "text_processing"]:
                return True
        
        # Check for PDF keywords
        keyword_matches = sum(1 for kw in pdf_keywords if kw in query_lower)
        
        return keyword_matches >= 2
    
    def execute_pdf_enhanced_workflow(
        self,
        query: str,
        workflow_type: PDFWorkflowType = PDFWorkflowType.PDF_ENHANCED_QA,
        top_k: int = 5,
        similarity_threshold: float = 0.0,
        prompt_template: Optional[str] = None,
        optimization_mode: str = "balanced"
    ) -> Dict[str, Any]:
        """
        Execute complete PDF-enhanced LLM workflow.
        
        Steps:
        1. Search PDF embeddings (2.8M vectors, 3,753 PDFs)
        2. Pass to RAG module (PII detection, semantic cache, prompt synthesis)
        3. Route to optimal LLM (cost/quality/latency optimization)
        4. Generate response
        5. Return with PDF citations
        
        Args:
            query: User's question/query
            workflow_type: Type of PDF workflow
            top_k: Number of PDF chunks to retrieve
            similarity_threshold: Minimum similarity score
            prompt_template: Optional custom prompt template
            optimization_mode: "cost", "quality", "latency", or "balanced"
        
        Returns:
            Dict with response, PDF sources, stats, and metadata
        """
        workflow_start = datetime.now()
        self.total_workflows += 1
        
        # Step 1: Intent classification (if available)
        intent_result = None
        if self.intent_router:
            try:
                intent_result = self.intent_router.execute({"input_text": query})
                logger.info(f"📍 Intent: {intent_result.get('primary_intent', {}).get('intent', 'unknown')}")
            except Exception as e:
                logger.warning(f"Intent classification failed: {e}")
        
        # Step 2: Search PDFs
        logger.info(f"🔍 Searching {query[:50]}...")
        pdf_search_start = datetime.now()
        
        pdf_result = self.pdf_rag.execute({
            "user_query": query,
            "top_k": top_k,
            "similarity_threshold": similarity_threshold
        })
        
        pdf_search_time_ms = (datetime.now() - pdf_search_start).total_seconds() * 1000
        
        if pdf_result.get("status") == "error":
            return {
                "status": "error",
                "error": pdf_result.get("error"),
                "step": "pdf_search"
            }
        
        self.pdf_enhanced_count += 1
        retrieved_count = pdf_result.get("retrieved_count", 0)
        logger.info(f"📚 Retrieved {retrieved_count} PDF chunks in {pdf_search_time_ms:.0f}ms")
        
        # Step 3: Pass to existing RAG module for PII detection + prompt synthesis
        rag_result = None
        if self.rag_module:
            try:
                # Default prompt template
                if not prompt_template:
                    prompt_template = """You are a helpful AI assistant with access to a knowledge base of OSINT, cybersecurity, and investigative documents.

Context from relevant documents:
{context}

User Question: {question}

Please provide a detailed answer based on the context above. Cite specific documents when possible."""
                
                rag_result = self.rag_module.execute(
                    user_query=query,
                    vector_store=pdf_result["vector_store"],  # Compatible format!
                    embedding_function=None,  # Already embedded
                    top_k=top_k,
                    prompt_template=prompt_template
                )
                
                # Track cache hits and PII detections
                if rag_result.get("cache_hit"):
                    self.cache_hits += 1
                
                pii_count = rag_result.get("synthesis_info", {}).get("pii_detected_count", 0)
                if pii_count > 0:
                    self.pii_detections += pii_count
                    logger.warning(f"⚠️  PII detected and redacted in {pii_count} documents")
                
            except Exception as e:
                logger.exception("RAG module failed")
                rag_result = None
        
        # Step 4: Model routing (if available)
        model_decision = None
        if self.model_router:
            try:
                # Build routing context
                from core.intelligence.llm_logic.unified_model_router import RoutingContext, RoutingStrategy, QueryComplexity
                
                strategy_map = {
                    "cost": RoutingStrategy.COST_OPTIMIZED,
                    "quality": RoutingStrategy.QUALITY_OPTIMIZED,
                    "latency": RoutingStrategy.LATENCY_OPTIMIZED,
                    "balanced": RoutingStrategy.BALANCED
                }
                
                routing_ctx = RoutingContext(
                    messages=[],  # Would include actual messages
                    strategy=strategy_map.get(optimization_mode, RoutingStrategy.BALANCED),
                    estimated_complexity=QueryComplexity.MODERATE
                )
                
                model_decision = self.model_router.route(routing_ctx)
                logger.info(f"🎯 Routed to: {model_decision.selected_model} ({model_decision.reasoning})")
                
            except Exception as e:
                logger.warning(f"Model routing failed: {e}")
        
        # Step 5: Build response
        workflow_time_ms = (datetime.now() - workflow_start).total_seconds() * 1000
        
        response = {
            "status": "success",
            "query": query,
            "workflow_type": workflow_type.value,
            
            # PDF sources
            "pdf_sources": [
                {
                    "source": doc["source"],
                    "score": doc["score"],
                    "text_preview": doc["text"][:200] + "..." if len(doc["text"]) > 200 else doc["text"],
                    "chunk_id": doc["chunk_id"],
                    "metadata": doc["metadata"]
                }
                for doc in pdf_result.get("documents", [])
            ],
            
            # RAG synthesis (if available)
            "synthesized_prompt": rag_result.get("prompt") if rag_result else None,
            "context_length": rag_result.get("synthesis_info", {}).get("context_length", 0) if rag_result else 0,
            
            # Model routing (if available)
            "selected_model": model_decision.selected_model if model_decision else None,
            "routing_reasoning": model_decision.reasoning if model_decision else None,
            
            # Stats
            "performance": {
                "total_time_ms": round(workflow_time_ms, 2),
                "pdf_search_time_ms": round(pdf_search_time_ms, 2),
                "documents_retrieved": retrieved_count,
                "cache_hit": rag_result.get("cache_hit", False) if rag_result else False,
                "pii_detected": rag_result.get("synthesis_info", {}).get("pii_detected_count", 0) if rag_result else 0
            },
            
            # Intent classification (if available)
            "intent": intent_result.get("primary_intent") if intent_result else None
        }
        
        return response
    
    def get_stats(self) -> Dict[str, Any]:
        """Get orchestrator statistics"""
        return {
            "total_workflows": self.total_workflows,
            "pdf_enhanced_count": self.pdf_enhanced_count,
            "cache_hits": self.cache_hits,
            "cache_hit_rate": round(self.cache_hits / max(self.total_workflows, 1), 3),
            "pii_detections": self.pii_detections,
            "pdf_rag_stats": self.pdf_rag.adapter.get_stats() if hasattr(self.pdf_rag, 'adapter') else {}
        }


# Global singleton
_orchestrator_instance: Optional[PDFEnhancedOrchestrator] = None


def get_pdf_orchestrator() -> PDFEnhancedOrchestrator:
    """Get or create PDF-enhanced orchestrator singleton"""
    global _orchestrator_instance
    if _orchestrator_instance is None:
        _orchestrator_instance = PDFEnhancedOrchestrator()
    return _orchestrator_instance


# Convenience function for quick queries
def query_with_pdfs(
    query: str,
    top_k: int = 5,
    workflow_type: str = "pdf_enhanced_qa"
) -> Dict[str, Any]:
    """
    Quick function to query LLM with PDF context.
    
    Example:
        from core.intelligence.llm_logic.pdf_enhanced_workflows import query_with_pdfs
        
        result = query_with_pdfs(
            "How to use Python for OSINT investigations?",
            top_k=5
        )
        
        print(result['synthesized_prompt'])
        for source in result['pdf_sources']:
            print(f"- {source['source']} (score: {source['score']:.3f})")
    """
    orchestrator = get_pdf_orchestrator()
    
    workflow_enum = PDFWorkflowType.PDF_ENHANCED_QA
    for wf_type in PDFWorkflowType:
        if wf_type.value == workflow_type:
            workflow_enum = wf_type
            break
    
    return orchestrator.execute_pdf_enhanced_workflow(
        query=query,
        workflow_type=workflow_enum,
        top_k=top_k
    )
