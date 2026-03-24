"""
Cost-Quality Analysis - Pareto Optimization for Model Selection

Analyzes cost-quality tradeoffs to find optimal models:
- Cost vs performance curves
- Pareto frontier identification
- ROI calculation
- Budget-aware recommendations
"""

import numpy as np
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Any, Tuple
import matplotlib.pyplot as plt
from collections import defaultdict


class CostMetric(Enum):
    """Types of cost metrics"""
    TRAINING_COST = "training_cost"
    INFERENCE_COST = "inference_cost"
    TOTAL_COST = "total_cost"
    COST_PER_1K_TOKENS = "cost_per_1k_tokens"
    COST_PER_REQUEST = "cost_per_request"


@dataclass
class ModelPoint:
    """Single model in cost-quality space"""
    model_id: str
    model_name: str
    
    # Quality metrics
    quality_score: float  # Primary quality metric (accuracy, F1, etc.)
    quality_metrics: Dict[str, float] = field(default_factory=dict)
    
    # Cost metrics
    training_cost: float = 0.0
    inference_cost_per_1k: float = 0.0
    
    # Computed metrics
    roi: float = 0.0  # Quality / Cost ratio
    efficiency: float = 0.0  # Quality per dollar
    
    # Pareto optimality
    is_pareto_optimal: bool = False
    dominated_by: Optional[str] = None  # Model ID that dominates this
    
    # Metadata
    provider: Optional[str] = None
    model_size: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CostQualityCurve:
    """Complete cost-quality analysis"""
    
    models: List[ModelPoint]
    
    # Pareto frontier
    pareto_optimal_models: List[ModelPoint] = field(default_factory=list)
    
    # Recommendations
    best_quality: Optional[ModelPoint] = None
    best_value: Optional[ModelPoint] = None  # Best ROI
    best_budget: Optional[ModelPoint] = None  # Given budget constraint
    
    # Statistics
    quality_range: Tuple[float, float] = (0.0, 1.0)
    cost_range: Tuple[float, float] = (0.0, 1.0)
    
    # Analysis
    cost_quality_correlation: float = 0.0
    diminishing_returns_point: Optional[float] = None
    
    def summary(self) -> str:
        """Human-readable summary"""
        lines = [
            "Cost-Quality Analysis",
            f"  Models analyzed: {len(self.models)}",
            f"  Pareto optimal: {len(self.pareto_optimal_models)}",
            f"",
            f"Quality range: [{self.quality_range[0]:.3f}, {self.quality_range[1]:.3f}]",
            f"Cost range: [${self.cost_range[0]:.2f}, ${self.cost_range[1]:.2f}]",
            f"Cost-quality correlation: {self.cost_quality_correlation:.3f}",
            f"",
            "Recommendations:"
        ]
        
        if self.best_quality:
            lines.append(
                f"  Best quality: {self.best_quality.model_name} "
                f"({self.best_quality.quality_score:.3f} @ ${self.best_quality.training_cost:.2f})"
            )
        
        if self.best_value:
            lines.append(
                f"  Best value: {self.best_value.model_name} "
                f"(ROI: {self.best_value.roi:.2f})"
            )
        
        if self.best_budget:
            lines.append(
                f"  Best for budget: {self.best_budget.model_name}"
            )
        
        if self.diminishing_returns_point:
            lines.append(
                f"  Diminishing returns beyond: ${self.diminishing_returns_point:.2f}"
            )
        
        return "\n".join(lines)


