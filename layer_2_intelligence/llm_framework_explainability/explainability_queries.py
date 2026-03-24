"""
Explainability Queries for Provenance Graph
============================================

Advanced query patterns that answer critical questions:
• Why did the model say this?
• Which sources influenced this output?
• What data would need removal to invalidate this answer?

Provides deep insights into model behavior through provenance analysis.
"""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple, Any
from enum import Enum

from .data_provenance import (
    NodeType,
    EdgeType,
    ProvenanceNode,
    ProvenanceEdge,
    ProvenanceMetadata,
)
from .lineage_tracker import LineageTracker


class InfluenceStrength(Enum):
    """Strength of influence from source to output."""
    CRITICAL = "critical"      # Output cannot exist without this
    STRONG = "strong"          # Major influence on output
    MODERATE = "moderate"      # Moderate influence
    WEAK = "weak"              # Minor influence
    NEGLIGIBLE = "negligible"  # Minimal influence


@dataclass
class InfluenceScore:
    """Quantifies how much a source influenced an output."""
    
    source_node_id: str
    target_node_id: str
    
    # Influence metrics
    strength: InfluenceStrength
    score: float  # 0.0 - 1.0
    
    # Path analysis
    path_count: int  # Number of paths connecting them
    shortest_path_length: int
    average_path_length: float
    
    # Confidence metrics
    path_confidence: float  # Average confidence along paths
    retrieval_score: Optional[float] = None  # If retrieved
    
    # Contribution analysis
    content_overlap: Optional[float] = None  # Content similarity
    is_direct_retrieval: bool = False
    is_critical_path: bool = False


@dataclass
class ExplainabilityChain:
    """
    Explains WHY the model said something.
    
    Traces the complete reasoning chain from sources to output.
    """
    
    output_node_id: str
    output_content_preview: str
    
    # The chain of reasoning
    reasoning_steps: List[ReasoningStep] = field(default_factory=list)
    
    # Source attribution
    source_documents: List[ProvenanceNode] = field(default_factory=list)
    retrieved_chunks: List[ProvenanceNode] = field(default_factory=list)
    
    # Model context
    model_version: Optional[ProvenanceNode] = None
    prompt_text: Optional[str] = None
    
    # Influence analysis
    influence_scores: List[InfluenceScore] = field(default_factory=list)
    
    # Quality metrics
    overall_confidence: float = 0.0
    source_diversity: float = 0.0  # How diverse are the sources
    retrieval_quality: float = 0.0
    
    # Summary
    explanation_summary: str = ""


@dataclass
class ReasoningStep:
    """A single step in the reasoning chain."""
    
    step_number: int
    step_type: str  # "retrieval", "context", "generation"
    
    description: str
    nodes_involved: List[str]
    
    confidence: float
    importance: float  # How important is this step


@dataclass
class SourceInfluenceReport:
    """
    Reports WHICH sources influenced an output and HOW MUCH.
    """
    
    output_node_id: str
    output_name: str
    
    # Ranked list of influences
    influences: List[InfluenceScore] = field(default_factory=list)
    
    # Source breakdown
    by_document: Dict[str, List[InfluenceScore]] = field(default_factory=dict)
    by_strength: Dict[InfluenceStrength, List[InfluenceScore]] = field(default_factory=dict)
    
    # Statistics
    total_sources: int = 0
    critical_sources: int = 0
    retrieved_sources: int = 0
    
    # Confidence
    attribution_confidence: float = 0.0


@dataclass
class InvalidationAnalysis:
    """
    Analyzes WHAT data removal would invalidate an answer.
    
    Identifies critical nodes whose removal would break the output.
    """
    
    output_node_id: str
    output_name: str
    
    # Critical nodes
    critical_nodes: List[ProvenanceNode] = field(default_factory=list)
    critical_paths: List[List[ProvenanceNode]] = field(default_factory=list)
    
    # Resilience analysis
    single_points_of_failure: List[ProvenanceNode] = field(default_factory=list)
    redundant_sources: List[ProvenanceNode] = field(default_factory=list)
    
    # Impact scenarios
    minimal_invalidation_set: List[str] = field(default_factory=list)  # Minimum nodes to remove
    cascade_effects: Dict[str, List[str]] = field(default_factory=dict)  # What else breaks
    
    # Metrics
    robustness_score: float = 0.0  # 0.0 = fragile, 1.0 = robust
    redundancy_factor: float = 0.0
    
    # Summary
    invalidation_summary: str = ""


