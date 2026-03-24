# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_SELF_EVOLUTION - Learning Engine
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Callable, Dict, List, Optional
import uuid


class LearningMode(str, Enum):
    """Modes of learning."""
    SUPERVISED = "supervised"        # Learning from labeled examples
    REINFORCEMENT = "reinforcement"  # Learning from rewards/penalties
    SELF_SUPERVISED = "self_supervised"  # Learning from internal signals
    IMITATION = "imitation"          # Learning from observed behavior
    CORRECTIVE = "corrective"        # Learning from errors


class LearningSignalType(str, Enum):
    """Types of learning signals."""
    REWARD = "reward"
    PENALTY = "penalty"
    CORRECTION = "correction"
    FEEDBACK = "feedback"
    OBSERVATION = "observation"


@dataclass
class LearningSignal:
    """A signal for learning."""
    signal_id: str
    signal_type: LearningSignalType
    source: str
    value: float
    context: Dict[str, Any]
    weight: float = 1.0
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class LearningEpisode:
    """A learning episode."""
    episode_id: str
    mode: LearningMode
    signals: List[LearningSignal]
    state_before: Dict[str, Any]
    state_after: Dict[str, Any]
    lessons_learned: List[str]
    started_at: datetime
    ended_at: Optional[datetime] = None
    success: bool = False


@dataclass
class KnowledgeUpdate:
    """An update to system knowledge."""
    update_id: str
    knowledge_type: str
    content: Dict[str, Any]
    confidence: float
    source_episode: str
    timestamp: datetime = field(default_factory=datetime.now)


class LearningEngine:
    """
    Engine for bounded, controlled learning.
    
    Learning is constrained by:
    - Governance policies
    - Stability requirements
    - Alignment constraints
    - Resource budgets
    """
    
    def __init__(self):
        self._signals: Dict[str, LearningSignal] = {}
        self._episodes: Dict[str, LearningEpisode] = {}
        self._knowledge: Dict[str, KnowledgeUpdate] = {}
        self._active_episode: Optional[str] = None
        self._signal_processors: Dict[LearningSignalType, Callable] = {}
        self._learning_budget: float = 1.0
        self._total_lessons = 0
    
    def ingest_signal(
        self,
        signal_type: LearningSignalType,
        source: str,
        value: float,
        context: Optional[Dict[str, Any]] = None,
        weight: float = 1.0,
    ) -> LearningSignal:
        """Ingest a learning signal."""
        signal = LearningSignal(
            signal_id=str(uuid.uuid4()),
            signal_type=signal_type,
            source=source,
            value=value,
            context=context or {},
            weight=weight,
        )
        
        self._signals[signal.signal_id] = signal
        
        # Add to active episode if one exists
        if self._active_episode and self._active_episode in self._episodes:
            self._episodes[self._active_episode].signals.append(signal)
        
        # Process signal
        self._process_signal(signal)
        
        return signal
    
    def _process_signal(self, signal: LearningSignal) -> None:
        """Process a learning signal."""
        if signal.signal_type in self._signal_processors:
            processor = self._signal_processors[signal.signal_type]
            processor(signal)
    
    def start_episode(
        self,
        mode: LearningMode,
        initial_state: Dict[str, Any],
    ) -> LearningEpisode:
        """Start a learning episode."""
        episode = LearningEpisode(
            episode_id=str(uuid.uuid4()),
            mode=mode,
            signals=[],
            state_before=initial_state,
            state_after={},
            lessons_learned=[],
            started_at=datetime.now(),
        )
        
        self._episodes[episode.episode_id] = episode
        self._active_episode = episode.episode_id
        
        return episode
    
    def end_episode(
        self,
        final_state: Dict[str, Any],
        success: bool = False,
    ) -> Optional[LearningEpisode]:
        """End the current learning episode."""
        if not self._active_episode:
            return None
        
        episode = self._episodes[self._active_episode]
        episode.state_after = final_state
        episode.ended_at = datetime.now()
        episode.success = success
        
        # Extract lessons
        episode.lessons_learned = self._extract_lessons(episode)
        self._total_lessons += len(episode.lessons_learned)
        
        self._active_episode = None
        
        return episode
    
    def _extract_lessons(self, episode: LearningEpisode) -> List[str]:
        """Extract lessons from an episode."""
        lessons = []
        
        # Analyze signals
        rewards = [s for s in episode.signals if s.signal_type == LearningSignalType.REWARD]
        penalties = [s for s in episode.signals if s.signal_type == LearningSignalType.PENALTY]
        corrections = [s for s in episode.signals if s.signal_type == LearningSignalType.CORRECTION]
        
        if rewards:
            avg_reward = sum(s.value * s.weight for s in rewards) / len(rewards)
            if avg_reward > 0.7:
                lessons.append("high_reward_behavior_identified")
        
        if penalties:
            lessons.append(f"avoid_{len(penalties)}_penalty_patterns")
        
        if corrections:
            for correction in corrections:
                lessons.append(f"correction_from_{correction.source}")
        
        if episode.success:
            lessons.append("successful_episode_pattern")
        
        return lessons
    
    def update_knowledge(
        self,
        knowledge_type: str,
        content: Dict[str, Any],
        confidence: float,
        source_episode: Optional[str] = None,
    ) -> KnowledgeUpdate:
        """Update system knowledge."""
        update = KnowledgeUpdate(
            update_id=str(uuid.uuid4()),
            knowledge_type=knowledge_type,
            content=content,
            confidence=min(max(confidence, 0.0), 1.0),
            source_episode=source_episode or "direct",
        )
        
        self._knowledge[update.update_id] = update
        
        return update
    
    def get_knowledge(
        self,
        knowledge_type: Optional[str] = None,
        min_confidence: float = 0.0,
    ) -> List[KnowledgeUpdate]:
        """Get knowledge updates."""
        updates = list(self._knowledge.values())
        
        if knowledge_type:
            updates = [u for u in updates if u.knowledge_type == knowledge_type]
        
        updates = [u for u in updates if u.confidence >= min_confidence]
        
        return sorted(updates, key=lambda u: u.confidence, reverse=True)
    
    def register_signal_processor(
        self,
        signal_type: LearningSignalType,
        processor: Callable[[LearningSignal], None],
    ) -> None:
        """Register a processor for a signal type."""
        self._signal_processors[signal_type] = processor
    
    def set_learning_budget(self, budget: float) -> None:
        """Set learning resource budget (0.0 to 1.0)."""
        self._learning_budget = min(max(budget, 0.0), 1.0)
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """Get learning summary."""
        episode_success_rate = 0.0
        if self._episodes:
            successful = sum(1 for e in self._episodes.values() if e.success)
            episode_success_rate = successful / len(self._episodes)
        
        signal_by_type = {}
        for signal in self._signals.values():
            signal_by_type[signal.signal_type.value] = signal_by_type.get(signal.signal_type.value, 0) + 1
        
        return {
            "total_signals": len(self._signals),
            "total_episodes": len(self._episodes),
            "total_knowledge": len(self._knowledge),
            "total_lessons": self._total_lessons,
            "episode_success_rate": episode_success_rate,
            "learning_budget": self._learning_budget,
            "active_episode": self._active_episode is not None,
            "signals_by_type": signal_by_type,
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get learning statistics."""
        return self.get_learning_summary()
