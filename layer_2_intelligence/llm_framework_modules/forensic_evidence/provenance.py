"""
Provenance Tracking

Data lineage, transformation logs, and source attribution.
"""

from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import hashlib
import json


class VerificationStatus(Enum):
    """Provenance verification status"""
    UNVERIFIED = "unverified"
    PENDING = "pending"
    VERIFIED = "verified"
    DISPUTED = "disputed"
    REJECTED = "rejected"


class TransformationType(Enum):
    """Types of data transformations"""
    GENERATION = "generation"
    MODIFICATION = "modification"
    AGGREGATION = "aggregation"
    DERIVATION = "derivation"
    FILTERING = "filtering"
    ENRICHMENT = "enrichment"
    VALIDATION = "validation"
    CONVERSION = "conversion"


@dataclass
class SourceAttribution:
    """Source attribution record"""
    source_id: str
    source_type: str
    location: str
    accessed_at: datetime
    accessed_by: str
    version: Optional[str] = None
    hash: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TransformationLog:
    """Transformation operation log"""
    transformation_id: str
    transformation_type: TransformationType
    timestamp: datetime
    operator: str
    inputs: List[str]
    outputs: List[str]
    parameters: Dict[str, Any] = field(default_factory=dict)
    description: str = ""
    code_reference: Optional[str] = None


@dataclass
class DataLineage:
    """
    Complete data lineage record.
    
    Tracks the full history of data from source to current state.
    """
    entity_id: str
    created_at: datetime
    created_by: str
    sources: List[SourceAttribution] = field(default_factory=list)
    transformations: List[TransformationLog] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def add_source(self, source: SourceAttribution) -> None:
        """Add source attribution"""
        self.sources.append(source)
    
    def add_transformation(self, transformation: TransformationLog) -> None:
        """Add transformation to history"""
        self.transformations.append(transformation)
        
        # Update dependencies
        for input_id in transformation.inputs:
            if input_id not in self.dependencies:
                self.dependencies.append(input_id)
    
    def get_transformation_chain(self) -> List[TransformationLog]:
        """Get ordered transformation chain"""
        return sorted(self.transformations, key=lambda t: t.timestamp)
    
    def get_upstream_dependencies(self) -> Set[str]:
        """Get all upstream dependencies"""
        deps = set(self.dependencies)
        
        for transformation in self.transformations:
            deps.update(transformation.inputs)
        
        return deps


class ProvenanceGraph:
    """
    Provenance graph builder.
    
    Tracks relationships between entities and their lineage.
    """
    
    def __init__(self):
        self.nodes: Dict[str, DataLineage] = {}
        self.edges: List[tuple] = []  # (source, target, relation)
    
    def add_lineage(self, lineage: DataLineage) -> None:
        """Add lineage to graph"""
        self.nodes[lineage.entity_id] = lineage
        
        # Add edges for dependencies
        for dep_id in lineage.dependencies:
            self.edges.append((dep_id, lineage.entity_id, "depends_on"))
    
    def get_ancestors(self, entity_id: str) -> Set[str]:
        """Get all ancestor entities"""
        ancestors = set()
        to_visit = [entity_id]
        
        while to_visit:
            current = to_visit.pop()
            
            for source, target, _ in self.edges:
                if target == current and source not in ancestors:
                    ancestors.add(source)
                    to_visit.append(source)
        
        return ancestors
    
    def get_descendants(self, entity_id: str) -> Set[str]:
        """Get all descendant entities"""
        descendants = set()
        to_visit = [entity_id]
        
        while to_visit:
            current = to_visit.pop()
            
            for source, target, _ in self.edges:
                if source == current and target not in descendants:
                    descendants.add(target)
                    to_visit.append(target)
        
        return descendants
    
    def get_impact_analysis(self, entity_id: str) -> Dict[str, Any]:
        """Analyze impact of changes to entity"""
        descendants = self.get_descendants(entity_id)
        
        # Categorize by transformation type
        impacted_by_type = {}
        
        for desc_id in descendants:
            if desc_id in self.nodes:
                lineage = self.nodes[desc_id]
                for trans in lineage.transformations:
                    if entity_id in trans.inputs:
                        trans_type = trans.transformation_type.value
                        if trans_type not in impacted_by_type:
                            impacted_by_type[trans_type] = []
                        impacted_by_type[trans_type].append(desc_id)
        
        return {
            'entity_id': entity_id,
            'total_impacted': len(descendants),
            'impacted_entities': list(descendants),
            'by_transformation_type': impacted_by_type
        }


