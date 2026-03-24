# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Trust Dashboard
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

from ..trust_engine.trust_scoring import TrustDimension, TrustScore


@dataclass
class TrustHistoryEntry:
    """Historical trust score entry."""
    timestamp: datetime
    overall_score: float
    grade: str
    dimensions: Dict[str, float]


class TrustDashboard:
    """
    Dashboard for trust score visualization.
    
    Provides real-time trust monitoring, trends,
    and alerting capabilities.
    """
    
    def __init__(self):
        self._history: List[TrustHistoryEntry] = []
        self._alerts: List[Dict[str, Any]] = []
        self._thresholds: Dict[str, float] = {
            "critical": 0.3,
            "warning": 0.6,
            "good": 0.8,
        }
    
    def record_score(self, score: TrustScore) -> None:
        """Record a trust score for history tracking."""
        entry = TrustHistoryEntry(
            timestamp=datetime.now(),
            overall_score=score.overall,
            grade=score.grade,
            dimensions={
                dim.value: score.dimensions.get(dim, 0.0)
                for dim in TrustDimension
            },
        )
        self._history.append(entry)
        
        # Check for alerts
        self._check_alerts(score)
    
    def _check_alerts(self, score: TrustScore) -> None:
        """Check score against thresholds and generate alerts."""
        if score.overall < self._thresholds["critical"]:
            self._alerts.append({
                "level": "CRITICAL",
                "message": f"Trust score critically low: {score.overall:.2%}",
                "timestamp": datetime.now(),
                "score": score.overall,
            })
        elif score.overall < self._thresholds["warning"]:
            self._alerts.append({
                "level": "WARNING",
                "message": f"Trust score below threshold: {score.overall:.2%}",
                "timestamp": datetime.now(),
                "score": score.overall,
            })
        
        # Check individual dimensions
        for dim, value in score.dimensions.items():
            if value < self._thresholds["critical"]:
                self._alerts.append({
                    "level": "WARNING",
                    "message": f"Low trust in {dim.value}: {value:.2%}",
                    "timestamp": datetime.now(),
                    "dimension": dim.value,
                    "score": value,
                })
    
    def get_current_score(self) -> Optional[TrustHistoryEntry]:
        """Get the most recent trust score."""
        return self._history[-1] if self._history else None
    
    def get_trend(self, last_n: int = 10) -> Dict[str, Any]:
        """Calculate trust score trend."""
        if len(self._history) < 2:
            return {"trend": "stable", "change": 0.0}
        
        recent = self._history[-last_n:]
        
        if len(recent) < 2:
            return {"trend": "stable", "change": 0.0}
        
        first_score = recent[0].overall_score
        last_score = recent[-1].overall_score
        change = last_score - first_score
        
        if abs(change) < 0.02:
            trend = "stable"
        elif change > 0:
            trend = "improving"
        else:
            trend = "declining"
        
        return {
            "trend": trend,
            "change": change,
            "first": first_score,
            "last": last_score,
            "samples": len(recent),
        }
    
    def get_dimension_breakdown(self) -> Dict[str, float]:
        """Get current dimension breakdown."""
        current = self.get_current_score()
        
        if not current:
            return {}
        
        return current.dimensions.copy()
    
    def get_alerts(
        self,
        level: Optional[str] = None,
        since: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """Get alerts, optionally filtered."""
        alerts = self._alerts.copy()
        
        if level:
            alerts = [a for a in alerts if a["level"] == level]
        
        if since:
            alerts = [a for a in alerts if a["timestamp"] >= since]
        
        return alerts
    
    def clear_alerts(self) -> int:
        """Clear all alerts."""
        count = len(self._alerts)
        self._alerts.clear()
        return count
    
    def set_thresholds(
        self,
        critical: Optional[float] = None,
        warning: Optional[float] = None,
        good: Optional[float] = None,
    ) -> None:
        """Configure alert thresholds."""
        if critical is not None:
            self._thresholds["critical"] = critical
        if warning is not None:
            self._thresholds["warning"] = warning
        if good is not None:
            self._thresholds["good"] = good
    
    def render_ascii(self, width: int = 60) -> str:
        """Render ASCII dashboard."""
        lines = []
        lines.append("╔" + "═" * (width - 2) + "╗")
        lines.append("║" + " TRUST DASHBOARD ".center(width - 2) + "║")
        lines.append("╠" + "═" * (width - 2) + "╣")
        
        current = self.get_current_score()
        
        if current:
            # Overall score
            score_pct = f"{current.overall_score:.1%}"
            grade_display = f"Grade: {current.grade}"
            line = f"  Overall Score: {score_pct}  |  {grade_display}"
            lines.append("║" + line.ljust(width - 2) + "║")
            lines.append("╟" + "─" * (width - 2) + "╢")
            
            # Dimension breakdown
            lines.append("║" + " Dimensions:".ljust(width - 2) + "║")
            
            for dim_name, value in current.dimensions.items():
                bar_width = int(value * 30)
                bar = "█" * bar_width + "░" * (30 - bar_width)
                line = f"  {dim_name[:12]:<12} [{bar}] {value:.0%}"
                lines.append("║" + line.ljust(width - 2) + "║")
            
            lines.append("╟" + "─" * (width - 2) + "╢")
            
            # Trend
            trend = self.get_trend()
            trend_symbol = {"improving": "↑", "declining": "↓", "stable": "→"}
            trend_line = f"  Trend: {trend_symbol.get(trend['trend'], '?')} {trend['trend'].capitalize()} ({trend['change']:+.1%})"
            lines.append("║" + trend_line.ljust(width - 2) + "║")
            
        else:
            lines.append("║" + " No data available ".center(width - 2) + "║")
        
        # Alerts
        if self._alerts:
            lines.append("╟" + "─" * (width - 2) + "╢")
            lines.append("║" + f" Alerts ({len(self._alerts)}):".ljust(width - 2) + "║")
            
            for alert in self._alerts[-3:]:  # Last 3 alerts
                symbol = "🔴" if alert["level"] == "CRITICAL" else "⚠️"
                msg = f"  {symbol} {alert['message'][:width - 8]}"
                lines.append("║" + msg.ljust(width - 2) + "║")
        
        lines.append("╚" + "═" * (width - 2) + "╝")
        
        return "\n".join(lines)
    
    def to_dict(self) -> Dict[str, Any]:
        """Export dashboard state to dictionary."""
        current = self.get_current_score()
        
        return {
            "current": {
                "score": current.overall_score if current else None,
                "grade": current.grade if current else None,
                "dimensions": current.dimensions if current else {},
                "timestamp": current.timestamp.isoformat() if current else None,
            },
            "trend": self.get_trend(),
            "alerts": self._alerts,
            "thresholds": self._thresholds,
            "history_length": len(self._history),
        }
