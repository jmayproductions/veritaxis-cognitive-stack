"""
Financial Risk

Financial risk assessment and mitigation.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict, deque
import logging

from .schemas import FinancialRisk as FinancialRiskSchema, RiskLevel


class FinancialRisk:
    """
    Financial risk assessment and mitigation engine.
    
    Features:
    - Cost overrun risk assessment
    - Budget depletion forecasting
    - Margin erosion detection
    - Revenue volatility analysis
    - Exposure limits
    - Risk scoring
    - Risk mitigation recommendations
    
    Risk Categories:
    - CRITICAL: Immediate threat to profitability
    - HIGH: Significant risk requiring action
    - MEDIUM: Moderate risk, monitor closely
    - LOW: Minor risk, routine monitoring
    - NEGLIGIBLE: Minimal risk
    
    Integration:
    - MarginGuard: Margin protection
    - BudgetAllocator: Budget management
    - CostEngine: Cost tracking
    - GovernanceCore: Risk governance
    
    Usage:
        risk_engine = FinancialRisk()
        
        # Assess operation risk
        risk = await risk_engine.assess_operation_risk(
            cost=100.0,
            revenue=120.0,
            budget_remaining=500.0,
        )
        
        # Get risk mitigation
        mitigation = await risk_engine.recommend_mitigation(
            risk_assessment=risk,
        )
    """
    
    def __init__(
        self,
        max_exposure: float = 10000.0,  # Maximum financial exposure
        critical_margin: float = 0.0,  # Margin below which is critical
        warning_margin: float = 0.1,  # Margin warning threshold
    ):
        """
        Initialize financial risk engine.
        
        Args:
            max_exposure: Maximum acceptable financial exposure
            critical_margin: Critical margin threshold
            warning_margin: Warning margin threshold
        """
        self._max_exposure = max_exposure
        self._critical_margin = critical_margin
        self._warning_margin = warning_margin
        
        # Risk history
        self._risk_history: deque = deque(maxlen=10000)
        
        # Active risks
        self._active_risks: List[Dict[str, Any]] = []
        
        # Statistics
        self._stats = {
            "total_assessments": 0,
            "critical_risks": 0,
            "high_risks": 0,
            "medium_risks": 0,
            "low_risks": 0,
            "total_exposure": 0.0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def assess_operation_risk(
        self,
        cost: float,
        revenue: float,
        budget_remaining: float,
        context: Optional[Dict[str, Any]] = None,
    ) -> FinancialRiskSchema:
        """
        Assess financial risk of an operation.
        
        Args:
            cost: Operation cost
            revenue: Expected revenue
            budget_remaining: Remaining budget
            context: Additional context
            
        Returns:
            Risk assessment
        """
        context = context or {}
        
        # Calculate metrics
        margin = (revenue - cost) / revenue if revenue > 0 else -1.0
        exposure = cost
        budget_utilization = exposure / budget_remaining if budget_remaining > 0 else 1.0
        
        # Risk factors
        risk_factors = {}
        risk_score = 0.0
        
        # Margin risk
        if margin < self._critical_margin:
            risk_factors["margin_risk"] = "CRITICAL: Negative or zero margin"
            risk_score += 40
        elif margin < self._warning_margin:
            risk_factors["margin_risk"] = f"HIGH: Margin {margin:.1%} below warning threshold"
            risk_score += 25
        elif margin < 0.2:
            risk_factors["margin_risk"] = f"MEDIUM: Margin {margin:.1%} below target"
            risk_score += 10
        
        # Budget risk
        if budget_utilization > 1.0:
            risk_factors["budget_risk"] = "CRITICAL: Exceeds remaining budget"
            risk_score += 40
        elif budget_utilization > 0.9:
            risk_factors["budget_risk"] = f"HIGH: Uses {budget_utilization:.1%} of remaining budget"
            risk_score += 25
        elif budget_utilization > 0.5:
            risk_factors["budget_risk"] = f"MEDIUM: Uses {budget_utilization:.1%} of remaining budget"
            risk_score += 10
        
        # Exposure risk
        exposure_ratio = exposure / self._max_exposure
        if exposure_ratio > 1.0:
            risk_factors["exposure_risk"] = "CRITICAL: Exceeds maximum exposure"
            risk_score += 40
        elif exposure_ratio > 0.5:
            risk_factors["exposure_risk"] = f"MEDIUM: {exposure_ratio:.1%} of max exposure"
            risk_score += 15
        
        # Determine risk level
        if risk_score >= 60:
            level = RiskLevel.CRITICAL
        elif risk_score >= 40:
            level = RiskLevel.HIGH
        elif risk_score >= 20:
            level = RiskLevel.MEDIUM
        elif risk_score >= 10:
            level = RiskLevel.LOW
        else:
            level = RiskLevel.NEGLIGIBLE
        
        # Calculate probability (simplified)
        probability = min(risk_score / 100.0, 1.0)
        
        # Calculate potential impact (cost at risk)
        impact = cost
        
        assessment = FinancialRiskSchema(
            risk_id=f"risk_{len(self._risk_history)}",
            risk_level=level,
            risk_score=risk_score,
            probability=probability,
            impact=impact,
            factors=risk_factors,
        )
        
        # Track assessment
        async with self._lock:
            self._stats["total_assessments"] += 1
            
            if level == RiskLevel.CRITICAL:
                self._stats["critical_risks"] += 1
            elif level == RiskLevel.HIGH:
                self._stats["high_risks"] += 1
            elif level == RiskLevel.MEDIUM:
                self._stats["medium_risks"] += 1
            elif level == RiskLevel.LOW:
                self._stats["low_risks"] += 1
            
            self._stats["total_exposure"] += exposure
            
            self._risk_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "assessment": assessment,
                "cost": cost,
                "revenue": revenue,
                "margin": margin,
            })
            
            # Track active high/critical risks
            if level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
                self._active_risks.append({
                    "timestamp": datetime.utcnow().isoformat(),
                    "assessment": assessment,
                })
        
        # Log critical risks
        if level == RiskLevel.CRITICAL:
            self._logger.warning(
                f"CRITICAL FINANCIAL RISK: {risk_factors} "
                f"(cost=${cost:.2f}, revenue=${revenue:.2f}, margin={margin:.1%})"
            )
        
        return assessment
    
    async def recommend_mitigation(
        self,
        risk_assessment: FinancialRiskSchema,
    ) -> Dict[str, Any]:
        """
        Recommend risk mitigation strategies.
        
        Args:
            risk_assessment: Risk assessment
            
        Returns:
            Mitigation recommendations
        """
        recommendations = []
        
        # Parse risk factors
        factors = risk_assessment.factors
        
        # Margin risk mitigation
        if "margin_risk" in factors:
            if "CRITICAL" in factors["margin_risk"]:
                recommendations.append({
                    "strategy": "reject_operation",
                    "priority": "CRITICAL",
                    "description": "Reject operation due to negative margin",
                    "expected_impact": "Prevents loss",
                })
            elif "HIGH" in factors["margin_risk"]:
                recommendations.append({
                    "strategy": "increase_pricing",
                    "priority": "HIGH",
                    "description": "Increase pricing to improve margin",
                    "expected_impact": "Improve margin by 5-10%",
                })
                recommendations.append({
                    "strategy": "optimize_cost",
                    "priority": "HIGH",
                    "description": "Optimize operation to reduce cost",
                    "expected_impact": "Reduce cost by 10-20%",
                })
        
        # Budget risk mitigation
        if "budget_risk" in factors:
            if "CRITICAL" in factors["budget_risk"]:
                recommendations.append({
                    "strategy": "reject_operation",
                    "priority": "CRITICAL",
                    "description": "Reject operation exceeding budget",
                    "expected_impact": "Prevents budget overrun",
                })
            elif "HIGH" in factors["budget_risk"]:
                recommendations.append({
                    "strategy": "defer_operation",
                    "priority": "HIGH",
                    "description": "Defer operation to next budget period",
                    "expected_impact": "Preserves current budget",
                })
        
        # Exposure risk mitigation
        if "exposure_risk" in factors:
            recommendations.append({
                "strategy": "limit_exposure",
                "priority": "HIGH",
                "description": "Implement exposure limits",
                "expected_impact": "Cap maximum loss",
            })
        
        # General mitigation
        if risk_assessment.risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            recommendations.append({
                "strategy": "increase_monitoring",
                "priority": "MEDIUM",
                "description": "Increase monitoring frequency",
                "expected_impact": "Early detection of issues",
            })
        
        return {
            "risk_id": risk_assessment.risk_id,
            "risk_level": risk_assessment.risk_level.value,
            "recommendations": recommendations,
            "immediate_action_required": risk_assessment.risk_level == RiskLevel.CRITICAL,
        }
    
    async def forecast_risk(
        self,
        current_spend_rate: float,  # per hour
        budget_remaining: float,
        forecast_hours: int = 24,
    ) -> Dict[str, Any]:
        """
        Forecast financial risk.
        
        Args:
            current_spend_rate: Current spending rate (per hour)
            budget_remaining: Remaining budget
            forecast_hours: Hours to forecast
            
        Returns:
            Risk forecast
        """
        # Project spending
        projected_spend = current_spend_rate * forecast_hours
        
        # Calculate depletion
        hours_to_depletion = (
            budget_remaining / current_spend_rate
            if current_spend_rate > 0
            else float('inf')
        )
        
        # Risk assessment
        if hours_to_depletion < 1:
            risk_level = RiskLevel.CRITICAL
            message = "Budget will be depleted within 1 hour"
        elif hours_to_depletion < 6:
            risk_level = RiskLevel.HIGH
            message = f"Budget will be depleted in {hours_to_depletion:.1f} hours"
        elif hours_to_depletion < 24:
            risk_level = RiskLevel.MEDIUM
            message = f"Budget will be depleted in {hours_to_depletion:.1f} hours"
        elif projected_spend > budget_remaining:
            risk_level = RiskLevel.MEDIUM
            message = "Projected spend exceeds remaining budget"
        else:
            risk_level = RiskLevel.LOW
            message = "Budget adequate for forecast period"
        
        return {
            "current_spend_rate": current_spend_rate,
            "budget_remaining": budget_remaining,
            "forecast_hours": forecast_hours,
            "projected_spend": projected_spend,
            "hours_to_depletion": hours_to_depletion,
            "risk_level": risk_level.value,
            "message": message,
        }
    
    async def calculate_value_at_risk(
        self,
        operations: List[Dict[str, Any]],
        confidence_level: float = 0.95,
    ) -> Dict[str, Any]:
        """
        Calculate Value at Risk (VaR).
        
        Args:
            operations: List of operations with cost and probability
            confidence_level: Confidence level (e.g., 0.95 for 95%)
            
        Returns:
            VaR calculation
        """
        # Calculate expected loss for each operation
        expected_losses = [
            op.get("cost", 0) * op.get("failure_probability", 0.05)
            for op in operations
        ]
        
        # Sort losses
        sorted_losses = sorted(expected_losses, reverse=True)
        
        # Calculate VaR at confidence level
        index = int(len(sorted_losses) * (1 - confidence_level))
        var = sorted_losses[index] if sorted_losses else 0
        
        # Calculate total exposure
        total_exposure = sum(op.get("cost", 0) for op in operations)
        
        # Calculate expected loss (average)
        expected_loss = sum(expected_losses) / len(expected_losses) if expected_losses else 0
        
        return {
            "confidence_level": confidence_level,
            "value_at_risk": var,
            "expected_loss": expected_loss,
            "total_exposure": total_exposure,
            "num_operations": len(operations),
        }
    
    async def get_risk_statistics(self) -> Dict[str, Any]:
        """Get risk statistics."""
        async with self._lock:
            total = self._stats["total_assessments"]
            
            if total == 0:
                return {
                    **self._stats,
                    "critical_rate": 0.0,
                    "high_risk_rate": 0.0,
                }
            
            return {
                **self._stats,
                "critical_rate": self._stats["critical_risks"] / total,
                "high_risk_rate": self._stats["high_risks"] / total,
                "medium_risk_rate": self._stats["medium_risks"] / total,
                "low_risk_rate": self._stats["low_risks"] / total,
                "average_exposure": self._stats["total_exposure"] / total,
                "active_high_risks": len([
                    r for r in self._active_risks
                    if datetime.fromisoformat(r["timestamp"]) >= datetime.utcnow() - timedelta(hours=1)
                ]),
            }
    
    async def get_active_risks(
        self,
        min_level: RiskLevel = RiskLevel.HIGH,
    ) -> List[Dict[str, Any]]:
        """Get active risks above minimum level."""
        async with self._lock:
            # Recent risks (last hour)
            cutoff = datetime.utcnow() - timedelta(hours=1)
            
            return [
                r for r in self._active_risks
                if (datetime.fromisoformat(r["timestamp"]) >= cutoff and
                    r["assessment"].risk_level.value >= min_level.value)
            ]
