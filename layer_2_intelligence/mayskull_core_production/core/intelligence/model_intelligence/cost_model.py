# ═══════════════════════════════════════════════════════════════════════════════
# ModelIntelligenceCore - Cost Model
# ═══════════════════════════════════════════════════════════════════════════════
# Economic modeling and cost prediction for LLM usage.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import logging
from typing import Dict, Optional, Tuple
from decimal import Decimal
from datetime import datetime, timedelta

from .schemas import ModelEconomics, ModelProfile

logger = logging.getLogger(__name__)


class CostModel:
    """
    Economic modeling for LLM usage.
    
    Provides:
    - Cost estimation for requests
    - Budget tracking and forecasting
    - Cost optimization recommendations
    - ROI analysis
    """
    
    def __init__(self):
        """Initialize cost model."""
        self._usage_history: Dict[str, List[Tuple[datetime, Decimal]]] = {}
    
    def estimate_request_cost(
        self,
        economics: ModelEconomics,
        input_tokens: int,
        output_tokens: int,
        has_vision: bool = False,
        has_audio: bool = False,
        audio_seconds: float = 0.0,
    ) -> Decimal:
        """
        Estimate cost for a single request.
        
        Args:
            economics: Model economic profile
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            has_vision: Whether request includes vision
            has_audio: Whether request includes audio
            audio_seconds: Duration of audio in seconds
            
        Returns:
            Estimated cost in USD
        """
        # Token costs
        input_cost = (economics.cost_per_1k_input_tokens / 1000) * input_tokens
        output_cost = (economics.cost_per_1k_output_tokens / 1000) * output_tokens
        
        # Base cost
        base_cost = economics.base_cost_per_request
        
        # Vision cost
        vision_cost = economics.cost_per_image if has_vision else Decimal("0")
        
        # Audio cost
        audio_cost = economics.cost_per_audio_second * Decimal(str(audio_seconds)) if has_audio else Decimal("0")
        
        total_cost = input_cost + output_cost + base_cost + vision_cost + audio_cost
        
        return total_cost
    
    def estimate_monthly_cost(
        self,
        profile: ModelProfile,
        requests_per_day: int,
        avg_input_tokens: int,
        avg_output_tokens: int,
    ) -> Decimal:
        """
        Estimate monthly cost for regular usage.
        
        Args:
            profile: Model profile
            requests_per_day: Average requests per day
            avg_input_tokens: Average input tokens per request
            avg_output_tokens: Average output tokens per request
            
        Returns:
            Estimated monthly cost in USD
        """
        cost_per_request = self.estimate_request_cost(
            profile.economics,
            avg_input_tokens,
            avg_output_tokens
        )
        
        daily_cost = cost_per_request * requests_per_day
        monthly_cost = daily_cost * 30
        
        return monthly_cost
    
    def compare_costs(
        self,
        profiles: Dict[str, ModelProfile],
        input_tokens: int,
        output_tokens: int,
    ) -> Dict[str, Decimal]:
        """
        Compare costs across multiple models for the same request.
        
        Args:
            profiles: Model profiles to compare
            input_tokens: Input tokens
            output_tokens: Output tokens
            
        Returns:
            model_id -> estimated_cost mapping
        """
        costs = {}
        
        for model_id, profile in profiles.items():
            cost = self.estimate_request_cost(
                profile.economics,
                input_tokens,
                output_tokens
            )
            costs[model_id] = cost
        
        return costs
    
    def find_cheapest(
        self,
        profiles: Dict[str, ModelProfile],
        input_tokens: int,
        output_tokens: int,
    ) -> Tuple[str, Decimal]:
        """
        Find cheapest model for a request.
        
        Returns:
            (model_id, cost) tuple
        """
        costs = self.compare_costs(profiles, input_tokens, output_tokens)
        
        if not costs:
            raise ValueError("No profiles provided")
        
        cheapest = min(costs.items(), key=lambda x: x[1])
        return cheapest
    
    def track_usage(self, model_id: str, cost: Decimal) -> None:
        """Track usage cost for a model."""
        if model_id not in self._usage_history:
            self._usage_history[model_id] = []
        
        self._usage_history[model_id].append((datetime.utcnow(), cost))
        
        # Keep last 30 days only
        cutoff = datetime.utcnow() - timedelta(days=30)
        self._usage_history[model_id] = [
            (ts, c) for ts, c in self._usage_history[model_id]
            if ts > cutoff
        ]
    
    def get_usage_summary(
        self,
        model_id: str,
        days: int = 30
    ) -> Dict[str, Decimal]:
        """
        Get usage summary for a model.
        
        Returns:
            Dictionary with total_cost, avg_daily_cost, request_count
        """
        if model_id not in self._usage_history:
            return {
                'total_cost': Decimal("0"),
                'avg_daily_cost': Decimal("0"),
                'request_count': 0,
            }
        
        cutoff = datetime.utcnow() - timedelta(days=days)
        recent = [
            cost for ts, cost in self._usage_history[model_id]
            if ts > cutoff
        ]
        
        total_cost = sum(recent)
        avg_daily = total_cost / days if days > 0 else Decimal("0")
        
        return {
            'total_cost': total_cost,
            'avg_daily_cost': avg_daily,
            'request_count': len(recent),
        }


__all__ = ["CostModel"]
