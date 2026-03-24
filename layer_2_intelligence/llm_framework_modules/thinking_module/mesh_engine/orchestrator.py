"""
Thinking Mesh Engine - Combines multiple thinking modules.

This engine orchestrates multiple thinking types, allowing them to work
together synergistically to produce more robust reasoning.
"""

from typing import List, Dict, Any, Optional
import numpy as np
from ..core.base import ThinkingModule, ThinkingOutput, Contradiction
import time


class ThinkingMeshEngine:
    """
    Orchestrates multiple thinking modules to work together.
    
    The mesh engine can:
    - Run modules in parallel or sequence
    - Fuse outputs using various strategies
    - Detect cross-module contradictions
    - Learn optimal module combinations
    - Arbitrate between conflicting conclusions
    """
    
    def __init__(self, modules: Optional[List[ThinkingModule]] = None):
        """
        Initialize the mesh engine.
        
        Args:
            modules: List of thinking modules to orchestrate
        """
        self.modules: List[ThinkingModule] = modules or []
        self.module_weights: Dict[str, float] = {}
        self.execution_history: List[Dict[str, Any]] = []
        self.fusion_strategy = "weighted_average"
        
        # Initialize equal weights
        for module in self.modules:
            self.module_weights[module.name] = 1.0 / len(self.modules) if self.modules else 0.0
    
    def add_module(self, module: ThinkingModule, weight: float = 1.0) -> None:
        """
        Add a thinking module to the mesh.
        
        Args:
            module: The thinking module to add
            weight: Initial weight for this module
        """
        self.modules.append(module)
        self.module_weights[module.name] = weight
        self._normalize_weights()
    
    def remove_module(self, module_name: str) -> None:
        """Remove a module by name."""
        self.modules = [m for m in self.modules if m.name != module_name]
        if module_name in self.module_weights:
            del self.module_weights[module_name]
        self._normalize_weights()
    
    def _normalize_weights(self) -> None:
        """Normalize module weights to sum to 1."""
        total = sum(self.module_weights.values())
        if total > 0:
            self.module_weights = {k: v/total for k, v in self.module_weights.items()}
    
    def set_fusion_strategy(self, strategy: str) -> None:
        """
        Set the strategy for fusing module outputs.
        
        Args:
            strategy: One of: weighted_average, max_confidence, min_confidence,
                     consensus, expert_voting
        """
        valid_strategies = [
            "weighted_average", "max_confidence", "min_confidence",
            "consensus", "expert_voting", "adaptive"
        ]
        if strategy not in valid_strategies:
            raise ValueError(f"Invalid strategy. Choose from: {valid_strategies}")
        
        self.fusion_strategy = strategy
    
    def ingest_all(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        """
        Feed input to all modules.
        
        Args:
            input_data: The input to process
            context: Additional context
        """
        for module in self.modules:
            module.ingest(input_data, context)
    
    def reason_parallel(self) -> Dict[str, ThinkingOutput]:
        """
        Execute all modules in parallel (simulated).
        
        Returns:
            Dictionary mapping module names to their outputs
        """
        results = {}
        for module in self.modules:
            results[module.name] = module.reason()
        return results
    
    def reason_sequential(self, order: Optional[List[str]] = None) -> Dict[str, ThinkingOutput]:
        """
        Execute modules sequentially, passing outputs forward.
        
        Args:
            order: Optional list of module names specifying execution order
            
        Returns:
            Dictionary mapping module names to their outputs
        """
        results = {}
        
        # Determine execution order
        if order:
            modules_to_run = [m for m in self.modules if m.name in order]
        else:
            modules_to_run = self.modules
        
        # Sequential execution
        previous_output = None
        for module in modules_to_run:
            # Feed previous output as context
            if previous_output:
                context = {
                    "previous_module": previous_output.module_name,
                    "previous_beliefs": previous_output.belief_updates,
                    "previous_insights": previous_output.insights
                }
                module.ingest(previous_output.belief_updates, context)
            
            output = module.reason()
            results[module.name] = output
            previous_output = output
        
        return results
    
    def fuse_outputs(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        """
        Fuse outputs from multiple modules using the selected strategy.
        
        Args:
            outputs: Dictionary of module outputs
            
        Returns:
            Fused ThinkingOutput
        """
        if not outputs:
            return ThinkingOutput(
                module_name="MeshEngine",
                belief_updates={},
                contradictions=[],
                insights=["No outputs to fuse"]
            )
        
        if self.fusion_strategy == "weighted_average":
            return self._fuse_weighted_average(outputs)
        elif self.fusion_strategy == "max_confidence":
            return self._fuse_max_confidence(outputs)
        elif self.fusion_strategy == "min_confidence":
            return self._fuse_min_confidence(outputs)
        elif self.fusion_strategy == "consensus":
            return self._fuse_consensus(outputs)
        elif self.fusion_strategy == "expert_voting":
            return self._fuse_expert_voting(outputs)
        elif self.fusion_strategy == "adaptive":
            return self._fuse_adaptive(outputs)
        else:
            return self._fuse_weighted_average(outputs)
    
    def _fuse_weighted_average(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        """Fuse using weighted average of confidences."""
        start_time = time.time()
        
        fused_beliefs: Dict[str, List[tuple]] = {}
        all_contradictions = []
        all_insights = ["🔀 Fusion Strategy: Weighted Average"]
        
        # Collect all belief updates with weights
        for module_name, output in outputs.items():
            weight = self.module_weights.get(module_name, 1.0)
            all_contradictions.extend(output.contradictions)
            all_insights.extend([f"  [{module_name}] {ins}" for ins in output.insights])
            
            for belief, confidence in output.belief_updates.items():
                if belief not in fused_beliefs:
                    fused_beliefs[belief] = []
                fused_beliefs[belief].append((confidence, weight))
        
        # Calculate weighted averages
        final_beliefs = {}
        for belief, values in fused_beliefs.items():
            weighted_sum = sum(conf * weight for conf, weight in values)
            total_weight = sum(weight for _, weight in values)
            final_beliefs[belief] = weighted_sum / total_weight if total_weight > 0 else 0.0
        
        processing_time = time.time() - start_time
        
        return ThinkingOutput(
            module_name="MeshEngine",
            belief_updates=final_beliefs,
            contradictions=all_contradictions,
            insights=all_insights,
            metadata={
                "fusion_strategy": "weighted_average",
                "modules_used": list(outputs.keys()),
                "weights": self.module_weights
            },
            processing_time=processing_time
        )
    
    def _fuse_max_confidence(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        """Take maximum confidence for each belief."""
        fused_beliefs: Dict[str, float] = {}
        
        for output in outputs.values():
            for belief, confidence in output.belief_updates.items():
                if belief not in fused_beliefs or confidence > fused_beliefs[belief]:
                    fused_beliefs[belief] = confidence
        
        all_contradictions = []
        for output in outputs.values():
            all_contradictions.extend(output.contradictions)
        
        return ThinkingOutput(
            module_name="MeshEngine",
            belief_updates=fused_beliefs,
            contradictions=all_contradictions,
            insights=["🔀 Fusion Strategy: Maximum Confidence"],
            metadata={"fusion_strategy": "max_confidence"}
        )
    
    def _fuse_min_confidence(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        """Take minimum confidence for each belief (conservative)."""
        fused_beliefs: Dict[str, float] = {}
        
        for output in outputs.values():
            for belief, confidence in output.belief_updates.items():
                if belief not in fused_beliefs:
                    fused_beliefs[belief] = confidence
                else:
                    fused_beliefs[belief] = min(fused_beliefs[belief], confidence)
        
        all_contradictions = []
        for output in outputs.values():
            all_contradictions.extend(output.contradictions)
        
        return ThinkingOutput(
            module_name="MeshEngine",
            belief_updates=fused_beliefs,
            contradictions=all_contradictions,
            insights=["🔀 Fusion Strategy: Minimum Confidence (Conservative)"],
            metadata={"fusion_strategy": "min_confidence"}
        )
    
    def _fuse_consensus(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        """Only include beliefs with consensus (agreement) across modules."""
        belief_votes: Dict[str, List[float]] = {}
        
        for output in outputs.values():
            for belief, confidence in output.belief_updates.items():
                if belief not in belief_votes:
                    belief_votes[belief] = []
                belief_votes[belief].append(confidence)
        
        # Calculate consensus (low variance = high consensus)
        fused_beliefs = {}
        consensus_threshold = 0.3  # Max std deviation for consensus
        
        for belief, confidences in belief_votes.items():
            if len(confidences) > 1:
                std = np.std(confidences)
                if std < consensus_threshold:
                    fused_beliefs[belief] = np.mean(confidences)
            elif len(confidences) == 1:
                fused_beliefs[belief] = confidences[0]
        
        return ThinkingOutput(
            module_name="MeshEngine",
            belief_updates=fused_beliefs,
            contradictions=[],
            insights=[f"🔀 Fusion Strategy: Consensus (threshold={consensus_threshold})",
                     f"   Consensus beliefs: {len(fused_beliefs)}/{len(belief_votes)}"],
            metadata={"fusion_strategy": "consensus"}
        )
    
    def _fuse_expert_voting(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        """Weight modules differently based on their expertise/past performance."""
        # Use module weights as expertise indicators
        return self._fuse_weighted_average(outputs)
    
    def _fuse_adaptive(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        """Adaptively choose fusion strategy based on context."""
        # Use consensus if high agreement, otherwise weighted average
        belief_votes: Dict[str, List[float]] = {}
        
        for output in outputs.values():
            for belief, confidence in output.belief_updates.items():
                if belief not in belief_votes:
                    belief_votes[belief] = []
                belief_votes[belief].append(confidence)
        
        # Check overall agreement
        total_variance = np.mean([np.var(votes) for votes in belief_votes.values() 
                                 if len(votes) > 1])
        
        if total_variance < 0.1:
            # High agreement - use consensus
            return self._fuse_consensus(outputs)
        else:
            # Low agreement - use weighted average
            return self._fuse_weighted_average(outputs)
    
    def detect_cross_module_contradictions(self, 
                                          outputs: Dict[str, ThinkingOutput]) -> List[Contradiction]:
        """
        Detect contradictions between different modules' conclusions.
        
        Args:
            outputs: Dictionary of module outputs
            
        Returns:
            List of contradictions found
        """
        contradictions = []
        
        module_names = list(outputs.keys())
        for i, name_a in enumerate(module_names):
            for name_b in module_names[i+1:]:
                output_a = outputs[name_a]
                output_b = outputs[name_b]
                
                # Check for opposite conclusions on same belief
                common_beliefs = set(output_a.belief_updates.keys()) & \
                               set(output_b.belief_updates.keys())
                
                for belief in common_beliefs:
                    conf_a = output_a.belief_updates[belief]
                    conf_b = output_b.belief_updates[belief]
                    
                    # Significant disagreement?
                    if abs(conf_a - conf_b) > 0.5:
                        contradictions.append(Contradiction(
                            belief_a=f"{name_a}: {belief}",
                            belief_b=f"{name_b}: {belief}",
                            severity=abs(conf_a - conf_b),
                            explanation=f"Modules {name_a} and {name_b} disagree "
                                      f"({conf_a:.2f} vs {conf_b:.2f})"
                        ))
        
        return contradictions
    
    def reason_mesh(self, execution_mode: str = "parallel") -> ThinkingOutput:
        """
        Execute the full thinking mesh.
        
        Args:
            execution_mode: "parallel" or "sequential"
            
        Returns:
            Fused thinking output
        """
        start_time = time.time()
        
        # Execute modules
        if execution_mode == "parallel":
            outputs = self.reason_parallel()
        else:
            outputs = self.reason_sequential()
        
        # Detect cross-module contradictions
        cross_contradictions = self.detect_cross_module_contradictions(outputs)
        
        # Fuse outputs
        fused_output = self.fuse_outputs(outputs)
        
        # Add cross-module contradictions
        fused_output.contradictions.extend(cross_contradictions)
        
        # Update metadata
        fused_output.metadata.update({
            "execution_mode": execution_mode,
            "total_modules": len(self.modules),
            "cross_module_contradictions": len(cross_contradictions),
            "total_time": time.time() - start_time
        })
        
        # Store in history
        self.execution_history.append({
            "timestamp": time.time(),
            "outputs": {k: v.to_dict() for k, v in outputs.items()},
            "fused": fused_output.to_dict()
        })
        
        return fused_output
    
    def adjust_weights_by_performance(self, feedback: Dict[str, float]) -> None:
        """
        Adjust module weights based on performance feedback.
        
        Args:
            feedback: Dictionary mapping module names to performance scores (0-1)
        """
        for module_name, score in feedback.items():
            if module_name in self.module_weights:
                # Increase weight for high-performing modules
                self.module_weights[module_name] *= (0.5 + score)
        
        self._normalize_weights()
    
    def export_mesh_state(self) -> Dict[str, Any]:
        """Export complete mesh engine state."""
        return {
            "modules": [m.export() for m in self.modules],
            "weights": self.module_weights,
            "fusion_strategy": self.fusion_strategy,
            "execution_history": self.execution_history[-10:]  # Last 10 executions
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about mesh performance."""
        if not self.execution_history:
            return {"message": "No execution history"}
        
        avg_processing_time = np.mean([
            h["fused"]["processing_time"] 
            for h in self.execution_history
        ])
        
        total_contradictions = sum([
            len(h["fused"]["contradictions"]) 
            for h in self.execution_history
        ])
        
        return {
            "total_executions": len(self.execution_history),
            "avg_processing_time": avg_processing_time,
            "total_contradictions_found": total_contradictions,
            "active_modules": len(self.modules),
            "current_weights": self.module_weights,
            "fusion_strategy": self.fusion_strategy
        }
