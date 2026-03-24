"""
Abstraction Engine
==================

Concept abstraction and hierarchy building.
"""

from typing import Dict, List, Optional, Any, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class AbstractionLevel(Enum):
    """Levels of abstraction"""
    CONCRETE = 0  # Specific instances
    LOW = 1  # Basic categories
    MEDIUM = 2  # Abstract categories
    HIGH = 3  # Very abstract concepts
    PHILOSOPHICAL = 4  # Most abstract


@dataclass
class AbstractConcept:
    """Abstract concept representation"""
    concept_id: str
    name: str
    level: AbstractionLevel
    
    # Specific instances or sub-concepts
    instances: List[str] = field(default_factory=list)
    
    # Common properties
    common_properties: Dict[str, Any] = field(default_factory=dict)
    
    # Abstraction relationships
    generalizes: List[str] = field(default_factory=list)  # More specific
    specialized_by: List[str] = field(default_factory=list)  # More abstract
    
    # Metadata
    confidence: float = 1.0
    created_at: datetime = field(default_factory=datetime.now)


class ConceptAbstractor:
    """Abstract concepts from instances"""
    
    def __init__(self):
        self.concepts: Dict[str, AbstractConcept] = {}
    
    def abstract_from_instances(
        self,
        instances: List[Dict[str, Any]],
        concept_name: str,
        level: AbstractionLevel = AbstractionLevel.LOW
    ) -> AbstractConcept:
        """
        Create abstract concept from instances
        
        Args:
            instances: List of instance dictionaries
            concept_name: Name for abstract concept
            level: Abstraction level
        
        Returns:
            AbstractConcept
        """
        # Extract common properties
        common_props = {}
        
        if instances:
            # Get all property keys
            all_keys = set()
            for inst in instances:
                all_keys.update(inst.keys())
            
            # Find properties common to all instances
            for key in all_keys:
                values = [inst.get(key) for inst in instances]
                
                # Check if all have same value
                unique_values = set(v for v in values if v is not None)
                
                if len(unique_values) == 1:
                    # Common property
                    common_props[key] = list(unique_values)[0]
                elif len(unique_values) > 0:
                    # Multiple values - store as set
                    common_props[f"{key}_values"] = list(unique_values)
        
        concept = AbstractConcept(
            concept_id=f"abstract:{concept_name}",
            name=concept_name,
            level=level,
            instances=[str(i.get('id', idx)) for idx, i in enumerate(instances)],
            common_properties=common_props,
            confidence=1.0 if instances else 0.5
        )
        
        self.concepts[concept.concept_id] = concept
        return concept
    
    def generalize(
        self,
        concept_ids: List[str],
        general_name: str
    ) -> Optional[AbstractConcept]:
        """Create more general concept from specific ones"""
        concepts = [
            self.concepts[cid]
            for cid in concept_ids
            if cid in self.concepts
        ]
        
        if not concepts:
            return None
        
        # Determine level (one higher than max of inputs)
        max_level_value = max(c.level.value for c in concepts)
        new_level = AbstractionLevel(min(max_level_value + 1, 4))
        
        # Combine instances
        all_instances = []
        for c in concepts:
            all_instances.extend(c.instances)
        
        # Find common properties across concepts
        common_props = {}
        if concepts:
            all_keys = set()
            for c in concepts:
                all_keys.update(c.common_properties.keys())
            
            for key in all_keys:
                values = [
                    c.common_properties.get(key)
                    for c in concepts
                    if key in c.common_properties
                ]
                
                unique_values = set(v for v in values if v is not None)
                
                if len(unique_values) == 1:
                    common_props[key] = list(unique_values)[0]
        
        general_concept = AbstractConcept(
            concept_id=f"abstract:{general_name}",
            name=general_name,
            level=new_level,
            instances=all_instances,
            common_properties=common_props,
            generalizes=concept_ids
        )
        
        # Update specialized_by for input concepts
        for cid in concept_ids:
            if cid in self.concepts:
                self.concepts[cid].specialized_by.append(general_concept.concept_id)
        
        self.concepts[general_concept.concept_id] = general_concept
        return general_concept


