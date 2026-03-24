"""
Token Economics

Token-level economic modeling and optimization.
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from collections import defaultdict, deque
import logging

from .schemas import TokenCost


class TokenEconomics:
    """
    Token-level economic intelligence and optimization.
    
    Features:
    - Token cost modeling
    - Token efficiency analysis
    - Prompt optimization for cost
    - Token-aware model selection
    - Token usage forecasting
    - Cost per token tracking
    - Tokenization strategy
    
    Token Cost Factors:
    - Input tokens vs output tokens (different pricing)
    - Model-specific pricing
    - Batch discounts
    - Token compression opportunities
    - Caching benefits
    
    Integration:
    - CostEngine: Token cost computation
    - ModelIntelligenceCore: Model selection
    - CognitiveRouter: Routing decisions
    
    Usage:
        token_econ = TokenEconomics()
        
        # Calculate token cost
        cost = await token_econ.calculate_token_cost(
            model_id="gpt-4",
            input_tokens=1000,
            output_tokens=500,
        )
        
        # Optimize for token efficiency
        optimized = await token_econ.optimize_token_usage(
            prompt="...",
            target_cost=1.0,
        )
    """
    
    def __init__(self):
        """Initialize token economics engine."""
        # Model token pricing (per 1000 tokens)
        self._model_pricing = {
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-4-turbo": {"input": 0.01, "output": 0.03},
            "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},
            "claude-3-opus": {"input": 0.015, "output": 0.075},
            "claude-3-sonnet": {"input": 0.003, "output": 0.015},
            "claude-3-haiku": {"input": 0.00025, "output": 0.00125},
            "gemini-pro": {"input": 0.00025, "output": 0.0005},
            "gemini-ultra": {"input": 0.01, "output": 0.02},
        }
        
        # Token efficiency scores (tokens per task)
        self._efficiency_baseline = {
            "summarization": {"input": 2000, "output": 200},
            "code_generation": {"input": 500, "output": 1000},
            "analysis": {"input": 3000, "output": 500},
            "translation": {"input": 1000, "output": 1000},
            "qa": {"input": 500, "output": 100},
        }
        
        # Token usage history
        self._usage_history: deque = deque(maxlen=10000)
        
        # Statistics
        self._stats = {
            "total_input_tokens": 0,
            "total_output_tokens": 0,
            "total_token_cost": 0.0,
            "cost_optimizations": 0,
        }
        
        self._lock = asyncio.Lock()
        self._logger = logging.getLogger(__name__)
    
    async def calculate_token_cost(
        self,
        model_id: str,
        input_tokens: int,
        output_tokens: int,
    ) -> TokenCost:
        """
        Calculate token cost for model and token counts.
        
        Args:
            model_id: Model identifier
            input_tokens: Number of input tokens
            output_tokens: Number of output tokens
            
        Returns:
            Token cost breakdown
        """
        pricing = self._model_pricing.get(model_id)
        if not pricing:
            # Default pricing if model unknown
            pricing = {"input": 0.01, "output": 0.02}
            self._logger.warning(f"Unknown model {model_id}, using default pricing")
        
        input_cost = (input_tokens / 1000.0) * pricing["input"]
        output_cost = (output_tokens / 1000.0) * pricing["output"]
        total_cost = input_cost + output_cost
        
        # Track usage
        async with self._lock:
            self._stats["total_input_tokens"] += input_tokens
            self._stats["total_output_tokens"] += output_tokens
            self._stats["total_token_cost"] += total_cost
            
            self._usage_history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "model_id": model_id,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_cost": total_cost,
            })
        
        return TokenCost(
            model_id=model_id,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            input_cost=input_cost,
            output_cost=output_cost,
            total_cost=total_cost,
        )
    
    async def estimate_token_count(
        self,
        text: str,
    ) -> int:
        """
        Estimate token count for text.
        
        Args:
            text: Text to estimate
            
        Returns:
            Estimated token count
        """
        # Simple estimation: ~4 characters per token on average
        return len(text) // 4
    
    async def optimize_for_cost(
        self,
        task_type: str,
        quality_threshold: float,
        max_cost: float,
    ) -> Dict[str, Any]:
        """
        Optimize model selection for cost.
        
        Args:
            task_type: Type of task
            quality_threshold: Minimum quality
            max_cost: Maximum acceptable cost
            
        Returns:
            Optimization result
        """
        # Get baseline token usage for task type
        baseline = self._efficiency_baseline.get(
            task_type,
            {"input": 1000, "output": 500},
        )
        
        # Find cheapest model meeting quality threshold
        candidates = []
        
        for model_id, pricing in self._model_pricing.items():
            # Estimate cost
            input_cost = (baseline["input"] / 1000.0) * pricing["input"]
            output_cost = (baseline["output"] / 1000.0) * pricing["output"]
            total_cost = input_cost + output_cost
            
            if total_cost <= max_cost:
                # Simplified quality scoring based on model tier
                if "gpt-4" in model_id or "opus" in model_id:
                    quality = 0.95
                elif "turbo" in model_id or "sonnet" in model_id:
                    quality = 0.85
                else:
                    quality = 0.75
                
                if quality >= quality_threshold:
                    candidates.append({
                        "model_id": model_id,
                        "estimated_cost": total_cost,
                        "quality": quality,
                        "input_tokens": baseline["input"],
                        "output_tokens": baseline["output"],
                    })
        
        if not candidates:
            return {
                "success": False,
                "reason": "No models meet cost and quality constraints",
            }
        
        # Select cheapest option
        best = min(candidates, key=lambda x: x["estimated_cost"])
        
        async with self._lock:
            self._stats["cost_optimizations"] += 1
        
        return {
            "success": True,
            "recommended_model": best["model_id"],
            "estimated_cost": best["estimated_cost"],
            "quality": best["quality"],
            "alternatives": sorted(candidates, key=lambda x: x["estimated_cost"])[:3],
        }
    
    async def analyze_token_efficiency(
        self,
        model_id: str,
        task_type: str,
        input_tokens: int,
        output_tokens: int,
    ) -> Dict[str, Any]:
        """
        Analyze token efficiency compared to baseline.
        
        Args:
            model_id: Model used
            task_type: Task type
            input_tokens: Input tokens used
            output_tokens: Output tokens used
            
        Returns:
            Efficiency analysis
        """
        baseline = self._efficiency_baseline.get(
            task_type,
            {"input": 1000, "output": 500},
        )
        
        input_efficiency = baseline["input"] / input_tokens if input_tokens > 0 else 1.0
        output_efficiency = baseline["output"] / output_tokens if output_tokens > 0 else 1.0
        overall_efficiency = (input_efficiency + output_efficiency) / 2
        
        # Calculate cost
        cost = await self.calculate_token_cost(model_id, input_tokens, output_tokens)
        
        return {
            "model_id": model_id,
            "task_type": task_type,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "baseline_input": baseline["input"],
            "baseline_output": baseline["output"],
            "input_efficiency": input_efficiency,
            "output_efficiency": output_efficiency,
            "overall_efficiency": overall_efficiency,
            "total_cost": cost.total_cost,
            "is_efficient": overall_efficiency >= 0.8,
        }
    
    async def recommend_compression(
        self,
        text: str,
        target_reduction: float = 0.3,
    ) -> Dict[str, Any]:
        """
        Recommend text compression strategies.
        
        Args:
            text: Text to compress
            target_reduction: Target reduction percentage
            
        Returns:
            Compression recommendations
        """
        current_tokens = await self.estimate_token_count(text)
        target_tokens = int(current_tokens * (1 - target_reduction))
        
        recommendations = []
        
        # Remove redundant whitespace
        if "  " in text or "\n\n\n" in text:
            recommendations.append({
                "strategy": "remove_redundant_whitespace",
                "estimated_saving": current_tokens * 0.05,
                "description": "Remove extra spaces and line breaks",
            })
        
        # Abbreviate common terms
        if any(word in text.lower() for word in ["please", "could you", "would you"]):
            recommendations.append({
                "strategy": "remove_politeness",
                "estimated_saving": current_tokens * 0.03,
                "description": "Remove politeness tokens for direct instructions",
            })
        
        # Use compact formats
        if "{" in text and ":" in text:  # Likely has examples
            recommendations.append({
                "strategy": "compact_examples",
                "estimated_saving": current_tokens * 0.1,
                "description": "Use more compact example formats",
            })
        
        total_savings = sum(r["estimated_saving"] for r in recommendations)
        
        return {
            "current_tokens": current_tokens,
            "target_tokens": target_tokens,
            "target_reduction": target_reduction,
            "estimated_savings": total_savings,
            "achievable": total_savings >= (current_tokens * target_reduction * 0.8),
            "recommendations": recommendations,
        }
    
    async def get_token_statistics(self) -> Dict[str, Any]:
        """Get token usage statistics."""
        async with self._lock:
            total_tokens = (
                self._stats["total_input_tokens"] +
                self._stats["total_output_tokens"]
            )
            
            avg_cost_per_token = (
                self._stats["total_token_cost"] / total_tokens
                if total_tokens > 0
                else 0.0
            )
            
            return {
                **self._stats,
                "total_tokens": total_tokens,
                "average_cost_per_token": avg_cost_per_token,
                "average_cost_per_1k": avg_cost_per_token * 1000,
            }
    
    def update_model_pricing(
        self,
        model_id: str,
        input_price: float,
        output_price: float,
    ) -> None:
        """Update model pricing."""
        self._model_pricing[model_id] = {
            "input": input_price,
            "output": output_price,
        }
        self._logger.info(f"Updated pricing for {model_id}")