class CostQualityAnalyzer:
    """
    Analyze cost-quality tradeoffs across models.
    
    Helps answer:
    - Which model gives best quality?
    - Which model gives best value (ROI)?
    - Where do diminishing returns kick in?
    - What's the Pareto optimal set?
    """
    
    def __init__(
        self,
        primary_quality_metric: str = "accuracy",
        budget_constraint: Optional[float] = None
    ):
        self.primary_quality_metric = primary_quality_metric
        self.budget_constraint = budget_constraint
    
    def analyze(
        self,
        model_results: List[Dict[str, Any]]
    ) -> CostQualityCurve:
        """
        Analyze cost-quality tradeoffs.
        
        Args:
            model_results: List of dicts with model results
                Each dict must have:
                - model_id: Unique identifier
                - model_name: Human-readable name
                - metrics: Dict of quality metrics
                - training_cost: Training cost ($)
                - inference_cost_per_1k: Inference cost per 1K tokens
                
        Returns:
            CostQualityCurve with analysis
        """
        # Convert to ModelPoints
        models = []
        for result in model_results:
            quality_score = result['metrics'].get(
                self.primary_quality_metric,
                0.0
            )
            
            model_point = ModelPoint(
                model_id=result['model_id'],
                model_name=result.get('model_name', result['model_id']),
                quality_score=quality_score,
                quality_metrics=result['metrics'],
                training_cost=result.get('training_cost', 0.0),
                inference_cost_per_1k=result.get('inference_cost_per_1k', 0.0),
                provider=result.get('provider'),
                model_size=result.get('model_size'),
                metadata=result.get('metadata', {})
            )
            
            # Compute ROI and efficiency
            model_point.roi = self._compute_roi(model_point)
            model_point.efficiency = self._compute_efficiency(model_point)
            
            models.append(model_point)
        
        # Sort by quality
        models.sort(key=lambda m: m.quality_score, reverse=True)
        
        # Identify Pareto frontier
        pareto_optimal = self._find_pareto_optimal(models)
        
        # Mark dominated models
        self._mark_dominated(models, pareto_optimal)
        
        # Find best models
        best_quality = max(models, key=lambda m: m.quality_score) if models else None
        best_value = max(models, key=lambda m: m.roi) if models else None
        best_budget = self._find_best_for_budget(models, self.budget_constraint)
        
        # Compute statistics
        quality_values = [m.quality_score for m in models]
        cost_values = [m.training_cost for m in models]
        
        quality_range = (min(quality_values), max(quality_values)) if quality_values else (0, 1)
        cost_range = (min(cost_values), max(cost_values)) if cost_values else (0, 1)
        
        # Cost-quality correlation
        if len(quality_values) > 1:
            correlation = np.corrcoef(quality_values, cost_values)[0, 1]
        else:
            correlation = 0.0
        
        # Find diminishing returns point
        diminishing_point = self._find_diminishing_returns(models)
        
        return CostQualityCurve(
            models=models,
            pareto_optimal_models=pareto_optimal,
            best_quality=best_quality,
            best_value=best_value,
            best_budget=best_budget,
            quality_range=quality_range,
            cost_range=cost_range,
            cost_quality_correlation=correlation,
            diminishing_returns_point=diminishing_point
        )
    
    def _compute_roi(self, model: ModelPoint) -> float:
        """
        Compute Return on Investment.
        
        ROI = Quality / Cost
        Higher is better.
        """
        total_cost = model.training_cost + model.inference_cost_per_1k
        
        if total_cost > 0:
            return model.quality_score / total_cost
        else:
            return float('inf') if model.quality_score > 0 else 0.0
    
    def _compute_efficiency(self, model: ModelPoint) -> float:
        """
        Compute efficiency (quality per dollar).
        
        Similar to ROI but normalized.
        """
        if model.training_cost > 0:
            return model.quality_score / model.training_cost
        else:
            return model.quality_score
    
    def _find_pareto_optimal(
        self,
        models: List[ModelPoint]
    ) -> List[ModelPoint]:
        """
        Find Pareto optimal models.
        
        A model is Pareto optimal if no other model has:
        - Higher quality AND lower cost
        """
        pareto_optimal = []
        
        for i, model_a in enumerate(models):
            is_dominated = False
            
            for j, model_b in enumerate(models):
                if i == j:
                    continue
                
                # Check if model_b dominates model_a
                # (better quality AND lower cost)
                if (model_b.quality_score >= model_a.quality_score and
                    model_b.training_cost <= model_a.training_cost and
                    (model_b.quality_score > model_a.quality_score or
                     model_b.training_cost < model_a.training_cost)):
                    
                    is_dominated = True
                    model_a.dominated_by = model_b.model_id
                    break
            
            if not is_dominated:
                model_a.is_pareto_optimal = True
                pareto_optimal.append(model_a)
        
        # Sort by cost
        pareto_optimal.sort(key=lambda m: m.training_cost)
        
        return pareto_optimal
    
    def _mark_dominated(
        self,
        all_models: List[ModelPoint],
        pareto_optimal: List[ModelPoint]
    ):
        """Mark which model dominates each non-optimal model"""
        pareto_ids = {m.model_id for m in pareto_optimal}
        
        for model in all_models:
            if model.model_id in pareto_ids:
                continue
            
            # Find dominating model
            for pareto_model in pareto_optimal:
                if (pareto_model.quality_score >= model.quality_score and
                    pareto_model.training_cost <= model.training_cost):
                    model.dominated_by = pareto_model.model_id
                    break
    
    def _find_best_for_budget(
        self,
        models: List[ModelPoint],
        budget: Optional[float]
    ) -> Optional[ModelPoint]:
        """Find best quality model within budget"""
        if budget is None:
            return None
        
        affordable = [
            m for m in models
            if m.training_cost <= budget
        ]
        
        if not affordable:
            return None
        
        return max(affordable, key=lambda m: m.quality_score)
    
    def _find_diminishing_returns(
        self,
        models: List[ModelPoint]
    ) -> Optional[float]:
        """
        Find point of diminishing returns.
        
        Uses second derivative of quality w.r.t. cost.
        Returns cost value where returns start diminishing.
        """
        if len(models) < 3:
            return None
        
        # Sort by cost
        sorted_models = sorted(models, key=lambda m: m.training_cost)
        
        costs = np.array([m.training_cost for m in sorted_models])
        qualities = np.array([m.quality_score for m in sorted_models])
        
        # Compute marginal improvement (first derivative)
        marginal_improvements = np.diff(qualities) / np.diff(costs)
        
        # Find where marginal improvement drops significantly
        # (second derivative becomes negative)
        if len(marginal_improvements) > 1:
            second_derivative = np.diff(marginal_improvements)
            
            # Find first significant drop
            for i, d2 in enumerate(second_derivative):
                if d2 < -0.1:  # Threshold for "significant"
                    return costs[i + 1]
        
        return None
    
    def plot_cost_quality_curve(
        self,
        curve: CostQualityCurve,
        save_path: Optional[str] = None
    ):
        """Plot cost vs quality with Pareto frontier"""
        plt.figure(figsize=(10, 6))
        
        # Plot all models
        non_pareto = [m for m in curve.models if not m.is_pareto_optimal]
        pareto = curve.pareto_optimal_models
        
        if non_pareto:
            costs = [m.training_cost for m in non_pareto]
            qualities = [m.quality_score for m in non_pareto]
            plt.scatter(costs, qualities, alpha=0.5, label='Models', color='gray')
        
        if pareto:
            costs = [m.training_cost for m in pareto]
            qualities = [m.quality_score for m in pareto]
            plt.scatter(costs, qualities, alpha=0.8, label='Pareto Optimal', 
                       color='red', s=100, marker='*')
            
            # Draw Pareto frontier
            plt.plot(costs, qualities, 'r--', alpha=0.5)
        
        # Mark special points
        if curve.best_value:
            plt.scatter(
                [curve.best_value.training_cost],
                [curve.best_value.quality_score],
                color='green', s=150, marker='^',
                label=f'Best Value (ROI: {curve.best_value.roi:.2f})'
            )
        
        if curve.best_budget:
            plt.scatter(
                [curve.best_budget.training_cost],
                [curve.best_budget.quality_score],
                color='blue', s=150, marker='s',
                label='Best for Budget'
            )
        
        # Diminishing returns line
        if curve.diminishing_returns_point:
            plt.axvline(
                x=curve.diminishing_returns_point,
                color='orange', linestyle='--',
                label=f'Diminishing Returns (${curve.diminishing_returns_point:.0f})'
            )
        
        plt.xlabel('Training Cost ($)')
        plt.ylabel(f'Quality ({self.primary_quality_metric})')
        plt.title('Cost-Quality Tradeoff Analysis')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.show()