class PatternAbstractor:
    """Abstract patterns from sequences"""
    
    def __init__(self):
        self.patterns: Dict[str, Dict[str, Any]] = {}
    
    def extract_pattern(
        self,
        sequences: List[List[Any]],
        pattern_name: str
    ) -> Dict[str, Any]:
        """
        Extract common pattern from sequences
        
        Args:
            sequences: List of sequences
            pattern_name: Name for pattern
        
        Returns:
            Pattern dictionary
        """
        if not sequences:
            return {'name': pattern_name, 'pattern': [], 'confidence': 0.0}
        
        # Find common length
        lengths = [len(seq) for seq in sequences]
        min_length = min(lengths)
        
        # Extract common elements at each position
        pattern = []
        
        for i in range(min_length):
            elements = [seq[i] for seq in sequences]
            unique = set(elements)
            
            if len(unique) == 1:
                # All same - concrete element
                pattern.append(('concrete', list(unique)[0]))
            else:
                # Variable element
                pattern.append(('variable', f'?x{i}', list(unique)))
        
        # Calculate confidence
        total_positions = sum(lengths)
        matched_positions = sum(
            len([seq[i] for seq in sequences if i < len(seq)])
            for i in range(min_length)
            if len(set(seq[i] for seq in sequences if i < len(seq))) == 1
        )
        
        confidence = matched_positions / total_positions if total_positions > 0 else 0.0
        
        pattern_dict = {
            'name': pattern_name,
            'pattern': pattern,
            'num_sequences': len(sequences),
            'min_length': min_length,
            'confidence': confidence,
            'extracted_at': datetime.now()
        }
        
        self.patterns[pattern_name] = pattern_dict
        return pattern_dict
    
    def match_pattern(
        self,
        sequence: List[Any],
        pattern_name: str
    ) -> Tuple[bool, Dict[str, Any]]:
        """
        Check if sequence matches pattern
        
        Returns (matches, bindings)
        """
        if pattern_name not in self.patterns:
            return False, {}
        
        pattern = self.patterns[pattern_name]['pattern']
        
        if len(sequence) < len(pattern):
            return False, {}
        
        bindings = {}
        
        for i, (ptype, *pdata) in enumerate(pattern):
            if ptype == 'concrete':
                # Must match exactly
                if sequence[i] != pdata[0]:
                    return False, {}
            
            elif ptype == 'variable':
                # Bind variable
                var_name = pdata[0]
                bindings[var_name] = sequence[i]
        
        return True, bindings


class HierarchyBuilder:
    """Build concept hierarchies"""
    
    def __init__(self):
        self.hierarchies: Dict[str, List[Tuple[str, str, float]]] = {}
    
    def build_hierarchy(
        self,
        items: List[str],
        similarity_func,
        hierarchy_name: str = "default",
        threshold: float = 0.7
    ) -> Dict[str, List[str]]:
        """
        Build hierarchy using similarity
        
        Args:
            items: Items to organize
            similarity_func: Function to compute similarity
            hierarchy_name: Name for hierarchy
            threshold: Similarity threshold for grouping
        
        Returns:
            Hierarchy dictionary (parent -> children)
        """
        # Compute all pairwise similarities
        similarities = {}
        
        for i, item1 in enumerate(items):
            for item2 in items[i+1:]:
                sim = similarity_func(item1, item2)
                similarities[(item1, item2)] = sim
                similarities[(item2, item1)] = sim
        
        # Cluster by similarity
        clusters: List[Set[str]] = []
        assigned = set()
        
        for item in items:
            if item in assigned:
                continue
            
            # Find similar items
            cluster = {item}
            
            for other in items:
                if other != item and other not in assigned:
                    if similarities.get((item, other), 0) >= threshold:
                        cluster.add(other)
            
            clusters.append(cluster)
            assigned.update(cluster)
        
        # Build hierarchy
        hierarchy = {}
        
        for i, cluster in enumerate(clusters):
            parent = f"cluster_{i}"
            hierarchy[parent] = list(cluster)
            
            # Store relationships
            if hierarchy_name not in self.hierarchies:
                self.hierarchies[hierarchy_name] = []
            
            for item in cluster:
                self.hierarchies[hierarchy_name].append((parent, item, 1.0))
        
        return hierarchy
    
    def get_parent(
        self,
        item: str,
        hierarchy_name: str = "default"
    ) -> Optional[str]:
        """Get parent of item"""
        if hierarchy_name not in self.hierarchies:
            return None
        
        for parent, child, _ in self.hierarchies[hierarchy_name]:
            if child == item:
                return parent
        
        return None
    
    def get_children(
        self,
        parent: str,
        hierarchy_name: str = "default"
    ) -> List[str]:
        """Get children of parent"""
        if hierarchy_name not in self.hierarchies:
            return []
        
        return [
            child for p, child, _ in self.hierarchies[hierarchy_name]
            if p == parent
        ]


