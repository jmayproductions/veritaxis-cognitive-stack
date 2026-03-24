"""
MaySkull Learning Fusion v1.0.0

Unified learning graph with shared feedback loops,
transfer learning, and collective intelligence.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any, Set, Tuple, Callable
from uuid import UUID, uuid4
from dataclasses import dataclass, field
import threading
from collections import defaultdict
import math

from .schemas import (
    LearningGraph, FusionState, FusionResult
)


@dataclass
class LearningNode:
    """Node in the learning graph"""
    node_id: UUID
    node_type: str  # model, skill, knowledge, pattern
    name: str
    version: str
    domain: str
    performance_metrics: Dict[str, float] = field(default_factory=dict)
    dependencies: List[UUID] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class FeedbackRecord:
    """Feedback for learning improvement"""
    feedback_id: UUID
    timestamp: datetime
    source: str
    target_node: UUID
    feedback_type: str  # positive, negative, correction, observation
    signal_strength: float
    context: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class TransferRecord:
    """Record of knowledge transfer"""
    transfer_id: UUID
    timestamp: datetime
    source_node: UUID
    target_node: UUID
    transfer_type: str  # full, partial, distilled
    success_rate: float
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LearningExperiment:
    """Learning experiment tracking"""
    experiment_id: UUID
    name: str
    hypothesis: str
    start_time: datetime
    end_time: Optional[datetime] = None
    nodes_involved: List[UUID] = field(default_factory=list)
    metrics: Dict[str, float] = field(default_factory=dict)
    results: Dict[str, Any] = field(default_factory=dict)
    status: str = "running"  # running, completed, failed, cancelled


class LearningFusionEngine:
    """
    MaySkull Learning Fusion Engine
    
    Provides:
    - Unified learning graph
    - Shared feedback loops
    - Transfer learning coordination
    - Collective intelligence
    - Experiment tracking
    """
    
    def __init__(self):
        self._graphs: Dict[UUID, LearningGraph] = {}
        self._nodes: Dict[UUID, LearningNode] = {}
        self._feedback: List[FeedbackRecord] = []
        self._transfers: List[TransferRecord] = []
        self._experiments: Dict[UUID, LearningExperiment] = {}
        
        self._node_index: Dict[str, Set[UUID]] = defaultdict(set)  # domain -> nodes
        self._feedback_index: Dict[UUID, List[FeedbackRecord]] = defaultdict(list)
        self._lock = threading.RLock()
        
        # Feedback aggregators
        self._aggregators: Dict[str, Callable] = {}
    
    # =========================================================================
    # LEARNING GRAPH MANAGEMENT
    # =========================================================================
    
    def create_graph(
        self,
        name: str,
        domain: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> LearningGraph:
        """Create a learning graph"""
        with self._lock:
            graph = LearningGraph(
                graph_id=uuid4(),
                name=name,
                metadata=metadata or {"domain": domain}
            )
            
            self._graphs[graph.graph_id] = graph
            return graph
    
    def get_graph(self, graph_id: UUID) -> Optional[LearningGraph]:
        """Get graph by ID"""
        return self._graphs.get(graph_id)
    
    def list_graphs(self) -> List[LearningGraph]:
        """List all graphs"""
        return list(self._graphs.values())
    
    # =========================================================================
    # LEARNING NODES
    # =========================================================================
    
    def create_node(
        self,
        graph_id: UUID,
        name: str,
        node_type: str,
        version: str,
        domain: str,
        performance_metrics: Optional[Dict[str, float]] = None,
        dependencies: Optional[List[UUID]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[LearningNode]:
        """Create a learning node"""
        with self._lock:
            graph = self._graphs.get(graph_id)
            if not graph:
                return None
            
            node = LearningNode(
                node_id=uuid4(),
                node_type=node_type,
                name=name,
                version=version,
                domain=domain,
                performance_metrics=performance_metrics or {},
                dependencies=dependencies or [],
                metadata=metadata or {}
            )
            
            self._nodes[node.node_id] = node
            graph.nodes.append(node.node_id)
            self._node_index[domain].add(node.node_id)
            
            return node
    
    def get_node(self, node_id: UUID) -> Optional[LearningNode]:
        """Get node by ID"""
        return self._nodes.get(node_id)
    
    def get_nodes_by_domain(self, domain: str) -> List[LearningNode]:
        """Get all nodes in a domain"""
        node_ids = self._node_index.get(domain, set())
        return [self._nodes[nid] for nid in node_ids if nid in self._nodes]
    
    def update_node_metrics(
        self,
        node_id: UUID,
        metrics: Dict[str, float]
    ) -> Optional[LearningNode]:
        """Update node performance metrics"""
        with self._lock:
            node = self._nodes.get(node_id)
            if not node:
                return None
            
            node.performance_metrics.update(metrics)
            return node
    
    def connect_nodes(
        self,
        graph_id: UUID,
        source_id: UUID,
        target_id: UUID,
        edge_type: str,
        weight: float = 1.0
    ) -> bool:
        """Connect two nodes in a graph"""
        with self._lock:
            graph = self._graphs.get(graph_id)
            if not graph:
                return False
            
            edge_key = f"{source_id}:{target_id}"
            graph.edges[edge_key] = {
                "source": str(source_id),
                "target": str(target_id),
                "type": edge_type,
                "weight": weight
            }
            
            # Update node dependencies
            source_node = self._nodes.get(source_id)
            if source_node and target_id not in source_node.dependencies:
                source_node.dependencies.append(target_id)
            
            return True
    
    # =========================================================================
    # FEEDBACK LOOPS
    # =========================================================================
    
    def record_feedback(
        self,
        target_node: UUID,
        source: str,
        feedback_type: str,
        signal_strength: float,
        context: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> FeedbackRecord:
        """Record feedback for a node"""
        with self._lock:
            record = FeedbackRecord(
                feedback_id=uuid4(),
                timestamp=datetime.utcnow(),
                source=source,
                target_node=target_node,
                feedback_type=feedback_type,
                signal_strength=signal_strength,
                context=context or {},
                metadata=metadata or {}
            )
            
            self._feedback.append(record)
            self._feedback_index[target_node].append(record)
            
            return record
    
    def get_feedback(
        self,
        node_id: Optional[UUID] = None,
        feedback_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[FeedbackRecord]:
        """Query feedback records"""
        if node_id:
            records = self._feedback_index.get(node_id, [])
        else:
            records = self._feedback
        
        if feedback_type:
            records = [r for r in records if r.feedback_type == feedback_type]
        if start_time:
            records = [r for r in records if r.timestamp >= start_time]
        if end_time:
            records = [r for r in records if r.timestamp <= end_time]
        
        return sorted(records, key=lambda r: r.timestamp, reverse=True)[:limit]
    
    def aggregate_feedback(
        self,
        node_id: UUID,
        aggregation: str = "mean"
    ) -> Dict[str, float]:
        """Aggregate feedback for a node"""
        records = self._feedback_index.get(node_id, [])
        
        if not records:
            return {"total": 0, "aggregated": 0.0}
        
        signals = [r.signal_strength for r in records]
        
        if aggregation == "mean":
            aggregated = sum(signals) / len(signals)
        elif aggregation == "sum":
            aggregated = sum(signals)
        elif aggregation == "max":
            aggregated = max(signals)
        elif aggregation == "min":
            aggregated = min(signals)
        elif aggregation == "weighted":
            # Recent feedback weighted more heavily
            weights = []
            now = datetime.utcnow()
            for r in records:
                age_hours = (now - r.timestamp).total_seconds() / 3600
                weight = math.exp(-age_hours / 24)  # Decay over 24 hours
                weights.append(weight)
            
            total_weight = sum(weights)
            if total_weight > 0:
                aggregated = sum(s * w for s, w in zip(signals, weights)) / total_weight
            else:
                aggregated = sum(signals) / len(signals)
        else:
            aggregated = sum(signals) / len(signals)
        
        by_type = defaultdict(list)
        for r in records:
            by_type[r.feedback_type].append(r.signal_strength)
        
        type_aggregates = {}
        for ft, signals in by_type.items():
            type_aggregates[ft] = sum(signals) / len(signals)
        
        return {
            "total_records": len(records),
            "aggregated_signal": aggregated,
            "aggregation_method": aggregation,
            "by_type": type_aggregates
        }
    
    def register_aggregator(
        self,
        name: str,
        aggregator: Callable[[List[float]], float]
    ) -> None:
        """Register a custom feedback aggregator"""
        self._aggregators[name] = aggregator
    
    # =========================================================================
    # TRANSFER LEARNING
    # =========================================================================
    
    def transfer_knowledge(
        self,
        source_node: UUID,
        target_node: UUID,
        transfer_type: str = "full",
        metadata: Optional[Dict[str, Any]] = None
    ) -> TransferRecord:
        """Record knowledge transfer between nodes"""
        with self._lock:
            # Calculate transfer success based on node similarity
            source = self._nodes.get(source_node)
            target = self._nodes.get(target_node)
            
            success_rate = 0.0
            if source and target:
                # Domain match bonus
                if source.domain == target.domain:
                    success_rate += 0.3
                
                # Type match bonus
                if source.node_type == target.node_type:
                    success_rate += 0.2
                
                # Performance-based transfer
                source_perf = source.performance_metrics.get("accuracy", 0.5)
                success_rate += source_perf * 0.5
            
            success_rate = min(success_rate, 1.0)
            
            record = TransferRecord(
                transfer_id=uuid4(),
                timestamp=datetime.utcnow(),
                source_node=source_node,
                target_node=target_node,
                transfer_type=transfer_type,
                success_rate=success_rate,
                metadata=metadata or {}
            )
            
            self._transfers.append(record)
            return record
    
    def get_transfer_history(
        self,
        node_id: Optional[UUID] = None,
        as_source: bool = True,
        as_target: bool = True
    ) -> List[TransferRecord]:
        """Get transfer history for a node"""
        if not node_id:
            return self._transfers
        
        records = []
        for record in self._transfers:
            if as_source and record.source_node == node_id:
                records.append(record)
            elif as_target and record.target_node == node_id:
                records.append(record)
        
        return records
    
    def find_transfer_candidates(
        self,
        node_id: UUID,
        min_performance: float = 0.7
    ) -> List[Tuple[LearningNode, float]]:
        """Find nodes suitable for transfer to target"""
        target = self._nodes.get(node_id)
        if not target:
            return []
        
        candidates = []
        for node in self._nodes.values():
            if node.node_id == node_id:
                continue
            
            # Calculate compatibility score
            score = 0.0
            
            # Domain match
            if node.domain == target.domain:
                score += 0.4
            
            # Type match
            if node.node_type == target.node_type:
                score += 0.2
            
            # Performance
            perf = node.performance_metrics.get("accuracy", 0.5)
            if perf >= min_performance:
                score += perf * 0.4
            else:
                continue
            
            candidates.append((node, score))
        
        return sorted(candidates, key=lambda x: x[1], reverse=True)
    
    # =========================================================================
    # EXPERIMENTS
    # =========================================================================
    
    def create_experiment(
        self,
        name: str,
        hypothesis: str,
        nodes_involved: List[UUID],
        metadata: Optional[Dict[str, Any]] = None
    ) -> LearningExperiment:
        """Create a learning experiment"""
        with self._lock:
            experiment = LearningExperiment(
                experiment_id=uuid4(),
                name=name,
                hypothesis=hypothesis,
                start_time=datetime.utcnow(),
                nodes_involved=nodes_involved,
                status="running"
            )
            
            self._experiments[experiment.experiment_id] = experiment
            return experiment
    
    def update_experiment_metrics(
        self,
        experiment_id: UUID,
        metrics: Dict[str, float]
    ) -> Optional[LearningExperiment]:
        """Update experiment metrics"""
        with self._lock:
            experiment = self._experiments.get(experiment_id)
            if not experiment:
                return None
            
            experiment.metrics.update(metrics)
            return experiment
    
    def complete_experiment(
        self,
        experiment_id: UUID,
        results: Dict[str, Any],
        status: str = "completed"
    ) -> Optional[LearningExperiment]:
        """Complete an experiment"""
        with self._lock:
            experiment = self._experiments.get(experiment_id)
            if not experiment:
                return None
            
            experiment.end_time = datetime.utcnow()
            experiment.results = results
            experiment.status = status
            
            return experiment
    
    def get_experiment(self, experiment_id: UUID) -> Optional[LearningExperiment]:
        """Get experiment by ID"""
        return self._experiments.get(experiment_id)
    
    def list_experiments(
        self,
        status: Optional[str] = None
    ) -> List[LearningExperiment]:
        """List experiments"""
        experiments = list(self._experiments.values())
        if status:
            experiments = [e for e in experiments if e.status == status]
        return experiments
    
    # =========================================================================
    # COLLECTIVE INTELLIGENCE
    # =========================================================================
    
    def get_collective_performance(
        self,
        domain: Optional[str] = None,
        metric: str = "accuracy"
    ) -> Dict[str, Any]:
        """Get collective performance across nodes"""
        nodes = self.get_nodes_by_domain(domain) if domain else list(self._nodes.values())
        
        if not nodes:
            return {"count": 0, "mean": 0.0}
        
        values = [
            n.performance_metrics.get(metric, 0.0)
            for n in nodes
            if metric in n.performance_metrics
        ]
        
        if not values:
            return {"count": len(nodes), "mean": 0.0, "measured": 0}
        
        return {
            "count": len(nodes),
            "measured": len(values),
            "mean": sum(values) / len(values),
            "max": max(values),
            "min": min(values),
            "metric": metric
        }
    
    def identify_improvement_opportunities(
        self,
        threshold: float = 0.5
    ) -> List[Dict[str, Any]]:
        """Identify nodes needing improvement"""
        opportunities = []
        
        for node in self._nodes.values():
            issues = []
            
            # Check performance metrics
            for metric, value in node.performance_metrics.items():
                if value < threshold:
                    issues.append({
                        "type": "low_performance",
                        "metric": metric,
                        "value": value,
                        "threshold": threshold
                    })
            
            # Check feedback
            feedback = self.aggregate_feedback(node.node_id)
            if feedback["aggregated_signal"] < 0:
                issues.append({
                    "type": "negative_feedback",
                    "signal": feedback["aggregated_signal"]
                })
            
            if issues:
                opportunities.append({
                    "node_id": str(node.node_id),
                    "name": node.name,
                    "domain": node.domain,
                    "issues": issues,
                    "transfer_candidates": len(self.find_transfer_candidates(node.node_id))
                })
        
        return opportunities
    
    # =========================================================================
    # LEARNING FUSION
    # =========================================================================
    
    def fuse_learning(
        self,
        learning_configs: List[Dict[str, Any]]
    ) -> FusionResult:
        """Fuse multiple learning systems"""
        fusion_id = uuid4()
        result = FusionResult(
            fusion_id=fusion_id,
            fusion_type="learning",
            state=FusionState.FUSING,
            source_systems=[c.get("system", "unknown") for c in learning_configs],
            target_system="mayskull.learning"
        )
        
        try:
            with self._lock:
                # Create unified graph
                unified_graph = self.create_graph(
                    name="mayskull_unified",
                    domain="unified",
                    metadata={"fusion_id": str(fusion_id)}
                )
                
                for config in learning_configs:
                    # Import nodes
                    for node_config in config.get("nodes", []):
                        self.create_node(
                            graph_id=unified_graph.graph_id,
                            name=node_config.get("name"),
                            node_type=node_config.get("type", "model"),
                            version=node_config.get("version", "1.0.0"),
                            domain=node_config.get("domain", "general"),
                            performance_metrics=node_config.get("metrics", {}),
                            metadata={
                                "source": config.get("system"),
                                "fusion_id": str(fusion_id)
                            }
                        )
                        result.nodes_fused += 1
                    
                    result.mappings_created += 1
                
                result.state = FusionState.ACTIVE
                result.completed_at = datetime.utcnow()
                
        except Exception as e:
            result.state = FusionState.FAILED
            result.errors.append(str(e))
        
        return result
    
    # =========================================================================
    # STATISTICS
    # =========================================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get learning statistics"""
        domains = set(n.domain for n in self._nodes.values())
        
        return {
            "total_graphs": len(self._graphs),
            "total_nodes": len(self._nodes),
            "total_feedback_records": len(self._feedback),
            "total_transfers": len(self._transfers),
            "total_experiments": len(self._experiments),
            "active_experiments": sum(1 for e in self._experiments.values() if e.status == "running"),
            "domains": list(domains),
            "node_types": list(set(n.node_type for n in self._nodes.values()))
        }
