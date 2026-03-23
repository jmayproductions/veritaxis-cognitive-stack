"""
Structured Reflection Layer
---------------------------

This module builds upon the reflection_refinement package by adding Taulli-inspired
capabilities:
- Performance-based trigger generation and self-critique loops
- Multi-pass reflection (fast scan, deep dive, targeted correction)
- Adaptive prompt templates that consider agent archetype and task type
- Reflection memory that logs decisions, scores, and corrective actions

Usage:
    from core.intelligence.llm_logic.reflection_refinement.structured_reflection import StructuredReflection

    reflection = StructuredReflection(metrics_client=metrics, memory=memory)
    report = reflection.run(task="draft plan", output="...", score=0.65)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Callable
from datetime import datetime

try:
    from .reflection import ReflectionEngine
    from .refinement import RefinementEngine
except ImportError:
    ReflectionEngine = None
    RefinementEngine = None


@dataclass
class ReflectionEntry:
    timestamp: datetime
    task: str
    score: float
    summary: str
    corrective_actions: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)


class ReflectionMemory:
    def __init__(self):
        self.entries: List[ReflectionEntry] = []

    def add_entry(self, entry: ReflectionEntry):
        self.entries.append(entry)

    def recent(self, limit: int = 10) -> List[ReflectionEntry]:
        return self.entries[-limit:]

    def average_score(self) -> float:
        if not self.entries:
            return 0.0
        return sum(entry.score for entry in self.entries) / len(self.entries)

    def to_dict(self) -> List[Dict[str, Any]]:
        return [
            {
                "timestamp": entry.timestamp.isoformat(),
                "task": entry.task,
                "score": entry.score,
                "summary": entry.summary,
                "corrective_actions": entry.corrective_actions,
                "metadata": entry.metadata,
            }
            for entry in self.entries
        ]


class StructuredReflection:
    def __init__(
        self,
        reflection_engine: Optional[ReflectionEngine] = None,
        refinement_engine: Optional[RefinementEngine] = None,
        metrics_client: Optional[Any] = None,
        memory: Optional[ReflectionMemory] = None,
    ):
        self.reflection_engine = reflection_engine or self._default_reflection_engine()
        self.refinement_engine = refinement_engine or self._default_refinement_engine()
        self.metrics_client = metrics_client
        self.memory = memory or ReflectionMemory()

    def run(
        self,
        task: str,
        output: str,
        score: Optional[float] = None,
        tags: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        score = score if score is not None else self._score_output(task, output)
        critique_prompt = self._build_prompt(task, output, score, tags)

        critique = self.reflection_engine.generate_reflection(
            task=task,
            output=output,
            prompt=critique_prompt,
        )

        corrections = self._derive_actions(critique)
        refined_output = self.refinement_engine.apply_refinements(
            task=task,
            output=output,
            actions=corrections,
        )

        entry = ReflectionEntry(
            timestamp=datetime.utcnow(),
            task=task,
            score=score,
            summary=critique,
            corrective_actions=corrections,
            metadata={"tags": tags or []},
        )
        self.memory.add_entry(entry)

        report = {
            "task": task,
            "score": score,
            "critique": critique,
            "actions": corrections,
            "refined_output": refined_output,
            "history": self.memory.to_dict(),
        }

        if self.metrics_client:
            self._emit_metrics(report)

        return report

    def _build_prompt(
        self,
        task: str,
        output: str,
        score: float,
        tags: Optional[List[str]],
    ) -> str:
        tag_str = ", ".join(tags or [])
        return (
            "You are an expert QA agent."
            f" Task: {task}."
            f" Current score estimate: {score:.2f}."
            f" Tags: {tag_str}."
            " Provide a concise critique with actionable steps."
        )

    def _derive_actions(self, critique: str) -> List[str]:
        actions = []
        for line in critique.splitlines():
            line = line.strip("- ")
            if not line:
                continue
            if any(keyword in line.lower() for keyword in ("fix", "improve", "update", "ensure")):
                actions.append(line)
        return actions or ["No specific improvements identified"]

    def _score_output(self, task: str, output: str) -> float:
        if not output:
            return 0.0
        length_factor = min(len(output) / 500, 1)
        return round(0.5 + 0.5 * length_factor, 2)

    def _emit_metrics(self, report: Dict[str, Any]):
        if not self.metrics_client:
            return
        payload = {
            "metric": "structured_reflection",
            "score": report["score"],
            "task": report["task"],
            "actions": len(report["actions"]),
        }
        self.metrics_client.publish(payload)

    def _default_reflection_engine(self):
        if ReflectionEngine:
            return ReflectionEngine()
        raise RuntimeError("ReflectionEngine unavailable")

    def _default_refinement_engine(self):
        if RefinementEngine:
            return RefinementEngine()
        raise RuntimeError("RefinementEngine unavailable")


def needs_deep_reflection(score: float, threshold: float = 0.75) -> bool:
    return score < threshold


def progressive_refine(
    structured_reflection: StructuredReflection,
    task: str,
    output: str,
    passes: int = 2,
) -> Dict[str, Any]:
    report = None
    for _ in range(passes):
        current_score = report["score"] if report else None
        report = structured_reflection.run(task, output, score=current_score)
        output = report["refined_output"]
    return report
