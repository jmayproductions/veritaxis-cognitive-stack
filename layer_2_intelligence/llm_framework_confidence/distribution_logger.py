"""
Confidence Distribution Logging
==============================

Track and log confidence score distributions for analysis and monitoring.

HARDENING (Phase 4):
- Confidence distribution logging (CONF-009)
- Histogram tracking of confidence scores
- Statistical analysis of distributions
"""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from enum import Enum
import logging
import math

logger = logging.getLogger(__name__)


class ConfidenceBin(Enum):
    """Bins for confidence distribution."""
    VERY_LOW = (0.0, 0.2)
    LOW = (0.2, 0.4)
    MEDIUM = (0.4, 0.6)
    HIGH = (0.6, 0.8)
    VERY_HIGH = (0.8, 1.0)


@dataclass
class ConfidenceEntry:
    """Single confidence score entry."""
    score: float
    timestamp: datetime = field(default_factory=datetime.now)
    context: Optional[Dict[str, any]] = None
    decision_id: Optional[str] = None
    
    def get_bin(self) -> ConfidenceBin:
        """Get confidence bin for this score."""
        for bin_enum in ConfidenceBin:
            min_val, max_val = bin_enum.value
            if min_val <= self.score <= max_val:
                return bin_enum
        return ConfidenceBin.VERY_HIGH


@dataclass
class DistributionSnapshot:
    """Snapshot of confidence distribution."""
    timestamp: datetime
    total_entries: int
    histogram: Dict[str, int]  # bin name -> count
    statistics: Dict[str, float]  # mean, std_dev, min, max, median
    percentiles: Dict[str, float]  # p50, p75, p90, p95, p99


