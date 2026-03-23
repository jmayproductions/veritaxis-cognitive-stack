"""
Module 22: Knowledge Graph Integration
Extracted from: Building AI Agents with LLMs, RAG, and Knowledge Graphs (2025)

Key capabilities:
- Entity extraction and relationship mapping
- Graph RAG for enhanced retrieval
- Knowledge graph reasoning and inference
- Triple store management
- Graph-based context enhancement

Integration points:
- RAGRetrieval: Graph-enhanced retrieval
- ContextManager: Graph-based context expansion
- StructuredQuery: Cypher/SPARQL generation
- MultimodalIntegration: Visual entity extraction
- PromptEngineering: Graph-aware prompts
"""

from typing import Dict, List, Any, Optional, Tuple, Set
from dataclasses import dataclass
from enum import Enum
import json
from datetime import datetime
from pathlib import Path
import hashlib

try:
    from ..base_module import BaseModule
except ImportError:
    try:
        from core.intelligence.base_module import BaseModule
    except ImportError:
        class BaseModule:
            def __init__(self, config: Optional[Dict[str, Any]] = None):
                self.config = config or {}


class GraphType(Enum):
    """Types of knowledge graphs"""
    RDF = "rdf"  # Resource Description Framework
    PROPERTY_GRAPH = "property_graph"  # Neo4j-style
    HYPERGRAPH = "hypergraph"  # Multi-entity relationships
    TEMPORAL = "temporal"  # Time-aware graphs


class EntityType(Enum):
    """Common entity types"""
    PERSON = "person"
    ORGANIZATION = "organization"
    LOCATION = "location"
    PRODUCT = "product"
    EVENT = "event"
    CONCEPT = "concept"
    DOCUMENT = "document"
    UNKNOWN = "unknown"


class RelationType(Enum):
    """Common relationship types"""
    IS_A = "is_a"
    PART_OF = "part_of"
    LOCATED_IN = "located_in"
    WORKS_FOR = "works_for"
    CREATED_BY = "created_by"
    RELATED_TO = "related_to"
    CAUSES = "causes"
    TEMPORAL = "temporal"
    CUSTOM = "custom"


class ReasoningType(Enum):
    """Types of graph reasoning"""
    TRANSITIVE = "transitive"  # A->B, B->C => A->C
    SYMMETRIC = "symmetric"  # A->B => B->A
    INVERSE = "inverse"  # spouse_of is inverse of spouse_of
    COMPOSITION = "composition"  # Combine multiple relations
    TEMPORAL_INFERENCE = "temporal"  # Time-based reasoning


@dataclass(frozen=True, eq=True)
class Entity:
    """Represents an entity in the knowledge graph"""
    id: str
    name: str
    type: EntityType
    properties: tuple  # Changed from Dict to make hashable
    confidence: float
    source: str
    
    def __hash__(self):
        return hash(self.id)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type.value,
            'properties': dict(self.properties) if self.properties else {},
            'confidence': self.confidence,
            'source': self.source
        }


@dataclass
class Relationship:
    """Represents a relationship between entities"""
    id: str
    source_entity: str
    target_entity: str
    relation_type: RelationType
    properties: Dict[str, Any]
    confidence: float
    bidirectional: bool = False
    
    def to_triple(self) -> Tuple[str, str, str]:
        """Convert to RDF-style triple"""
        return (self.source_entity, self.relation_type.value, self.target_entity)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'source': self.source_entity,
            'target': self.target_entity,
            'type': self.relation_type.value,
            'properties': self.properties,
            'confidence': self.confidence,
            'bidirectional': self.bidirectional
        }


@dataclass
class GraphQuery:
    """Query configuration for knowledge graph"""
    query_text: str
    max_depth: int = 2
    min_confidence: float = 0.7
    entity_types: Optional[List[EntityType]] = None
    relation_types: Optional[List[RelationType]] = None
    use_reasoning: bool = True


@dataclass
class GraphRAGResult:
    """Results from graph-enhanced RAG"""
    entities: List[Entity]
    relationships: List[Relationship]
    subgraph: Dict[str, Any]
    context: str
    reasoning_path: List[str]
    confidence: float