class ProvenanceTracker:
    """
    Comprehensive provenance tracking system.
    
    Features:
    - Source attribution
    - Transformation logging
    - Lineage tracking
    - Impact analysis
    - Verification workflows
    """
    
    def __init__(self, case_id: str):
        self.case_id = case_id
        self.lineages: Dict[str, DataLineage] = {}
        self.sources: Dict[str, SourceAttribution] = {}
        self.transformations: List[TransformationLog] = []
        self.graph = ProvenanceGraph()
        
        # Statistics
        self.stats = {
            'total_entities': 0,
            'total_sources': 0,
            'total_transformations': 0,
            'by_transformation_type': {},
            'by_verification_status': {}
        }
    
    def create_lineage(
        self,
        entity_id: str,
        created_by: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> DataLineage:
        """Create new data lineage record"""
        lineage = DataLineage(
            entity_id=entity_id,
            created_at=datetime.now(),
            created_by=created_by,
            metadata=metadata or {}
        )
        
        self.lineages[entity_id] = lineage
        self.graph.add_lineage(lineage)
        
        self.stats['total_entities'] += 1
        self.stats['by_verification_status']['unverified'] = \
            self.stats['by_verification_status'].get('unverified', 0) + 1
        
        return lineage
    
    def add_source(
        self,
        entity_id: str,
        source_id: str,
        source_type: str,
        location: str,
        accessed_by: str,
        version: Optional[str] = None,
        hash: Optional[str] = None
    ) -> Optional[SourceAttribution]:
        """Add source attribution to entity"""
        if entity_id not in self.lineages:
            return None
        
        source = SourceAttribution(
            source_id=source_id,
            source_type=source_type,
            location=location,
            accessed_at=datetime.now(),
            accessed_by=accessed_by,
            version=version,
            hash=hash
        )
        
        self.lineages[entity_id].add_source(source)
        self.sources[source_id] = source
        
        self.stats['total_sources'] += 1
        
        return source
    
    def log_transformation(
        self,
        transformation_type: TransformationType,
        operator: str,
        inputs: List[str],
        outputs: List[str],
        parameters: Optional[Dict[str, Any]] = None,
        description: str = "",
        code_reference: Optional[str] = None
    ) -> TransformationLog:
        """Log a data transformation"""
        transformation = TransformationLog(
            transformation_id=f"trans_{len(self.transformations)}",
            transformation_type=transformation_type,
            timestamp=datetime.now(),
            operator=operator,
            inputs=inputs,
            outputs=outputs,
            parameters=parameters or {},
            description=description,
            code_reference=code_reference
        )
        
        self.transformations.append(transformation)
        
        # Update lineages for output entities
        for output_id in outputs:
            if output_id in self.lineages:
                self.lineages[output_id].add_transformation(transformation)
                
                # Update graph
                self.graph.add_lineage(self.lineages[output_id])
        
        self.stats['total_transformations'] += 1
        trans_type = transformation_type.value
        self.stats['by_transformation_type'][trans_type] = \
            self.stats['by_transformation_type'].get(trans_type, 0) + 1
        
        return transformation
    
    def get_lineage(self, entity_id: str) -> Optional[DataLineage]:
        """Get lineage for entity"""
        return self.lineages.get(entity_id)
    
    def get_full_lineage_tree(self, entity_id: str) -> Dict[str, Any]:
        """Get complete lineage tree for entity"""
        if entity_id not in self.lineages:
            return {}
        
        lineage = self.lineages[entity_id]
        ancestors = self.graph.get_ancestors(entity_id)
        
        # Build tree structure
        tree = {
            'entity_id': entity_id,
            'created_at': lineage.created_at.isoformat(),
            'created_by': lineage.created_by,
            'sources': [
                {
                    'source_id': s.source_id,
                    'source_type': s.source_type,
                    'location': s.location,
                    'version': s.version
                }
                for s in lineage.sources
            ],
            'transformations': [
                {
                    'transformation_id': t.transformation_id,
                    'type': t.transformation_type.value,
                    'timestamp': t.timestamp.isoformat(),
                    'operator': t.operator,
                    'inputs': t.inputs,
                    'description': t.description
                }
                for t in lineage.get_transformation_chain()
            ],
            'dependencies': list(lineage.dependencies),
            'ancestor_count': len(ancestors),
            'verification_status': lineage.verification_status.value
        }
        
        return tree
    
    def verify_lineage(
        self,
        entity_id: str,
        verifier: str,
        notes: Optional[str] = None
    ) -> bool:
        """Verify data lineage"""
        if entity_id not in self.lineages:
            return False
        
        lineage = self.lineages[entity_id]
        old_status = lineage.verification_status.value
        
        # Check if all sources are verified
        all_sources_verified = all(
            s.source_id in self.sources for s in lineage.sources
        )
        
        if all_sources_verified:
            lineage.verification_status = VerificationStatus.VERIFIED
            lineage.metadata['verified_by'] = verifier
            lineage.metadata['verified_at'] = datetime.now().isoformat()
            if notes:
                lineage.metadata['verification_notes'] = notes
            
            # Update stats
            self.stats['by_verification_status'][old_status] = \
                self.stats['by_verification_status'].get(old_status, 0) - 1
            self.stats['by_verification_status']['verified'] = \
                self.stats['by_verification_status'].get('verified', 0) + 1
            
            return True
        
        lineage.verification_status = VerificationStatus.PENDING
        return False
    
    def trace_back_to_sources(self, entity_id: str) -> List[SourceAttribution]:
        """Trace entity back to original sources"""
        all_sources = []
        visited = set()
        
        def traverse(eid: str):
            if eid in visited or eid not in self.lineages:
                return
            
            visited.add(eid)
            lineage = self.lineages[eid]
            
            # Add sources
            all_sources.extend(lineage.sources)
            
            # Traverse dependencies
            for dep_id in lineage.dependencies:
                traverse(dep_id)
        
        traverse(entity_id)
        return all_sources
    
    def get_transformation_history(
        self,
        entity_id: str,
        transformation_type: Optional[TransformationType] = None
    ) -> List[TransformationLog]:
        """Get transformation history for entity"""
        if entity_id not in self.lineages:
            return []
        
        lineage = self.lineages[entity_id]
        transformations = lineage.get_transformation_chain()
        
        if transformation_type:
            transformations = [
                t for t in transformations 
                if t.transformation_type == transformation_type
            ]
        
        return transformations
    
    def analyze_impact(self, entity_id: str) -> Dict[str, Any]:
        """Analyze impact of entity changes"""
        return self.graph.get_impact_analysis(entity_id)
    
    def find_related_entities(
        self,
        entity_id: str,
        max_depth: int = 2
    ) -> Set[str]:
        """Find entities related to this entity"""
        related = set()
        
        # Get ancestors and descendants
        ancestors = self.graph.get_ancestors(entity_id)
        descendants = self.graph.get_descendants(entity_id)
        
        related.update(ancestors)
        related.update(descendants)
        
        # Limit by depth if needed
        # (simplified - full implementation would track depth)
        
        return related
    
    def export_provenance_report(self, entity_id: str) -> str:
        """Export provenance report for entity"""
        lineage_tree = self.get_full_lineage_tree(entity_id)
        all_sources = self.trace_back_to_sources(entity_id)
        impact = self.analyze_impact(entity_id)
        
        report = {
            'entity_id': entity_id,
            'lineage': lineage_tree,
            'source_count': len(all_sources),
            'sources': [
                {
                    'source_id': s.source_id,
                    'type': s.source_type,
                    'location': s.location,
                    'accessed_at': s.accessed_at.isoformat()
                }
                for s in all_sources
            ],
            'impact_analysis': impact,
            'generated_at': datetime.now().isoformat()
        }
        
        return json.dumps(report, indent=2)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get provenance statistics"""
        return {
            **self.stats,
            'graph_nodes': len(self.graph.nodes),
            'graph_edges': len(self.graph.edges)
        }
