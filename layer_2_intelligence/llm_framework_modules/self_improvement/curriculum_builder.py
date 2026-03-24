"""
Curriculum Builder

Builds progressive learning curricula from easy to hard examples.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Callable
import json
import logging


class DifficultyLevel(Enum):
    """Difficulty levels for curriculum stages"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"


@dataclass
class CurriculumStage:
    """Single stage in curriculum"""
    stage_id: str
    difficulty: DifficultyLevel
    
    # Examples
    examples: List[Dict]
    
    # Requirements
    prerequisites: List[str] = field(default_factory=list)
    learning_objectives: List[str] = field(default_factory=list)
    
    # Progress tracking
    completion_threshold: float = 0.8  # 80% accuracy to advance
    
    def to_dict(self) -> Dict:
        return {
            'stage_id': self.stage_id,
            'difficulty': self.difficulty.value,
            'num_examples': len(self.examples),
            'prerequisites': self.prerequisites,
            'learning_objectives': self.learning_objectives,
            'completion_threshold': self.completion_threshold,
        }


@dataclass
class LearningPath:
    """Complete learning path"""
    path_id: str
    created_at: datetime
    
    # Stages
    stages: List[CurriculumStage]
    
    # Progress
    current_stage: int = 0
    completed_stages: List[str] = field(default_factory=list)
    
    # Performance
    stage_performance: Dict[str, float] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            'path_id': self.path_id,
            'created_at': self.created_at.isoformat(),
            'total_stages': len(self.stages),
            'current_stage': self.current_stage,
            'completed_stages': self.completed_stages,
            'stage_performance': self.stage_performance,
            'stages': [s.to_dict() for s in self.stages],
        }