class Generalizer:
    """Generalize from specific to general"""
    
    def __init__(self):
        self.generalizations: Dict[str, Dict[str, Any]] = {}
    
    def generalize_properties(
        self,
        instances: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generalize properties from instances"""
        if not instances:
            return {}
        
        general = {}
        
        # Get all property keys
        all_keys = set()
        for inst in instances:
            all_keys.update(inst.keys())
        
        for key in all_keys:
            values = [inst.get(key) for inst in instances if key in inst]
            
            if not values:
                continue
            
            # Try to generalize based on type
            if all(isinstance(v, (int, float)) for v in values):
                # Numeric - use range
                general[key] = {
                    'type': 'numeric',
                    'min': min(values),
                    'max': max(values),
                    'avg': sum(values) / len(values)
                }
            
            elif all(isinstance(v, str) for v in values):
                # String - use set or pattern
                unique = set(values)
                
                if len(unique) <= 5:
                    # Small set - enumerate
                    general[key] = {
                        'type': 'enumeration',
                        'values': list(unique)
                    }
                else:
                    # Large set - describe
                    general[key] = {
                        'type': 'string',
                        'num_unique': len(unique),
                        'avg_length': sum(len(v) for v in values) / len(values)
                    }
            
            elif all(isinstance(v, bool) for v in values):
                # Boolean - distribution
                true_count = sum(1 for v in values if v)
                general[key] = {
                    'type': 'boolean',
                    'true_ratio': true_count / len(values)
                }
            
            else:
                # Mixed or other - just note presence
                general[key] = {
                    'type': 'mixed',
                    'present_in': len(values) / len(instances)
                }
        
        return general
    
    def generalize_sequence(
        self,
        sequence: List[Any],
        max_variables: int = 3
    ) -> List[Tuple[str, Any]]:
        """
        Generalize sequence by replacing repeating values with variables
        
        Returns generalized pattern
        """
        # Count occurrences
        counts = {}
        for item in sequence:
            counts[item] = counts.get(item, 0) + 1
        
        # Find most common items
        sorted_items = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        to_replace = [item for item, _ in sorted_items[:max_variables] if counts[item] > 1]
        
        # Replace with variables
        pattern = []
        var_map = {item: f'?var{i}' for i, item in enumerate(to_replace)}
        
        for item in sequence:
            if item in var_map:
                pattern.append(('variable', var_map[item]))
            else:
                pattern.append(('constant', item))
        
        return pattern


class AbstractionEngine:
    """
    Abstraction Engine
    
    Combines:
    - Concept abstraction
    - Pattern abstraction
    - Hierarchy building
    - Generalization
    """
    
    def __init__(self):
        self.concept_abstractor = ConceptAbstractor()
        self.pattern_abstractor = PatternAbstractor()
        self.hierarchy_builder = HierarchyBuilder()
        self.generalizer = Generalizer()
        
        # Statistics
        self.stats = {
            'concepts_abstracted': 0,
            'patterns_extracted': 0,
            'hierarchies_built': 0,
            'generalizations_created': 0
        }
    
    def abstract_concept(
        self,
        instances: List[Dict[str, Any]],
        concept_name: str,
        level: AbstractionLevel = AbstractionLevel.LOW
    ) -> AbstractConcept:
        """Abstract concept from instances"""
        concept = self.concept_abstractor.abstract_from_instances(
            instances, concept_name, level
        )
        self.stats['concepts_abstracted'] += 1
        return concept
    
    def extract_pattern(
        self,
        sequences: List[List[Any]],
        pattern_name: str
    ) -> Dict[str, Any]:
        """Extract pattern from sequences"""
        pattern = self.pattern_abstractor.extract_pattern(sequences, pattern_name)
        self.stats['patterns_extracted'] += 1
        return pattern
    
    def build_hierarchy(
        self,
        items: List[str],
        similarity_func,
        threshold: float = 0.7
    ) -> Dict[str, List[str]]:
        """Build concept hierarchy"""
        hierarchy = self.hierarchy_builder.build_hierarchy(
            items, similarity_func, "default", threshold
        )
        self.stats['hierarchies_built'] += 1
        return hierarchy
    
    def generalize(
        self,
        instances: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Generalize properties"""
        general = self.generalizer.generalize_properties(instances)
        self.stats['generalizations_created'] += 1
        return general
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get abstraction statistics"""
        return self.stats.copy()