class KnowledgeGraphModule(BaseModule):
    """
    Knowledge Graph Integration Module
    
    Implements graph-based reasoning and retrieval for LLM applications.
    Supports entity extraction, relationship mapping, and graph RAG.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.module_name = "KnowledgeGraphModule"
        
        # Graph storage (in-memory for demo, would use Neo4j/RDF store in production)
        self.entities: Dict[str, Entity] = {}
        self.relationships: Dict[str, Relationship] = {}
        self.entity_index: Dict[str, Set[str]] = {}  # name -> entity IDs
        
        # Reasoning rules
        self.reasoning_rules = self._initialize_reasoning_rules()
        
        # Graph statistics
        self.stats = {
            'total_entities': 0,
            'total_relationships': 0,
            'entity_types': {},
            'relation_types': {},
            'avg_connectivity': 0.0
        }
    
    def _initialize_reasoning_rules(self) -> Dict[str, Any]:
        """Initialize logical reasoning rules for graph inference"""
        return {
            'transitive': [
                # If A part_of B and B part_of C, then A part_of C
                ('part_of', 'part_of', 'part_of'),
                # If A located_in B and B located_in C, then A located_in C
                ('located_in', 'located_in', 'located_in'),
            ],
            'symmetric': [
                # spouse_of is symmetric
                ('spouse_of', 'spouse_of'),
                # colleague_of is symmetric
                ('colleague_of', 'colleague_of'),
            ],
            'inverse': [
                # parent_of and child_of are inverses
                ('parent_of', 'child_of'),
                ('manages', 'managed_by'),
            ]
        }
    
    def extract_entities(
        self,
        text: str,
        use_llm: bool = True,
        confidence_threshold: float = 0.7
    ) -> List[Entity]:
        """
        Extract entities from text using LLM
        
        In production, this would use:
        - GPT-4 for entity extraction
        - spaCy NER for fast extraction
        - Custom fine-tuned models
        
        Pattern from PDF: "Entity extraction is the first step in KG construction"
        """
        if use_llm:
            # Simulate LLM-based entity extraction
            prompt = f"""Extract all entities from the following text.
For each entity, identify:
1. Entity name
2. Entity type (person, organization, location, product, event, concept)
3. Key properties

Text: {text}