class BudgetOptimizer:
    """
    Optimize model selection given budget constraints.
    
    Helps answer:
    - What's the best model I can afford?
    - How much more quality can I get with X more dollars?
    - What's the minimum budget for target quality?
    """
    
    def recommend_for_budget(
        self,
        curve: CostQualityCurve,
        budget: float
    ) -> Dict[str, Any]:
        """
        Recommend best model for given budget.
        
        Returns recommendation with alternatives.
        """
        # Find affordable models
        affordable = [
            m for m in curve.models
            if m.training_cost <= budget
        ]
        
        if not affordable:
            return {
                'status': 'insufficient_budget',
                'message': f'No models available within ${budget:.2f} budget',
                'min_budget_required': min(m.training_cost for m in curve.models)
            }
        
        # Best quality within budget
        best = max(affordable, key=lambda m: m.quality_score)
        
        # Best value within budget
        best_value = max(affordable, key=lambda m: m.roi)
        
        # Next tier (just above budget)
        above_budget = [
            m for m in curve.models
            if m.training_cost > budget
        ]
        next_tier = min(above_budget, key=lambda m: m.training_cost) if above_budget else None
        
        recommendation = {
            'status': 'success',
            'budget': budget,
            'recommended': {
                'model_id': best.model_id,
                'model_name': best.model_name,
                'quality': best.quality_score,
                'cost': best.training_cost,
                'reason': 'Best quality within budget'
            },
            'alternative': {
                'model_id': best_value.model_id,
                'model_name': best_value.model_name,
                'quality': best_value.quality_score,
                'cost': best_value.training_cost,
                'roi': best_value.roi,
                'reason': 'Best value (ROI) within budget'
            } if best_value.model_id != best.model_id else None
        }
        
        if next_tier:
            quality_gain = next_tier.quality_score - best.quality_score
            cost_increase = next_tier.training_cost - budget
            
            recommendation['upgrade_option'] = {
                'model_id': next_tier.model_id,
                'model_name': next_tier.model_name,
                'quality': next_tier.quality_score,
                'cost': next_tier.training_cost,
                'additional_cost': cost_increase,
                'quality_gain': quality_gain,
                'marginal_roi': quality_gain / cost_increase if cost_increase > 0 else 0
            }
        
        return recommendation
    
    def compute_budget_for_quality(
        self,
        curve: CostQualityCurve,
        target_quality: float
    ) -> Dict[str, Any]:
        """
        Compute minimum budget needed for target quality.
        
        Uses Pareto frontier for optimal cost.
        """
        # Find models meeting quality target
        meeting_target = [
            m for m in curve.models
            if m.quality_score >= target_quality
        ]
        
        if not meeting_target:
            return {
                'status': 'unachievable',
                'message': f'No models achieve quality {target_quality:.3f}',
                'max_quality': max(m.quality_score for m in curve.models)
            }
        
        # Find cheapest model meeting target
        cheapest = min(meeting_target, key=lambda m: m.training_cost)
        
        # Find Pareto optimal model meeting target
        pareto_meeting_target = [
            m for m in curve.pareto_optimal_models
            if m.quality_score >= target_quality
        ]
        pareto_cheapest = min(
            pareto_meeting_target,
            key=lambda m: m.training_cost
        ) if pareto_meeting_target else cheapest
        
        return {
            'status': 'achievable',
            'target_quality': target_quality,
            'minimum_budget': cheapest.training_cost,
            'recommended_model': {
                'model_id': pareto_cheapest.model_id,
                'model_name': pareto_cheapest.model_name,
                'quality': pareto_cheapest.quality_score,
                'cost': pareto_cheapest.training_cost,
                'is_pareto_optimal': pareto_cheapest.is_pareto_optimal
            },
            'cheapest_model': {
                'model_id': cheapest.model_id,
                'model_name': cheapest.model_name,
                'quality': cheapest.quality_score,
                'cost': cheapest.training_cost
            } if cheapest.model_id != pareto_cheapest.model_id else None
        }
