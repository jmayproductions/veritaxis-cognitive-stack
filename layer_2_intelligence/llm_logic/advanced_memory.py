"""
Module 24: Advanced Memory Systems
Extracted from: Building AI Agents with LLMs, RAG, and Knowledge Graphs (2025)

Key capabilities:
- Episodic memory (experiences/events)
- Semantic memory (facts/knowledge)
- Procedural memory (skills/strategies)
- Memory consolidation and forgetting
- Hierarchical memory retrieval
- Memory-augmented generation

Integration points:
- ContextManager: Long-term conversation memory
- KnowledgeGraph: Semantic memory storage
- AgenticWorkflows: Procedural memory for strategies
- RAGRetrieval: Memory-augmented retrieval
- EmbeddingManager: Memory similarity search
"""

from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import json
from datetime import datetime, timedelta
from collections import defaultdict
import hashlib

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            """Fallback BaseModule"""
            pass


class MemoryType(Enum):
    """Types of memory systems"""
    EPISODIC = "episodic"  # Experiences, events, conversations
    SEMANTIC = "semantic"  # Facts, knowledge, entities
    PROCEDURAL = "procedural"  # Skills, strategies, how-to
    WORKING = "working"  # Short-term active memory


class MemoryImportance(Enum):
    """Importance levels for memory retention"""
    CRITICAL = "critical"  # Never forget
    HIGH = "high"  # Long retention
    MEDIUM = "medium"  # Normal retention
    LOW = "low"  # Short retention
    EPHEMERAL = "ephemeral"  # Temporary


class ConsolidationStatus(Enum):
    """Memory consolidation states"""
    ACTIVE = "active"  # In working memory
    CONSOLIDATING = "consolidating"  # Moving to long-term
    CONSOLIDATED = "consolidated"  # In long-term memory
    FORGOTTEN = "forgotten"  # Decayed/removed


@dataclass
class MemoryItem:
    """Base class for memory items"""
    id: str
    content: str
    memory_type: MemoryType
    importance: MemoryImportance
    created_at: str
    last_accessed: str
    access_count: int = 0
    consolidation_status: ConsolidationStatus = ConsolidationStatus.ACTIVE
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def access(self):
        """Record memory access"""
        self.access_count += 1
        self.last_accessed = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'content': self.content[:200],  # Truncate for display
            'type': self.memory_type.value,
            'importance': self.importance.value,
            'created': self.created_at,
            'accessed': self.access_count,
            'status': self.consolidation_status.value,
            'metadata': self.metadata
        }


@dataclass
class Episode(MemoryItem):
    """Episodic memory: specific events/experiences"""
    participants: List[str] = field(default_factory=list)
    location: Optional[str] = None
    outcome: Optional[str] = None
    emotions: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if self.memory_type != MemoryType.EPISODIC:
            self.memory_type = MemoryType.EPISODIC


@dataclass
class Fact(MemoryItem):
    """Semantic memory: facts and knowledge"""
    subject: str = ""
    predicate: str = ""
    object: str = ""
    confidence: float = 1.0
    sources: List[str] = field(default_factory=list)
    
    def __post_init__(self):
        if self.memory_type != MemoryType.SEMANTIC:
            self.memory_type = MemoryType.SEMANTIC


@dataclass
class Strategy(MemoryItem):
    """Procedural memory: strategies and skills"""
    task_type: str = ""
    steps: List[str] = field(default_factory=list)
    success_rate: float = 0.0
    avg_performance: float = 0.0
    use_count: int = 0
    
    def __post_init__(self):
        if self.memory_type != MemoryType.PROCEDURAL:
            self.memory_type = MemoryType.PROCEDURAL
    
    def update_performance(self, success: bool, performance: float):
        """Update strategy performance metrics"""
        self.use_count += 1
        # Running average
        self.success_rate = (
            (self.success_rate * (self.use_count - 1) + (1.0 if success else 0.0)) 
            / self.use_count
        )
        self.avg_performance = (
            (self.avg_performance * (self.use_count - 1) + performance) 
            / self.use_count
        )


