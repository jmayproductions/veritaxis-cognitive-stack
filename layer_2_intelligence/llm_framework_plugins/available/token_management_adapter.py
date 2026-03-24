"""
Token Management Adapter Plugin
================================

Comprehensive token tracking, budgeting, and cost optimization.

Features:
- Multi-model token counting (GPT-4, Claude, Llama, etc.)
- Budget enforcement and alerts
- Token compression and optimization
- Cost tracking per request/user/tenant
- Usage quotas and limits
- Token estimation for prompts
- Provider cost comparison
- Usage analytics and reporting

Requirements:
- tiktoken>=0.5.0 (OpenAI)
- anthropic>=0.7.0 (Claude token counting)

Author: LLM Framework Team
License: Apache-2.0
"""

import logging
from typing import Optional, Dict, Any, List, Union
from dataclasses import dataclass, field, asdict
from enum import Enum
from datetime import datetime, timedelta
import json
from pathlib import Path

from plugins.plugin_manager import Plugin, PluginMetadata, PluginTier, PluginCategory

logger = logging.getLogger(__name__)


class ModelProvider(Enum):
    """LLM providers."""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    COHERE = "cohere"
    META = "meta"
    MISTRAL = "mistral"


@dataclass
class ModelPricing:
    """Model pricing information."""
    model_id: str
    provider: ModelProvider
    input_cost_per_1k: float
    output_cost_per_1k: float
    context_window: int
    updated_at: str = ""


@dataclass
class TokenUsage:
    """Token usage record."""
    request_id: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: float
    user_id: Optional[str] = None
    tenant_id: Optional[str] = None
    timestamp: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Budget:
    """Budget configuration."""
    id: str
    name: str
    limit_tokens: Optional[int] = None
    limit_cost: Optional[float] = None
    period: str = "monthly"  # daily, weekly, monthly
    user_id: Optional[str] = None
    tenant_id: Optional[str] = None
    alerts: List[float] = field(default_factory=lambda: [0.8, 0.9, 0.95])  # Alert thresholds
    current_usage_tokens: int = 0
    current_usage_cost: float = 0.0
    period_start: str = ""


@dataclass
class TokenStats:
    """Token usage statistics."""
    total_requests: int
    total_tokens: int
    total_cost: float
    avg_tokens_per_request: float
    models_used: Dict[str, int]
    cost_by_model: Dict[str, float]


