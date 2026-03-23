"""
Self-Supervised Learner

Learns from unlabeled interaction data to improve performance.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import json
import logging
from collections import defaultdict


@dataclass
class InteractionExample:
    """Single interaction example"""
    interaction_id: str
    timestamp: datetime
    
    # Content
    input_text: str
    output_text: str
    
    # Context
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    
    # Signals
    success_indicators: List[str] = field(default_factory=list)
    failure_indicators: List[str] = field(default_factory=list)
    
    # Metadata
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            'interaction_id': self.interaction_id,
            'timestamp': self.timestamp.isoformat(),
            'input_text': self.input_text,
            'output_text': self.output_text,
            'user_id': self.user_id,
            'session_id': self.session_id,
            'success_indicators': self.success_indicators,
            'failure_indicators': self.failure_indicators,
            'metadata': self.metadata,
        }


@dataclass
class LearningSignal:
    """Extracted learning signal from interaction"""
    signal_type: str  # success, failure, preference
    strength: float  # 0.0 to 1.0
    
    # Pattern
    pattern: str  # What pattern was observed
    context: str  # Context in which it occurred
    
    # Examples
    positive_examples: List[str] = field(default_factory=list)
    negative_examples: List[str] = field(default_factory=list)
    
    # Actionable insight
    improvement_suggestion: str = ""


class ContrastiveLearner:
    """
    Learns from contrasting examples (good vs bad).
    
    Identifies what makes some outputs better than others.
    """
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def learn_from_contrasts(
        self,
        positive_examples: List[InteractionExample],
        negative_examples: List[InteractionExample],
    ) -> List[LearningSignal]:
        """
        Learn from contrasting examples.
        
        Args:
            positive_examples: Successful interactions
            negative_examples: Failed interactions
            
        Returns:
            signals: Extracted learning signals
        """
        signals = []
        
        # Find distinguishing patterns
        positive_patterns = self._extract_patterns(positive_examples)
        negative_patterns = self._extract_patterns(negative_examples)
        
        # Identify unique positive patterns
        for pattern, frequency in positive_patterns.items():
            if pattern not in negative_patterns or frequency > negative_patterns[pattern] * 1.5:
                signals.append(LearningSignal(
                    signal_type="success",
                    strength=min(1.0, frequency / len(positive_examples)),
                    pattern=pattern,
                    context="Appears in successful interactions",
                    positive_examples=[ex.output_text[:100] for ex in positive_examples[:3]],
                    improvement_suggestion=f"Increase use of pattern: {pattern}",
                ))
        
        # Identify negative patterns to avoid
        for pattern, frequency in negative_patterns.items():
            if pattern not in positive_patterns or frequency > positive_patterns[pattern] * 1.5:
                signals.append(LearningSignal(
                    signal_type="failure",
                    strength=min(1.0, frequency / len(negative_examples)),
                    pattern=pattern,
                    context="Appears in failed interactions",
                    negative_examples=[ex.output_text[:100] for ex in negative_examples[:3]],
                    improvement_suggestion=f"Avoid pattern: {pattern}",
                ))
        
        return signals
    
    def _extract_patterns(self, examples: List[InteractionExample]) -> Dict[str, int]:
        """Extract common patterns from examples"""
        patterns = defaultdict(int)
        
        for example in examples:
            # Extract patterns (simplified: word n-grams)
            words = example.output_text.lower().split()
            
            # Unigrams
            for word in words:
                if len(word) > 3:  # Skip short words
                    patterns[f"word:{word}"] += 1
            
            # Bigrams
            for i in range(len(words) - 1):
                bigram = f"{words[i]}_{words[i+1]}"
                patterns[f"bigram:{bigram}"] += 1
            
            # Structural patterns
            if len(words) < 20:
                patterns["structure:concise"] += 1
            elif len(words) > 100:
                patterns["structure:detailed"] += 1
            
            # Sentiment/tone patterns (simplified)
            if any(word in example.output_text.lower() for word in ['error', 'wrong', 'incorrect']):
                patterns["tone:negative"] += 1
            if any(word in example.output_text.lower() for word in ['good', 'correct', 'excellent']):
                patterns["tone:positive"] += 1
        
        return patterns


class SelfSupervisedLearner:
    """
    Self-supervised learning from unlabeled interaction data.
    
    Features:
    - Learning from interaction patterns
    - Success/failure signal extraction
    - Contrastive learning
    - Pattern discovery
    """
    
    def __init__(
        self,
        storage_path: str = "./self_supervised",
        min_examples: int = 10,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.min_examples = min_examples
        self.logger = logging.getLogger(__name__)
        
        # Contrastive learner
        self.contrastive_learner = ContrastiveLearner()
        
        # Collected examples
        self.examples: List[InteractionExample] = []
    
    def add_interaction(
        self,
        interaction_id: str,
        input_text: str,
        output_text: str,
        success_indicators: Optional[List[str]] = None,
        failure_indicators: Optional[List[str]] = None,
        metadata: Optional[Dict] = None,
    ):
        """Add interaction for learning"""
        example = InteractionExample(
            interaction_id=interaction_id,
            timestamp=datetime.now(),
            input_text=input_text,
            output_text=output_text,
            success_indicators=success_indicators or [],
            failure_indicators=failure_indicators or [],
            metadata=metadata or {},
        )
        
        self.examples.append(example)
        
        # Save to disk
        self._save_example(example)
    
    def learn_from_interactions(
        self,
        interactions: Optional[List[InteractionExample]] = None,
    ) -> List[LearningSignal]:
        """
        Learn from interaction history.
        
        Args:
            interactions: Specific interactions to learn from (optional)
            
        Returns:
            signals: Extracted learning signals
        """
        interactions = interactions or self.examples
        
        if len(interactions) < self.min_examples:
            self.logger.warning(
                f"Insufficient examples ({len(interactions)} < {self.min_examples})"
            )
            return []
        
        self.logger.info(f"Learning from {len(interactions)} interactions")
        
        # Separate positive and negative examples
        positive, negative = self._separate_examples(interactions)
        
        self.logger.info(
            f"Found {len(positive)} positive and {len(negative)} negative examples"
        )
        
        # Learn from contrasts
        signals = []
        if positive and negative:
            signals.extend(
                self.contrastive_learner.learn_from_contrasts(positive, negative)
            )
        
        # Extract general patterns
        signals.extend(self._extract_general_patterns(interactions))
        
        # Save signals
        self._save_signals(signals)
        
        self.logger.info(f"Extracted {len(signals)} learning signals")
        
        return signals
    
    def _separate_examples(
        self,
        examples: List[InteractionExample]
    ) -> Tuple[List[InteractionExample], List[InteractionExample]]:
        """Separate positive and negative examples"""
        positive = []
        negative = []
        
        for example in examples:
            # Determine if positive or negative based on indicators
            success_score = len(example.success_indicators)
            failure_score = len(example.failure_indicators)
            
            if success_score > failure_score:
                positive.append(example)
            elif failure_score > success_score:
                negative.append(example)
            # Skip neutral examples
        
        return positive, negative
    
    def _extract_general_patterns(
        self,
        examples: List[InteractionExample]
    ) -> List[LearningSignal]:
        """Extract general patterns from all examples"""
        signals = []
        
        # Common input patterns
        input_patterns = defaultdict(int)
        for example in examples:
            # Extract question type
            if '?' in example.input_text:
                input_patterns['question'] += 1
            if any(word in example.input_text.lower() for word in ['how', 'what', 'why', 'when', 'where']):
                input_patterns['wh_question'] += 1
            if 'explain' in example.input_text.lower():
                input_patterns['explanation_request'] += 1
        
        # Add signals for common patterns
        for pattern, count in input_patterns.items():
            if count > len(examples) * 0.3:  # >30% frequency
                signals.append(LearningSignal(
                    signal_type="pattern",
                    strength=count / len(examples),
                    pattern=f"input:{pattern}",
                    context=f"Common input pattern ({count}/{len(examples)} examples)",
                    improvement_suggestion=f"Optimize for {pattern} type inputs",
                ))
        
        # Output length patterns
        avg_output_length = sum(len(ex.output_text.split()) for ex in examples) / len(examples)
        signals.append(LearningSignal(
            signal_type="pattern",
            strength=0.7,
            pattern=f"output_length:{int(avg_output_length)}",
            context=f"Average output length: {int(avg_output_length)} words",
            improvement_suggestion=f"Maintain outputs around {int(avg_output_length)} words for consistency",
        ))
        
        return signals
    
    def _save_example(self, example: InteractionExample):
        """Save example to disk"""
        # Daily file
        date_str = example.timestamp.strftime("%Y-%m-%d")
        examples_file = self.storage_path / f"interactions_{date_str}.jsonl"
        
        with open(examples_file, 'a') as f:
            f.write(json.dumps(example.to_dict()) + '\n')
    
    def _save_signals(self, signals: List[LearningSignal]):
        """Save learning signals"""
        signals_file = self.storage_path / "learning_signals.json"
        
        data = {
            'generated_at': datetime.now().isoformat(),
            'num_signals': len(signals),
            'signals': [
                {
                    'type': s.signal_type,
                    'strength': s.strength,
                    'pattern': s.pattern,
                    'context': s.context,
                    'improvement': s.improvement_suggestion,
                }
                for s in signals
            ],
        }
        
        with open(signals_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_top_signals(self, n: int = 10) -> List[LearningSignal]:
        """Get top N strongest learning signals"""
        signals_file = self.storage_path / "learning_signals.json"
        if not signals_file.exists():
            return []
        
        with open(signals_file, 'r') as f:
            data = json.load(f)
        
        signals = []
        for s in data.get('signals', []):
            signals.append(LearningSignal(
                signal_type=s['type'],
                strength=s['strength'],
                pattern=s['pattern'],
                context=s['context'],
                improvement_suggestion=s['improvement'],
            ))
        
        # Sort by strength
        signals.sort(key=lambda s: s.strength, reverse=True)
        
        return signals[:n]
