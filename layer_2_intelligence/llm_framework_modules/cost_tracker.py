"""
Real-Time Cost Tracker - LLM usage cost monitoring and budgeting

Provides comprehensive cost tracking:
- Per-query cost tracking across all providers
- Budget alerts and thresholds
- Cost attribution by user/project/model
- SQLite database persistence
- Cost reports and analytics
- Budget forecasting

Based on: The LLM Mesh - Cost Reporting and Management
"""

import sqlite3
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path

logger = logging.getLogger(__name__)


class BudgetPeriod(Enum):
    """Budget period types"""
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"


class AlertLevel(Enum):
    """Budget alert levels"""
    INFO = "info"           # 50% of budget
    WARNING = "warning"     # 75% of budget
    CRITICAL = "critical"   # 90% of budget
    EXCEEDED = "exceeded"   # 100%+ of budget


@dataclass
class CostRecord:
    """Individual cost record for a query"""
    record_id: Optional[int] = None
    timestamp: datetime = field(default_factory=datetime.now)
    model: str = ""
    provider: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    cost: float = 0.0
    user_id: Optional[str] = None
    project_id: Optional[str] = None
    session_id: Optional[str] = None
    latency_ms: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['timestamp'] = self.timestamp.isoformat()
        data['metadata'] = json.dumps(self.metadata)
        return data


@dataclass
class BudgetAlert:
    """Budget threshold alert"""
    alert_id: Optional[int] = None
    timestamp: datetime = field(default_factory=datetime.now)
    period: BudgetPeriod = BudgetPeriod.DAILY
    budget_limit: float = 0.0
    current_spend: float = 0.0
    percentage_used: float = 0.0
    level: AlertLevel = AlertLevel.INFO
    triggered_by: Optional[str] = None  # user_id, project_id, or "global"
    message: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "alert_id": self.alert_id,
            "timestamp": self.timestamp.isoformat(),
            "period": self.period.value,
            "budget_limit": self.budget_limit,
            "current_spend": self.current_spend,
            "percentage_used": self.percentage_used,
            "level": self.level.value,
            "triggered_by": self.triggered_by,
            "message": self.message
        }


@dataclass
class CostReport:
    """Cost report for a time period"""
    start_date: datetime
    end_date: datetime
    total_cost: float
    total_queries: int
    total_tokens: int
    avg_cost_per_query: float
    breakdown_by_model: Dict[str, float]
    breakdown_by_provider: Dict[str, float]
    breakdown_by_user: Dict[str, float]
    breakdown_by_project: Dict[str, float]
    top_users: List[Tuple[str, float]]
    top_projects: List[Tuple[str, float]]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "start_date": self.start_date.isoformat(),
            "end_date": self.end_date.isoformat(),
            "total_cost": self.total_cost,
            "total_queries": self.total_queries,
            "total_tokens": self.total_tokens,
            "avg_cost_per_query": self.avg_cost_per_query,
            "breakdown_by_model": self.breakdown_by_model,
            "breakdown_by_provider": self.breakdown_by_provider,
            "breakdown_by_user": self.breakdown_by_user,
            "breakdown_by_project": self.breakdown_by_project,
            "top_users": self.top_users,
            "top_projects": self.top_projects
        }