@dataclass
class CounterfactualQuery:
    """What would have happened if...?"""
    
    output_node_id: str
    hypothetical_change: str  # Description of change
    
    # Analysis
    affected_nodes: List[ProvenanceNode] = field(default_factory=list)
    would_change_output: bool = False
    confidence_in_prediction: float = 0.0
    
    alternative_sources: List[ProvenanceNode] = field(default_factory=list)
    explanation: str = ""


class ExplainabilityQueryEngine:
    """
    Advanced query engine for explainability questions.
    
    Answers:
    - Why did the model say this?
    - Which sources influenced this output?
    - What would invalidate this answer?
    """
    
    def __init__(self, tracker: LineageTracker):
        """
        Initialize the explainability query engine.
        
        Args:
            tracker: The lineage tracker
        """
        self.tracker = tracker
    
    # ========================================================================
    # Query 1: Why did the model say this?
    # ========================================================================
    
    def explain_output(
        self,
        output_id: str,
        include_reasoning_chain: bool = True,
        include_source_attribution: bool = True,
    ) -> ExplainabilityChain:
        """
        Explain WHY the model produced this output.
        
        Traces the complete chain from sources → retrieval → context → generation.
        
        Args:
            output_id: Output node to explain
            include_reasoning_chain: Include step-by-step reasoning
            include_source_attribution: Include source influence analysis
            
        Returns:
            Complete explainability chain
        """
        output_node = self.tracker.get_node(output_id)
        if not output_node:
            raise ValueError(f"Output {output_id} not found")
        
        chain = ExplainabilityChain(
            output_node_id=output_id,
            output_content_preview=output_node.content_preview or "",
        )
        
        # 1. Find the prompt
        prompt_node = self._find_prompt_for_output(output_id)
        if prompt_node:
            chain.prompt_text = prompt_node.content_preview
        
        # 2. Find the model
        chain.model_version = self._find_model_for_output(output_id)
        
        # 3. Trace back to sources
        sources = self._trace_to_sources(output_id)
        chain.source_documents = [s for s in sources if s.node_type == NodeType.SOURCE_DOCUMENT]
        
        # 4. Find retrieved chunks
        if prompt_node:
            chain.retrieved_chunks = self._find_retrieved_chunks(prompt_node.node_id)
        
        # 5. Build reasoning chain
        if include_reasoning_chain:
            chain.reasoning_steps = self._build_reasoning_chain(output_id, prompt_node)
        
        # 6. Calculate influence scores
        if include_source_attribution:
            chain.influence_scores = self._calculate_influence_scores(output_id, sources)
        
        # 7. Calculate quality metrics
        chain.overall_confidence = self._calculate_overall_confidence(output_id)
        chain.source_diversity = self._calculate_source_diversity(chain.source_documents)
        chain.retrieval_quality = self._calculate_retrieval_quality(chain.retrieved_chunks)
        
        # 8. Generate summary
        chain.explanation_summary = self._generate_explanation_summary(chain)
        
        return chain
    
    def _find_prompt_for_output(self, output_id: str) -> Optional[ProvenanceNode]:
        """Find the prompt that generated this output."""
        output_node = self.tracker.get_node(output_id)
        if not output_node:
            return None
        
        # Look for USED_IN_PROMPT edge
        for parent_id in output_node.parent_ids:
            edges = self.tracker.get_edges_between(parent_id, output_id)
            for edge in edges:
                if edge.edge_type == EdgeType.USED_IN_PROMPT:
                    return self.tracker.get_node(parent_id)
        
        return None
    
    def _find_model_for_output(self, output_id: str) -> Optional[ProvenanceNode]:
        """Find the model that generated this output."""
        output_node = self.tracker.get_node(output_id)
        if not output_node:
            return None
        
        # Look for GENERATED_BY edge
        for parent_id in output_node.parent_ids:
            edges = self.tracker.get_edges_between(parent_id, output_id)
            for edge in edges:
                if edge.edge_type == EdgeType.GENERATED_BY:
                    model = self.tracker.get_node(parent_id)
                    if model and model.node_type == NodeType.MODEL_VERSION:
                        return model
        
        return None
    
    def _trace_to_sources(self, node_id: str) -> List[ProvenanceNode]:
        """Trace node back to all source documents."""
        sources = []
        visited = set()
        queue = deque([node_id])
        
        while queue:
            current_id = queue.popleft()
            if current_id in visited:
                continue
            visited.add(current_id)
            
            node = self.tracker.get_node(current_id)
            if not node:
                continue
            
            # If source document, add it
            if node.node_type == NodeType.SOURCE_DOCUMENT:
                sources.append(node)
                continue
            
            # Otherwise, traverse to parents
            queue.extend(node.parent_ids)
        
        return sources
    
    def _find_retrieved_chunks(self, prompt_id: str) -> List[ProvenanceNode]:
        """Find chunks retrieved for this prompt."""
        prompt_node = self.tracker.get_node(prompt_id)
        if not prompt_node:
            return []
        
        retrieved = []
        for parent_id in prompt_node.parent_ids:
            edges = self.tracker.get_edges_between(parent_id, prompt_id)
            for edge in edges:
                if edge.edge_type == EdgeType.RETRIEVED_FOR:
                    chunk = self.tracker.get_node(parent_id)
                    if chunk and chunk.node_type == NodeType.CHUNK:
                        retrieved.append(chunk)
        
        return retrieved
    
    def _build_reasoning_chain(
        self,
        output_id: str,
        prompt_node: Optional[ProvenanceNode],
    ) -> List[ReasoningStep]:
        """Build step-by-step reasoning chain."""
        steps = []
        step_num = 1
        
        # Step 1: User query
        if prompt_node:
            steps.append(ReasoningStep(
                step_number=step_num,
                step_type="query",
                description=f"User asked: '{prompt_node.content_preview or 'N/A'}'",
                nodes_involved=[prompt_node.node_id],
                confidence=1.0,
                importance=1.0,
            ))
            step_num += 1
            
            # Step 2: Retrieval
            retrieved = self._find_retrieved_chunks(prompt_node.node_id)
            if retrieved:
                steps.append(ReasoningStep(
                    step_number=step_num,
                    step_type="retrieval",
                    description=f"Retrieved {len(retrieved)} relevant chunks from knowledge base",
                    nodes_involved=[c.node_id for c in retrieved],
                    confidence=self._avg_confidence([c.metadata.confidence_score for c in retrieved]),
                    importance=0.9,
                ))
                step_num += 1
        
        # Step 3: Context building
        sources = self._trace_to_sources(output_id)
        if sources:
            steps.append(ReasoningStep(
                step_number=step_num,
                step_type="context",
                description=f"Built context from {len(sources)} source document(s)",
                nodes_involved=[s.node_id for s in sources],
                confidence=self._avg_confidence([s.metadata.confidence_score for s in sources]),
                importance=0.8,
            ))
            step_num += 1
        
        # Step 4: Generation
        output_node = self.tracker.get_node(output_id)
        if output_node:
            steps.append(ReasoningStep(
                step_number=step_num,
                step_type="generation",
                description=f"Model generated response",
                nodes_involved=[output_id],
                confidence=output_node.metadata.confidence_score or 0.0,
                importance=1.0,
            ))
        
        return steps
    
    def _avg_confidence(self, scores: List[Optional[float]]) -> float:
        """Calculate average confidence score."""
        valid_scores = [s for s in scores if s is not None]
        return sum(valid_scores) / len(valid_scores) if valid_scores else 0.0
    
    def _calculate_overall_confidence(self, output_id: str) -> float:
        """Calculate overall confidence in the output."""
        output_node = self.tracker.get_node(output_id)
        if not output_node:
            return 0.0
        
        # Start with output confidence
        confidence = output_node.metadata.confidence_score or 0.5
        
        # Factor in source confidence
        sources = self._trace_to_sources(output_id)
        if sources:
            source_conf = self._avg_confidence([s.metadata.confidence_score for s in sources])
            confidence = (confidence + source_conf) / 2
        
        return confidence
    
    def _calculate_source_diversity(self, sources: List[ProvenanceNode]) -> float:
        """Calculate diversity of sources (0.0 = single source, 1.0 = many diverse sources)."""
        if not sources:
            return 0.0
        
        if len(sources) == 1:
            return 0.0
        
        # Count unique data sources
        data_sources = set()
        for source in sources:
            if source.metadata.data_source:
                data_sources.add(source.metadata.data_source)
        
        # More diverse sources = higher score
        diversity = min(len(data_sources) / 5.0, 1.0)  # Cap at 5 sources
        return diversity
    
    def _calculate_retrieval_quality(self, chunks: List[ProvenanceNode]) -> float:
        """Calculate quality of retrieval."""
        if not chunks:
            return 0.0
        
        # Average quality score of retrieved chunks
        quality_scores = [c.metadata.quality_score for c in chunks if c.metadata.quality_score]
        if not quality_scores:
            return 0.5
        
        return sum(quality_scores) / len(quality_scores)
    
    def _calculate_influence_scores(
        self,
        output_id: str,
        sources: List[ProvenanceNode],
    ) -> List[InfluenceScore]:
        """Calculate how much each source influenced the output."""
        influences = []
        
        for source in sources:
            influence = self._calculate_single_influence(output_id, source)
            influences.append(influence)
        
        # Sort by score descending
        influences.sort(key=lambda x: x.score, reverse=True)
        
        return influences
    
    def _calculate_single_influence(
        self,
        output_id: str,
        source: ProvenanceNode,
    ) -> InfluenceScore:
        """Calculate influence of a single source on output."""
        # Find all paths from source to output
        paths = self._find_all_paths(source.node_id, output_id)
        
        # Calculate metrics
        path_count = len(paths)
        if path_count == 0:
            # No direct path found
            return InfluenceScore(
                source_node_id=source.node_id,
                target_node_id=output_id,
                strength=InfluenceStrength.NEGLIGIBLE,
                score=0.0,
                path_count=0,
                shortest_path_length=999,
                average_path_length=999.0,
                path_confidence=0.0,
            )
        
        # Path analysis
        path_lengths = [len(p) for p in paths]
        shortest = min(path_lengths)
        average = sum(path_lengths) / len(path_lengths)
        
        # Confidence analysis
        confidences = []
        for path in paths:
            path_conf = self._calculate_path_confidence(path)
            confidences.append(path_conf)
        avg_confidence = sum(confidences) / len(confidences)
        
        # Check if directly retrieved
        is_direct = self._is_directly_retrieved(source.node_id, output_id)
        
        # Calculate overall score
        score = self._compute_influence_score(
            path_count, shortest, is_direct, avg_confidence
        )
        
        # Determine strength
        strength = self._determine_influence_strength(score, is_direct, path_count)
        
        # Check if critical path
        is_critical = path_count == 1  # Only one path means critical
        
        return InfluenceScore(
            source_node_id=source.node_id,
            target_node_id=output_id,
            strength=strength,
            score=score,
            path_count=path_count,
            shortest_path_length=shortest,
            average_path_length=average,
            path_confidence=avg_confidence,
            is_direct_retrieval=is_direct,
            is_critical_path=is_critical,
        )
    
    def _find_all_paths(
        self,
        start_id: str,
        end_id: str,
        max_depth: int = 10,
    ) -> List[List[str]]:
        """Find all paths from start to end node."""
        paths = []
        
        def dfs(current: str, target: str, path: List[str], visited: Set[str], depth: int):
            if depth > max_depth:
                return
            
            if current == target:
                paths.append(path[:])
                return
            
            if current in visited:
                return
            
            visited.add(current)
            
            node = self.tracker.get_node(current)
            if node:
                for child_id in node.child_ids:
                    path.append(child_id)
                    dfs(child_id, target, path, visited, depth + 1)
                    path.pop()
            
            visited.remove(current)
        
        dfs(start_id, end_id, [start_id], set(), 0)
        return paths
    
    def _calculate_path_confidence(self, path: List[str]) -> float:
        """Calculate confidence along a path."""
        confidences = []
        for node_id in path:
            node = self.tracker.get_node(node_id)
            if node and node.metadata.confidence_score:
                confidences.append(node.metadata.confidence_score)
        
        if not confidences:
            return 0.5
        
        # Product of confidences (chain rule)
        result = 1.0
        for conf in confidences:
            result *= conf
        return result
    
    def _is_directly_retrieved(self, source_id: str, output_id: str) -> bool:
        """Check if source was directly retrieved for this output."""
        # Check if there's a RETRIEVED_FOR edge in the path
        paths = self._find_all_paths(source_id, output_id, max_depth=5)
        
        for path in paths:
            for i in range(len(path) - 1):
                edges = self.tracker.get_edges_between(path[i], path[i + 1])
                for edge in edges:
                    if edge.edge_type == EdgeType.RETRIEVED_FOR:
                        return True
        
        return False
    
    def _compute_influence_score(
        self,
        path_count: int,
        shortest_path: int,
        is_direct: bool,
        confidence: float,
    ) -> float:
        """Compute overall influence score (0.0 - 1.0)."""
        score = 0.0
        
        # More paths = more influence (up to 5 paths)
        score += min(path_count / 5.0, 1.0) * 0.3
        
        # Shorter paths = more direct influence
        score += max(0, 1.0 - (shortest_path - 1) / 10.0) * 0.3
        
        # Direct retrieval = strong influence
        if is_direct:
            score += 0.2
        
        # Higher confidence = stronger influence
        score += confidence * 0.2
        
        return min(score, 1.0)
    
    def _determine_influence_strength(
        self,
        score: float,
        is_direct: bool,
        path_count: int,
    ) -> InfluenceStrength:
        """Determine categorical influence strength."""
        if path_count == 1 and is_direct:
            return InfluenceStrength.CRITICAL
        
        if score >= 0.8:
            return InfluenceStrength.STRONG
        elif score >= 0.6:
            return InfluenceStrength.MODERATE
        elif score >= 0.3:
            return InfluenceStrength.WEAK
        else:
            return InfluenceStrength.NEGLIGIBLE
    
    def _generate_explanation_summary(self, chain: ExplainabilityChain) -> str:
        """Generate human-readable explanation summary."""
        parts = []
        
        # Model
        if chain.model_version:
            parts.append(f"Generated by {chain.model_version.name}")
        
        # Sources
        if chain.source_documents:
            parts.append(f"using {len(chain.source_documents)} source document(s)")
        
        # Retrieval
        if chain.retrieved_chunks:
            parts.append(f"with {len(chain.retrieved_chunks)} retrieved chunk(s)")
        
        # Confidence
        conf_pct = int(chain.overall_confidence * 100)
        parts.append(f"(confidence: {conf_pct}%)")
        
        return " ".join(parts)
    
    # ========================================================================
    # Query 2: Which sources influenced this output?
    # ========================================================================
    
    def analyze_source_influence(
        self,
        output_id: str,
        min_influence_score: float = 0.1,
    ) -> SourceInfluenceReport:
        """
        Analyze WHICH sources influenced an output and HOW MUCH.
        
        Ranks sources by influence strength and provides attribution.
        
        Args:
            output_id: Output to analyze
            min_influence_score: Minimum score to include (0.0 - 1.0)
            
        Returns:
            Source influence report with rankings
        """
        output_node = self.tracker.get_node(output_id)
        if not output_node:
            raise ValueError(f"Output {output_id} not found")
        
        report = SourceInfluenceReport(
            output_node_id=output_id,
            output_name=output_node.name or output_id[:8],
        )
        
        # Find all sources
        sources = self._trace_to_sources(output_id)
        
        # Calculate influence for each source
        for source in sources:
            influence = self._calculate_single_influence(output_id, source)
            
            if influence.score >= min_influence_score:
                report.influences.append(influence)
        
        # Sort by score
        report.influences.sort(key=lambda x: x.score, reverse=True)
        
        # Group by document
        for influence in report.influences:
            source = self.tracker.get_node(influence.source_node_id)
            if source:
                doc_name = source.name or source.node_id[:8]
                if doc_name not in report.by_document:
                    report.by_document[doc_name] = []
                report.by_document[doc_name].append(influence)
        
        # Group by strength
        for influence in report.influences:
            if influence.strength not in report.by_strength:
                report.by_strength[influence.strength] = []
            report.by_strength[influence.strength].append(influence)
        
        # Calculate statistics
        report.total_sources = len(report.influences)
        report.critical_sources = len(report.by_strength.get(InfluenceStrength.CRITICAL, []))
        report.retrieved_sources = sum(1 for i in report.influences if i.is_direct_retrieval)
        
        # Attribution confidence
        if report.influences:
            avg_confidence = sum(i.path_confidence for i in report.influences) / len(report.influences)
            report.attribution_confidence = avg_confidence
        
        return report
    
    # ========================================================================
    # Query 3: What data removal would invalidate this answer?
    # ========================================================================
    
    def analyze_invalidation(
        self,
        output_id: str,
        analyze_redundancy: bool = True,
    ) -> InvalidationAnalysis:
        """
        Analyze what data removal would INVALIDATE an output.
        
        Identifies critical nodes and minimal invalidation sets.
        
        Args:
            output_id: Output to analyze
            analyze_redundancy: Whether to analyze redundancy
            
        Returns:
            Invalidation analysis with critical nodes
        """
        output_node = self.tracker.get_node(output_id)
        if not output_node:
            raise ValueError(f"Output {output_id} not found")
        
        analysis = InvalidationAnalysis(
            output_node_id=output_id,
            output_name=output_node.name or output_id[:8],
        )
        
        # Find all paths to output
        sources = self._trace_to_sources(output_id)
        all_paths = []
        for source in sources:
            paths = self._find_all_paths(source.node_id, output_id)
            all_paths.extend(paths)
        
        if not all_paths:
            analysis.invalidation_summary = "No paths found - output may be orphaned"
            return analysis
        
        # Find critical paths (paths with no alternative)
        analysis.critical_paths = self._find_critical_paths(all_paths, output_id)
        
        # Find single points of failure
        analysis.single_points_of_failure = self._find_single_points_of_failure(
            all_paths, output_id
        )
        
        # Find critical nodes (nodes that appear in all paths)
        analysis.critical_nodes = self._find_critical_nodes(all_paths)
        
        # Find minimal invalidation set
        analysis.minimal_invalidation_set = self._find_minimal_invalidation_set(
            all_paths, output_id
        )
        
        # Analyze redundancy
        if analyze_redundancy:
            analysis.redundant_sources = self._find_redundant_sources(
                sources, output_id, all_paths
            )
        
        # Calculate robustness
        analysis.robustness_score = self._calculate_robustness(
            len(all_paths),
            len(analysis.single_points_of_failure),
            len(analysis.redundant_sources),
        )
        
        # Calculate redundancy factor
        if sources:
            analysis.redundancy_factor = len(sources) / max(len(analysis.critical_nodes), 1)
        
        # Analyze cascade effects
        analysis.cascade_effects = self._analyze_cascade_effects(
            analysis.minimal_invalidation_set
        )
        
        # Generate summary
        analysis.invalidation_summary = self._generate_invalidation_summary(analysis)
        
        return analysis
    
    def _find_critical_paths(
        self,
        all_paths: List[List[str]],
        output_id: str,
    ) -> List[List[ProvenanceNode]]:
        """Find paths with no alternative (critical for output)."""
        critical = []
        
        # Group paths by source
        paths_by_source = defaultdict(list)
        for path in all_paths:
            if path:
                paths_by_source[path[0]].append(path)
        
        # If a source has only one path, that path is critical
        for source_id, paths in paths_by_source.items():
            if len(paths) == 1:
                nodes = [self.tracker.get_node(nid) for nid in paths[0]]
                nodes = [n for n in nodes if n is not None]
                if nodes:
                    critical.append(nodes)
        
        return critical
    
    def _find_single_points_of_failure(
        self,
        all_paths: List[List[str]],
        output_id: str,
    ) -> List[ProvenanceNode]:
        """Find nodes that appear in ALL paths (removing them breaks everything)."""
        if not all_paths:
            return []
        
        # Count how many paths each node appears in
        node_counts = defaultdict(int)
        for path in all_paths:
            for node_id in path:
                if node_id != output_id:  # Don't count the output itself
                    node_counts[node_id] += 1
        
        # Single points of failure appear in ALL paths
        total_paths = len(all_paths)
        spof = []
        
        for node_id, count in node_counts.items():
            if count == total_paths:
                node = self.tracker.get_node(node_id)
                if node:
                    spof.append(node)
        
        return spof
    
    def _find_critical_nodes(self, all_paths: List[List[str]]) -> List[ProvenanceNode]:
        """Find nodes that are critical (appear in majority of paths)."""
        if not all_paths:
            return []
        
        node_counts = defaultdict(int)
        for path in all_paths:
            unique_nodes = set(path)
            for node_id in unique_nodes:
                node_counts[node_id] += 1
        
        # Critical if appears in >50% of paths
        threshold = len(all_paths) * 0.5
        critical = []
        
        for node_id, count in node_counts.items():
            if count > threshold:
                node = self.tracker.get_node(node_id)
                if node:
                    critical.append(node)
        
        return critical
    
    def _find_minimal_invalidation_set(
        self,
        all_paths: List[List[str]],
        output_id: str,
    ) -> List[str]:
        """
        Find minimal set of nodes to remove that invalidates output.
        
        This is a variant of the minimum vertex cover problem.
        """
        if not all_paths:
            return []
        
        # Greedy approach: find node that appears in most paths
        node_counts = defaultdict(int)
        for path in all_paths:
            for node_id in path:
                if node_id != output_id:
                    node_counts[node_id] += 1
        
        invalidation_set = []
        remaining_paths = [set(path) for path in all_paths]
        
        while remaining_paths:
            # Find node that covers most remaining paths
            best_node = None
            best_count = 0
            
            for node_id, _ in node_counts.items():
                if node_id in invalidation_set:
                    continue
                
                # Count how many remaining paths this covers
                cover_count = sum(1 for path in remaining_paths if node_id in path)
                if cover_count > best_count:
                    best_count = cover_count
                    best_node = node_id
            
            if best_node is None:
                break
            
            # Add to set and remove covered paths
            invalidation_set.append(best_node)
            remaining_paths = [p for p in remaining_paths if best_node not in p]
        
        return invalidation_set
    
    def _find_redundant_sources(
        self,
        sources: List[ProvenanceNode],
        output_id: str,
        all_paths: List[List[str]],
    ) -> List[ProvenanceNode]:
        """Find sources that have alternative sources (not critical)."""
        redundant = []
        
        for source in sources:
            # Check if there are other sources
            other_sources = [s for s in sources if s.node_id != source.node_id]
            
            # Check if removing this source still leaves paths
            paths_without_this = [
                p for p in all_paths if source.node_id not in p
            ]
            
            if other_sources and paths_without_this:
                redundant.append(source)
        
        return redundant
    
    def _calculate_robustness(
        self,
        total_paths: int,
        spof_count: int,
        redundant_count: int,
    ) -> float:
        """Calculate robustness score (0.0 = fragile, 1.0 = robust)."""
        if total_paths == 0:
            return 0.0
        
        # More paths = more robust
        path_score = min(total_paths / 10.0, 1.0) * 0.4
        
        # Fewer single points of failure = more robust
        spof_penalty = (spof_count / max(total_paths, 1)) * 0.3
        
        # More redundant sources = more robust
        redundancy_score = min(redundant_count / 5.0, 1.0) * 0.3
        
        return path_score - spof_penalty + redundancy_score
    
    def _analyze_cascade_effects(
        self,
        invalidation_set: List[str],
    ) -> Dict[str, List[str]]:
        """Analyze what else would break if these nodes are removed."""
        cascade = {}
        
        for node_id in invalidation_set:
            node = self.tracker.get_node(node_id)
            if not node:
                continue
            
            # Find all downstream nodes
            affected = []
            queue = deque([node_id])
            visited = set()
            
            while queue:
                current_id = queue.popleft()
                if current_id in visited:
                    continue
                visited.add(current_id)
                
                current = self.tracker.get_node(current_id)
                if current:
                    for child_id in current.child_ids:
                        if child_id != node_id:
                            affected.append(child_id)
                            queue.append(child_id)
            
            cascade[node_id] = affected
        
        return cascade
    
    def _generate_invalidation_summary(self, analysis: InvalidationAnalysis) -> str:
        """Generate human-readable invalidation summary."""
        parts = []
        
        # Robustness
        if analysis.robustness_score >= 0.7:
            parts.append("Output is ROBUST")
        elif analysis.robustness_score >= 0.4:
            parts.append("Output has MODERATE robustness")
        else:
            parts.append("Output is FRAGILE")
        
        # Minimal set
        if analysis.minimal_invalidation_set:
            parts.append(
                f"Removing {len(analysis.minimal_invalidation_set)} node(s) would invalidate it"
            )
        
        # Single points of failure
        if analysis.single_points_of_failure:
            parts.append(
                f"Has {len(analysis.single_points_of_failure)} single point(s) of failure"
            )
        
        # Redundancy
        if analysis.redundant_sources:
            parts.append(
                f"{len(analysis.redundant_sources)} source(s) provide redundancy"
            )
        
        return ". ".join(parts) + "."
    
    # ========================================================================
    # Counterfactual Analysis
    # ========================================================================
    
    def analyze_counterfactual(
        self,
        output_id: str,
        hypothetical_removal_ids: List[str],
    ) -> CounterfactualQuery:
        """
        Analyze: What if these nodes were removed?
        
        Args:
            output_id: Output to analyze
            hypothetical_removal_ids: Nodes to hypothetically remove
            
        Returns:
            Counterfactual analysis
        """
        output_node = self.tracker.get_node(output_id)
        if not output_node:
            raise ValueError(f"Output {output_id} not found")
        
        analysis = CounterfactualQuery(
            output_node_id=output_id,
            hypothetical_change=f"Remove {len(hypothetical_removal_ids)} node(s)",
        )
        
        # Find all paths to output
        sources = self._trace_to_sources(output_id)
        all_paths = []
        for source in sources:
            paths = self._find_all_paths(source.node_id, output_id)
            all_paths.extend(paths)
        
        # Check which paths would be broken
        broken_paths = []
        surviving_paths = []
        
        for path in all_paths:
            if any(node_id in hypothetical_removal_ids for node_id in path):
                broken_paths.append(path)
            else:
                surviving_paths.append(path)
        
        # Find affected nodes
        affected_ids = set()
        for path in broken_paths:
            affected_ids.update(path)
        
        analysis.affected_nodes = [
            self.tracker.get_node(nid)
            for nid in affected_ids
            if self.tracker.get_node(nid)
        ]
        
        # Would this invalidate the output?
        analysis.would_change_output = len(surviving_paths) == 0
        
        # Confidence in prediction
        if len(all_paths) > 0:
            analysis.confidence_in_prediction = len(broken_paths) / len(all_paths)
        
        # Find alternative sources
        if surviving_paths:
            surviving_sources = set()
            for path in surviving_paths:
                if path:
                    surviving_sources.add(path[0])
            
            analysis.alternative_sources = [
                self.tracker.get_node(sid)
                for sid in surviving_sources
                if self.tracker.get_node(sid)
            ]
        
        # Generate explanation
        if analysis.would_change_output:
            analysis.explanation = (
                f"Removing these nodes would INVALIDATE the output. "
                f"All {len(all_paths)} path(s) would be broken."
            )
        else:
            analysis.explanation = (
                f"Output would still be valid. "
                f"{len(surviving_paths)}/{len(all_paths)} path(s) would survive. "
                f"Alternative sources: {len(analysis.alternative_sources)}"
            )
        
        return analysis


__all__ = [
    "InfluenceStrength",
    "InfluenceScore",
    "ExplainabilityChain",
    "ReasoningStep",
    "SourceInfluenceReport",
    "InvalidationAnalysis",
    "CounterfactualQuery",
    "ExplainabilityQueryEngine",
]
