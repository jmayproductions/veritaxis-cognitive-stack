# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Curriculum Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class CurriculumStage(str, Enum):
    """Stages in a learning curriculum."""
    FOUNDATION = "foundation"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"
    MASTERY = "mastery"


class ProgressionType(str, Enum):
    """Types of curriculum progression."""
    LINEAR = "linear"          # Sequential stages
    BRANCHING = "branching"    # Multiple paths
    SPIRAL = "spiral"          # Revisiting with depth
    ADAPTIVE = "adaptive"      # Performance-based


@dataclass
class LearningObjective:
    """A learning objective."""
    objective_id: str
    name: str
    description: str
    stage: CurriculumStage
    prerequisites: List[str]
    mastery_threshold: float
    current_mastery: float = 0.0
    completed: bool = False


@dataclass
class LearningPath:
    """A path through the curriculum."""
    path_id: str
    name: str
    objectives: List[LearningObjective]
    current_index: int = 0
    progress: float = 0.0
    created: datetime = field(default_factory=datetime.now)


@dataclass
class CurriculumProgress:
    """Progress through curriculum."""
    objectives_completed: int
    objectives_total: int
    current_stage: CurriculumStage
    mastery_scores: Dict[str, float]
    estimated_completion: float


class CurriculumEngine:
    """
    Engine for managing learning curriculum.
    
    Handles:
    - Learning paths
    - Objective tracking
    - Progress management
    - Adaptive sequencing
    """
    
    def __init__(self):
        self._objectives: Dict[str, LearningObjective] = {}
        self._paths: Dict[str, LearningPath] = {}
        self._progression_type = ProgressionType.ADAPTIVE
        self._stage_thresholds = {
            CurriculumStage.FOUNDATION: 0.0,
            CurriculumStage.INTERMEDIATE: 0.2,
            CurriculumStage.ADVANCED: 0.4,
            CurriculumStage.EXPERT: 0.6,
            CurriculumStage.MASTERY: 0.8,
        }
    
    def create_objective(
        self,
        name: str,
        description: str,
        stage: CurriculumStage,
        mastery_threshold: float = 0.8,
        prerequisites: Optional[List[str]] = None,
    ) -> LearningObjective:
        """Create a learning objective."""
        objective = LearningObjective(
            objective_id=str(uuid.uuid4()),
            name=name,
            description=description,
            stage=stage,
            prerequisites=prerequisites or [],
            mastery_threshold=mastery_threshold,
        )
        
        self._objectives[objective.objective_id] = objective
        return objective
    
    def create_path(
        self,
        name: str,
        objective_ids: List[str],
    ) -> LearningPath:
        """Create a learning path from objectives."""
        objectives = [
            self._objectives[oid]
            for oid in objective_ids
            if oid in self._objectives
        ]
        
        path = LearningPath(
            path_id=str(uuid.uuid4()),
            name=name,
            objectives=objectives,
        )
        
        self._paths[path.path_id] = path
        return path
    
    def update_mastery(
        self,
        objective_id: str,
        mastery_score: float,
    ) -> LearningObjective:
        """Update mastery score for an objective."""
        if objective_id not in self._objectives:
            raise ValueError(f"Unknown objective: {objective_id}")
        
        objective = self._objectives[objective_id]
        objective.current_mastery = mastery_score
        
        if mastery_score >= objective.mastery_threshold:
            objective.completed = True
        
        return objective
    
    def check_prerequisites(
        self,
        objective_id: str,
    ) -> bool:
        """Check if prerequisites are met for an objective."""
        if objective_id not in self._objectives:
            return False
        
        objective = self._objectives[objective_id]
        
        for prereq_id in objective.prerequisites:
            if prereq_id not in self._objectives:
                return False
            if not self._objectives[prereq_id].completed:
                return False
        
        return True
    
    def get_next_objective(
        self,
        path_id: str,
    ) -> Optional[LearningObjective]:
        """Get the next objective in a learning path."""
        if path_id not in self._paths:
            return None
        
        path = self._paths[path_id]
        
        if self._progression_type == ProgressionType.LINEAR:
            return self._get_next_linear(path)
        elif self._progression_type == ProgressionType.ADAPTIVE:
            return self._get_next_adaptive(path)
        else:
            return self._get_next_linear(path)
    
    def _get_next_linear(self, path: LearningPath) -> Optional[LearningObjective]:
        """Get next objective in linear progression."""
        for objective in path.objectives:
            if not objective.completed:
                if self.check_prerequisites(objective.objective_id):
                    return objective
        return None
    
    def _get_next_adaptive(self, path: LearningPath) -> Optional[LearningObjective]:
        """Get next objective adaptively based on performance."""
        # Find all ready objectives
        ready = []
        for objective in path.objectives:
            if not objective.completed:
                if self.check_prerequisites(objective.objective_id):
                    ready.append(objective)
        
        if not ready:
            return None
        
        # Sort by: lowest mastery first (needs work), then by stage
        ready.sort(key=lambda o: (o.current_mastery, list(CurriculumStage).index(o.stage)))
        
        return ready[0]
    
    def get_progress(self, path_id: str) -> CurriculumProgress:
        """Get progress for a learning path."""
        if path_id not in self._paths:
            return CurriculumProgress(
                objectives_completed=0,
                objectives_total=0,
                current_stage=CurriculumStage.FOUNDATION,
                mastery_scores={},
                estimated_completion=0.0,
            )
        
        path = self._paths[path_id]
        
        completed = sum(1 for o in path.objectives if o.completed)
        total = len(path.objectives)
        
        mastery_scores = {o.name: o.current_mastery for o in path.objectives}
        
        # Determine current stage
        progress_ratio = completed / total if total > 0 else 0.0
        current_stage = CurriculumStage.FOUNDATION
        
        for stage, threshold in sorted(
            self._stage_thresholds.items(),
            key=lambda x: x[1],
            reverse=True,
        ):
            if progress_ratio >= threshold:
                current_stage = stage
                break
        
        # Update path progress
        path.progress = progress_ratio
        
        return CurriculumProgress(
            objectives_completed=completed,
            objectives_total=total,
            current_stage=current_stage,
            mastery_scores=mastery_scores,
            estimated_completion=progress_ratio,
        )
    
    def recommend_focus(self, path_id: str) -> List[LearningObjective]:
        """Recommend objectives to focus on."""
        if path_id not in self._paths:
            return []
        
        path = self._paths[path_id]
        recommendations = []
        
        for objective in path.objectives:
            if not objective.completed:
                if self.check_prerequisites(objective.objective_id):
                    recommendations.append(objective)
        
        # Sort by mastery gap (most needed improvement first)
        recommendations.sort(
            key=lambda o: o.mastery_threshold - o.current_mastery,
            reverse=True,
        )
        
        return recommendations[:3]  # Top 3 recommendations
    
    def set_progression_type(self, progression_type: ProgressionType) -> None:
        """Set the curriculum progression type."""
        self._progression_type = progression_type
    
    def get_stats(self) -> Dict[str, Any]:
        """Get curriculum engine statistics."""
        by_stage = {}
        completed_count = 0
        
        for obj in self._objectives.values():
            by_stage[obj.stage.value] = by_stage.get(obj.stage.value, 0) + 1
            if obj.completed:
                completed_count += 1
        
        return {
            "total_objectives": len(self._objectives),
            "total_paths": len(self._paths),
            "completed_objectives": completed_count,
            "progression_type": self._progression_type.value,
            "by_stage": by_stage,
        }
