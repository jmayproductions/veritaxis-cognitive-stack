"""
Knowledge Management Module
Manages knowledge bases, semantic search, and information organization
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

try:
    from core.intelligence.base_module import BaseModule
except ImportError:
    class BaseModule:
        def __init__(self, config: Optional[Dict[str, Any]] = None):
            self.config = config or {}

logger = logging.getLogger(__name__)


class KnowledgeSource(Enum):
    """Sources of knowledge"""
    DOCUMENT = "document"
    DATABASE = "database"
    API = "api"
    EXPERT_INPUT = "expert_input"
    CROWDSOURCED = "crowdsourced"
    AUTOMATED = "automated"


class KnowledgeType(Enum):
    """Types of knowledge"""
    FACTUAL = "factual"
    PROCEDURAL = "procedural"
    CONCEPTUAL = "conceptual"
    METACOGNITIVE = "metacognitive"
    EXPERIENTIAL = "experiential"


class RelevanceScore(Enum):
    """Relevance scoring levels"""
    HIGHLY_RELEVANT = "highly_relevant"
    RELEVANT = "relevant"
    SOMEWHAT_RELEVANT = "somewhat_relevant"
    MARGINALLY_RELEVANT = "marginally_relevant"
    NOT_RELEVANT = "not_relevant"


class UpdateFrequency(Enum):
    """Knowledge update frequency"""
    REAL_TIME = "real_time"
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"


class KnowledgeManagementModule(BaseModule):
    """Knowledge Management Module for LLM Logic"""
    
    def __init__(self):
        super().__init__()
        self.module_name = "knowledge_management"
        logger.info("KnowledgeManagementModule initialized")
    MONTHLY = "monthly"
    STATIC = "static"


class AccessLevel(Enum):
    """Access control levels"""
    PUBLIC = "public"
    INTERNAL = "internal"
    RESTRICTED = "restricted"
    CONFIDENTIAL = "confidential"
    SECRET = "secret"


@dataclass
class KnowledgeItem:
    """Individual knowledge item"""
    item_id: str
    title: str
    content: str
    knowledge_type: KnowledgeType
    source: KnowledgeSource
    relevance: float  # 0.0 to 1.0
    confidence: float  # 0.0 to 1.0
    metadata: Dict[str, Any]
    

@dataclass
class SearchResult:
    """Result from knowledge search"""
    result_id: str
    item_id: str
    relevance_score: RelevanceScore
    score: float
    snippet: str
    match_type: str  # semantic, keyword, hybrid
    

@dataclass
class KnowledgeBase:
    """Collection of organized knowledge"""
    kb_id: str
    name: str
    description: str
    item_count: int
    update_frequency: UpdateFrequency
    access_level: AccessLevel
    categories: List[str]


class KnowledgeManagementModule(BaseModule):
    """
    Knowledge Management Module
    
    Manages knowledge bases, performs semantic search,
    and organizes information for retrieval and analysis.
    """
    
    def __init__(self):
        super().__init__(
            name="knowledge_management",
            version="1.0.0"
        )
        
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Manage knowledge and perform searches
        
        Args:
            input_data: Dictionary containing:
                - operation: Operation to perform (search, add, update, organize)
                - query: Search query (for search operations)
                - knowledge_items: Items to add/update
                - kb_config: Knowledge base configuration
                
        Returns:
            Dictionary with operation results
        """
        try:
            operation = input_data.get("operation", "search")
            query = input_data.get("query", "")
            knowledge_items_data = input_data.get("knowledge_items", {})
            kb_config = input_data.get("kb_config", {})
            
            # Build or load knowledge items
            knowledge_items = self._build_knowledge_items(knowledge_items_data)
            
            # Perform operation
            if operation == "search":
                results = self._search_knowledge(query, knowledge_items)
                organized = []
                kb_info = None
            elif operation == "add":
                results = []
                organized = self._organize_knowledge(knowledge_items)
                kb_info = self._get_kb_info(organized, kb_config)
            elif operation == "organize":
                results = []
                organized = self._organize_knowledge(knowledge_items)
                kb_info = self._build_knowledge_base(organized, kb_config)
            else:
                results = self._search_knowledge(query, knowledge_items)
                organized = self._organize_knowledge(knowledge_items)
                kb_info = self._build_knowledge_base(organized, kb_config)
            
            # Generate insights
            insights = self._generate_insights(knowledge_items, results, organized)
            
            return self.format_output({
                "operation": operation,
                "knowledge_item_count": len(knowledge_items),
                "search_result_count": len(results),
                "organized_item_count": len(organized),
                "knowledge_items": [
                    {
                        "item_id": item.item_id,
                        "title": item.title,
                        "knowledge_type": item.knowledge_type.value,
                        "source": item.source.value,
                        "relevance": item.relevance,
                        "confidence": item.confidence
                    }
                    for item in knowledge_items[:10]  # Limit output
                ],
                "search_results": [
                    {
                        "result_id": result.result_id,
                        "item_id": result.item_id,
                        "relevance_score": result.relevance_score.value,
                        "score": result.score,
                        "match_type": result.match_type,
                        "snippet": result.snippet[:200]
                    }
                    for result in results[:20]  # Top 20 results
                ],
                "knowledge_base": {
                    "kb_id": kb_info.kb_id,
                    "name": kb_info.name,
                    "item_count": kb_info.item_count,
                    "update_frequency": kb_info.update_frequency.value,
                    "access_level": kb_info.access_level.value,
                    "category_count": len(kb_info.categories)
                } if kb_info else None,
                "insights": insights
            })
            
        except Exception as e:
            logger.error(f"Knowledge management failed: {str(e)}")
            return self.format_output(
                {"error": str(e)},
                status="error"
            )
    
    def _build_knowledge_items(
        self,
        items_data: Dict[str, Any]
    ) -> List[KnowledgeItem]:
        """Build knowledge items from input data"""
        items = []
        
        for item_data in items_data.get("items", []):
            item = KnowledgeItem(
                item_id=item_data.get("item_id", f"item_{len(items) + 1}"),
                title=item_data.get("title", "Untitled"),
                content=item_data.get("content", ""),
                knowledge_type=KnowledgeType[item_data.get("knowledge_type", "FACTUAL").upper()],
                source=KnowledgeSource[item_data.get("source", "DOCUMENT").upper()],
                relevance=float(item_data.get("relevance", 0.5)),
                confidence=float(item_data.get("confidence", 0.5)),
                metadata=item_data.get("metadata", {})
            )
            items.append(item)
        
        return items
    
    def _search_knowledge(
        self,
        query: str,
        knowledge_items: List[KnowledgeItem]
    ) -> List[SearchResult]:
        """Search knowledge items"""
        results = []
        
        if not query or not knowledge_items:
            return results
        
        query_lower = query.lower()
        
        for item in knowledge_items:
            # Simple keyword matching (production would use embeddings)
            score = 0.0
            match_type = "keyword"
            
            # Check title match
            if query_lower in item.title.lower():
                score += 0.5
            
            # Check content match
            if query_lower in item.content.lower():
                score += 0.3
            
            # Apply relevance and confidence
            score = score * item.relevance * item.confidence
            
            if score > 0:
                # Determine relevance score category
                if score >= 0.8:
                    relevance_score = RelevanceScore.HIGHLY_RELEVANT
                elif score >= 0.6:
                    relevance_score = RelevanceScore.RELEVANT
                elif score >= 0.4:
                    relevance_score = RelevanceScore.SOMEWHAT_RELEVANT
                elif score >= 0.2:
                    relevance_score = RelevanceScore.MARGINALLY_RELEVANT
                else:
                    relevance_score = RelevanceScore.NOT_RELEVANT
                
                # Extract snippet
                snippet = item.content[:300] if len(item.content) > 300 else item.content
                
                result = SearchResult(
                    result_id=f"result_{item.item_id}",
                    item_id=item.item_id,
                    relevance_score=relevance_score,
                    score=score,
                    snippet=snippet,
                    match_type=match_type
                )
                results.append(result)
        
        # Sort by score
        results.sort(key=lambda x: x.score, reverse=True)
        
        return results
    
    def _organize_knowledge(
        self,
        knowledge_items: List[KnowledgeItem]
    ) -> List[KnowledgeItem]:
        """Organize knowledge items by relevance and type"""
        # Sort by relevance and confidence
        organized = sorted(
            knowledge_items,
            key=lambda x: (x.relevance * x.confidence),
            reverse=True
        )
        return organized
    
    def _get_kb_info(
        self,
        items: List[KnowledgeItem],
        config: Dict[str, Any]
    ) -> KnowledgeBase:
        """Get knowledge base info"""
        categories = list(set(item.knowledge_type.value for item in items))
        
        return KnowledgeBase(
            kb_id=config.get("kb_id", "kb_default"),
            name=config.get("name", "Default Knowledge Base"),
            description=config.get("description", ""),
            item_count=len(items),
            update_frequency=UpdateFrequency[config.get("update_frequency", "DAILY").upper()],
            access_level=AccessLevel[config.get("access_level", "INTERNAL").upper()],
            categories=categories
        )
    
    def _build_knowledge_base(
        self,
        items: List[KnowledgeItem],
        config: Dict[str, Any]
    ) -> KnowledgeBase:
        """Build a structured knowledge base"""
        return self._get_kb_info(items, config)
    
    def _generate_insights(
        self,
        knowledge_items: List[KnowledgeItem],
        search_results: List[SearchResult],
        organized_items: List[KnowledgeItem]
    ) -> Dict[str, Any]:
        """Generate insights about knowledge management operation"""
        return {
            "total_items": len(knowledge_items),
            "search_hits": len(search_results),
            "avg_confidence": sum(item.confidence for item in knowledge_items) / len(knowledge_items) if knowledge_items else 0,
            "avg_relevance": sum(item.relevance for item in knowledge_items) / len(knowledge_items) if knowledge_items else 0,
            "knowledge_types": list(set(item.knowledge_type.value for item in knowledge_items)),
            "sources": list(set(item.source.value for item in knowledge_items)),
            "timestamp": datetime.now().isoformat()
        }
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Return the schema for module output"""
        return {
            "operation": "str",
            "knowledge_item_count": "int",
            "search_result_count": "int",
            "organized_item_count": "int",
            "knowledge_items": "list",
            "search_results": "list",
            "knowledge_base": "object or null",
            "insights": "object"
        }
