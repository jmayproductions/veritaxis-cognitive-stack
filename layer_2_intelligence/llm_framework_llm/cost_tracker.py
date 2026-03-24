"""
Cost Tracker - Budget Management and Usage Analytics.

Tracks LLM usage costs across providers with:
- Real-time budget monitoring
- Daily/monthly limits with alerts
- Detailed usage analytics
- Cost optimization insights

Extracted from: llm_logic/cost_tracker.py, llm_logic/cost_optimization.py
"""

from __future__ import annotations

import asyncio
import logging
import sqlite3
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class AlertLevel(Enum):
    """Budget alert severity levels."""
    
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class BudgetAlert:
    """Budget alert notification."""
    
    level: AlertLevel
    message: str
    current_spend: float
    limit: float
    percentage: float
    timestamp: float = field(default_factory=time.time)


@dataclass
class UsageRecord:
    """Single usage record."""
    
    timestamp: float
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    cost: float
    request_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class UsageStats:
    """Aggregated usage statistics."""
    
    period: str  # "daily", "monthly", "all_time"
    total_cost: float
    total_requests: int
    total_prompt_tokens: int
    total_completion_tokens: int
    by_provider: Dict[str, float] = field(default_factory=dict)
    by_model: Dict[str, float] = field(default_factory=dict)
    start_time: Optional[float] = None
    end_time: Optional[float] = None