class CostTracker:
    """
    Real-time cost tracking with database persistence
    
    Features:
    - SQLite database for persistence
    - Per-query cost recording
    - Budget alerts and monitoring
    - Cost reports and analytics
    - Attribution by user/project/model
    """
    
    def __init__(self, db_path: str = "llm_costs.db"):
        self.db_path = db_path
        self._init_database()
        
        # Budget thresholds
        self.budgets: Dict[str, Dict[BudgetPeriod, float]] = {}
        self.default_budgets = {
            BudgetPeriod.HOURLY: 10.0,
            BudgetPeriod.DAILY: 100.0,
            BudgetPeriod.WEEKLY: 500.0,
            BudgetPeriod.MONTHLY: 2000.0
        }
        
        # Alert callbacks
        self.alert_callbacks: List[callable] = []
    
    def _init_database(self):
        """Initialize SQLite database with tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Cost records table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cost_records (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                model TEXT NOT NULL,
                provider TEXT NOT NULL,
                input_tokens INTEGER NOT NULL,
                output_tokens INTEGER NOT NULL,
                total_tokens INTEGER NOT NULL,
                cost REAL NOT NULL,
                user_id TEXT,
                project_id TEXT,
                session_id TEXT,
                latency_ms REAL,
                metadata TEXT
            )
        """)
        
        # Budget alerts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS budget_alerts (
                alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                period TEXT NOT NULL,
                budget_limit REAL NOT NULL,
                current_spend REAL NOT NULL,
                percentage_used REAL NOT NULL,
                level TEXT NOT NULL,
                triggered_by TEXT,
                message TEXT
            )
        """)
        
        # Create indexes for common queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_timestamp 
            ON cost_records(timestamp)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_user_id 
            ON cost_records(user_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_project_id 
            ON cost_records(project_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_model 
            ON cost_records(model)
        """)
        
        conn.commit()
        conn.close()
        
        logger.info(f"Initialized cost tracker database: {self.db_path}")
    
    def track_query_cost(
        self,
        model: str,
        provider: str,
        input_tokens: int,
        output_tokens: int,
        cost: float,
        user_id: Optional[str] = None,
        project_id: Optional[str] = None,
        session_id: Optional[str] = None,
        latency_ms: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> CostRecord:
        """
        Track cost for a single query
        
        Args:
            model: Model identifier
            provider: Provider name
            input_tokens: Input token count
            output_tokens: Output token count
            cost: Total cost in USD
            user_id: User identifier (optional)
            project_id: Project identifier (optional)
            session_id: Session identifier (optional)
            latency_ms: Query latency in ms (optional)
            metadata: Additional metadata (optional)
        
        Returns:
            CostRecord with record_id
        """
        record = CostRecord(
            timestamp=datetime.now(),
            model=model,
            provider=provider,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens,
            cost=cost,
            user_id=user_id,
            project_id=project_id,
            session_id=session_id,
            latency_ms=latency_ms,
            metadata=metadata or {}
        )
        
        # Insert into database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO cost_records 
            (timestamp, model, provider, input_tokens, output_tokens, 
             total_tokens, cost, user_id, project_id, session_id, latency_ms, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record.timestamp.isoformat(),
            record.model,
            record.provider,
            record.input_tokens,
            record.output_tokens,
            record.total_tokens,
            record.cost,
            record.user_id,
            record.project_id,
            record.session_id,
            record.latency_ms,
            json.dumps(record.metadata)
        ))
        
        record.record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Check budget alerts
        self._check_budget_alerts(cost, user_id, project_id)
        
        logger.info(f"Tracked cost: ${cost:.4f} for {model} (user: {user_id}, project: {project_id})")
        
        return record
    
    def set_budget(
        self,
        period: BudgetPeriod,
        amount: float,
        scope: str = "global",  # "global", user_id, or project_id
    ):
        """
        Set budget threshold
        
        Args:
            period: Budget period (hourly, daily, weekly, monthly)
            amount: Budget amount in USD
            scope: Budget scope (global, user_id, or project_id)
        """
        if scope not in self.budgets:
            self.budgets[scope] = {}
        
        self.budgets[scope][period] = amount
        logger.info(f"Set {period.value} budget for {scope}: ${amount:.2f}")
    
    def get_current_spend(
        self,
        period: BudgetPeriod,
        scope: str = "global",
        user_id: Optional[str] = None,
        project_id: Optional[str] = None
    ) -> float:
        """
        Get current spend for a period
        
        Args:
            period: Budget period
            scope: Budget scope
            user_id: Filter by user (optional)
            project_id: Filter by project (optional)
        
        Returns:
            Current spend in USD
        """
        # Calculate time range
        now = datetime.now()
        if period == BudgetPeriod.HOURLY:
            start_time = now.replace(minute=0, second=0, microsecond=0)
        elif period == BudgetPeriod.DAILY:
            start_time = now.replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == BudgetPeriod.WEEKLY:
            start_time = now - timedelta(days=now.weekday())
            start_time = start_time.replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == BudgetPeriod.MONTHLY:
            start_time = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        else:
            start_time = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
        
        # Query database
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT SUM(cost) FROM cost_records WHERE timestamp >= ?"
        params = [start_time.isoformat()]
        
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        
        if project_id:
            query += " AND project_id = ?"
            params.append(project_id)
        
        cursor.execute(query, params)
        result = cursor.fetchone()[0]
        conn.close()
        
        return result or 0.0
    
    def _check_budget_alerts(
        self,
        new_cost: float,
        user_id: Optional[str] = None,
        project_id: Optional[str] = None
    ):
        """Check if budget thresholds are exceeded"""
        
        # Check global budgets
        for period, limit in self.default_budgets.items():
            current = self.get_current_spend(period, "global")
            percentage = (current / limit) * 100 if limit > 0 else 0
            
            # Determine alert level
            if percentage >= 100:
                level = AlertLevel.EXCEEDED
            elif percentage >= 90:
                level = AlertLevel.CRITICAL
            elif percentage >= 75:
                level = AlertLevel.WARNING
            elif percentage >= 50:
                level = AlertLevel.INFO
            else:
                continue  # No alert needed
            
            # Create alert
            alert = BudgetAlert(
                timestamp=datetime.now(),
                period=period,
                budget_limit=limit,
                current_spend=current,
                percentage_used=percentage,
                level=level,
                triggered_by="global",
                message=f"Global {period.value} budget at {percentage:.1f}% (${current:.2f}/${limit:.2f})"
            )
            
            self._save_alert(alert)
            self._trigger_alert_callbacks(alert)
    
    def _save_alert(self, alert: BudgetAlert):
        """Save alert to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO budget_alerts 
            (timestamp, period, budget_limit, current_spend, percentage_used, 
             level, triggered_by, message)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            alert.timestamp.isoformat(),
            alert.period.value,
            alert.budget_limit,
            alert.current_spend,
            alert.percentage_used,
            alert.level.value,
            alert.triggered_by,
            alert.message
        ))
        
        alert.alert_id = cursor.lastrowid
        conn.commit()
        conn.close()
    
    def _trigger_alert_callbacks(self, alert: BudgetAlert):
        """Trigger registered alert callbacks"""
        for callback in self.alert_callbacks:
            try:
                callback(alert)
            except Exception as e:
                logger.error(f"Error in alert callback: {e}")
    
    def register_alert_callback(self, callback: callable):
        """Register callback for budget alerts"""
        self.alert_callbacks.append(callback)
    
    def generate_report(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        group_by: str = "model"  # model, provider, user, project
    ) -> CostReport:
        """
        Generate cost report for time period
        
        Args:
            start_date: Start of report period (default: 30 days ago)
            end_date: End of report period (default: now)
            group_by: Primary grouping dimension
        
        Returns:
            CostReport with analytics
        """
        if not end_date:
            end_date = datetime.now()
        if not start_date:
            start_date = end_date - timedelta(days=30)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get total metrics
        cursor.execute("""
            SELECT 
                SUM(cost) as total_cost,
                COUNT(*) as total_queries,
                SUM(total_tokens) as total_tokens
            FROM cost_records
            WHERE timestamp >= ? AND timestamp <= ?
        """, (start_date.isoformat(), end_date.isoformat()))
        
        total_cost, total_queries, total_tokens = cursor.fetchone()
        total_cost = total_cost or 0.0
        total_queries = total_queries or 0
        total_tokens = total_tokens or 0
        
        avg_cost_per_query = total_cost / total_queries if total_queries > 0 else 0
        
        # Breakdown by model
        cursor.execute("""
            SELECT model, SUM(cost)
            FROM cost_records
            WHERE timestamp >= ? AND timestamp <= ?
            GROUP BY model
        """, (start_date.isoformat(), end_date.isoformat()))
        breakdown_by_model = dict(cursor.fetchall())
        
        # Breakdown by provider
        cursor.execute("""
            SELECT provider, SUM(cost)
            FROM cost_records
            WHERE timestamp >= ? AND timestamp <= ?
            GROUP BY provider
        """, (start_date.isoformat(), end_date.isoformat()))
        breakdown_by_provider = dict(cursor.fetchall())
        
        # Breakdown by user
        cursor.execute("""
            SELECT COALESCE(user_id, 'unknown'), SUM(cost)
            FROM cost_records
            WHERE timestamp >= ? AND timestamp <= ?
            GROUP BY user_id
        """, (start_date.isoformat(), end_date.isoformat()))
        breakdown_by_user = dict(cursor.fetchall())
        
        # Breakdown by project
        cursor.execute("""
            SELECT COALESCE(project_id, 'unknown'), SUM(cost)
            FROM cost_records
            WHERE timestamp >= ? AND timestamp <= ?
            GROUP BY project_id
        """, (start_date.isoformat(), end_date.isoformat()))
        breakdown_by_project = dict(cursor.fetchall())
        
        # Top users
        cursor.execute("""
            SELECT user_id, SUM(cost)
            FROM cost_records
            WHERE timestamp >= ? AND timestamp <= ? AND user_id IS NOT NULL
            GROUP BY user_id
            ORDER BY SUM(cost) DESC
            LIMIT 10
        """, (start_date.isoformat(), end_date.isoformat()))
        top_users = cursor.fetchall()
        
        # Top projects
        cursor.execute("""
            SELECT project_id, SUM(cost)
            FROM cost_records
            WHERE timestamp >= ? AND timestamp <= ? AND project_id IS NOT NULL
            GROUP BY project_id
            ORDER BY SUM(cost) DESC
            LIMIT 10
        """, (start_date.isoformat(), end_date.isoformat()))
        top_projects = cursor.fetchall()
        
        conn.close()
        
        return CostReport(
            start_date=start_date,
            end_date=end_date,
            total_cost=total_cost,
            total_queries=total_queries,
            total_tokens=total_tokens,
            avg_cost_per_query=avg_cost_per_query,
            breakdown_by_model=breakdown_by_model,
            breakdown_by_provider=breakdown_by_provider,
            breakdown_by_user=breakdown_by_user,
            breakdown_by_project=breakdown_by_project,
            top_users=top_users,
            top_projects=top_projects
        )
    
    def get_recent_alerts(self, limit: int = 10) -> List[BudgetAlert]:
        """Get recent budget alerts"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT alert_id, timestamp, period, budget_limit, current_spend,
                   percentage_used, level, triggered_by, message
            FROM budget_alerts
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        
        alerts = []
        for row in cursor.fetchall():
            alert = BudgetAlert(
                alert_id=row[0],
                timestamp=datetime.fromisoformat(row[1]),
                period=BudgetPeriod(row[2]),
                budget_limit=row[3],
                current_spend=row[4],
                percentage_used=row[5],
                level=AlertLevel(row[6]),
                triggered_by=row[7],
                message=row[8]
            )
            alerts.append(alert)
        
        conn.close()
        return alerts
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total records
        cursor.execute("SELECT COUNT(*) FROM cost_records")
        total_records = cursor.fetchone()[0]
        
        # Total cost
        cursor.execute("SELECT SUM(cost) FROM cost_records")
        total_cost = cursor.fetchone()[0] or 0.0
        
        # Total tokens
        cursor.execute("SELECT SUM(total_tokens) FROM cost_records")
        total_tokens = cursor.fetchone()[0] or 0
        
        conn.close()
        
        return {
            "total_records": total_records,
            "total_cost": total_cost,
            "total_tokens": total_tokens,
            "database_path": self.db_path
        }