class DistributionLogger:
    """Logs and analyzes confidence distributions."""
    
    def __init__(self, max_entries: int = 10000):
        """Initialize distribution logger.
        
        Args:
            max_entries: Maximum entries to keep (FIFO when exceeded)
        """
        self.max_entries = max_entries
        self._entries: List[ConfidenceEntry] = []
        self._histogram: Dict[str, int] = {bin_enum.name: 0 for bin_enum in ConfidenceBin}
    
    def log_confidence(
        self,
        score: float,
        decision_id: Optional[str] = None,
        context: Optional[Dict[str, any]] = None
    ):
        """Log a confidence score.
        
        Args:
            score: Confidence score (0.0-1.0)
            decision_id: Optional decision identifier
            context: Optional context information
        """
        # Validate score
        if not (0.0 <= score <= 1.0):
            logger.warning(f"Invalid confidence score: {score}, clamping")
            score = max(0.0, min(1.0, score))
        
        entry = ConfidenceEntry(
            score=score,
            decision_id=decision_id,
            context=context
        )
        
        # Add to entries
        self._entries.append(entry)
        
        # Update histogram
        bin_enum = entry.get_bin()
        self._histogram[bin_enum.name] += 1
        
        # Enforce max entries
        if len(self._entries) > self.max_entries:
            removed = self._entries.pop(0)
            self._histogram[removed.get_bin().name] -= 1
    
    def get_histogram(self) -> Dict[str, int]:
        """Get current histogram.
        
        Returns:
            Dictionary of bin -> count
        """
        return self._histogram.copy()
    
    def get_statistics(self) -> Dict[str, float]:
        """Get distribution statistics.
        
        Returns:
            Statistics: mean, std_dev, min, max, median
        """
        if len(self._entries) == 0:
            return {
                "mean": 0.0,
                "std_dev": 0.0,
                "min": 0.0,
                "max": 0.0,
                "median": 0.0
            }
        
        scores = [e.score for e in self._entries]
        
        # Mean
        mean = sum(scores) / len(scores)
        
        # Standard deviation
        variance = sum((s - mean) ** 2 for s in scores) / len(scores)
        std_dev = math.sqrt(variance)
        
        # Min/Max
        min_score = min(scores)
        max_score = max(scores)
        
        # Median
        sorted_scores = sorted(scores)
        n = len(sorted_scores)
        median = (
            sorted_scores[n // 2]
            if n % 2 == 1
            else (sorted_scores[n // 2 - 1] + sorted_scores[n // 2]) / 2
        )
        
        return {
            "mean": mean,
            "std_dev": std_dev,
            "min": min_score,
            "max": max_score,
            "median": median
        }
    
    def get_percentiles(self) -> Dict[str, float]:
        """Get percentile distribution.
        
        Returns:
            Dictionary of percentile -> value
        """
        if len(self._entries) == 0:
            return {
                "p50": 0.0,
                "p75": 0.0,
                "p90": 0.0,
                "p95": 0.0,
                "p99": 0.0
            }
        
        sorted_scores = sorted([e.score for e in self._entries])
        n = len(sorted_scores)
        
        def percentile(p: float) -> float:
            index = int((p / 100.0) * n)
            return sorted_scores[min(index, n - 1)]
        
        return {
            "p50": percentile(50),
            "p75": percentile(75),
            "p90": percentile(90),
            "p95": percentile(95),
            "p99": percentile(99)
        }
    
    def get_snapshot(self) -> DistributionSnapshot:
        """Get complete distribution snapshot.
        
        Returns:
            DistributionSnapshot with all metrics
        """
        return DistributionSnapshot(
            timestamp=datetime.now(),
            total_entries=len(self._entries),
            histogram=self.get_histogram(),
            statistics=self.get_statistics(),
            percentiles=self.get_percentiles()
        )
    
    def get_recent_entries(self, limit: int = 100) -> List[ConfidenceEntry]:
        """Get recent entries.
        
        Args:
            limit: Maximum entries to return
        
        Returns:
            List of recent entries
        """
        return self._entries[-limit:]
    
    def get_entries_by_time_range(
        self,
        start_time: datetime,
        end_time: datetime
    ) -> List[ConfidenceEntry]:
        """Get entries within time range.
        
        Args:
            start_time: Start of range
            end_time: End of range
        
        Returns:
            List of entries in range
        """
        return [
            e for e in self._entries
            if start_time <= e.timestamp <= end_time
        ]
    
    def get_entries_by_bin(self, bin_enum: ConfidenceBin) -> List[ConfidenceEntry]:
        """Get entries in specific bin.
        
        Args:
            bin_enum: Confidence bin
        
        Returns:
            List of entries in that bin
        """
        return [e for e in self._entries if e.get_bin() == bin_enum]
    
    def get_bin_percentage(self, bin_enum: ConfidenceBin) -> float:
        """Get percentage of entries in bin.
        
        Args:
            bin_enum: Confidence bin
        
        Returns:
            Percentage (0-100)
        """
        if len(self._entries) == 0:
            return 0.0
        
        count = self._histogram[bin_enum.name]
        return (count / len(self._entries)) * 100.0
    
    def clear(self):
        """Clear all logged entries."""
        self._entries.clear()
        self._histogram = {bin_enum.name: 0 for bin_enum in ConfidenceBin}
        logger.info("Cleared all distribution entries")
    
    def print_report(self):
        """Print formatted distribution report."""
        stats = self.get_statistics()
        percentiles = self.get_percentiles()
        
        print("\n" + "=" * 70)
        print("CONFIDENCE DISTRIBUTION REPORT")
        print("=" * 70)
        print(f"Total Entries: {len(self._entries)}")
        print()
        print("HISTOGRAM:")
        for bin_enum in ConfidenceBin:
            count = self._histogram[bin_enum.name]
            pct = self.get_bin_percentage(bin_enum)
            bar = "█" * int(pct / 2)
            print(f"  {bin_enum.name:12} {count:6} ({pct:5.1f}%) {bar}")
        print()
        print("STATISTICS:")
        print(f"  Mean:      {stats['mean']:.4f}")
        print(f"  Median:    {stats['median']:.4f}")
        print(f"  Std Dev:   {stats['std_dev']:.4f}")
        print(f"  Min:       {stats['min']:.4f}")
        print(f"  Max:       {stats['max']:.4f}")
        print()
        print("PERCENTILES:")
        print(f"  P50:       {percentiles['p50']:.4f}")
        print(f"  P75:       {percentiles['p75']:.4f}")
        print(f"  P90:       {percentiles['p90']:.4f}")
        print(f"  P95:       {percentiles['p95']:.4f}")
        print(f"  P99:       {percentiles['p99']:.4f}")
        print("=" * 70)


# Global distribution logger
_global_logger: Optional[DistributionLogger] = None


def get_distribution_logger() -> DistributionLogger:
    """Get or create global distribution logger."""
    global _global_logger
    if _global_logger is None:
        _global_logger = DistributionLogger()
    return _global_logger


def log_confidence_global(
    score: float,
    decision_id: Optional[str] = None,
    context: Optional[Dict[str, any]] = None
):
    """Log confidence using global logger."""
    logger = get_distribution_logger()
    logger.log_confidence(score, decision_id, context)
