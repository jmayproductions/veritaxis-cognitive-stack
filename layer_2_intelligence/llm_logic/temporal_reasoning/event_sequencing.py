"""
Event Sequencing
================

Detect and match patterns in event sequences.
"""

from typing import Dict, List, Optional, Any, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import re


class SequenceType(Enum):
    """Types of event sequences"""
    STRICT = "strict"  # Exact order, no gaps
    ORDERED = "ordered"  # Correct order, gaps allowed
    CONCURRENT = "concurrent"  # Overlapping events
    CAUSAL = "causal"  # Causal dependencies
    CYCLIC = "cyclic"  # Repeating pattern
    CONDITIONAL = "conditional"  # If-then patterns


@dataclass
class EventSequence:
    """Sequence of events"""
    sequence_id: str
    events: List[str]  # Event IDs in order
    
    # Sequence properties
    sequence_type: SequenceType = SequenceType.ORDERED
    
    # Timing constraints
    min_duration: Optional[timedelta] = None
    max_duration: Optional[timedelta] = None
    
    # Event constraints
    required_events: Set[str] = field(default_factory=set)
    forbidden_events: Set[str] = field(default_factory=set)
    
    # Metadata
    confidence: float = 1.0
    frequency: int = 1  # How many times observed
    source: str = "detected"
    
    def __len__(self) -> int:
        return len(self.events)
    
    def __getitem__(self, index: int) -> str:
        return self.events[index]


@dataclass
class SequencePattern:
    """Pattern template for matching sequences"""
    pattern_id: str
    name: str
    
    # Pattern elements (can include wildcards)
    elements: List[str]  # e.g., ["login", "*", "purchase"]
    
    # Constraints
    min_length: int = 1
    max_length: Optional[int] = None
    
    sequence_type: SequenceType = SequenceType.ORDERED
    
    # Timing constraints
    max_gap: Optional[timedelta] = None  # Max time between events
    
    # Conditions
    preconditions: List[Callable] = field(default_factory=list)
    postconditions: List[Callable] = field(default_factory=list)
    
    # Statistics
    match_count: int = 0
    last_match: Optional[datetime] = None
    
    def matches_length(self, sequence: EventSequence) -> bool:
        """Check if sequence length matches constraints"""
        length = len(sequence)
        
        if length < self.min_length:
            return False
        
        if self.max_length is not None and length > self.max_length:
            return False
        
        return True


