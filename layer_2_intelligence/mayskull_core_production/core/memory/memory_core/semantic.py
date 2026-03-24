#!/usr/bin/env python3
"""
MemoryCore - Semantic Memory
============================

Concept-based, meaning-oriented memory with relational knowledge graphs.
"""

from collections import defaultdict
from typing import Dict, List, Optional, Set, Tuple
import networkx as nx

from .schemas import (
    SemanticConcept,
    SemanticRelation,
    MemoryEntry,
)


class SemanticMemory:
    """
    Semantic memory implementation.
    
    Features:
    - Concept storage
    - Relationship graphs
    - Ontology support
    - Hierarchical concepts
    - Semantic search
    - Inference
    """
    
    def __init__(self):
        """Initialize semantic memory."""
        # Concept storage
        self._concepts: Dict[str, SemanticConcept] = {}
        self._concept_names: Dict[str, str] = {}  # Name -> ID
        
        # Relations
        self._relations: Dict[str, SemanticRelation] = {}
        
        # Graph for traversal
        self._graph = nx.DiGraph()
    
    async def store_concept(
        self,
        concept_name: str,
        definition: str = "",
        description: str = "",
        parent_concepts: Optional[List[str]] = None,
        examples: Optional[List[str]] = None,
        confidence: float = 1.0,
    ) -> SemanticConcept:
        """Store a semantic concept."""
        # Check if exists
        if concept_name in self._concept_names:
            concept_id = self._concept_names[concept_name]
            concept = self._concepts[concept_id]
            # Update
            concept.definition = definition or concept.definition
            concept.description = description or concept.description
            concept.confidence = confidence
            return concept
        
        # Create new concept
        concept = SemanticConcept(
            concept_name=concept_name,
            definition=definition,
            description=description,
            parent_concepts=parent_concepts or [],
            examples=examples or [],
            confidence=confidence,
        )
        
        self._concepts[concept.concept_id] = concept
        self._concept_names[concept_name] = concept.concept_id
        
        # Add to graph
        self._graph.add_node(concept.concept_id, name=concept_name)
        
        # Create parent relations
        for parent_name in (parent_concepts or []):
            await self.add_relation(
                concept_name,
                "is_a",
                parent_name,
                strength=1.0
            )
        
        return concept
    
    async def get_concept(self, concept_name: str) -> Optional[SemanticConcept]:
        """Retrieve concept by name."""
        concept_id = self._concept_names.get(concept_name)
        if not concept_id:
            return None
        
        concept = self._concepts[concept_id]
        concept.access_count += 1
        
        return concept
    
    async def add_relation(
        self,
        subject: str,
        predicate: str,
        object_name: str,
        strength: float = 1.0,
        confidence: float = 1.0,
        bidirectional: bool = False,
    ) -> SemanticRelation:
        """
        Add relationship between concepts.
        
        Args:
            subject: Subject concept name
            predicate: Relationship type (is_a, part_of, related_to, etc.)
            object_name: Object concept name
            strength: Relationship strength 0-1
            confidence: Confidence in relationship 0-1
            bidirectional: If true, create reverse relation
            
        Returns:
            Created relation
        """
        # Ensure concepts exist
        subject_concept = await self.get_concept(subject)
        object_concept = await self.get_concept(object_name)
        
        if not subject_concept:
            subject_concept = await self.store_concept(subject)
        if not object_concept:
            object_concept = await self.store_concept(object_name)
        
        # Create relation
        relation = SemanticRelation(
            subject_id=subject_concept.concept_id,
            predicate=predicate,
            object_id=object_concept.concept_id,
            strength=strength,
            confidence=confidence,
            bidirectional=bidirectional,
        )
        
        self._relations[relation.relation_id] = relation
        
        # Update concept relationships
        subject_concept.related_concepts.append(object_concept.concept_id)
        
        if predicate == "is_a":
            subject_concept.parent_concepts.append(object_concept.concept_id)
            object_concept.child_concepts.append(subject_concept.concept_id)
        
        # Update graph
        self._graph.add_edge(
            subject_concept.concept_id,
            object_concept.concept_id,
            predicate=predicate,
            strength=strength
        )
        
        # Bidirectional
        if bidirectional:
            self._graph.add_edge(
                object_concept.concept_id,
                subject_concept.concept_id,
                predicate=predicate,
                strength=strength
            )
        
        return relation
    
    async def get_related_concepts(
        self,
        concept_name: str,
        relation_types: Optional[List[str]] = None,
        max_depth: int = 1,
    ) -> List[Tuple[str, str, float]]:
        """
        Get related concepts.
        
        Args:
            concept_name: Starting concept
            relation_types: Filter by relation types
            max_depth: Maximum traversal depth
            
        Returns:
            List of (concept_name, relation, strength) tuples
        """
        concept = await self.get_concept(concept_name)
        if not concept:
            return []
        
        related = []
        visited = {concept.concept_id}
        queue = [(concept.concept_id, 0, 1.0)]  # (id, depth, strength)
        
        while queue:
            current_id, depth, strength = queue.pop(0)
            
            if depth >= max_depth:
                continue
            
            # Get neighbors
            for neighbor_id in self._graph.successors(current_id):
                if neighbor_id in visited:
                    continue
                
                edge_data = self._graph.get_edge_data(current_id, neighbor_id)
                predicate = edge_data.get("predicate", "related_to")
                edge_strength = edge_data.get("strength", 1.0)
                
                # Filter by relation type
                if relation_types and predicate not in relation_types:
                    continue
                
                neighbor_concept = self._concepts[neighbor_id]
                combined_strength = strength * edge_strength
                
                related.append((
                    neighbor_concept.concept_name,
                    predicate,
                    combined_strength
                ))
                
                visited.add(neighbor_id)
                queue.append((neighbor_id, depth + 1, combined_strength))
        
        # Sort by strength
        related.sort(key=lambda x: x[2], reverse=True)
        
        return related
    
    async def find_path(
        self,
        source: str,
        target: str,
    ) -> Optional[List[str]]:
        """
        Find semantic path between concepts.
        
        Args:
            source: Source concept name
            target: Target concept name
            
        Returns:
            List of concept names in path, or None
        """
        source_concept = await self.get_concept(source)
        target_concept = await self.get_concept(target)
        
        if not source_concept or not target_concept:
            return None
        
        try:
            path_ids = nx.shortest_path(
                self._graph,
                source_concept.concept_id,
                target_concept.concept_id
            )
            
            return [
                self._concepts[cid].concept_name
                for cid in path_ids
            ]
        except nx.NetworkXNoPath:
            return None
    
    async def search_concepts(
        self,
        query: str,
        limit: int = 10,
    ) -> List[SemanticConcept]:
        """
        Search concepts by name/description.
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            Matching concepts
        """
        query_lower = query.lower()
        matches = []
        
        for concept in self._concepts.values():
            score = 0.0
            
            # Name match
            if query_lower in concept.concept_name.lower():
                score += 1.0
            
            # Definition match
            if query_lower in concept.definition.lower():
                score += 0.5
            
            # Description match
            if query_lower in concept.description.lower():
                score += 0.3
            
            if score > 0:
                matches.append((score, concept))
        
        # Sort by score
        matches.sort(key=lambda x: x[0], reverse=True)
        
        return [c for _, c in matches[:limit]]
    
    def get_statistics(self) -> Dict:
        """Get semantic memory statistics."""
        return {
            "total_concepts": len(self._concepts),
            "total_relations": len(self._relations),
            "graph_nodes": self._graph.number_of_nodes(),
            "graph_edges": self._graph.number_of_edges(),
            "graph_density": nx.density(self._graph),
        }
