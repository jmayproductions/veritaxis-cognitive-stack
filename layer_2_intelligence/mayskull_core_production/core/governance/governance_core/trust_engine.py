"""
Trust Engine

Multi-dimensional trust scoring for AI systems.
Tracks confidence, reliability, consistency, and transparency.
"""

from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
from collections import deque
import asyncio

from .schemas import TrustScore, TrustLevel, RiskLevel


class TrustEngine:
    """
    Trust scoring and confidence modeling for AI systems.
    
    Features:
    - Multi-dimensional trust scoring
    - Historical performance tracking
    - Trust level computation
    - Trend analysis
    - Verification mechanisms
    """
    
    def __init__(
        self,
        confidence_threshold: float = 0.7,
        reliability_threshold: float = 0.8,
        history_window_hours: int = 24
    ):
        """
        Initialize trust engine.
        
        Args:
            confidence_threshold: Minimum confidence for trusted status
            reliability_threshold: Minimum reliability for trusted status
            history_window_hours: Hours of history to consider
        """
        self._confidence_threshold = confidence_threshold
        self._reliability_threshold = reliability_threshold
        self._history_window = timedelta(hours=history_window_hours)
        
        self._lock = asyncio.Lock()
        self._trust_scores: Dict[str, List[TrustScore]] = {}
        self._performance_history: Dict[str, deque] = {}
    
    async def compute_trust_score(
        self,
        entity_type: str,
        entity_id: str,
        confidence_score: float,
        reliability_score: float,
        consistency_score: float,
        transparency_score: float,
        positive_factors: Optional[List[str]] = None,
        negative_factors: Optional[List[str]] = None,
        risk_factors: Optional[List[str]] = None
    ) -> TrustScore:
        """
        Compute comprehensive trust score for an entity.
        
        Args:
            entity_type: Type of entity (model, user, system, etc.)
            entity_id: Unique entity ID
            confidence_score: Confidence score (0.0-1.0)
            reliability_score: Reliability score (0.0-1.0)
            consistency_score: Consistency score (0.0-1.0)
            transparency_score: Transparency score (0.0-1.0)
            positive_factors: Factors that increase trust
            negative_factors: Factors that decrease trust
            risk_factors: Identified risk factors
            
        Returns:
            TrustScore with overall trust assessment
        """
        async with self._lock:
            # Compute overall trust score (weighted average)
            overall_score = (
                confidence_score * 0.3 +
                reliability_score * 0.35 +
                consistency_score * 0.2 +
                transparency_score * 0.15
            )
            
            # Determine trust level
            trust_level = self._compute_trust_level(
                overall_score,
                confidence_score,
                reliability_score
            )
            
            # Get historical performance
            historical_performance = await self._get_historical_performance(
                entity_type,
                entity_id
            )
            
            # Compute trend
            trend = await self._compute_trend(entity_type, entity_id, overall_score)
            
            # Create trust score
            trust_score = TrustScore(
                score_id=f"trust-{entity_type}-{entity_id}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
                timestamp=datetime.utcnow(),
                entity_type=entity_type,
                entity_id=entity_id,
                trust_level=trust_level,
                confidence_score=confidence_score,
                reliability_score=reliability_score,
                consistency_score=consistency_score,
                transparency_score=transparency_score,
                overall_score=overall_score,
                positive_factors=positive_factors or [],
                negative_factors=negative_factors or [],
                risk_factors=risk_factors or [],
                historical_performance=historical_performance,
                trend=trend,
                verified=False,
                verification_method=None,
                verification_timestamp=None
            )
            
            # Store trust score
            if entity_id not in self._trust_scores:
                self._trust_scores[entity_id] = []
            self._trust_scores[entity_id].append(trust_score)
            
            # Update performance history
            if entity_id not in self._performance_history:
                self._performance_history[entity_id] = deque(maxlen=1000)
            self._performance_history[entity_id].append({
                "timestamp": datetime.utcnow(),
                "overall_score": overall_score,
                "trust_level": trust_level.value
            })
            
            return trust_score
    
    def _compute_trust_level(
        self,
        overall_score: float,
        confidence_score: float,
        reliability_score: float
    ) -> TrustLevel:
        """
        Compute trust level from scores.
        
        Args:
            overall_score: Overall trust score
            confidence_score: Confidence score
            reliability_score: Reliability score
            
        Returns:
            TrustLevel enum
        """
        # Verified requires both thresholds met
        if (confidence_score >= self._confidence_threshold and 
            reliability_score >= self._reliability_threshold and
            overall_score >= 0.8):
            return TrustLevel.VERIFIED
        
        # High trust
        if overall_score >= 0.75:
            return TrustLevel.HIGH
        
        # Medium trust
        if overall_score >= 0.5:
            return TrustLevel.MEDIUM
        
        # Low trust
        if overall_score >= 0.25:
            return TrustLevel.LOW
        
        # Untrusted
        if overall_score > 0:
            return TrustLevel.UNTRUSTED
        
        # Unknown
        return TrustLevel.UNKNOWN
    
    async def _get_historical_performance(
        self,
        entity_type: str,
        entity_id: str
    ) -> Dict[str, Any]:
        """
        Get historical performance metrics.
        
        Args:
            entity_type: Entity type
            entity_id: Entity ID
            
        Returns:
            Dictionary with historical performance data
        """
        if entity_id not in self._performance_history:
            return {
                "total_evaluations": 0,
                "average_score": 0.0,
                "min_score": 0.0,
                "max_score": 0.0
            }
        
        history = self._performance_history[entity_id]
        
        # Filter to history window
        cutoff = datetime.utcnow() - self._history_window
        recent_history = [
            entry for entry in history
            if entry["timestamp"] >= cutoff
        ]
        
        if not recent_history:
            return {
                "total_evaluations": 0,
                "average_score": 0.0,
                "min_score": 0.0,
                "max_score": 0.0
            }
        
        scores = [entry["overall_score"] for entry in recent_history]
        
        return {
            "total_evaluations": len(recent_history),
            "average_score": sum(scores) / len(scores),
            "min_score": min(scores),
            "max_score": max(scores)
        }
    
    async def _compute_trend(
        self,
        entity_type: str,
        entity_id: str,
        current_score: float
    ) -> str:
        """
        Compute trust score trend.
        
        Args:
            entity_type: Entity type
            entity_id: Entity ID
            current_score: Current trust score
            
        Returns:
            Trend string (improving, declining, stable, unknown)
        """
        if entity_id not in self._performance_history:
            return "unknown"
        
        history = self._performance_history[entity_id]
        
        # Filter to history window
        cutoff = datetime.utcnow() - self._history_window
        recent_history = [
            entry for entry in history
            if entry["timestamp"] >= cutoff
        ]
        
        if len(recent_history) < 2:
            return "unknown"
        
        # Compare recent average to historical average
        recent_scores = [entry["overall_score"] for entry in recent_history[-10:]]
        historical_scores = [entry["overall_score"] for entry in recent_history[:-10]]
        
        if not historical_scores:
            return "stable"
        
        recent_avg = sum(recent_scores) / len(recent_scores)
        historical_avg = sum(historical_scores) / len(historical_scores)
        
        diff = recent_avg - historical_avg
        
        if diff > 0.1:
            return "improving"
        elif diff < -0.1:
            return "declining"
        else:
            return "stable"
    
    async def verify_trust_score(
        self,
        score_id: str,
        verification_method: str,
        verified_by: str
    ) -> bool:
        """
        Verify a trust score.
        
        Args:
            score_id: Trust score ID
            verification_method: Method used for verification
            verified_by: Who verified the score
            
        Returns:
            True if verification successful
        """
        async with self._lock:
            # Find trust score
            for entity_scores in self._trust_scores.values():
                for score in entity_scores:
                    if score.score_id == score_id:
                        score.verified = True
                        score.verification_method = verification_method
                        score.verification_timestamp = datetime.utcnow()
                        return True
            
            return False
    
    async def get_trust_score(
        self,
        entity_type: str,
        entity_id: str
    ) -> Optional[TrustScore]:
        """
        Get latest trust score for an entity.
        
        Args:
            entity_type: Entity type
            entity_id: Entity ID
            
        Returns:
            Latest TrustScore or None
        """
        async with self._lock:
            if entity_id in self._trust_scores:
                scores = self._trust_scores[entity_id]
                if scores:
                    return scores[-1]
            return None
    
    async def get_trust_history(
        self,
        entity_type: str,
        entity_id: str,
        limit: int = 100
    ) -> List[TrustScore]:
        """
        Get trust score history for an entity.
        
        Args:
            entity_type: Entity type
            entity_id: Entity ID
            limit: Maximum number of scores to return
            
        Returns:
            List of TrustScore objects
        """
        async with self._lock:
            if entity_id in self._trust_scores:
                scores = self._trust_scores[entity_id]
                return scores[-limit:]
            return []
    
    async def assess_risk_level(
        self,
        trust_score: TrustScore
    ) -> RiskLevel:
        """
        Assess risk level based on trust score.
        
        Args:
            trust_score: TrustScore to assess
            
        Returns:
            RiskLevel enum
        """
        # High trust = low risk
        if trust_score.trust_level == TrustLevel.VERIFIED:
            return RiskLevel.MINIMAL
        elif trust_score.trust_level == TrustLevel.HIGH:
            return RiskLevel.LOW
        elif trust_score.trust_level == TrustLevel.MEDIUM:
            return RiskLevel.MEDIUM
        elif trust_score.trust_level == TrustLevel.LOW:
            return RiskLevel.HIGH
        elif trust_score.trust_level == TrustLevel.UNTRUSTED:
            return RiskLevel.CRITICAL
        else:
            return RiskLevel.PROHIBITED
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get trust engine statistics.
        
        Returns:
            Dictionary with statistics
        """
        total_entities = len(self._trust_scores)
        total_scores = sum(len(scores) for scores in self._trust_scores.values())
        
        # Count by trust level
        level_counts = {}
        for scores in self._trust_scores.values():
            if scores:
                latest = scores[-1]
                level = latest.trust_level.value
                level_counts[level] = level_counts.get(level, 0) + 1
        
        return {
            "total_entities_tracked": total_entities,
            "total_scores_computed": total_scores,
            "trust_level_distribution": level_counts,
            "confidence_threshold": self._confidence_threshold,
            "reliability_threshold": self._reliability_threshold,
            "history_window_hours": self._history_window.total_seconds() / 3600
        }