class CostTracker:
    """
    Track and manage LLM usage costs.
    
    Features:
    - Real-time cost tracking per request
    - Daily and monthly budget limits
    - Alert callbacks when approaching limits
    - Persistent storage with SQLite
    - Detailed analytics and reporting
    
    Example:
        tracker = CostTracker(
            daily_limit=10.0,
            monthly_limit=100.0,
        )
        
        await tracker.record_usage(
            provider="openai",
            model="gpt-4o-mini",
            prompt_tokens=1000,
            completion_tokens=500,
            cost=0.002,
        )
        
        stats = await tracker.get_stats()
        print(f"Today's spend: ${stats['daily']['total_cost']:.2f}")
    """
    
    def __init__(
        self,
        daily_limit: Optional[float] = None,
        monthly_limit: Optional[float] = None,
        alert_threshold: float = 0.8,
        db_path: Optional[Path] = None,
        alert_callback: Optional[Callable[[BudgetAlert], None]] = None,
    ):
        self.daily_limit = daily_limit
        self.monthly_limit = monthly_limit
        self.alert_threshold = alert_threshold
        self.alert_callback = alert_callback
        
        # In-memory cache for fast access
        self._daily_cache: Dict[str, float] = {}  # date -> cost
        self._monthly_cache: Dict[str, float] = {}  # month -> cost
        
        # SQLite storage
        self.db_path = db_path or Path("llm_usage.db")
        self._init_db()
        
        # Alert tracking to avoid duplicate alerts
        self._alerts_sent: set = set()
        
        logger.info(
            f"Cost tracker initialized. "
            f"Daily limit: ${daily_limit}, Monthly limit: ${monthly_limit}"
        )
    
    def _init_db(self) -> None:
        """Initialize SQLite database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                provider TEXT NOT NULL,
                model TEXT NOT NULL,
                prompt_tokens INTEGER NOT NULL,
                completion_tokens INTEGER NOT NULL,
                cost REAL NOT NULL,
                request_id TEXT,
                metadata TEXT,
                date TEXT NOT NULL,
                month TEXT NOT NULL
            )
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_date ON usage(date)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_month ON usage(month)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_provider ON usage(provider)
        """)
        
        conn.commit()
        conn.close()
    
    async def record_usage(
        self,
        provider: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        cost: float,
        request_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Record a usage event.
        
        Args:
            provider: Provider name (openai, anthropic, etc.)
            model: Model identifier
            prompt_tokens: Number of input tokens
            completion_tokens: Number of output tokens
            cost: Calculated cost in USD
            request_id: Optional request identifier
            metadata: Optional additional metadata
        """
        timestamp = time.time()
        date_str = datetime.now().strftime("%Y-%m-%d")
        month_str = datetime.now().strftime("%Y-%m")
        
        # Update caches
        self._daily_cache[date_str] = self._daily_cache.get(date_str, 0) + cost
        self._monthly_cache[month_str] = self._monthly_cache.get(month_str, 0) + cost
        
        # Store in database (run in thread pool to not block)
        await asyncio.get_event_loop().run_in_executor(
            None,
            self._store_usage,
            timestamp,
            provider,
            model,
            prompt_tokens,
            completion_tokens,
            cost,
            request_id,
            metadata,
            date_str,
            month_str,
        )
        
        # Check budget alerts
        await self._check_alerts()
    
    def _store_usage(
        self,
        timestamp: float,
        provider: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        cost: float,
        request_id: Optional[str],
        metadata: Optional[Dict[str, Any]],
        date_str: str,
        month_str: str,
    ) -> None:
        """Store usage record in database."""
        import json
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO usage (
                timestamp, provider, model, prompt_tokens, completion_tokens,
                cost, request_id, metadata, date, month
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            timestamp,
            provider,
            model,
            prompt_tokens,
            completion_tokens,
            cost,
            request_id,
            json.dumps(metadata) if metadata else None,
            date_str,
            month_str,
        ))
        
        conn.commit()
        conn.close()
    
    async def _check_alerts(self) -> None:
        """Check and trigger budget alerts if needed."""
        alerts = []
        today = datetime.now().strftime("%Y-%m-%d")
        month = datetime.now().strftime("%Y-%m")
        
        # Daily limit check
        if self.daily_limit:
            daily_spend = self._daily_cache.get(today, 0)
            daily_pct = daily_spend / self.daily_limit
            
            if daily_pct >= 1.0:
                alert_key = f"daily_exceeded_{today}"
                if alert_key not in self._alerts_sent:
                    alerts.append(BudgetAlert(
                        level=AlertLevel.CRITICAL,
                        message=f"Daily budget EXCEEDED: ${daily_spend:.2f} / ${self.daily_limit:.2f}",
                        current_spend=daily_spend,
                        limit=self.daily_limit,
                        percentage=daily_pct,
                    ))
                    self._alerts_sent.add(alert_key)
            elif daily_pct >= self.alert_threshold:
                alert_key = f"daily_warning_{today}"
                if alert_key not in self._alerts_sent:
                    alerts.append(BudgetAlert(
                        level=AlertLevel.WARNING,
                        message=f"Daily budget at {daily_pct*100:.0f}%: ${daily_spend:.2f} / ${self.daily_limit:.2f}",
                        current_spend=daily_spend,
                        limit=self.daily_limit,
                        percentage=daily_pct,
                    ))
                    self._alerts_sent.add(alert_key)
        
        # Monthly limit check
        if self.monthly_limit:
            monthly_spend = self._monthly_cache.get(month, 0)
            monthly_pct = monthly_spend / self.monthly_limit
            
            if monthly_pct >= 1.0:
                alert_key = f"monthly_exceeded_{month}"
                if alert_key not in self._alerts_sent:
                    alerts.append(BudgetAlert(
                        level=AlertLevel.CRITICAL,
                        message=f"Monthly budget EXCEEDED: ${monthly_spend:.2f} / ${self.monthly_limit:.2f}",
                        current_spend=monthly_spend,
                        limit=self.monthly_limit,
                        percentage=monthly_pct,
                    ))
                    self._alerts_sent.add(alert_key)
            elif monthly_pct >= self.alert_threshold:
                alert_key = f"monthly_warning_{month}"
                if alert_key not in self._alerts_sent:
                    alerts.append(BudgetAlert(
                        level=AlertLevel.WARNING,
                        message=f"Monthly budget at {monthly_pct*100:.0f}%: ${monthly_spend:.2f} / ${self.monthly_limit:.2f}",
                        current_spend=monthly_spend,
                        limit=self.monthly_limit,
                        percentage=monthly_pct,
                    ))
                    self._alerts_sent.add(alert_key)
        
        # Trigger callbacks
        for alert in alerts:
            logger.warning(f"Budget Alert: {alert.message}")
            if self.alert_callback:
                self.alert_callback(alert)
    
    async def can_afford(self, estimated_cost: float) -> bool:
        """
        Check if estimated cost is within budget.
        
        Args:
            estimated_cost: Estimated cost of upcoming request
        
        Returns:
            True if within budget, False otherwise
        """
        today = datetime.now().strftime("%Y-%m-%d")
        month = datetime.now().strftime("%Y-%m")
        
        if self.daily_limit:
            daily_spend = self._daily_cache.get(today, 0)
            if daily_spend + estimated_cost > self.daily_limit:
                return False
        
        if self.monthly_limit:
            monthly_spend = self._monthly_cache.get(month, 0)
            if monthly_spend + estimated_cost > self.monthly_limit:
                return False
        
        return True
    
    async def get_stats(self) -> Dict[str, Any]:
        """
        Get comprehensive usage statistics.
        
        Returns:
            Dict with daily, monthly, and all-time stats
        """
        today = datetime.now().strftime("%Y-%m-%d")
        month = datetime.now().strftime("%Y-%m")
        
        # Get from database
        daily_stats = await self._get_period_stats(date=today)
        monthly_stats = await self._get_period_stats(month=month)
        all_time_stats = await self._get_period_stats()
        
        return {
            "tracking_enabled": True,
            "daily": {
                "total_cost": daily_stats.total_cost,
                "total_requests": daily_stats.total_requests,
                "total_tokens": daily_stats.total_prompt_tokens + daily_stats.total_completion_tokens,
                "limit": self.daily_limit,
                "remaining": (self.daily_limit - daily_stats.total_cost) if self.daily_limit else None,
                "by_provider": daily_stats.by_provider,
                "by_model": daily_stats.by_model,
            },
            "monthly": {
                "total_cost": monthly_stats.total_cost,
                "total_requests": monthly_stats.total_requests,
                "total_tokens": monthly_stats.total_prompt_tokens + monthly_stats.total_completion_tokens,
                "limit": self.monthly_limit,
                "remaining": (self.monthly_limit - monthly_stats.total_cost) if self.monthly_limit else None,
                "by_provider": monthly_stats.by_provider,
                "by_model": monthly_stats.by_model,
            },
            "all_time": {
                "total_cost": all_time_stats.total_cost,
                "total_requests": all_time_stats.total_requests,
                "total_tokens": all_time_stats.total_prompt_tokens + all_time_stats.total_completion_tokens,
                "by_provider": all_time_stats.by_provider,
                "by_model": all_time_stats.by_model,
            },
        }
    
    async def _get_period_stats(
        self,
        date: Optional[str] = None,
        month: Optional[str] = None,
    ) -> UsageStats:
        """Get stats for a specific period."""
        return await asyncio.get_event_loop().run_in_executor(
            None,
            self._query_stats,
            date,
            month,
        )
    
    def _query_stats(
        self,
        date: Optional[str] = None,
        month: Optional[str] = None,
    ) -> UsageStats:
        """Query stats from database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Build query
        where_clause = ""
        params = []
        if date:
            where_clause = "WHERE date = ?"
            params = [date]
        elif month:
            where_clause = "WHERE month = ?"
            params = [month]
        
        # Total stats
        cursor.execute(f"""
            SELECT 
                COUNT(*) as total_requests,
                COALESCE(SUM(cost), 0) as total_cost,
                COALESCE(SUM(prompt_tokens), 0) as total_prompt_tokens,
                COALESCE(SUM(completion_tokens), 0) as total_completion_tokens
            FROM usage {where_clause}
        """, params)
        
        row = cursor.fetchone()
        total_requests = row[0]
        total_cost = row[1]
        total_prompt_tokens = row[2]
        total_completion_tokens = row[3]
        
        # By provider
        cursor.execute(f"""
            SELECT provider, SUM(cost) as cost
            FROM usage {where_clause}
            GROUP BY provider
        """, params)
        by_provider = {row[0]: row[1] for row in cursor.fetchall()}
        
        # By model
        cursor.execute(f"""
            SELECT model, SUM(cost) as cost
            FROM usage {where_clause}
            GROUP BY model
        """, params)
        by_model = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        
        period = "daily" if date else ("monthly" if month else "all_time")
        
        return UsageStats(
            period=period,
            total_cost=total_cost,
            total_requests=total_requests,
            total_prompt_tokens=total_prompt_tokens,
            total_completion_tokens=total_completion_tokens,
            by_provider=by_provider,
            by_model=by_model,
        )
    
    async def get_usage_history(
        self,
        days: int = 30,
    ) -> List[Dict[str, Any]]:
        """
        Get daily usage history.
        
        Args:
            days: Number of days to retrieve
        
        Returns:
            List of daily usage records
        """
        return await asyncio.get_event_loop().run_in_executor(
            None,
            self._query_history,
            days,
        )
    
    def _query_history(self, days: int) -> List[Dict[str, Any]]:
        """Query usage history from database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        
        cursor.execute("""
            SELECT 
                date,
                COUNT(*) as requests,
                SUM(cost) as cost,
                SUM(prompt_tokens) as prompt_tokens,
                SUM(completion_tokens) as completion_tokens
            FROM usage
            WHERE date >= ?
            GROUP BY date
            ORDER BY date DESC
        """, [start_date])
        
        history = []
        for row in cursor.fetchall():
            history.append({
                "date": row[0],
                "requests": row[1],
                "cost": row[2],
                "prompt_tokens": row[3],
                "completion_tokens": row[4],
            })
        
        conn.close()
        return history
    
    async def get_optimization_suggestions(self) -> List[str]:
        """
        Analyze usage and provide cost optimization suggestions.
        
        Returns:
            List of optimization suggestions
        """
        stats = await self.get_stats()
        suggestions = []
        
        monthly = stats.get("monthly", {})
        by_model = monthly.get("by_model", {})
        
        # Check for expensive model usage
        expensive_models = ["gpt-4o", "claude-3-5-sonnet-20241022", "gemini-1.5-pro"]
        for model, cost in by_model.items():
            if any(exp in model for exp in expensive_models) and cost > 10:
                suggestions.append(
                    f"Consider using smaller models for simple tasks. "
                    f"${cost:.2f} spent on {model} this month."
                )
        
        # Check token efficiency
        total_tokens = monthly.get("total_tokens", 0)
        total_requests = monthly.get("total_requests", 1)
        avg_tokens = total_tokens / total_requests if total_requests > 0 else 0
        
        if avg_tokens > 5000:
            suggestions.append(
                f"Average request uses {avg_tokens:.0f} tokens. "
                "Consider prompt optimization to reduce token usage."
            )
        
        # Check for unused budget
        limit = monthly.get("limit")
        remaining = monthly.get("remaining")
        if limit and remaining and remaining > limit * 0.5:
            suggestions.append(
                f"Only using {((limit-remaining)/limit)*100:.0f}% of monthly budget. "
                "Consider running more experiments or reducing budget limit."
            )
        
        if not suggestions:
            suggestions.append("Usage looks efficient! No immediate optimizations needed.")
        
        return suggestions


__all__ = [
    "CostTracker",
    "BudgetAlert",
    "AlertLevel",
    "UsageRecord",
    "UsageStats",
]