Return as JSON array."""
            
            # Simulate response (in production, call actual LLM)
            entities = self._simulate_entity_extraction(text)
        else:
            # Use rule-based extraction
            entities = self._rule_based_entity_extraction(text)
        
        # Filter by confidence
        entities = [e for e in entities if e.confidence >= confidence_threshold]
        
        # Store entities
        for entity in entities:
            self.add_entity(entity)
        
        return entities
    
    def _simulate_entity_extraction(self, text: str) -> List[Entity]:
        """Simulate LLM entity extraction (would be real LLM in production)"""
        entities = []
        
        # Common patterns for demonstration
        if 'python' in text.lower():
            entities.append(Entity(
                id=self._generate_entity_id('Python'),
                name='Python',
                type=EntityType.PRODUCT,
                properties=tuple([('category', 'programming_language'), ('paradigm', 'multi-paradigm')]),
                confidence=0.95,
                source='llm_extraction'
            ))
        
        if 'openai' in text.lower() or 'gpt' in text.lower():
            entities.append(Entity(
                id=self._generate_entity_id('OpenAI'),
                name='OpenAI',
                type=EntityType.ORGANIZATION,
                properties=tuple([('industry', 'ai_research'), ('founded', 2015)]),
                confidence=0.98,
                source='llm_extraction'
            ))
        
        if 'knowledge graph' in text.lower():
            entities.append(Entity(
                id=self._generate_entity_id('Knowledge Graph'),
                name='Knowledge Graph',
                type=EntityType.CONCEPT,
                properties=tuple([('domain', 'ai'), ('representation', 'graph')]),
                confidence=0.92,
                source='llm_extraction'
            ))
        
        return entities
    
    def _rule_based_entity_extraction(self, text: str) -> List[Entity]:
        """Fast rule-based entity extraction"""
        # Simplified version - production would use spaCy
        entities = []
        
        # Capitalized words heuristic
        words = text.split()
        for word in words:
            if word and word[0].isupper() and len(word) > 2:
                entities.append(Entity(
                    id=self._generate_entity_id(word),
                    name=word,
                    type=EntityType.UNKNOWN,
                    properties=tuple(),
                    confidence=0.6,
                    source='rule_based'
                ))
        
        return entities
    
    def extract_relationships(
        self,
        text: str,
        entities: List[Entity],
        use_llm: bool = True
    ) -> List[Relationship]:
        """
        Extract relationships between entities
        
        Pattern from PDF: "Triplet extraction: (subject, predicate, object)"
        """
        if use_llm:
            # Simulate LLM-based relationship extraction
            relationships = self._simulate_relationship_extraction(text, entities)
        else:
            # Use pattern matching
            relationships = self._pattern_based_relationship_extraction(text, entities)
        
        # Store relationships
        for rel in relationships:
            self.add_relationship(rel)
        
        return relationships
    
    def _simulate_relationship_extraction(
        self,
        text: str,
        entities: List[Entity]
    ) -> List[Relationship]:
        """Simulate LLM relationship extraction"""
        relationships = []
        
        # Create relationships based on co-occurrence and context
        entity_dict = {e.name: e for e in entities}
        
        if 'Python' in entity_dict and 'OpenAI' in entity_dict:
            relationships.append(Relationship(
                id=self._generate_relationship_id(),
                source_entity=entity_dict['OpenAI'].id,
                target_entity=entity_dict['Python'].id,
                relation_type=RelationType.RELATED_TO,
                properties={'context': 'uses_for_development'},
                confidence=0.85,
                bidirectional=True
            ))
        
        if 'Knowledge Graph' in entity_dict and 'OpenAI' in entity_dict:
            relationships.append(Relationship(
                id=self._generate_relationship_id(),
                source_entity=entity_dict['OpenAI'].id,
                target_entity=entity_dict['Knowledge Graph'].id,
                relation_type=RelationType.RELATED_TO,
                properties={'context': 'research_area'},
                confidence=0.88,
                bidirectional=False
            ))
        
        return relationships
    
    def _pattern_based_relationship_extraction(
        self,
        text: str,
        entities: List[Entity]
    ) -> List[Relationship]:
        """Extract relationships using linguistic patterns"""
        relationships = []
        
        # Pattern: "X is a Y" -> IS_A relationship
        # Pattern: "X works for Y" -> WORKS_FOR relationship
        # Pattern: "X located in Y" -> LOCATED_IN relationship
        
        # Simplified for demonstration
        return relationships
    
    def add_entity(self, entity: Entity) -> None:
        """Add entity to graph"""
        self.entities[entity.id] = entity
        
        # Update index
        name_lower = entity.name.lower()
        if name_lower not in self.entity_index:
            self.entity_index[name_lower] = set()
        self.entity_index[name_lower].add(entity.id)
        
        # Update stats
        self.stats['total_entities'] = len(self.entities)
        type_name = entity.type.value
        self.stats['entity_types'][type_name] = self.stats['entity_types'].get(type_name, 0) + 1
    
    def add_relationship(self, relationship: Relationship) -> None:
        """Add relationship to graph"""
        self.relationships[relationship.id] = relationship
        
        # Update stats
        self.stats['total_relationships'] = len(self.relationships)
        type_name = relationship.relation_type.value
        self.stats['relation_types'][type_name] = self.stats['relation_types'].get(type_name, 0) + 1
    
    def find_entity(self, name: str, fuzzy: bool = True) -> Optional[Entity]:
        """Find entity by name"""
        name_lower = name.lower()
        
        if name_lower in self.entity_index:
            entity_ids = self.entity_index[name_lower]
            if entity_ids:
                return self.entities[next(iter(entity_ids))]
        
        if fuzzy:
            # Fuzzy matching
            for indexed_name, entity_ids in self.entity_index.items():
                if name_lower in indexed_name or indexed_name in name_lower:
                    return self.entities[next(iter(entity_ids))]
        
        return None
    
    def get_neighbors(
        self,
        entity_id: str,
        max_depth: int = 1,
        relation_types: Optional[List[RelationType]] = None
    ) -> Dict[str, Any]:
        """
        Get neighboring entities in the graph
        
        Pattern from PDF: "Graph traversal for context expansion"
        """
        neighbors = {
            'entities': [],
            'relationships': [],
            'depth': max_depth
        }
        
        visited = set([entity_id])
        current_level = {entity_id}
        
        for depth in range(max_depth):
            next_level = set()
            
            for ent_id in current_level:
                # Find outgoing relationships
                for rel_id, rel in self.relationships.items():
                    if relation_types and rel.relation_type not in relation_types:
                        continue
                    
                    if rel.source_entity == ent_id and rel.target_entity not in visited:
                        neighbors['relationships'].append(rel)
                        neighbors['entities'].append(self.entities[rel.target_entity])
                        visited.add(rel.target_entity)
                        next_level.add(rel.target_entity)
                    
                    # Handle bidirectional
                    if rel.bidirectional and rel.target_entity == ent_id and rel.source_entity not in visited:
                        neighbors['relationships'].append(rel)
                        neighbors['entities'].append(self.entities[rel.source_entity])
                        visited.add(rel.source_entity)
                        next_level.add(rel.source_entity)
            
            current_level = next_level
            if not current_level:
                break
        
        return neighbors
    
    def apply_reasoning(
        self,
        reasoning_type: ReasoningType
    ) -> List[Relationship]:
        """
        Apply logical reasoning to infer new relationships
        
        Pattern from PDF: "Knowledge graph reasoning to predict missing relationships"
        Example: If A husband_of B and A father_of C, infer B mother_of C
        """
        inferred = []
        
        if reasoning_type == ReasoningType.TRANSITIVE:
            inferred = self._apply_transitive_reasoning()
        elif reasoning_type == ReasoningType.SYMMETRIC:
            inferred = self._apply_symmetric_reasoning()
        elif reasoning_type == ReasoningType.INVERSE:
            inferred = self._apply_inverse_reasoning()
        
        # Add inferred relationships
        for rel in inferred:
            if rel.id not in self.relationships:
                self.add_relationship(rel)
        
        return inferred
    
    def _apply_transitive_reasoning(self) -> List[Relationship]:
        """Apply transitive closure reasoning"""
        inferred = []
        
        # For each transitive rule
        for rel1_type, rel2_type, result_type in self.reasoning_rules['transitive']:
            # Find all chains A->B->C
            for rel1_id, rel1 in self.relationships.items():
                if rel1.relation_type.value != rel1_type:
                    continue
                
                for rel2_id, rel2 in self.relationships.items():
                    if rel2.relation_type.value != rel2_type:
                        continue
                    
                    # Check if they form a chain
                    if rel1.target_entity == rel2.source_entity:
                        # Create inferred relationship A->C
                        new_rel = Relationship(
                            id=self._generate_relationship_id(),
                            source_entity=rel1.source_entity,
                            target_entity=rel2.target_entity,
                            relation_type=RelationType.PART_OF if result_type == 'part_of' else RelationType.LOCATED_IN,
                            properties={'inferred': True, 'rule': 'transitive'},
                            confidence=min(rel1.confidence, rel2.confidence) * 0.9,
                            bidirectional=False
                        )
                        
                        # Check if not already exists
                        exists = any(
                            r.source_entity == new_rel.source_entity and
                            r.target_entity == new_rel.target_entity and
                            r.relation_type == new_rel.relation_type
                            for r in self.relationships.values()
                        )
                        
                        if not exists:
                            inferred.append(new_rel)
        
        return inferred
    
    def _apply_symmetric_reasoning(self) -> List[Relationship]:
        """Apply symmetric relationship inference"""
        inferred = []
        
        for rel_id, rel in self.relationships.items():
            if not rel.bidirectional:
                continue
            
            # Check if reverse exists
            reverse_exists = any(
                r.source_entity == rel.target_entity and
                r.target_entity == rel.source_entity and
                r.relation_type == rel.relation_type
                for r in self.relationships.values()
            )
            
            if not reverse_exists:
                reverse_rel = Relationship(
                    id=self._generate_relationship_id(),
                    source_entity=rel.target_entity,
                    target_entity=rel.source_entity,
                    relation_type=rel.relation_type,
                    properties={'inferred': True, 'rule': 'symmetric'},
                    confidence=rel.confidence,
                    bidirectional=True
                )
                inferred.append(reverse_rel)
        
        return inferred
    
    def _apply_inverse_reasoning(self) -> List[Relationship]:
        """Apply inverse relationship inference"""
        # Example: parent_of implies child_of in reverse
        # Simplified for demonstration
        return []
    
    def graph_rag_retrieval(
        self,
        query: GraphQuery
    ) -> GraphRAGResult:
        """
        Graph-enhanced RAG retrieval
        
        Pattern from PDF: "Graph RAG combines traditional retrieval with graph traversal"
        Benefits: Better context, entity disambiguation, relationship awareness
        """
        # 1. Extract entities from query
        query_entities = self.extract_entities(query.query_text, use_llm=True)
        
        # 2. Find relevant entities in graph
        relevant_entities = []
        for qe in query_entities:
            graph_entity = self.find_entity(qe.name)
            if graph_entity:
                relevant_entities.append(graph_entity)
        
        # 3. Expand context through graph traversal
        all_entities = set(relevant_entities)
        all_relationships = []
        reasoning_path = []
        
        for entity in relevant_entities:
            neighbors = self.get_neighbors(
                entity.id,
                max_depth=query.max_depth,
                relation_types=query.relation_types
            )
            
            all_entities.update(neighbors['entities'])
            all_relationships.extend(neighbors['relationships'])
            reasoning_path.append(f"Expanded from {entity.name} (depth={query.max_depth})")
        
        # 4. Apply reasoning if enabled
        if query.use_reasoning:
            inferred = self.apply_reasoning(ReasoningType.TRANSITIVE)
            all_relationships.extend(inferred)
            if inferred:
                reasoning_path.append(f"Applied reasoning: {len(inferred)} relationships inferred")
        
        # 5. Build subgraph
        subgraph = self._build_subgraph(list(all_entities), all_relationships)
        
        # 6. Generate context from subgraph
        context = self._subgraph_to_context(subgraph)
        
        # 7. Calculate confidence
        avg_confidence = sum(e.confidence for e in all_entities) / len(all_entities) if all_entities else 0.0
        
        return GraphRAGResult(
            entities=list(all_entities),
            relationships=all_relationships,
            subgraph=subgraph,
            context=context,
            reasoning_path=reasoning_path,
            confidence=avg_confidence
        )
    
    def _build_subgraph(
        self,
        entities: List[Entity],
        relationships: List[Relationship]
    ) -> Dict[str, Any]:
        """Build subgraph representation"""
        entity_ids = {e.id for e in entities}
        
        # Filter relationships to only those within entity set
        filtered_rels = [
            r for r in relationships
            if r.source_entity in entity_ids and r.target_entity in entity_ids
        ]
        
        return {
            'nodes': [e.to_dict() for e in entities],
            'edges': [r.to_dict() for r in filtered_rels],
            'node_count': len(entities),
            'edge_count': len(filtered_rels)
        }
    
    def _subgraph_to_context(self, subgraph: Dict[str, Any]) -> str:
        """Convert subgraph to natural language context"""
        context_parts = []
        
        context_parts.append(f"Knowledge Graph Context ({subgraph['node_count']} entities, {subgraph['edge_count']} relationships):\n")
        
        # List entities
        for node in subgraph['nodes'][:10]:  # Limit to top 10
            context_parts.append(f"- {node['name']} ({node['type']})")
        
        # List relationships
        context_parts.append("\nKey Relationships:")
        for edge in subgraph['edges'][:10]:  # Limit to top 10
            source_name = next((n['name'] for n in subgraph['nodes'] if n['id'] == edge['source']), 'Unknown')
            target_name = next((n['name'] for n in subgraph['nodes'] if n['id'] == edge['target']), 'Unknown')
            context_parts.append(f"- {source_name} --[{edge['type']}]--> {target_name}")
        
        return '\n'.join(context_parts)
    
    def generate_cypher_query(self, natural_language: str) -> str:
        """
        Generate Cypher query from natural language
        
        Integration with Module 20 (StructuredQuery)
        """
        # Simplified - production would use LLM
        if 'find all' in natural_language.lower():
            return "MATCH (n) RETURN n LIMIT 100"
        elif 'connected to' in natural_language.lower():
            return "MATCH (a)-[r]-(b) WHERE a.name = $name RETURN a, r, b"
        else:
            return "MATCH (n) RETURN n LIMIT 10"
    
    def _generate_entity_id(self, name: str) -> str:
        """Generate unique entity ID"""
        hash_obj = hashlib.md5(name.encode())
        return f"ent_{hash_obj.hexdigest()[:16]}"
    
    def _generate_relationship_id(self) -> str:
        """Generate unique relationship ID"""
        timestamp = datetime.now().isoformat()
        hash_obj = hashlib.md5(timestamp.encode())
        return f"rel_{hash_obj.hexdigest()[:16]}"
    
    # ============================================================================
    # CROSS-MODULE INTEGRATIONS
    # ============================================================================
    
    def integrate_with_rag(self, rag_module) -> Dict[str, Any]:
        """
        Enhance RAG retrieval with graph context
        
        Integration with Module 6 (RAGRetrieval)
        Pattern: Graph RAG provides structured context to traditional RAG
        """
        return {
            'integration': 'rag_enhancement',
            'benefits': [
                'Entity disambiguation in queries',
                'Relationship-aware context expansion',
                'Multi-hop reasoning over documents',
                'Structured knowledge augmentation'
            ],
            'workflow': [
                '1. Traditional RAG retrieves documents',
                '2. Extract entities from documents',
                '3. Expand context through graph traversal',
                '4. Combine graph + document context',
                '5. Generate graph-aware response'
            ]
        }
    
    def integrate_with_context_manager(self, context_module) -> Dict[str, Any]:
        """
        Provide graph-based context expansion
        
        Integration with Module 7 (ContextManager)
        Pattern: Graph provides structured long-term memory
        """
        return {
            'integration': 'context_expansion',
            'benefits': [
                'Persistent entity memory across sessions',
                'Relationship tracking over time',
                'Automatic context inference through graph',
                'Structured conversation memory'
            ],
            'graph_context_types': [
                'entity_history',
                'relationship_evolution',
                'temporal_patterns',
                'cross-session_connections'
            ]
        }
    
    def integrate_with_multimodal(self, multimodal_module) -> Dict[str, Any]:
        """
        Extract visual entities and relationships
        
        Integration with Module 18 (MultimodalIntegration)
        Pattern: Vision models extract entities from images/videos
        """
        return {
            'integration': 'visual_entity_extraction',
            'capabilities': [
                'Face recognition -> person entities',
                'Object detection -> product entities',
                'Scene understanding -> location entities',
                'Video analysis -> event entities'
            ],
            'workflow': [
                '1. Analyze image/video with vision model',
                '2. Extract detected objects as entities',
                '3. Identify spatial relationships',
                '4. Build visual knowledge graph',
                '5. Merge with text-based graph'
            ]
        }
    
    def integrate_with_structured_query(self, query_module) -> Dict[str, Any]:
        """
        Generate graph queries (Cypher/SPARQL)
        
        Integration with Module 20 (StructuredQuery)
        Pattern: Natural language to graph query languages
        """
        return {
            'integration': 'graph_query_generation',
            'query_languages': [
                'Cypher (Neo4j)',
                'SPARQL (RDF)',
                'Gremlin (TinkerPop)',
                'GraphQL'
            ],
            'query_types': [
                'path_finding: Find shortest path between entities',
                'pattern_matching: Match complex graph patterns',
                'aggregation: Count/sum over subgraphs',
                'traversal: Multi-hop neighbor queries'
            ]
        }
    
    def integrate_with_prompt_engineering(self, prompt_module) -> Dict[str, Any]:
        """
        Inject graph context into prompts
        
        Integration with Module 1 (PromptEngineering)
        Pattern: Graph context enhances prompt quality
        """
        graph_context = f"""