@dataclass
class MemoryQuery:
    """Query for memory retrieval"""
    query_text: str
    memory_types: Optional[List[MemoryType]] = None
    time_range: Optional[Tuple[str, str]] = None
    min_importance: Optional[MemoryImportance] = None
    max_results: int = 10
    similarity_threshold: float = 0.7


class AdvancedMemoryModule(BaseModule):
    """
    Advanced Memory Systems Module
    
    Implements multi-type memory systems with consolidation,
    forgetting, and hierarchical retrieval for LLM agents.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        super().__init__(config)
        self.module_name = "AdvancedMemoryModule"
        
        # Memory stores by type
        self.episodic_memory: Dict[str, Episode] = {}
        self.semantic_memory: Dict[str, Fact] = {}
        self.procedural_memory: Dict[str, Strategy] = {}
        self.working_memory: List[MemoryItem] = []
        
        # Configuration
        self.working_memory_size = self.config.get('working_memory_size', 7)  # Miller's Law
        self.consolidation_threshold = self.config.get('consolidation_threshold', 3)  # Access count
        self.forgetting_enabled = self.config.get('forgetting_enabled', True)
        self.retention_days = {
            MemoryImportance.CRITICAL: None,  # Never forget
            MemoryImportance.HIGH: 365,
            MemoryImportance.MEDIUM: 90,
            MemoryImportance.LOW: 30,
            MemoryImportance.EPHEMERAL: 1
        }
        
        # Statistics
        self.stats = {
            'total_memories': 0,
            'episodic_count': 0,
            'semantic_count': 0,
            'procedural_count': 0,
            'consolidated': 0,
            'forgotten': 0,
            'retrievals': 0,
            'consolidations_performed': 0
        }
    
    def store_episode(
        self,
        content: str,
        participants: Optional[List[str]] = None,
        location: Optional[str] = None,
        outcome: Optional[str] = None,
        importance: MemoryImportance = MemoryImportance.MEDIUM
    ) -> Episode:
        """
        Store episodic memory
        
        Pattern from PDF: "Episodic memory stores specific experiences and events"
        """
        episode_id = self._generate_memory_id(content)
        
        episode = Episode(
            id=episode_id,
            content=content,
            memory_type=MemoryType.EPISODIC,
            importance=importance,
            created_at=datetime.now().isoformat(),
            last_accessed=datetime.now().isoformat(),
            participants=participants or [],
            location=location,
            outcome=outcome
        )
        
        # Add to working memory first
        self._add_to_working_memory(episode)
        
        # Store in episodic memory
        self.episodic_memory[episode_id] = episode
        self.stats['episodic_count'] += 1
        self.stats['total_memories'] += 1
        
        return episode
    
    def store_fact(
        self,
        content: str,
        subject: str = "",
        predicate: str = "",
        obj: str = "",
        confidence: float = 1.0,
        sources: Optional[List[str]] = None,
        importance: MemoryImportance = MemoryImportance.MEDIUM
    ) -> Fact:
        """
        Store semantic memory (fact)
        
        Pattern from PDF: "Semantic memory stores general knowledge and facts"
        """
        fact_id = self._generate_memory_id(f"{subject}_{predicate}_{obj}")
        
        fact = Fact(
            id=fact_id,
            content=content,
            memory_type=MemoryType.SEMANTIC,
            importance=importance,
            created_at=datetime.now().isoformat(),
            last_accessed=datetime.now().isoformat(),
            subject=subject,
            predicate=predicate,
            object=obj,
            confidence=confidence,
            sources=sources or []
        )
        
        self._add_to_working_memory(fact)
        self.semantic_memory[fact_id] = fact
        self.stats['semantic_count'] += 1
        self.stats['total_memories'] += 1
        
        return fact
    
    def store_strategy(
        self,
        content: str,
        task_type: str,
        steps: List[str],
        importance: MemoryImportance = MemoryImportance.HIGH
    ) -> Strategy:
        """
        Store procedural memory (strategy/skill)
        
        Pattern from PDF: "Procedural memory stores how to perform tasks"
        """
        strategy_id = self._generate_memory_id(f"strategy_{task_type}")
        
        strategy = Strategy(
            id=strategy_id,
            content=content,
            memory_type=MemoryType.PROCEDURAL,
            importance=importance,
            created_at=datetime.now().isoformat(),
            last_accessed=datetime.now().isoformat(),
            task_type=task_type,
            steps=steps
        )
        
        self._add_to_working_memory(strategy)
        self.procedural_memory[strategy_id] = strategy
        self.stats['procedural_count'] += 1
        self.stats['total_memories'] += 1
        
        return strategy
    
    def _add_to_working_memory(self, item: MemoryItem):
        """Add item to working memory with capacity limit"""
        self.working_memory.append(item)
        
        # Enforce capacity (Miller's Law: 7±2 items)
        if len(self.working_memory) > self.working_memory_size:
            # Remove oldest, least important item
            self.working_memory.sort(
                key=lambda x: (x.importance.value, x.created_at)
            )
            removed = self.working_memory.pop(0)
            
            # Trigger consolidation if accessed enough
            if removed.access_count >= self.consolidation_threshold:
                self._consolidate_memory(removed)
    
    def _consolidate_memory(self, item: MemoryItem):
        """
        Consolidate memory from working to long-term
        
        Pattern from PDF: "Memory consolidation strengthens important memories"
        """
        item.consolidation_status = ConsolidationStatus.CONSOLIDATED
        self.stats['consolidated'] += 1
        self.stats['consolidations_performed'] += 1
        
        # In production, would:
        # 1. Generate embedding
        # 2. Store in vector database
        # 3. Create knowledge graph links
        # 4. Compress/summarize if needed
    
    def retrieve(
        self,
        query: MemoryQuery
    ) -> List[MemoryItem]:
        """
        Retrieve memories with hierarchical search
        
        Pattern from PDF: "Hierarchical memory retrieval searches working -> long-term"
        """
        self.stats['retrievals'] += 1
        results = []
        
        # 1. Search working memory first (fastest, most recent)
        for item in self.working_memory:
            if self._matches_query(item, query):
                item.access()
                results.append(item)
        
        # 2. Search long-term memory by type
        memory_stores = []
        if not query.memory_types or MemoryType.EPISODIC in query.memory_types:
            memory_stores.append(self.episodic_memory)
        if not query.memory_types or MemoryType.SEMANTIC in query.memory_types:
            memory_stores.append(self.semantic_memory)
        if not query.memory_types or MemoryType.PROCEDURAL in query.memory_types:
            memory_stores.append(self.procedural_memory)
        
        for store in memory_stores:
            for item in store.values():
                if self._matches_query(item, query) and item not in results:
                    item.access()
                    results.append(item)
        
        # 3. Sort by relevance (importance + recency + access frequency)
        results.sort(key=lambda x: self._calculate_relevance(x, query), reverse=True)
        
        # 4. Limit results
        return results[:query.max_results]
    
    def _matches_query(self, item: MemoryItem, query: MemoryQuery) -> bool:
        """Check if memory item matches query criteria"""
        # Type filter
        if query.memory_types and item.memory_type not in query.memory_types:
            return False
        
        # Importance filter
        if query.min_importance:
            importance_order = [e for e in MemoryImportance]
            if importance_order.index(item.importance) < importance_order.index(query.min_importance):
                return False
        
        # Time range filter
        if query.time_range:
            start, end = query.time_range
            if not (start <= item.created_at <= end):
                return False
        
        # Content match (simplified - production would use embeddings)
        query_lower = query.query_text.lower()
        content_lower = item.content.lower()
        
        # Simple keyword matching
        query_words = set(query_lower.split())
        content_words = set(content_lower.split())
        overlap = len(query_words & content_words)
        
        if overlap == 0:
            return False
        
        return True
    
    def _calculate_relevance(self, item: MemoryItem, query: MemoryQuery) -> float:
        """Calculate relevance score for ranking"""
        score = 0.0
        
        # Importance weight (0-1)
        importance_weights = {
            MemoryImportance.CRITICAL: 1.0,
            MemoryImportance.HIGH: 0.8,
            MemoryImportance.MEDIUM: 0.6,
            MemoryImportance.LOW: 0.4,
            MemoryImportance.EPHEMERAL: 0.2
        }
        score += importance_weights[item.importance] * 0.3
        
        # Recency weight (0-1)
        created = datetime.fromisoformat(item.created_at)
        age_hours = (datetime.now() - created).total_seconds() / 3600
        recency_score = max(0, 1.0 - (age_hours / (24 * 30)))  # Decay over 30 days
        score += recency_score * 0.3
        
        # Access frequency weight (0-1)
        access_score = min(1.0, item.access_count / 10.0)  # Cap at 10 accesses
        score += access_score * 0.4
        
        return score
    
    def apply_forgetting(self):
        """
        Apply forgetting curve to memories
        
        Pattern from PDF: "Forgetting removes low-importance, old memories"
        Based on Ebbinghaus forgetting curve
        """
        if not self.forgetting_enabled:
            return
        
        now = datetime.now()
        forgotten_count = 0
        
        for memory_store in [self.episodic_memory, self.semantic_memory, self.procedural_memory]:
            to_forget = []
            
            for mem_id, item in memory_store.items():
                # Critical memories never forgotten
                if item.importance == MemoryImportance.CRITICAL:
                    continue
                
                # Check retention period
                retention_days = self.retention_days[item.importance]
                if retention_days is None:
                    continue
                
                created = datetime.fromisoformat(item.created_at)
                age = (now - created).days
                
                if age > retention_days:
                    to_forget.append(mem_id)
            
            # Remove forgotten memories
            for mem_id in to_forget:
                memory_store[mem_id].consolidation_status = ConsolidationStatus.FORGOTTEN
                del memory_store[mem_id]
                forgotten_count += 1
        
        self.stats['forgotten'] += forgotten_count
        return forgotten_count
    
    def get_strategy_for_task(self, task_type: str) -> Optional[Strategy]:
        """
        Retrieve best strategy for task type
        
        Pattern from PDF: "Procedural memory provides task-specific strategies"
        """
        matching_strategies = [
            s for s in self.procedural_memory.values()
            if s.task_type == task_type
        ]
        
        if not matching_strategies:
            return None
        
        # Return strategy with highest success rate
        best_strategy = max(matching_strategies, key=lambda s: s.success_rate)
        best_strategy.access()
        
        return best_strategy
    
    def consolidate_experiences(self, time_window_hours: int = 24) -> List[Fact]:
        """
        Consolidate recent episodes into semantic facts
        
        Pattern from PDF: "Memory consolidation converts episodes to semantic knowledge"
        """
        now = datetime.now()
        cutoff = now - timedelta(hours=time_window_hours)
        
        recent_episodes = [
            e for e in self.episodic_memory.values()
            if datetime.fromisoformat(e.created_at) > cutoff
        ]
        
        # Extract common patterns/facts from episodes
        facts = []
        
        # Group episodes by participants
        participant_groups = defaultdict(list)
        for episode in recent_episodes:
            for participant in episode.participants:
                participant_groups[participant].append(episode)
        
        # Create facts about frequent interactions
        for participant, episodes in participant_groups.items():
            if len(episodes) >= 2:  # Multiple interactions
                fact = self.store_fact(
                    content=f"Frequent interaction with {participant}",
                    subject="user",
                    predicate="frequently_interacts_with",
                    obj=participant,
                    confidence=min(1.0, len(episodes) / 10.0),
                    importance=MemoryImportance.HIGH
                )
                facts.append(fact)
        
        return facts
    
    def _generate_memory_id(self, content: str) -> str:
        """Generate unique memory ID"""
        timestamp = datetime.now().isoformat()
        hash_obj = hashlib.md5(f"{content}_{timestamp}".encode())
        return f"mem_{hash_obj.hexdigest()[:16]}"
    
    # ============================================================================
    # CROSS-MODULE INTEGRATIONS
    # ============================================================================
    
    def integrate_with_context_manager(self, context_module) -> Dict[str, Any]:
        """
        Provide long-term conversation memory
        
        Integration with Module 7 (ContextManager)
        Pattern: Episodes become persistent conversation history
        """
        return {
            'integration': 'persistent_conversation_memory',
            'benefits': [
                'Episodic memory stores full conversations',
                'Semantic facts extracted from patterns',
                'Automatic forgetting of old chats',
                'Memory-augmented context retrieval'
            ],
            'workflow': [
                '1. Store each conversation as episode',
                '2. Extract facts from conversation patterns',
                '3. Retrieve relevant past conversations',
                '4. Augment current context with memories',
                '5. Apply forgetting to old conversations'
            ]
        }
    
    def integrate_with_knowledge_graph(self, kg_module) -> Dict[str, Any]:
        """
        Semantic memory backed by knowledge graph
        
        Integration with Module 22 (KnowledgeGraph)
        Pattern: Facts stored as graph triples
        """
        return {
            'integration': 'graph_backed_semantic_memory',
            'benefits': [
                'Facts stored as (subject, predicate, object) triples',
                'Graph reasoning over memories',
                'Entity-centric memory organization',
                'Relationship-based memory retrieval'
            ],
            'memory_to_graph': {
                'episodic': 'Events with participants as entities',
                'semantic': 'Direct mapping to graph triples',
                'procedural': 'Task types as entity classes'
            }
        }
    
    def integrate_with_agentic_workflows(self, agent_module) -> Dict[str, Any]:
        """
        Procedural memory for agent strategies
        
        Integration with Module 23 (AgenticWorkflows)
        Pattern: Learn successful strategies from experience
        """
        return {
            'integration': 'learned_agent_strategies',
            'benefits': [
                'Store successful tool-use patterns',
                'Learn from failed attempts',
                'Optimize strategy selection over time',
                'Transfer learning across similar tasks'
            ],
            'learning_loop': [
                '1. Agent executes task with strategy',
                '2. Record outcome in procedural memory',
                '3. Update strategy success metrics',
                '4. Retrieve best strategy for future tasks',
                '5. Gradually improve performance'
            ]
        }
    
    def integrate_with_rag_retrieval(self, rag_module) -> Dict[str, Any]:
        """
        Memory-augmented RAG
        
        Integration with Module 8 (RAGRetrieval)
        Pattern: Combine external docs with internal memories
        """
        return {
            'integration': 'memory_augmented_rag',
            'benefits': [
                'Personal memories + external knowledge',
                'Episodic context for document retrieval',
                'Learned document preferences',
                'Memory-guided query expansion'
            ],
            'combined_retrieval': [
                '1. Query episodic memory for context',
                '2. Query semantic memory for facts',
                '3. Query procedural memory for strategies',
                '4. Query RAG for external documents',
                '5. Synthesize all memory sources'
            ]
        }
    
    def integrate_with_embedding_manager(self, embedding_module) -> Dict[str, Any]:
        """
        Semantic similarity for memory retrieval
        
        Integration with Module 4 (EmbeddingManager)
        Pattern: Embed memories for similarity search
        """
        return {
            'integration': 'semantic_memory_retrieval',
            'benefits': [
                'Similarity-based memory recall',
                'Fuzzy memory matching',
                'Cross-memory-type associations',
                'Efficient vector search'
            ],
            'embedding_strategy': {
                'episodic': 'Embed full episode narrative',
                'semantic': 'Embed fact content + triple',
                'procedural': 'Embed task description + steps'
            }
        }
    
    # ============================================================================
    # MODULE INTERFACE IMPLEMENTATION
    # ============================================================================
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute memory operations
        
        Supported operations:
        - store_episode: Store episodic memory
        - store_fact: Store semantic memory
        - store_strategy: Store procedural memory
        - retrieve: Query memories
        - consolidate: Convert episodes to facts
        - forget: Apply forgetting curve
        - get_strategy: Retrieve task strategy
        """
        operation = inputs.get('operation', 'retrieve')
        
        if operation == 'store_episode':
            episode = self.store_episode(
                content=inputs.get('content', ''),
                participants=inputs.get('participants'),
                location=inputs.get('location'),
                outcome=inputs.get('outcome'),
                importance=MemoryImportance[inputs.get('importance', 'MEDIUM')]
            )
            return {'episode': episode.to_dict(), 'success': True}
        
        elif operation == 'store_fact':
            fact = self.store_fact(
                content=inputs.get('content', ''),
                subject=inputs.get('subject', ''),
                predicate=inputs.get('predicate', ''),
                obj=inputs.get('object', ''),
                confidence=inputs.get('confidence', 1.0),
                importance=MemoryImportance[inputs.get('importance', 'MEDIUM')]
            )
            return {'fact': fact.to_dict(), 'success': True}
        
        elif operation == 'store_strategy':
            strategy = self.store_strategy(
                content=inputs.get('content', ''),
                task_type=inputs.get('task_type', ''),
                steps=inputs.get('steps', []),
                importance=MemoryImportance[inputs.get('importance', 'HIGH')]
            )
            return {'strategy': strategy.to_dict(), 'success': True}
        
        elif operation == 'retrieve':
            query_text = inputs.get('query', '')
            memory_types_str = inputs.get('memory_types', [])
            memory_types = [MemoryType[t] for t in memory_types_str] if memory_types_str else None
            
            query = MemoryQuery(
                query_text=query_text,
                memory_types=memory_types,
                max_results=inputs.get('max_results', 10),
                similarity_threshold=inputs.get('similarity_threshold', 0.7)
            )
            
            results = self.retrieve(query)
            return {
                'memories': [m.to_dict() for m in results],
                'count': len(results)
            }
        
        elif operation == 'consolidate':
            facts = self.consolidate_experiences(
                time_window_hours=inputs.get('time_window_hours', 24)
            )
            return {
                'consolidated_facts': [f.to_dict() for f in facts],
                'count': len(facts)
            }
        
        elif operation == 'forget':
            forgotten = self.apply_forgetting()
            return {
                'forgotten_count': forgotten,
                'total_remaining': self.stats['total_memories']
            }
        
        elif operation == 'get_strategy':
            task_type = inputs.get('task_type', '')
            strategy = self.get_strategy_for_task(task_type)
            
            if strategy:
                return {
                    'strategy': strategy.to_dict(),
                    'steps': strategy.steps,
                    'success_rate': strategy.success_rate
                }
            return {'strategy': None}
        
        elif operation == 'stats':
            return {
                'statistics': self.stats,
                'working_memory_size': len(self.working_memory),
                'memory_breakdown': {
                    'episodic': len(self.episodic_memory),
                    'semantic': len(self.semantic_memory),
                    'procedural': len(self.procedural_memory)
                }
            }
        
        return {'error': f'Unknown operation: {operation}'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema for memory operations"""
        return {
            'store_episode': {
                'episode': 'dict',
                'success': 'bool'
            },
            'retrieve': {
                'memories': 'list[dict]',
                'count': 'int'
            },
            'consolidate': {
                'consolidated_facts': 'list[dict]',
                'count': 'int'
            },
            'stats': {
                'statistics': 'dict',
                'working_memory_size': 'int',
                'memory_breakdown': 'dict'
            }
        }