class SequenceMatcher:
    """
    Match event sequences against patterns
    
    Supports wildcards and flexible matching
    """
    
    def __init__(self):
        self.patterns: Dict[str, SequencePattern] = {}
        
        # Statistics
        self.total_matches = 0
        self.matches_by_pattern: Dict[str, int] = {}
    
    def add_pattern(self, pattern: SequencePattern):
        """Add sequence pattern"""
        self.patterns[pattern.pattern_id] = pattern
        self.matches_by_pattern[pattern.pattern_id] = 0
    
    def match_sequence(
        self,
        sequence: EventSequence,
        pattern_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Match sequence against patterns
        
        Returns list of matches with details
        """
        matches = []
        
        # Match against specific pattern or all patterns
        patterns = (
            [self.patterns[pattern_id]] if pattern_id
            else self.patterns.values()
        )
        
        for pattern in patterns:
            if self._matches_pattern(sequence, pattern):
                match_info = {
                    'pattern_id': pattern.pattern_id,
                    'pattern_name': pattern.name,
                    'sequence_id': sequence.sequence_id,
                    'confidence': self._calculate_match_confidence(
                        sequence, pattern
                    ),
                    'matched_elements': self._get_matched_elements(
                        sequence, pattern
                    )
                }
                matches.append(match_info)
                
                # Update statistics
                self.total_matches += 1
                self.matches_by_pattern[pattern.pattern_id] += 1
                pattern.match_count += 1
        
        return matches
    
    def _matches_pattern(
        self,
        sequence: EventSequence,
        pattern: SequencePattern
    ) -> bool:
        """Check if sequence matches pattern"""
        # Check length
        if not pattern.matches_length(sequence):
            return False
        
        # Check sequence type compatibility
        if sequence.sequence_type != pattern.sequence_type:
            return False
        
        # Match elements
        return self._match_elements(sequence.events, pattern.elements)
    
    def _match_elements(
        self,
        events: List[str],
        pattern_elements: List[str]
    ) -> bool:
        """Match events against pattern elements"""
        if len(pattern_elements) == 0:
            return len(events) == 0
        
        # Convert pattern to regex
        regex_pattern = self._pattern_to_regex(pattern_elements)
        
        # Join events into string
        event_string = " ".join(events)
        
        # Match
        return bool(re.match(regex_pattern, event_string))
    
    def _pattern_to_regex(self, elements: List[str]) -> str:
        """Convert pattern elements to regex"""
        regex_parts = []
        
        for element in elements:
            if element == "*":
                # Wildcard: match any single event
                regex_parts.append(r"\w+")
            elif element == "**":
                # Wildcard: match zero or more events
                regex_parts.append(r"(?:\w+\s*)*")
            else:
                # Literal event name
                regex_parts.append(re.escape(element))
        
        return r"^" + r"\s+".join(regex_parts) + r"$"
    
    def _calculate_match_confidence(
        self,
        sequence: EventSequence,
        pattern: SequencePattern
    ) -> float:
        """Calculate confidence of match"""
        # Base confidence from sequence
        confidence = sequence.confidence
        
        # Adjust for exact vs wildcard matches
        exact_matches = sum(
            1 for e, p in zip(sequence.events, pattern.elements)
            if e == p
        )
        
        if len(pattern.elements) > 0:
            exactness = exact_matches / len(pattern.elements)
            confidence *= exactness
        
        return min(confidence, 1.0)
    
    def _get_matched_elements(
        self,
        sequence: EventSequence,
        pattern: SequencePattern
    ) -> List[Dict[str, str]]:
        """Get details of matched elements"""
        matches = []
        
        for i, (event, element) in enumerate(
            zip(sequence.events, pattern.elements)
        ):
            matches.append({
                'position': i,
                'event': event,
                'pattern_element': element,
                'is_exact': event == element
            })
        
        return matches
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get matching statistics"""
        return {
            'total_patterns': len(self.patterns),
            'total_matches': self.total_matches,
            'matches_by_pattern': self.matches_by_pattern.copy()
        }


class PatternDetector:
    """
    Detect recurring patterns in event sequences
    
    Uses frequency-based mining
    """
    
    def __init__(self, min_support: int = 2):
        """
        Args:
            min_support: Minimum occurrences for pattern
        """
        self.min_support = min_support
        
        # Discovered patterns
        self.patterns: List[SequencePattern] = []
        
        # Frequency counts
        self.sequence_counts: Dict[tuple, int] = {}
    
    def detect_patterns(
        self,
        sequences: List[EventSequence],
        max_pattern_length: int = 5
    ) -> List[SequencePattern]:
        """
        Detect frequent patterns
        
        Returns discovered patterns
        """
        # Count all subsequences
        for sequence in sequences:
            self._count_subsequences(sequence, max_pattern_length)
        
        # Find frequent patterns
        frequent = [
            (seq, count) for seq, count in self.sequence_counts.items()
            if count >= self.min_support
        ]
        
        # Sort by frequency
        frequent.sort(key=lambda x: x[1], reverse=True)
        
        # Convert to SequencePattern objects
        self.patterns = []
        
        for i, (event_tuple, count) in enumerate(frequent):
            pattern = SequencePattern(
                pattern_id=f"pattern_{i}",
                name=f"Pattern {i}: {' -> '.join(event_tuple)}",
                elements=list(event_tuple),
                min_length=len(event_tuple),
                max_length=len(event_tuple)
            )
            pattern.match_count = count
            
            self.patterns.append(pattern)
        
        return self.patterns
    
    def _count_subsequences(
        self,
        sequence: EventSequence,
        max_length: int
    ):
        """Count all subsequences"""
        events = sequence.events
        n = len(events)
        
        # Generate all contiguous subsequences
        for length in range(1, min(max_length + 1, n + 1)):
            for start in range(n - length + 1):
                subseq = tuple(events[start:start + length])
                self.sequence_counts[subseq] = (
                    self.sequence_counts.get(subseq, 0) + 1
                )
    
    def get_top_patterns(self, k: int = 10) -> List[SequencePattern]:
        """Get top k most frequent patterns"""
        return self.patterns[:k]


class EventSequencer:
    """
    Main event sequencing system
    
    Manages sequences, patterns, and matching
    """
    
    def __init__(self, min_support: int = 2):
        self.sequences: Dict[str, EventSequence] = {}
        self.matcher = SequenceMatcher()
        self.detector = PatternDetector(min_support)
        
        # Statistics
        self.stats = {
            'total_sequences': 0,
            'total_patterns': 0,
            'total_matches': 0
        }
    
    def add_sequence(self, sequence: EventSequence):
        """Add event sequence"""
        self.sequences[sequence.sequence_id] = sequence
        self.stats['total_sequences'] = len(self.sequences)
    
    def create_sequence(
        self,
        sequence_id: str,
        events: List[str],
        sequence_type: SequenceType = SequenceType.ORDERED,
        **kwargs
    ) -> EventSequence:
        """Create and add event sequence"""
        sequence = EventSequence(
            sequence_id=sequence_id,
            events=events,
            sequence_type=sequence_type,
            **kwargs
        )
        
        self.add_sequence(sequence)
        
        return sequence
    
    def add_pattern(self, pattern: SequencePattern):
        """Add sequence pattern"""
        self.matcher.add_pattern(pattern)
        self.stats['total_patterns'] = len(self.matcher.patterns)
    
    def detect_patterns(
        self,
        max_pattern_length: int = 5
    ) -> List[SequencePattern]:
        """Detect patterns from sequences"""
        sequences = list(self.sequences.values())
        patterns = self.detector.detect_patterns(sequences, max_pattern_length)
        
        # Add detected patterns to matcher
        for pattern in patterns:
            self.add_pattern(pattern)
        
        return patterns
    
    def match_sequences(
        self,
        sequence_ids: Optional[List[str]] = None
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Match sequences against patterns
        
        Returns matches for each sequence
        """
        # Default: match all sequences
        if sequence_ids is None:
            sequence_ids = list(self.sequences.keys())
        
        results = {}
        
        for seq_id in sequence_ids:
            if seq_id in self.sequences:
                sequence = self.sequences[seq_id]
                matches = self.matcher.match_sequence(sequence)
                results[seq_id] = matches
                
                self.stats['total_matches'] += len(matches)
        
        return results
    
    def find_similar_sequences(
        self,
        sequence_id: str,
        threshold: float = 0.8
    ) -> List[Dict[str, Any]]:
        """Find sequences similar to given sequence"""
        if sequence_id not in self.sequences:
            return []
        
        target = self.sequences[sequence_id]
        similar = []
        
        for seq_id, sequence in self.sequences.items():
            if seq_id == sequence_id:
                continue
            
            # Calculate similarity
            similarity = self._calculate_similarity(target, sequence)
            
            if similarity >= threshold:
                similar.append({
                    'sequence_id': seq_id,
                    'similarity': similarity,
                    'events': sequence.events
                })
        
        # Sort by similarity
        similar.sort(key=lambda x: x['similarity'], reverse=True)
        
        return similar
    
    def _calculate_similarity(
        self,
        seq1: EventSequence,
        seq2: EventSequence
    ) -> float:
        """Calculate sequence similarity (Jaccard)"""
        set1 = set(seq1.events)
        set2 = set(seq2.events)
        
        if len(set1) == 0 and len(set2) == 0:
            return 1.0
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0.0
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get sequencing statistics"""
        return {
            **self.stats,
            'matcher_stats': self.matcher.get_statistics()
        }
    
    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive report"""
        # Get top patterns
        top_patterns = self.detector.get_top_patterns(k=10)
        
        # Longest sequence
        longest = max(
            self.sequences.values(),
            key=lambda s: len(s),
            default=None
        )
        
        return {
            'total_sequences': self.stats['total_sequences'],
            'total_patterns': self.stats['total_patterns'],
            'total_matches': self.stats['total_matches'],
            'longest_sequence': {
                'sequence_id': longest.sequence_id,
                'length': len(longest),
                'events': longest.events
            } if longest else None,
            'top_patterns': [
                {
                    'pattern_id': p.pattern_id,
                    'name': p.name,
                    'elements': p.elements,
                    'match_count': p.match_count
                }
                for p in top_patterns
            ]
        }
