"""
Thinking Mesh Engine — orchestrates multiple thinking modules.
Ported from Parmenion/Agents/thinking_module/mesh_engine/orchestrator.py
"""

from typing import List, Dict, Any, Optional
import numpy as np
from .base import ThinkingModule, ThinkingOutput, Contradiction
import time


class ThinkingMeshEngine:
    """
    Orchestrates multiple thinking modules synergistically.

    Supports:
    - Parallel or sequential execution
    - 6 fusion strategies: weighted_average, max_confidence, min_confidence,
      consensus, expert_voting, adaptive
    - Cross-module contradiction detection
    - Performance-based weight adjustment
    """

    def __init__(self, modules: Optional[List[ThinkingModule]] = None):
        self.modules: List[ThinkingModule] = modules or []
        self.module_weights: Dict[str, float] = {}
        self.execution_history: List[Dict[str, Any]] = []
        self.fusion_strategy = "weighted_average"

        for module in self.modules:
            self.module_weights[module.name] = 1.0 / len(self.modules) if self.modules else 0.0

    def add_module(self, module: ThinkingModule, weight: float = 1.0) -> None:
        self.modules.append(module)
        self.module_weights[module.name] = weight
        self._normalize_weights()

    def remove_module(self, module_name: str) -> None:
        self.modules = [m for m in self.modules if m.name != module_name]
        if module_name in self.module_weights:
            del self.module_weights[module_name]
        self._normalize_weights()

    def _normalize_weights(self) -> None:
        total = sum(self.module_weights.values())
        if total > 0:
            self.module_weights = {k: v / total for k, v in self.module_weights.items()}

    def set_fusion_strategy(self, strategy: str) -> None:
        valid = ["weighted_average", "max_confidence", "min_confidence",
                 "consensus", "expert_voting", "adaptive"]
        if strategy not in valid:
            raise ValueError(f"Invalid strategy. Choose from: {valid}")
        self.fusion_strategy = strategy

    def ingest_all(self, input_data: Any, context: Optional[Dict[str, Any]] = None) -> None:
        for module in self.modules:
            module.ingest(input_data, context)

    def reason_parallel(self) -> Dict[str, ThinkingOutput]:
        return {module.name: module.reason() for module in self.modules}

    def reason_sequential(self, order: Optional[List[str]] = None) -> Dict[str, ThinkingOutput]:
        results = {}
        modules_to_run = [m for m in self.modules if m.name in order] if order else self.modules
        previous_output = None

        for module in modules_to_run:
            if previous_output:
                context = {
                    "previous_module": previous_output.module_name,
                    "previous_beliefs": previous_output.belief_updates,
                    "previous_insights": previous_output.insights,
                }
                module.ingest(previous_output.belief_updates, context)
            output = module.reason()
            results[module.name] = output
            previous_output = output

        return results

    def fuse_outputs(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        if not outputs:
            return ThinkingOutput(
                module_name="MeshEngine",
                belief_updates={},
                contradictions=[],
                insights=["No outputs to fuse"],
            )

        dispatch = {
            "weighted_average": self._fuse_weighted_average,
            "max_confidence":   self._fuse_max_confidence,
            "min_confidence":   self._fuse_min_confidence,
            "consensus":        self._fuse_consensus,
            "expert_voting":    self._fuse_expert_voting,
            "adaptive":         self._fuse_adaptive,
        }
        return dispatch.get(self.fusion_strategy, self._fuse_weighted_average)(outputs)

    def _fuse_weighted_average(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        start_time = time.time()
        fused: Dict[str, List[tuple]] = {}
        all_contradictions = []
        all_insights = ["Fusion Strategy: Weighted Average"]

        for module_name, output in outputs.items():
            weight = self.module_weights.get(module_name, 1.0)
            all_contradictions.extend(output.contradictions)
            all_insights.extend([f"  [{module_name}] {ins}" for ins in output.insights])
            for belief, confidence in output.belief_updates.items():
                fused.setdefault(belief, []).append((confidence, weight))

        final_beliefs = {
            belief: sum(c * w for c, w in vals) / sum(w for _, w in vals)
            for belief, vals in fused.items()
        }

        return ThinkingOutput(
            module_name="MeshEngine",
            belief_updates=final_beliefs,
            contradictions=all_contradictions,
            insights=all_insights,
            metadata={
                "fusion_strategy": "weighted_average",
                "modules_used": list(outputs.keys()),
                "weights": self.module_weights,
            },
            processing_time=time.time() - start_time,
        )

    def _fuse_max_confidence(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        fused: Dict[str, float] = {}
        all_contradictions = []
        for output in outputs.values():
            all_contradictions.extend(output.contradictions)
            for belief, confidence in output.belief_updates.items():
                if belief not in fused or confidence > fused[belief]:
                    fused[belief] = confidence

        return ThinkingOutput(
            module_name="MeshEngine",
            belief_updates=fused,
            contradictions=all_contradictions,
            insights=["Fusion Strategy: Maximum Confidence"],
            metadata={"fusion_strategy": "max_confidence"},
        )

    def _fuse_min_confidence(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        fused: Dict[str, float] = {}
        all_contradictions = []
        for output in outputs.values():
            all_contradictions.extend(output.contradictions)
            for belief, confidence in output.belief_updates.items():
                if belief not in fused:
                    fused[belief] = confidence
                else:
                    fused[belief] = min(fused[belief], confidence)

        return ThinkingOutput(
            module_name="MeshEngine",
            belief_updates=fused,
            contradictions=all_contradictions,
            insights=["Fusion Strategy: Minimum Confidence (Conservative)"],
            metadata={"fusion_strategy": "min_confidence"},
        )

    def _fuse_consensus(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        belief_votes: Dict[str, List[float]] = {}
        for output in outputs.values():
            for belief, confidence in output.belief_updates.items():
                belief_votes.setdefault(belief, []).append(confidence)

        consensus_threshold = 0.3
        fused = {}
        for belief, confidences in belief_votes.items():
            if len(confidences) > 1:
                if np.std(confidences) < consensus_threshold:
                    fused[belief] = float(np.mean(confidences))
            elif len(confidences) == 1:
                fused[belief] = confidences[0]

        return ThinkingOutput(
            module_name="MeshEngine",
            belief_updates=fused,
            contradictions=[],
            insights=[
                f"Fusion Strategy: Consensus (threshold={consensus_threshold})",
                f"Consensus beliefs: {len(fused)}/{len(belief_votes)}",
            ],
            metadata={"fusion_strategy": "consensus"},
        )

    def _fuse_expert_voting(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        return self._fuse_weighted_average(outputs)

    def _fuse_adaptive(self, outputs: Dict[str, ThinkingOutput]) -> ThinkingOutput:
        belief_votes: Dict[str, List[float]] = {}
        for output in outputs.values():
            for belief, confidence in output.belief_updates.items():
                belief_votes.setdefault(belief, []).append(confidence)

        multi = [votes for votes in belief_votes.values() if len(votes) > 1]
        total_variance = float(np.mean([np.var(v) for v in multi])) if multi else 0.0

        if total_variance < 0.1:
            return self._fuse_consensus(outputs)
        return self._fuse_weighted_average(outputs)

    def detect_cross_module_contradictions(
        self, outputs: Dict[str, ThinkingOutput]
    ) -> List[Contradiction]:
        contradictions = []
        names = list(outputs.keys())
        for i, name_a in enumerate(names):
            for name_b in names[i + 1:]:
                common = set(outputs[name_a].belief_updates) & set(outputs[name_b].belief_updates)
                for belief in common:
                    ca = outputs[name_a].belief_updates[belief]
                    cb = outputs[name_b].belief_updates[belief]
                    if abs(ca - cb) > 0.5:
                        contradictions.append(Contradiction(
                            belief_a=f"{name_a}: {belief}",
                            belief_b=f"{name_b}: {belief}",
                            severity=abs(ca - cb),
                            explanation=f"Modules {name_a} and {name_b} disagree ({ca:.2f} vs {cb:.2f})",
                        ))
        return contradictions

    def reason_mesh(self, execution_mode: str = "parallel") -> ThinkingOutput:
        start_time = time.time()

        outputs = self.reason_parallel() if execution_mode == "parallel" else self.reason_sequential()
        cross_contradictions = self.detect_cross_module_contradictions(outputs)
        fused = self.fuse_outputs(outputs)
        fused.contradictions.extend(cross_contradictions)
        fused.metadata.update({
            "execution_mode": execution_mode,
            "total_modules": len(self.modules),
            "cross_module_contradictions": len(cross_contradictions),
            "total_time": time.time() - start_time,
            "fusion_strategy": self.fusion_strategy,
        })

        self.execution_history.append({
            "timestamp": time.time(),
            "outputs": {k: v.to_dict() for k, v in outputs.items()},
            "fused": fused.to_dict(),
        })

        return fused

    def adjust_weights_by_performance(self, feedback: Dict[str, float]) -> None:
        for module_name, score in feedback.items():
            if module_name in self.module_weights:
                self.module_weights[module_name] *= (0.5 + score)
        self._normalize_weights()

    def export_mesh_state(self) -> Dict[str, Any]:
        return {
            "modules": [m.export() for m in self.modules],
            "weights": self.module_weights,
            "fusion_strategy": self.fusion_strategy,
            "execution_history": self.execution_history[-10:],
        }

    def get_statistics(self) -> Dict[str, Any]:
        if not self.execution_history:
            return {"message": "No execution history"}
        return {
            "total_executions": len(self.execution_history),
            "avg_processing_time": float(np.mean([
                h["fused"]["processing_time"] for h in self.execution_history
            ])),
            "total_contradictions_found": sum(
                len(h["fused"]["contradictions"]) for h in self.execution_history
            ),
            "active_modules": len(self.modules),
            "current_weights": self.module_weights,
            "fusion_strategy": self.fusion_strategy,
        }