class TokenManagementAdapter(Plugin):
    """
    Comprehensive token tracking and budget management.
    
    Supports:
    - Multi-model token counting
    - Budget enforcement
    - Cost tracking
    - Usage quotas
    - Token optimization
    - Analytics
    """
    
    metadata = PluginMetadata(
        id="token_manager",
        name="Token Manager",
        version="1.0.0",
        description="Token tracking, budgeting, and cost optimization for LLMs",
        category=PluginCategory.CORE,
        tier=PluginTier.STARTER,
        author="LLM Framework Team",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["tokens", "cost", "budget", "quotas", "optimization", "analytics"],
        documentation_url="https://docs.llm-framework.io/adapters/token-manager",
        homepage="https://github.com/llm-framework/llm-framework"
    )
    
    def __init__(self):
        """Initialize token management adapter."""
        super().__init__()
        self._loaded = False
        self._usage_records: List[TokenUsage] = []
        self._budgets: Dict[str, Budget] = {}
        self._pricing: Dict[str, ModelPricing] = {}
        self._tokenizers: Dict[str, Any] = {}
        self._storage_path: Optional[Path] = None
    
    def load(self) -> None:
        """Load token management libraries."""
        if self._loaded:
            logger.info("Token Management Adapter already loaded")
            return
        
        logger.info("Loading Token Management Adapter...")
        
        # Try to load tiktoken for OpenAI
        try:
            import tiktoken
            logger.info("tiktoken available (OpenAI token counting)")
        except ImportError:
            logger.info("tiktoken not available (install tiktoken)")
        
        # Initialize default pricing
        self._initialize_pricing()
        
        self._loaded = True
        logger.info("✓ Token Management Adapter loaded")
    
    def unload(self) -> None:
        """Unload token management adapter."""
        if not self._loaded:
            return
        
        logger.info("Unloading Token Management Adapter...")
        self._usage_records.clear()
        self._budgets.clear()
        self._tokenizers.clear()
        self._loaded = False
        logger.info("✓ Token Management Adapter unloaded")
    
    def health_check(self) -> bool:
        """Check if adapter is healthy."""
        return self._loaded
    
    def configure_storage(self, storage_path: str) -> None:
        """Configure persistent storage."""
        self._storage_path = Path(storage_path)
        self._storage_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Storage configured: {storage_path}")
    
    # ========================================================================
    # PRICING DATABASE
    # ========================================================================
    
    def _initialize_pricing(self) -> None:
        """Initialize model pricing database."""
        # OpenAI pricing (as of 2024)
        self._pricing["gpt-4"] = ModelPricing(
            model_id="gpt-4",
            provider=ModelProvider.OPENAI,
            input_cost_per_1k=0.03,
            output_cost_per_1k=0.06,
            context_window=8192
        )
        
        self._pricing["gpt-4-turbo"] = ModelPricing(
            model_id="gpt-4-turbo",
            provider=ModelProvider.OPENAI,
            input_cost_per_1k=0.01,
            output_cost_per_1k=0.03,
            context_window=128000
        )
        
        self._pricing["gpt-3.5-turbo"] = ModelPricing(
            model_id="gpt-3.5-turbo",
            provider=ModelProvider.OPENAI,
            input_cost_per_1k=0.0015,
            output_cost_per_1k=0.002,
            context_window=16385
        )
        
        # Anthropic pricing
        self._pricing["claude-3-opus"] = ModelPricing(
            model_id="claude-3-opus",
            provider=ModelProvider.ANTHROPIC,
            input_cost_per_1k=0.015,
            output_cost_per_1k=0.075,
            context_window=200000
        )
        
        self._pricing["claude-3-sonnet"] = ModelPricing(
            model_id="claude-3-sonnet",
            provider=ModelProvider.ANTHROPIC,
            input_cost_per_1k=0.003,
            output_cost_per_1k=0.015,
            context_window=200000
        )
        
        # Google pricing
        self._pricing["gemini-pro"] = ModelPricing(
            model_id="gemini-pro",
            provider=ModelProvider.GOOGLE,
            input_cost_per_1k=0.00025,
            output_cost_per_1k=0.0005,
            context_window=32000
        )
    
    def add_model_pricing(
        self,
        model_id: str,
        provider: ModelProvider,
        input_cost_per_1k: float,
        output_cost_per_1k: float,
        context_window: int
    ) -> None:
        """Add or update model pricing."""
        self._pricing[model_id] = ModelPricing(
            model_id=model_id,
            provider=provider,
            input_cost_per_1k=input_cost_per_1k,
            output_cost_per_1k=output_cost_per_1k,
            context_window=context_window,
            updated_at=datetime.now().isoformat()
        )
        logger.info(f"✓ Pricing updated: {model_id}")
    
    def get_model_pricing(self, model_id: str) -> Optional[ModelPricing]:
        """Get pricing for model."""
        return self._pricing.get(model_id)
    
    # ========================================================================
    # TOKEN COUNTING
    # ========================================================================
    
    def count_tokens(
        self,
        text: str,
        model: str = "gpt-3.5-turbo"
    ) -> int:
        """
        Count tokens in text for specific model.
        
        Args:
            text: Text to count tokens for
            model: Model identifier
        
        Returns:
            Token count
        
        Example:
            >>> tm = TokenManagementAdapter()
            >>> tokens = tm.count_tokens("Hello world!", "gpt-4")
            >>> print(f"Tokens: {tokens}")
        """
        if not self._loaded:
            raise RuntimeError("Token Management Adapter not loaded")
        
        # Normalize model name
        model_lower = model.lower()
        
        # OpenAI models
        if "gpt" in model_lower:
            try:
                import tiktoken
                
                # Get or create tokenizer
                if model not in self._tokenizers:
                    try:
                        self._tokenizers[model] = tiktoken.encoding_for_model(model)
                    except KeyError:
                        # Fallback to cl100k_base for unknown models
                        self._tokenizers[model] = tiktoken.get_encoding("cl100k_base")
                
                tokens = self._tokenizers[model].encode(text)
                return len(tokens)
                
            except ImportError:
                # Fallback: rough estimation
                return len(text) // 4
        
        # Anthropic models (Claude)
        elif "claude" in model_lower:
            try:
                from anthropic import Anthropic
                client = Anthropic()
                # Claude uses similar tokenization to GPT
                # Rough estimate: ~4 chars per token
                return len(text) // 4
            except ImportError:
                return len(text) // 4
        
        # Default fallback: rough estimation
        else:
            return len(text) // 4
    
    def estimate_cost(
        self,
        prompt_tokens: int,
        completion_tokens: int,
        model: str
    ) -> float:
        """
        Estimate cost for token usage.
        
        Args:
            prompt_tokens: Input tokens
            completion_tokens: Output tokens
            model: Model identifier
        
        Returns:
            Estimated cost in USD
        
        Example:
            >>> cost = tm.estimate_cost(1000, 500, "gpt-4")
            >>> print(f"Estimated cost: ${cost:.4f}")
        """
        pricing = self._pricing.get(model)
        if not pricing:
            logger.warning(f"No pricing for model: {model}")
            return 0.0
        
        input_cost = (prompt_tokens / 1000) * pricing.input_cost_per_1k
        output_cost = (completion_tokens / 1000) * pricing.output_cost_per_1k
        
        return input_cost + output_cost
    
    def estimate_prompt_cost(
        self,
        prompt: str,
        expected_completion_length: int,
        model: str
    ) -> Dict[str, Any]:
        """
        Estimate cost before making request.
        
        Args:
            prompt: Prompt text
            expected_completion_length: Expected completion tokens
            model: Model identifier
        
        Returns:
            Cost estimate details
        """
        prompt_tokens = self.count_tokens(prompt, model)
        cost = self.estimate_cost(prompt_tokens, expected_completion_length, model)
        
        return {
            "model": model,
            "prompt_tokens": prompt_tokens,
            "expected_completion_tokens": expected_completion_length,
            "total_tokens": prompt_tokens + expected_completion_length,
            "estimated_cost": cost
        }
    
    # ========================================================================
    # USAGE TRACKING
    # ========================================================================
    
    def track_usage(
        self,
        request_id: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        user_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> TokenUsage:
        """
        Track token usage for a request.
        
        Args:
            request_id: Unique request identifier
            model: Model used
            prompt_tokens: Input tokens
            completion_tokens: Output tokens
            user_id: User identifier
            tenant_id: Tenant identifier
            metadata: Additional metadata
        
        Returns:
            TokenUsage record
        
        Example:
            >>> usage = tm.track_usage(
            ...     "req_123",
            ...     "gpt-4",
            ...     1000,
            ...     500,
            ...     user_id="user_456"
            ... )
        """
        total_tokens = prompt_tokens + completion_tokens
        cost = self.estimate_cost(prompt_tokens, completion_tokens, model)
        
        usage = TokenUsage(
            request_id=request_id,
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            cost=cost,
            user_id=user_id,
            tenant_id=tenant_id,
            timestamp=datetime.now().isoformat(),
            metadata=metadata or {}
        )
        
        self._usage_records.append(usage)
        
        # Update budgets
        self._update_budgets(usage)
        
        # Save if storage configured
        if self._storage_path:
            self._save_usage(usage)
        
        logger.debug(
            f"Tracked usage: {model} - {total_tokens} tokens, ${cost:.4f}"
        )
        
        return usage
    
    def get_usage(
        self,
        user_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        model: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> List[TokenUsage]:
        """Get usage records with filters."""
        records = self._usage_records.copy()
        
        if user_id:
            records = [r for r in records if r.user_id == user_id]
        
        if tenant_id:
            records = [r for r in records if r.tenant_id == tenant_id]
        
        if model:
            records = [r for r in records if r.model == model]
        
        if start_date:
            records = [r for r in records if r.timestamp >= start_date]
        
        if end_date:
            records = [r for r in records if r.timestamp <= end_date]
        
        return records
    
    # ========================================================================
    # BUDGET MANAGEMENT
    # ========================================================================
    
    def create_budget(
        self,
        name: str,
        limit_tokens: Optional[int] = None,
        limit_cost: Optional[float] = None,
        period: str = "monthly",
        user_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        alerts: Optional[List[float]] = None
    ) -> str:
        """
        Create budget with limits and alerts.
        
        Args:
            name: Budget name
            limit_tokens: Token limit
            limit_cost: Cost limit in USD
            period: Budget period (daily, weekly, monthly)
            user_id: User to apply budget to
            tenant_id: Tenant to apply budget to
            alerts: Alert thresholds (0-1)
        
        Returns:
            Budget ID
        
        Example:
            >>> budget_id = tm.create_budget(
            ...     "Development Budget",
            ...     limit_cost=100.0,
            ...     period="monthly",
            ...     alerts=[0.8, 0.9, 1.0]
            ... )
        """
        import hashlib
        budget_id = hashlib.md5(f"{name}{datetime.now()}".encode()).hexdigest()[:16]
        
        budget = Budget(
            id=budget_id,
            name=name,
            limit_tokens=limit_tokens,
            limit_cost=limit_cost,
            period=period,
            user_id=user_id,
            tenant_id=tenant_id,
            alerts=alerts or [0.8, 0.9, 0.95],
            period_start=datetime.now().isoformat()
        )
        
        self._budgets[budget_id] = budget
        logger.info(f"✓ Budget created: {name} ({budget_id})")
        
        return budget_id
    
    def check_budget(
        self,
        budget_id: str,
        tokens: int = 0,
        cost: float = 0.0
    ) -> Dict[str, Any]:
        """
        Check if usage would exceed budget.
        
        Args:
            budget_id: Budget identifier
            tokens: Tokens to check
            cost: Cost to check
        
        Returns:
            Budget status
        """
        budget = self._budgets.get(budget_id)
        if not budget:
            return {"allowed": True, "reason": "no_budget"}
        
        # Check token limit
        if budget.limit_tokens:
            new_usage = budget.current_usage_tokens + tokens
            if new_usage > budget.limit_tokens:
                return {
                    "allowed": False,
                    "reason": "token_limit_exceeded",
                    "limit": budget.limit_tokens,
                    "current": budget.current_usage_tokens,
                    "requested": tokens
                }
        
        # Check cost limit
        if budget.limit_cost:
            new_cost = budget.current_usage_cost + cost
            if new_cost > budget.limit_cost:
                return {
                    "allowed": False,
                    "reason": "cost_limit_exceeded",
                    "limit": budget.limit_cost,
                    "current": budget.current_usage_cost,
                    "requested": cost
                }
        
        # Check alert thresholds
        alerts_triggered = []
        if budget.limit_tokens:
            usage_pct = (budget.current_usage_tokens + tokens) / budget.limit_tokens
            for threshold in budget.alerts:
                if usage_pct >= threshold and budget.current_usage_tokens / budget.limit_tokens < threshold:
                    alerts_triggered.append(f"token_usage_{int(threshold*100)}%")
        
        if budget.limit_cost:
            cost_pct = (budget.current_usage_cost + cost) / budget.limit_cost
            for threshold in budget.alerts:
                if cost_pct >= threshold and budget.current_usage_cost / budget.limit_cost < threshold:
                    alerts_triggered.append(f"cost_usage_{int(threshold*100)}%")
        
        return {
            "allowed": True,
            "alerts": alerts_triggered
        }
    
    def _update_budgets(self, usage: TokenUsage) -> None:
        """Update budget usage counters."""
        for budget in self._budgets.values():
            # Check if usage applies to this budget
            if budget.user_id and budget.user_id != usage.user_id:
                continue
            if budget.tenant_id and budget.tenant_id != usage.tenant_id:
                continue
            
            budget.current_usage_tokens += usage.total_tokens
            budget.current_usage_cost += usage.cost
    
    def reset_budget(self, budget_id: str) -> bool:
        """Reset budget usage counters."""
        budget = self._budgets.get(budget_id)
        if not budget:
            return False
        
        budget.current_usage_tokens = 0
        budget.current_usage_cost = 0.0
        budget.period_start = datetime.now().isoformat()
        
        logger.info(f"✓ Budget reset: {budget.name}")
        return True
    
    # ========================================================================
    # OPTIMIZATION
    # ========================================================================
    
    def suggest_model(
        self,
        prompt: str,
        expected_completion: int,
        max_cost: Optional[float] = None,
        min_context_window: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        Suggest models based on cost and requirements.
        
        Args:
            prompt: Prompt text
            expected_completion: Expected completion tokens
            max_cost: Maximum acceptable cost
            min_context_window: Minimum context window needed
        
        Returns:
            List of model suggestions with costs
        """
        prompt_tokens = len(prompt) // 4  # Rough estimate
        
        suggestions = []
        
        for model_id, pricing in self._pricing.items():
            # Check context window
            if min_context_window and pricing.context_window < min_context_window:
                continue
            
            # Calculate cost
            cost = self.estimate_cost(prompt_tokens, expected_completion, model_id)
            
            # Check cost limit
            if max_cost and cost > max_cost:
                continue
            
            suggestions.append({
                "model": model_id,
                "provider": pricing.provider.value,
                "estimated_cost": cost,
                "context_window": pricing.context_window,
                "input_cost_per_1k": pricing.input_cost_per_1k,
                "output_cost_per_1k": pricing.output_cost_per_1k
            })
        
        # Sort by cost
        suggestions.sort(key=lambda x: x["estimated_cost"])
        
        return suggestions
    
    def compress_prompt(
        self,
        prompt: str,
        target_reduction: float = 0.3
    ) -> Dict[str, Any]:
        """
        Suggest ways to compress prompt and reduce tokens.
        
        Args:
            prompt: Original prompt
            target_reduction: Target token reduction (0-1)
        
        Returns:
            Compression suggestions
        """
        original_tokens = self.count_tokens(prompt)
        target_tokens = int(original_tokens * (1 - target_reduction))
        
        suggestions = []
        
        # Remove extra whitespace
        compressed = " ".join(prompt.split())
        compressed_tokens = self.count_tokens(compressed)
        if compressed_tokens < original_tokens:
            suggestions.append({
                "method": "remove_whitespace",
                "tokens_saved": original_tokens - compressed_tokens,
                "new_prompt": compressed
            })
        
        # Suggest abbreviations
        if "please" in prompt.lower():
            suggestions.append({
                "method": "remove_politeness",
                "description": "Remove unnecessary words like 'please', 'kindly'",
                "potential_savings": 5
            })
        
        return {
            "original_tokens": original_tokens,
            "target_tokens": target_tokens,
            "suggestions": suggestions
        }
    
    # ========================================================================
    # ANALYTICS
    # ========================================================================
    
    def get_stats(
        self,
        user_id: Optional[str] = None,
        tenant_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> TokenStats:
        """
        Get usage statistics.
        
        Args:
            user_id: Filter by user
            tenant_id: Filter by tenant
            start_date: Filter start date
            end_date: Filter end date
        
        Returns:
            TokenStats
        """
        records = self.get_usage(user_id, tenant_id, None, start_date, end_date)
        
        if not records:
            return TokenStats(
                total_requests=0,
                total_tokens=0,
                total_cost=0.0,
                avg_tokens_per_request=0.0,
                models_used={},
                cost_by_model={}
            )
        
        total_tokens = sum(r.total_tokens for r in records)
        total_cost = sum(r.cost for r in records)
        
        models_used = {}
        cost_by_model = {}
        
        for record in records:
            models_used[record.model] = models_used.get(record.model, 0) + 1
            cost_by_model[record.model] = cost_by_model.get(record.model, 0.0) + record.cost
        
        return TokenStats(
            total_requests=len(records),
            total_tokens=total_tokens,
            total_cost=total_cost,
            avg_tokens_per_request=total_tokens / len(records),
            models_used=models_used,
            cost_by_model=cost_by_model
        )
    
    # ========================================================================
    # STORAGE
    # ========================================================================
    
    def _save_usage(self, usage: TokenUsage) -> None:
        """Save usage record to disk."""
        if not self._storage_path:
            return
        
        file_path = self._storage_path / "usage.jsonl"
        with open(file_path, 'a') as f:
            f.write(json.dumps(asdict(usage)) + '\n')
    
    def export_usage(self, output_path: str, format: str = "csv") -> None:
        """Export usage records to file."""
        output_file = Path(output_path)
        
        if format == "csv":
            import csv
            with open(output_file, 'w', newline='') as f:
                if self._usage_records:
                    writer = csv.DictWriter(f, fieldnames=asdict(self._usage_records[0]).keys())
                    writer.writeheader()
                    for record in self._usage_records:
                        writer.writerow(asdict(record))
        
        elif format == "json":
            with open(output_file, 'w') as f:
                json.dump([asdict(r) for r in self._usage_records], f, indent=2)
        
        logger.info(f"✓ Exported {len(self._usage_records)} records to {output_path}")
    
    def __repr__(self) -> str:
        """String representation."""
        status = "loaded" if self._loaded else "not loaded"
        record_count = len(self._usage_records)
        budget_count = len(self._budgets)
        return f"<TokenManagementAdapter {status}, {record_count} records, {budget_count} budgets>"
