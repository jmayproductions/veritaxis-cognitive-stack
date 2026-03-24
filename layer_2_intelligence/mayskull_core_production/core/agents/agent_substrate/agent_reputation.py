"""
Agent Reputation System

Reputation scoring with achievements and peer ratings.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    ReputationScore,
    ReputationTier,
    PerformanceMetrics,
)


class AgentReputationSystem:
    """
    Reputation scoring and management system.
    
    Features:
    - Reputation score calculation (0-100)
    - Reputation tiers (NOVICE → MASTER)
    - Achievement tracking
    - Peer ratings
    - Specialization recognition
    - Historical performance
    - Tier progression
    - Leaderboards
    
    Reputation Components:
    - Performance: Task success, quality, speed
    - Consistency: Reliability over time
    - Specialization: Domain expertise
    - Collaboration: Peer ratings, teamwork
    - Achievements: Milestones reached
    
    Usage:
        reputation = AgentReputationSystem()
        
        # Calculate reputation
        score = await reputation.calculate_reputation(
            agent_id="agent_123",
        )
        
        # Record achievement
        await reputation.record_achievement(
            agent_id="agent_123",
            achievement_type="expert_specialist",
            description="Completed 1000 specialized tasks",
        )
        
        # Submit peer rating
        await reputation.submit_peer_rating(
            agent_id="agent_123",
            rater_id="agent_456",
            rating=4.5,
        )
    """
    
    def __init__(self):
        """Initialize reputation system."""
        # Reputation scores
        self._reputation_scores: Dict[str, ReputationScore] = {}
        
        # Achievements
        self._achievements: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
        # Peer ratings
        self._peer_ratings: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
        # Specialization tracking
        self._specializations: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        
        # Statistics
        self._stats = {
            "total_agents": 0,
            "novice": 0,
            "apprentice": 0,
            "competent": 0,
            "proficient": 0,
            "expert": 0,
            "master": 0,
        }
        
        # Achievement definitions
        self._achievement_bonuses = {
            "first_task": 5,
            "hundred_tasks": 10,
            "thousand_tasks": 20,
            "specialist": 15,
            "expert_specialist": 30,
            "collaborative": 10,
            "reliable": 15,
            "fast_responder": 10,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def calculate_reputation(
        self,
        agent_id: str,
        performance: Optional[PerformanceMetrics] = None,
    ) -> Dict[str, Any]:
        """
        Calculate reputation score for agent.
        
        Args:
            agent_id: Agent identifier
            performance: Optional performance metrics
            
        Returns:
            Reputation calculation result
        """
        # Base score from performance
        performance_score = 0.0
        if performance:
            # Success rate (0-40 points)
            if performance.total_tasks > 0:
                success_rate = performance.successful_tasks / performance.total_tasks
                performance_score += success_rate * 40
            
            # Error rate penalty (0-10 points)
            error_penalty = performance.error_rate * 10
            performance_score -= error_penalty
            
            # Response time (0-10 points, faster = better)
            if performance.avg_response_time_ms > 0:
                # Optimal response time: 200ms
                # Max points at <200ms, penalty above 1000ms
                if performance.avg_response_time_ms <= 200:
                    performance_score += 10
                elif performance.avg_response_time_ms <= 1000:
                    performance_score += 10 * (1 - (performance.avg_response_time_ms - 200) / 800)
        else:
            performance_score = 25  # Neutral score
        
        # Achievement bonuses
        achievements = self._achievements.get(agent_id, [])
        achievement_score = sum(
            self._achievement_bonuses.get(a["type"], 0)
            for a in achievements
        )
        achievement_score = min(30, achievement_score)  # Cap at 30
        
        # Peer ratings (0-20 points)
        peer_ratings = self._peer_ratings.get(agent_id, [])
        peer_score = 0.0
        if peer_ratings:
            avg_rating = sum(r["rating"] for r in peer_ratings) / len(peer_ratings)
            peer_score = (avg_rating / 5.0) * 20  # Normalize 0-5 to 0-20
        
        # Specialization bonus (0-10 points)
        specializations = self._specializations.get(agent_id, {})
        specialization_score = 0.0
        if specializations:
            # Most specialized domain
            max_tasks = max(specializations.values())
            if max_tasks >= 100:
                specialization_score = 10
            elif max_tasks >= 50:
                specialization_score = 5
            elif max_tasks >= 10:
                specialization_score = 2
        
        # Total score (0-100)
        total_score = (
            performance_score +
            achievement_score +
            peer_score +
            specialization_score
        )
        total_score = max(0, min(100, total_score))  # Clamp to [0, 100]
        
        # Determine tier
        tier = self._score_to_tier(total_score)
        
        # Create reputation score
        reputation_score = ReputationScore(
            agent_id=agent_id,
            score=total_score,
            tier=tier,
            achievements=len(achievements),
            peer_ratings=len(peer_ratings),
            specializations=list(specializations.keys()),
            last_updated=datetime.utcnow(),
        )
        
        async with self._lock:
            # Update reputation score
            old_tier = self._reputation_scores[agent_id].tier if agent_id in self._reputation_scores else None
            self._reputation_scores[agent_id] = reputation_score
            
            # Update statistics
            if old_tier != tier:
                if old_tier:
                    self._stats[old_tier.value.lower()] -= 1
                else:
                    self._stats["total_agents"] += 1
                self._stats[tier.value.lower()] += 1
        
        self._logger.info(
            f"Reputation calculated for {agent_id}: {total_score:.1f} ({tier.value})"
        )
        
        return {
            "success": True,
            "agent_id": agent_id,
            "score": total_score,
            "tier": tier.value,
            "components": {
                "performance": performance_score,
                "achievements": achievement_score,
                "peer_ratings": peer_score,
                "specialization": specialization_score,
            },
        }
    
    async def record_achievement(
        self,
        agent_id: str,
        achievement_type: str,
        description: str,
    ) -> Dict[str, Any]:
        """
        Record achievement for agent.
        
        Args:
            agent_id: Agent identifier
            achievement_type: Achievement type
            description: Achievement description
            
        Returns:
            Recording result
        """
        achievement = {
            "type": achievement_type,
            "description": description,
            "timestamp": datetime.utcnow().isoformat(),
            "bonus": self._achievement_bonuses.get(achievement_type, 0),
        }
        
        async with self._lock:
            self._achievements[agent_id].append(achievement)
        
        self._logger.info(
            f"Achievement recorded for {agent_id}: {achievement_type}"
        )
        
        return {
            "success": True,
            "agent_id": agent_id,
            "achievement": achievement,
        }
    
    async def submit_peer_rating(
        self,
        agent_id: str,
        rater_id: str,
        rating: float,
        comment: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Submit peer rating.
        
        Args:
            agent_id: Agent being rated
            rater_id: Agent submitting rating
            rating: Rating value (0.0-5.0)
            comment: Optional comment
            
        Returns:
            Submission result
        """
        # Validate rating
        if not 0.0 <= rating <= 5.0:
            return {
                "success": False,
                "reason": "Rating must be between 0.0 and 5.0",
            }
        
        peer_rating = {
            "rater_id": rater_id,
            "rating": rating,
            "comment": comment,
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        async with self._lock:
            self._peer_ratings[agent_id].append(peer_rating)
        
        self._logger.info(
            f"Peer rating submitted for {agent_id}: {rating:.1f} by {rater_id}"
        )
        
        return {
            "success": True,
            "agent_id": agent_id,
            "rating": rating,
        }
    
    async def track_specialization(
        self,
        agent_id: str,
        domain: str,
    ) -> Dict[str, Any]:
        """
        Track agent specialization in domain.
        
        Args:
            agent_id: Agent identifier
            domain: Domain name
            
        Returns:
            Tracking result
        """
        async with self._lock:
            self._specializations[agent_id][domain] += 1
            count = self._specializations[agent_id][domain]
        
        # Check for specialization achievements
        if count == 10:
            await self.record_achievement(
                agent_id=agent_id,
                achievement_type="specialist",
                description=f"Completed 10 tasks in {domain}",
            )
        elif count == 100:
            await self.record_achievement(
                agent_id=agent_id,
                achievement_type="expert_specialist",
                description=f"Completed 100 tasks in {domain}",
            )
        
        return {
            "success": True,
            "agent_id": agent_id,
            "domain": domain,
            "count": count,
        }
    
    async def get_reputation_score(
        self,
        agent_id: str,
    ) -> Optional[ReputationScore]:
        """
        Get reputation score for agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Reputation score or None
        """
        return self._reputation_scores.get(agent_id)
    
    async def get_leaderboard(
        self,
        tier: Optional[ReputationTier] = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Get reputation leaderboard.
        
        Args:
            tier: Optional tier filter
            limit: Maximum results
            
        Returns:
            Leaderboard entries
        """
        # Filter by tier if specified
        scores = list(self._reputation_scores.values())
        if tier:
            scores = [s for s in scores if s.tier == tier]
        
        # Sort by score
        scores.sort(key=lambda s: s.score, reverse=True)
        
        # Take top N
        top_scores = scores[:limit]
        
        # Format results
        leaderboard = []
        for rank, score in enumerate(top_scores, 1):
            leaderboard.append({
                "rank": rank,
                "agent_id": score.agent_id,
                "score": score.score,
                "tier": score.tier.value,
                "achievements": score.achievements,
                "specializations": score.specializations,
            })
        
        return leaderboard
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get reputation statistics."""
        async with self._lock:
            stats = dict(self._stats)
            
            # Add average scores per tier
            for tier in ReputationTier:
                tier_scores = [
                    s.score for s in self._reputation_scores.values()
                    if s.tier == tier
                ]
                if tier_scores:
                    stats[f"avg_{tier.value.lower()}_score"] = sum(tier_scores) / len(tier_scores)
            
            return stats
    
    def _score_to_tier(self, score: float) -> ReputationTier:
        """Convert numeric score to reputation tier."""
        if score >= 90:
            return ReputationTier.MASTER
        elif score >= 75:
            return ReputationTier.EXPERT
        elif score >= 60:
            return ReputationTier.PROFICIENT
        elif score >= 45:
            return ReputationTier.COMPETENT
        elif score >= 25:
            return ReputationTier.APPRENTICE
        else:
            return ReputationTier.NOVICE