Relevant Knowledge Graph:
- Total entities: {self.stats['total_entities']}
- Total relationships: {self.stats['total_relationships']}
- Entity types: {', '.join(self.stats['entity_types'].keys())}

Use this structured knowledge to provide accurate, fact-based responses.
"""
        
        return {
            'integration': 'graph_aware_prompts',
            'context_injection': graph_context,
            'benefits': [
                'Reduced hallucination through grounding',
                'Entity-aware generation',
                'Relationship-based reasoning',
                'Structured fact verification'
            ]
        }
    
    # ============================================================================
    # MODULE INTERFACE IMPLEMENTATION
    # ============================================================================
    
    def execute(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute knowledge graph operations
        
        Supported operations:
        - extract_entities: Extract entities from text
        - extract_relationships: Extract relationships
        - graph_rag: Graph-enhanced retrieval
        - reasoning: Apply logical inference
        - query: Natural language graph queries
        """
        operation = inputs.get('operation', 'graph_rag')
        
        if operation == 'extract_entities':
            text = inputs.get('text', '')
            entities = self.extract_entities(text)
            return {
                'entities': [e.to_dict() for e in entities],
                'count': len(entities)
            }
        
        elif operation == 'extract_relationships':
            text = inputs.get('text', '')
            entities_data = inputs.get('entities', [])
            entities = [Entity(**e) if isinstance(e, dict) else e for e in entities_data]
            
            relationships = self.extract_relationships(text, entities)
            return {
                'relationships': [r.to_dict() for r in relationships],
                'count': len(relationships)
            }
        
        elif operation == 'graph_rag':
            query_text = inputs.get('query', '')
            max_depth = inputs.get('max_depth', 2)
            
            query = GraphQuery(
                query_text=query_text,
                max_depth=max_depth,
                use_reasoning=inputs.get('use_reasoning', True)
            )
            
            result = self.graph_rag_retrieval(query)
            
            return {
                'entities': [e.to_dict() for e in result.entities],
                'relationships': [r.to_dict() for r in result.relationships],
                'subgraph': result.subgraph,
                'context': result.context,
                'reasoning_path': result.reasoning_path,
                'confidence': result.confidence
            }
        
        elif operation == 'reasoning':
            reasoning_type = ReasoningType[inputs.get('type', 'TRANSITIVE')]
            inferred = self.apply_reasoning(reasoning_type)
            
            return {
                'inferred_relationships': [r.to_dict() for r in inferred],
                'count': len(inferred),
                'type': reasoning_type.value
            }
        
        elif operation == 'query':
            nl_query = inputs.get('query', '')
            cypher = self.generate_cypher_query(nl_query)
            
            return {
                'cypher_query': cypher,
                'natural_language': nl_query
            }
        
        elif operation == 'stats':
            return {
                'statistics': self.stats,
                'entity_count': len(self.entities),
                'relationship_count': len(self.relationships)
            }
        
        return {'error': f'Unknown operation: {operation}'}
    
    def get_output_schema(self) -> Dict[str, Any]:
        """Define output schema for knowledge graph operations"""
        return {
            'graph_rag': {
                'entities': 'list[Entity]',
                'relationships': 'list[Relationship]',
                'subgraph': 'dict',
                'context': 'str',
                'reasoning_path': 'list[str]',
                'confidence': 'float'
            },
            'extract_entities': {
                'entities': 'list[Entity]',
                'count': 'int'
            },
            'reasoning': {
                'inferred_relationships': 'list[Relationship]',
                'count': 'int',
                'type': 'str'
            }
        }
