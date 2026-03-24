"""
Agent Trust Modeling System

Trust scoring and verification engine.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import logging

from .schemas import (
    TrustScore,
    TrustLevel,
    PerformanceMetrics,
)


class AgentTrustSystem:
    """
    Trust modeling and scoring engine.
    
    Features:
    - Trust score calculation (0.0-1.0)
    - Trust levels (UNTRUSTED/LOW/MEDIUM/HIGH/VERIFIED/CRITICAL)
    - Reliability tracking
    - Security assessment
    - Compliance monitoring
    - Decay modeling
    - Trust verification
    - Reputation integration
    
    Trust Components:
    - Reliability: Task completion, uptime, consistency
    - Security: Identity verification, credential validity
    - Compliance: Policy adherence, audit records
    - Performance: Response time, quality metrics
    - History: Age, experience, track record
    
    Usage:
        trust = AgentTrustSystem()
        
        # Calculate trust
        score = await trust.calculate_trust(
            agent_id="agent_123",
        )
        
        # Record interaction
        await trust.record_interaction(
            agent_id="agent_123",
            success=True,
            duration_ms=250,
        )
        
        # Verify trust
        is_trusted = await trust.verify_trust(
            agent_id="agent_123",
            required_level=TrustLevel.HIGH,
        )
    """
    
    def __init__(self):
        """Initialize trust system."""
        # Trust scores
        self._trust_scores: Dict[str, TrustScore] = {}
        
        # Performance metrics
        self._performance_metrics: Dict[str, PerformanceMetrics] = {}
        
        # Interaction history
        self._interaction_history: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
        # Security incidents
        self._security_incidents: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
        # Statistics
        self._stats = {
            "total_agents": 0,
            "untrusted": 0,
            "low_trust": 0,
            "medium_trust": 0,
            "high_trust": 0,
            "verified": 0,
            "critical": 0,
        }
        
        # Trust decay parameters
        self._decay_rate = 0.01  # 1% per day
        self._decay_interval = timedelta(days=1)
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def calculate_trust(
        self,
        agent_id: str,
        performance: Optional[PerformanceMetrics] = None,
    ) -> Dict[str, Any]:
        """
        Calculate trust score for agent.
        
        Args:
            agent_id: Agent identifier
            performance: Optional performance metrics
            
        Returns:
            Trust calculation result
        """
        # Get or create metrics
        if agent_id not in self._performance_metrics:
            metrics = PerformanceMetrics(
                agent_id=agent_id,
                total_tasks=0,
                successful_tasks=0,
                failed_tasks=0,
                avg_response_time_ms=0.0,
                error_rate=0.0,
                uptime_percentage=100.0,
            )
        else:
            metrics = self._performance_metrics[agent_id]
        
        # Override with provided metrics
        if performance:
            metrics = performance
        
        # Calculate reliability (based on success rate)
        reliability = 0.0
        if metrics.total_tasks > 0:
            reliability = metrics.successful_tasks / metrics.total_tasks
        else:
            reliability = 0.5  # Neutral for new agents
        
        # Calculate security (based on incidents)
        incidents = len(self._security_incidents.get(agent_id, []))
        security = max(0.0, 1.0 - (incidents * 0.1))  # -10% per incident
        
        # Calculate compliance (based on history)
        history = self._interaction_history.get(agent_id, [])
        compliance = 1.0
        if history:
            # Check recent interactions (last 100)
            recent = history[-100:]
            policy_violations = sum(1 for h in recent if h.get("policy_violation"))
            compliance = max(0.0, 1.0 - (policy_violations / len(recent)))
        
        # Calculate performance (based on response time and error rate)
        performance_score = 1.0
        if metrics.avg_response_time_ms > 0:
            # Penalize slow responses (>1000ms)
            if metrics.avg_response_time_ms > 1000:
                performance_score -= (metrics.avg_response_time_ms - 1000) / 10000
        performance_score = max(0.0, performance_score - metrics.error_rate)
        
        # Calculate history factor (trust builds over time)
        history_factor = min(1.0, len(history) / 1000)  # Max at 1000 interactions
        
        # Weighted combination
        raw_score = (
            reliability * 0.35 +
            security * 0.25 +
            compliance * 0.20 +
            performance_score * 0.15 +
            history_factor * 0.05
        )
        
        # Apply decay (trust degrades without activity)
        trust_score = self._trust_scores.get(agent_id)
        if trust_score:
            time_since_update = datetime.utcnow() - trust_score.last_updated
            decay_periods = time_since_update / self._decay_interval
            decay_factor = (1 - self._decay_rate) ** decay_periods
            raw_score = raw_score * decay_factor
        
        # Clamp to [0.0, 1.0]
        final_score = max(0.0, min(1.0, raw_score))
        
        # Determine trust level
        trust_level = self._score_to_level(final_score)
        
        # Create trust score
        new_trust_score = TrustScore(
            agent_id=agent_id,
            score=final_score,
            level=trust_level,
            reliability=reliability,
            security=security,
            compliance=compliance,
            last_updated=datetime.utcnow(),
        )
        
        async with self._lock:
            # Update trust score
            old_level = self._trust_scores[agent_id].level if agent_id in self._trust_scores else None
            self._trust_scores[agent_id] = new_trust_score
            
            # Update performance metrics
            if performance:
                self._performance_metrics[agent_id] = performance
            
            # Update statistics
            if old_level != trust_level:
                if old_level:
                    self._stats[f"{old_level.value.lower()}_trust"] -= 1
                else:
                    self._stats["total_agents"] += 1
                self._stats[f"{trust_level.value.lower()}_trust"] += 1
        
        self._logger.info(
            f"Trust calculated for {agent_id}: {final_score:.3f} ({trust_level.value})"
        )
        
        return {
            "success": True,
            "agent_id": agent_id,
            "score": final_score,
            "level": trust_level.value,
            "components": {
                "reliability": reliability,
                "security": security,
                "compliance": compliance,
                "performance": performance_score,
                "history": history_factor,
            },
        }
    
    async def record_interaction(
        self,
        agent_id: str,
        success: bool,
        duration_ms: float,
        policy_violation: bool = False,
    ) -> Dict[str, Any]:
        """
        Record agent interaction.
        
        Args:
            agent_id: Agent identifier
            success: Whether interaction succeeded
            duration_ms: Duration in milliseconds
            policy_violation: Policy violation flag
            
        Returns:
            Recording result
        """
        interaction = {
            "timestamp": datetime.utcnow().isoformat(),
            "success": success,
            "duration_ms": duration_ms,
            "policy_violation": policy_violation,
        }
        
        async with self._lock:
            self._interaction_history[agent_id].append(interaction)
            
            # Update performance metrics
            if agent_id not in self._performance_metrics:
                self._performance_metrics[agent_id] = PerformanceMetrics(
                    agent_id=agent_id,
                    total_tasks=0,
                    successful_tasks=0,
                    failed_tasks=0,
                    avg_response_time_ms=0.0,
                    error_rate=0.0,
                    uptime_percentage=100.0,
                )
            
            metrics = self._performance_metrics[agent_id]
            metrics.total_tasks += 1
            if success:
                metrics.successful_tasks += 1
            else:
                metrics.failed_tasks += 1
            
            # Update average response time (running average)
            metrics.avg_response_time_ms = (
                (metrics.avg_response_time_ms * (metrics.total_tasks - 1) + duration_ms)
                / metrics.total_tasks
            )
            
            # Update error rate
            metrics.error_rate = metrics.failed_tasks / metrics.total_tasks
        
        return {
            "success": True,
            "agent_id": agent_id,
        }
    
    async def record_security_incident(
        self,
        agent_id: str,
        incident_type: str,
        severity: str,
        description: str,
    ) -> Dict[str, Any]:
        """
        Record security incident.
        
        Args:
            agent_id: Agent identifier
            incident_type: Type of incident
            severity: Severity level
            description: Incident description
            
        Returns:
            Recording result
        """
        incident = {
            "timestamp": datetime.utcnow().isoformat(),
            "type": incident_type,
            "severity": severity,
            "description": description,
        }
        
        async with self._lock:
            self._security_incidents[agent_id].append(incident)
        
        self._logger.warning(
            f"Security incident for {agent_id}: {incident_type} ({severity})"
        )
        
        # Recalculate trust
        await self.calculate_trust(agent_id)
        
        return {
            "success": True,
            "agent_id": agent_id,
            "incident_id": len(self._security_incidents[agent_id]) - 1,
        }
    
    async def verify_trust(
        self,
        agent_id: str,
        required_level: TrustLevel,
    ) -> bool:
        """
        Verify agent meets trust requirement.
        
        Args:
            agent_id: Agent identifier
            required_level: Required trust level
            
        Returns:
            True if agent meets requirement
        """
        trust_score = self._trust_scores.get(agent_id)
        if not trust_score:
            return False
        
        # Map levels to numeric values
        level_values = {
            TrustLevel.UNTRUSTED: 0,
            TrustLevel.LOW: 1,
            TrustLevel.MEDIUM: 2,
            TrustLevel.HIGH: 3,
            TrustLevel.VERIFIED: 4,
            TrustLevel.CRITICAL: 5,
        }
        
        current_value = level_values[trust_score.level]
        required_value = level_values[required_level]
        
        return current_value >= required_value
    
    async def get_trust_score(
        self,
        agent_id: str,
    ) -> Optional[TrustScore]:
        """
        Get trust score for agent.
        
        Args:
            agent_id: Agent identifier
            
        Returns:
            Trust score or None
        """
        return self._trust_scores.get(agent_id)
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get trust statistics."""
        async with self._lock:
            return dict(self._stats)
    
    def _score_to_level(self, score: float) -> TrustLevel:
        """Convert numeric score to trust level."""
        if score >= 0.95:
            return TrustLevel.CRITICAL
        elif score >= 0.85:
            return TrustLevel.VERIFIED
        elif score >= 0.70:
            return TrustLevel.HIGH
        elif score >= 0.50:
            return TrustLevel.MEDIUM
        elif score >= 0.30:
            return TrustLevel.LOW
        else:
            return TrustLevel.UNTRUSTED
