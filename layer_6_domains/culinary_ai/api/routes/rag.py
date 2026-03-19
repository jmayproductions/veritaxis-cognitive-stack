"""
RAG Engine API Routes
Recipe and culinary knowledge retrieval system
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum

from engines.rag_engine import (
    RAGEngine,
    RAGQuery,
    KnowledgeType,
    RetrievalStrategy,
    KnowledgeDocument
)

router = APIRouter()
engine = RAGEngine(embedding_dim=384)


# ============================================================================
# ENUMS FOR API
# ============================================================================

class KnowledgeTypeEnum(str, Enum):
    """Knowledge type options"""
    RECIPE = "recipe"
    TECHNIQUE = "technique"
    INGREDIENT = "ingredient"
    PAIRING = "pairing"
    SUBSTITUTION = "substitution"
    TIMING = "timing"
    TEMPERATURE = "temperature"
    EQUIPMENT = "equipment"
    CUISINE_RULE = "cuisine_rule"
    FLAVOR_PROFILE = "flavor_profile"


class RetrievalStrategyEnum(str, Enum):
    """Retrieval strategy options"""
    SEMANTIC = "semantic"
    KEYWORD = "keyword"
    HYBRID = "hybrid"
    GRAPH = "graph"
    CONTEXTUAL = "contextual"


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class IndexRecipeRequest(BaseModel):
    """Request to index a recipe"""
    name: str = Field(..., description="Recipe name")
    description: str = Field("", description="Recipe description")
    ingredients: List[str] = Field(default_factory=list, description="List of ingredients")
    techniques: List[str] = Field(default_factory=list, description="Cooking techniques used")
    cooking_time: Optional[int] = Field(None, description="Cooking time in minutes")
    prep_time: Optional[int] = Field(None, description="Prep time in minutes")
    servings: Optional[int] = Field(None, description="Number of servings")
    cuisine: Optional[str] = Field(None, description="Cuisine type")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Pad Thai",
                "description": "Classic Thai stir-fried rice noodles",
                "ingredients": ["rice noodles", "shrimp", "tamarind", "fish sauce", "peanuts"],
                "techniques": ["stir-fry", "balancing flavors"],
                "cooking_time": 15,
                "prep_time": 20,
                "servings": 4,
                "cuisine": "Thai",
                "tags": ["noodles", "seafood", "quick"]
            }
        }


class IndexTechniqueRequest(BaseModel):
    """Request to index a cooking technique"""
    name: str = Field(..., description="Technique name")
    description: str = Field("", description="Technique description")
    equipment: List[str] = Field(default_factory=list, description="Required equipment")
    temp_range: Optional[List[int]] = Field(None, description="Temperature range [min, max]")
    timing_critical: bool = Field(False, description="Whether timing is critical")
    tags: List[str] = Field(default_factory=list, description="Tags")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Sous Vide",
                "description": "Precision cooking in temperature-controlled water bath",
                "equipment": ["immersion circulator", "vacuum sealer", "bags"],
                "temp_range": [54, 85],
                "timing_critical": False,
                "tags": ["precision", "advanced"]
            }
        }


class RetrieveRequest(BaseModel):
    """Request to retrieve knowledge"""
    query: str = Field(..., description="Search query")
    strategy: RetrievalStrategyEnum = Field(
        RetrievalStrategyEnum.HYBRID,
        description="Retrieval strategy"
    )
    knowledge_types: List[KnowledgeTypeEnum] = Field(
        default_factory=list,
        description="Filter by knowledge types (empty = all types)"
    )
    cuisine_filter: Optional[str] = Field(None, description="Filter by cuisine")
    max_results: int = Field(10, description="Maximum number of results", ge=1, le=50)
    min_relevance: float = Field(0.5, description="Minimum relevance score", ge=0.0, le=1.0)
    context: Optional[Dict[str, Any]] = Field(None, description="Additional context")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "how to make Thai curry paste",
                "strategy": "hybrid",
                "knowledge_types": ["recipe", "technique"],
                "cuisine_filter": "Thai",
                "max_results": 5,
                "min_relevance": 0.6
            }
        }


class KnowledgeDocumentResponse(BaseModel):
    """Knowledge document in response"""
    doc_id: str
    knowledge_type: str
    title: str
    content: str
    metadata: Dict[str, Any]
    tags: List[str]
    cuisine: Optional[str]
    difficulty: Optional[int]
    relevance_score: float


class RetrieveResponse(BaseModel):
    """Response from retrieval"""
    query: str
    documents: List[KnowledgeDocumentResponse]
    total_found: int
    retrieval_time_ms: float
    strategy_used: str
    augmented_context: Optional[str] = None


class IndexResponse(BaseModel):
    """Response after indexing"""
    doc_id: str
    status: str
    message: str


class StatsResponse(BaseModel):
    """RAG system statistics"""
    total_documents: int
    by_type: Dict[str, int]
    by_cuisine: Dict[str, int]
    cache_size: int
    graph_nodes: int


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def _knowledge_type_to_engine(kt: KnowledgeTypeEnum) -> KnowledgeType:
    """Convert API enum to engine enum"""
    mapping = {
        KnowledgeTypeEnum.RECIPE: KnowledgeType.RECIPE,
        KnowledgeTypeEnum.TECHNIQUE: KnowledgeType.TECHNIQUE,
        KnowledgeTypeEnum.INGREDIENT: KnowledgeType.INGREDIENT,
        KnowledgeTypeEnum.PAIRING: KnowledgeType.PAIRING,
        KnowledgeTypeEnum.SUBSTITUTION: KnowledgeType.SUBSTITUTION,
        KnowledgeTypeEnum.TIMING: KnowledgeType.TIMING,
        KnowledgeTypeEnum.TEMPERATURE: KnowledgeType.TEMPERATURE,
        KnowledgeTypeEnum.EQUIPMENT: KnowledgeType.EQUIPMENT,
        KnowledgeTypeEnum.CUISINE_RULE: KnowledgeType.CUISINE_RULE,
        KnowledgeTypeEnum.FLAVOR_PROFILE: KnowledgeType.FLAVOR_PROFILE
    }
    return mapping[kt]


def _strategy_to_engine(strategy: RetrievalStrategyEnum) -> RetrievalStrategy:
    """Convert API enum to engine enum"""
    mapping = {
        RetrievalStrategyEnum.SEMANTIC: RetrievalStrategy.SEMANTIC,
        RetrievalStrategyEnum.KEYWORD: RetrievalStrategy.KEYWORD,
        RetrievalStrategyEnum.HYBRID: RetrievalStrategy.HYBRID,
        RetrievalStrategyEnum.GRAPH: RetrievalStrategy.GRAPH,
        RetrievalStrategyEnum.CONTEXTUAL: RetrievalStrategy.CONTEXTUAL
    }
    return mapping[strategy]


# ============================================================================
# ENDPOINTS
# ============================================================================

@router.post("/index/recipe", response_model=IndexResponse)
async def index_recipe(request: IndexRecipeRequest):
    """
    Index a recipe into the RAG system
    
    Stores recipe with vector embeddings for semantic search.
    Builds knowledge graph connections to ingredients and techniques.
    """
    try:
        recipe_data = {
            'name': request.name,
            'description': request.description,
            'ingredients': request.ingredients,
            'techniques': request.techniques,
            'cooking_time': request.cooking_time,
            'prep_time': request.prep_time,
            'servings': request.servings,
            'cuisine': request.cuisine,
            'tags': request.tags,
            'metadata': request.metadata
        }
        
        doc_id = engine.index_recipe(recipe_data)
        
        return IndexResponse(
            doc_id=doc_id,
            status="success",
            message=f"Recipe '{request.name}' indexed successfully"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to index recipe: {str(e)}"
        )


@router.post("/index/technique", response_model=IndexResponse)
async def index_technique(request: IndexTechniqueRequest):
    """
    Index a cooking technique into the RAG system
    
    Stores technique with embeddings for semantic retrieval.
    """
    try:
        technique_data = {
            'name': request.name,
            'description': request.description,
            'equipment': request.equipment,
            'temp_range': tuple(request.temp_range) if request.temp_range else None,
            'timing_critical': request.timing_critical,
            'tags': request.tags,
            'metadata': request.metadata
        }
        
        doc_id = engine.index_technique(technique_data)
        
        return IndexResponse(
            doc_id=doc_id,
            status="success",
            message=f"Technique '{request.name}' indexed successfully"
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to index technique: {str(e)}"
        )


@router.post("/retrieve", response_model=RetrieveResponse)
async def retrieve_knowledge(request: RetrieveRequest):
    """
    Retrieve culinary knowledge based on query
    
    Supports multiple retrieval strategies:
    - Semantic: Vector similarity search
    - Keyword: Exact/fuzzy text matching
    - Hybrid: Combined semantic + keyword (recommended)
    - Graph: Knowledge graph traversal
    - Contextual: Context-aware retrieval
    """
    try:
        # Convert enums
        knowledge_types = [_knowledge_type_to_engine(kt) for kt in request.knowledge_types]
        strategy = _strategy_to_engine(request.strategy)
        
        # Build query
        query = RAGQuery(
            query_text=request.query,
            strategy=strategy,
            knowledge_types=knowledge_types,
            cuisine_filter=request.cuisine_filter,
            max_results=request.max_results,
            min_relevance=request.min_relevance,
            context=request.context
        )
        
        # Execute retrieval
        result = engine.retrieve(query)
        
        # Build augmented context
        augmented_context = engine.augment_context(request.query, result.documents)
        
        # Convert documents to response format
        doc_responses = [
            KnowledgeDocumentResponse(
                doc_id=doc.doc_id,
                knowledge_type=doc.knowledge_type.value,
                title=doc.title,
                content=doc.content,
                metadata=doc.metadata,
                tags=doc.tags,
                cuisine=doc.cuisine,
                difficulty=doc.difficulty,
                relevance_score=doc.relevance_score
            )
            for doc in result.documents
        ]
        
        return RetrieveResponse(
            query=request.query,
            documents=doc_responses,
            total_found=result.total_found,
            retrieval_time_ms=result.retrieval_time_ms,
            strategy_used=result.strategy_used.value,
            augmented_context=augmented_context
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Retrieval failed: {str(e)}"
        )


@router.get("/stats", response_model=StatsResponse)
async def get_stats():
    """
    Get RAG system statistics
    
    Returns document counts by type, cuisine, cache size, and graph metrics.
    """
    try:
        stats = engine.get_stats()
        return StatsResponse(**stats)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get stats: {str(e)}"
        )


@router.get("/health")
async def health_check():
    """
    Health check for RAG engine
    
    Verifies the RAG system is operational.
    """
    stats = engine.get_stats()
    return {
        "status": "operational",
        "engine": "RAGEngine",
        "total_documents": stats["total_documents"],
        "embedding_dim": 384,
        "cache_enabled": True
    }