# Example usage
if __name__ == "__main__":
    print("="*80)
    print("COST TRACKER - EXAMPLES")
    print("="*80)
    
    # Initialize tracker
    tracker = CostTracker("example_costs.db")
    
    # Set budgets
    tracker.set_budget(BudgetPeriod.DAILY, 10.0, "global")
    tracker.set_budget(BudgetPeriod.WEEKLY, 50.0, "global")
    
    # Register alert callback
    def alert_handler(alert: BudgetAlert):
        print(f"\n🚨 BUDGET ALERT: {alert.message}")
    
    tracker.register_alert_callback(alert_handler)
    
    # Track some queries
    print("\n--- Tracking Sample Queries ---")
    
    records = [
        tracker.track_query_cost("gpt-4-turbo-1106", "openai", 1000, 500, 0.025, user_id="user1", project_id="project_a"),
        tracker.track_query_cost("claude-3-sonnet-20240229", "anthropic", 2000, 1000, 0.021, user_id="user1", project_id="project_a"),
        tracker.track_query_cost("gemini-pro", "google", 1500, 500, 0.0008, user_id="user2", project_id="project_b"),
        tracker.track_query_cost("gpt-3.5-turbo", "openai", 500, 300, 0.0008, user_id="user2", project_id="project_b"),
        tracker.track_query_cost("claude-3-haiku-20240307", "anthropic", 800, 400, 0.0005, user_id="user3", project_id="project_a"),
    ]
    
    for record in records:
        print(f"  Tracked: {record.model} - ${record.cost:.4f}")
    
    # Get current spend
    print("\n--- Current Spend ---")
    daily_spend = tracker.get_current_spend(BudgetPeriod.DAILY)
    print(f"Daily spend: ${daily_spend:.4f}")
    
    # Generate report
    print("\n--- Cost Report (Last 30 Days) ---")
    report = tracker.generate_report()
    
    print(f"Total cost: ${report.total_cost:.4f}")
    print(f"Total queries: {report.total_queries}")
    print(f"Total tokens: {report.total_tokens:,}")
    print(f"Avg cost per query: ${report.avg_cost_per_query:.4f}")
    
    print("\nBreakdown by Model:")
    for model, cost in sorted(report.breakdown_by_model.items(), key=lambda x: x[1], reverse=True):
        print(f"  {model}: ${cost:.4f}")
    
    print("\nBreakdown by Provider:")
    for provider, cost in sorted(report.breakdown_by_provider.items(), key=lambda x: x[1], reverse=True):
        print(f"  {provider}: ${cost:.4f}")
    
    print("\nTop Users:")
    for user, cost in report.top_users[:5]:
        print(f"  {user}: ${cost:.4f}")
    
    print("\nTop Projects:")
    for project, cost in report.top_projects[:5]:
        print(f"  {project}: ${cost:.4f}")
    
    # Statistics
    print("\n--- Overall Statistics ---")
    stats = tracker.get_statistics()
    print(f"Total records: {stats['total_records']}")
    print(f"Total cost: ${stats['total_cost']:.4f}")
    print(f"Total tokens: {stats['total_tokens']:,}")
    print(f"Database: {stats['database_path']}")
    
    # Clean up example database
    import os
    if os.path.exists("example_costs.db"):
        os.remove("example_costs.db")
        print("\n✅ Cleaned up example database")