class CurriculumBuilder:
    """
    Builds progressive learning curricula.
    
    Features:
    - Automatic difficulty assessment
    - Progressive curriculum generation
    - Adaptive difficulty adjustment
    - Performance-based progression
    """
    
    def __init__(
        self,
        storage_path: str = "./curriculum",
        difficulty_scorer: Optional[Callable] = None,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.difficulty_scorer = difficulty_scorer or self._default_difficulty_scorer
        self.logger = logging.getLogger(__name__)
        
        # Active learning paths
        self.learning_paths: Dict[str, LearningPath] = {}
    
    def build_curriculum(
        self,
        examples: List[Dict],
        num_stages: int = 4,
        objectives: Optional[List[str]] = None,
    ) -> LearningPath:
        """
        Build curriculum from examples.
        
        Args:
            examples: Training examples
            num_stages: Number of curriculum stages
            objectives: Learning objectives
            
        Returns:
            path: Complete learning path
        """
        from uuid import uuid4
        
        self.logger.info(
            f"Building curriculum from {len(examples)} examples "
            f"with {num_stages} stages"
        )
        
        # Score difficulties
        scored_examples = [
            {
                **ex,
                'difficulty_score': self.difficulty_scorer(ex),
            }
            for ex in examples
        ]
        
        # Sort by difficulty
        scored_examples.sort(key=lambda x: x['difficulty_score'])
        
        # Split into stages
        stage_size = len(scored_examples) // num_stages
        stages = []
        
        for i in range(num_stages):
            start_idx = i * stage_size
            end_idx = (i + 1) * stage_size if i < num_stages - 1 else len(scored_examples)
            
            stage_examples = scored_examples[start_idx:end_idx]
            
            # Determine difficulty level
            avg_difficulty = sum(ex['difficulty_score'] for ex in stage_examples) / len(stage_examples)
            if avg_difficulty < 0.3:
                difficulty = DifficultyLevel.EASY
            elif avg_difficulty < 0.6:
                difficulty = DifficultyLevel.MEDIUM
            elif avg_difficulty < 0.85:
                difficulty = DifficultyLevel.HARD
            else:
                difficulty = DifficultyLevel.EXPERT
            
            # Prerequisites (previous stages)
            prerequisites = [f"stage_{j}" for j in range(i)]
            
            # Stage objectives
            stage_objectives = objectives[i:i+1] if objectives and i < len(objectives) else [
                f"Master {difficulty.value} level examples"
            ]
            
            stage = CurriculumStage(
                stage_id=f"stage_{i}",
                difficulty=difficulty,
                examples=stage_examples,
                prerequisites=prerequisites,
                learning_objectives=stage_objectives,
            )
            
            stages.append(stage)
        
        # Create learning path
        path = LearningPath(
            path_id=str(uuid4()),
            created_at=datetime.now(),
            stages=stages,
        )
        
        # Save
        self._save_path(path)
        self.learning_paths[path.path_id] = path
        
        self.logger.info(
            f"Curriculum built: {len(stages)} stages "
            f"({DifficultyLevel.EASY.value} → {DifficultyLevel.EXPERT.value})"
        )
        
        return path
    
    def get_next_examples(
        self,
        path_id: str,
        batch_size: int = 10,
    ) -> Optional[List[Dict]]:
        """
        Get next batch of examples from curriculum.
        
        Args:
            path_id: Learning path ID
            batch_size: Number of examples to return
            
        Returns:
            examples: Next examples to learn from (None if completed)
        """
        path = self.learning_paths.get(path_id)
        if not path:
            return None
        
        # Check if completed
        if path.current_stage >= len(path.stages):
            self.logger.info("Curriculum completed!")
            return None
        
        # Get current stage
        stage = path.stages[path.current_stage]
        
        # Return batch
        return stage.examples[:batch_size]
    
    def update_progress(
        self,
        path_id: str,
        performance: float,
    ) -> bool:
        """
        Update learning progress.
        
        Args:
            path_id: Learning path ID
            performance: Performance score (0.0 to 1.0)
            
        Returns:
            advanced: Whether advanced to next stage
        """
        path = self.learning_paths.get(path_id)
        if not path:
            return False
        
        current_stage = path.stages[path.current_stage]
        
        # Record performance
        path.stage_performance[current_stage.stage_id] = performance
        
        # Check if ready to advance
        if performance >= current_stage.completion_threshold:
            # Advance to next stage
            path.completed_stages.append(current_stage.stage_id)
            path.current_stage += 1
            
            self.logger.info(
                f"Advanced to stage {path.current_stage}/{len(path.stages)} "
                f"(performance: {performance:.2f})"
            )
            
            # Save progress
            self._save_path(path)
            
            return True
        else:
            self.logger.info(
                f"Continuing stage {path.current_stage} "
                f"(performance: {performance:.2f} < {current_stage.completion_threshold})"
            )
            return False
    
    def _default_difficulty_scorer(self, example: Dict) -> float:
        """
        Default difficulty scoring (heuristic).
        
        Factors:
        - Input length (longer = harder)
        - Output length (longer = more complex)
        - Vocabulary complexity
        - Question type
        """
        score = 0.0
        
        input_text = example.get('input', '')
        output_text = example.get('output', '')
        
        # Input length factor
        input_words = len(input_text.split())
        if input_words < 10:
            score += 0.1
        elif input_words < 30:
            score += 0.3
        elif input_words < 100:
            score += 0.5
        else:
            score += 0.7
        
        # Output length factor
        output_words = len(output_text.split()) if output_text else 0
        if output_words < 20:
            score += 0.1
        elif output_words < 50:
            score += 0.2
        elif output_words < 100:
            score += 0.3
        else:
            score += 0.4
        
        # Question complexity
        if '?' in input_text:
            # Simple questions
            if any(word in input_text.lower() for word in ['what', 'when', 'where', 'who']):
                score += 0.05
            # Complex questions
            elif any(word in input_text.lower() for word in ['why', 'how', 'explain']):
                score += 0.15
        
        # Multi-part questions
        if input_text.count('?') > 1:
            score += 0.2
        
        # Technical vocabulary (simplified)
        technical_words = ['algorithm', 'function', 'implementation', 'architecture', 'optimization']
        if any(word in input_text.lower() for word in technical_words):
            score += 0.1
        
        # Normalize to 0-1
        return min(1.0, score)
    
    def _save_path(self, path: LearningPath):
        """Save learning path"""
        path_file = self.storage_path / f"path_{path.path_id}.json"
        
        with open(path_file, 'w') as f:
            json.dump(path.to_dict(), f, indent=2)
    
    def load_path(self, path_id: str) -> Optional[LearningPath]:
        """Load learning path from disk"""
        path_file = self.storage_path / f"path_{path_id}.json"
        if not path_file.exists():
            return None
        
        with open(path_file, 'r') as f:
            data = json.load(f)
        
        # Reconstruct path (simplified - would need full reconstruction)
        # For now, just check if exists
        return self.learning_paths.get(path_id)
    
    def get_statistics(self, path_id: str) -> Optional[Dict[str, Any]]:
        """Get curriculum statistics"""
        path = self.learning_paths.get(path_id)
        if not path:
            return None
        
        completed = len(path.completed_stages)
        total = len(path.stages)
        progress = completed / total if total > 0 else 0.0
        
        avg_performance = (
            sum(path.stage_performance.values()) / len(path.stage_performance)
            if path.stage_performance else 0.0
        )
        
        return {
            'path_id': path_id,
            'progress': progress,
            'completed_stages': completed,
            'total_stages': total,
            'current_difficulty': path.stages[path.current_stage].difficulty.value if path.current_stage < total else 'completed',
            'avg_performance': avg_performance,
            'stage_performance': path.stage_performance,
        }
