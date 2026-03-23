"""
DDL Memory — persistent content performance, funnel metrics, and growth logs.

Three layers:
  content_performance — which hooks/formats/platforms perform best
  funnel_metrics      — funnel conversion history
  growth_logs         — aggregate reach and lead tracking per run
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List, Optional


class DDLMemory:
    """Persistent store for DDL runs."""

    def __init__(self, persist_path: Optional[str] = None) -> None:
        self._path                = persist_path
        self._content_performance: List[Dict] = []
        self._funnel_metrics:      List[Dict] = []
        self._growth_logs:         List[Dict] = []

        if persist_path and os.path.isfile(persist_path):
            self._load()

    # ── content performance layer ──────────────────────────────────────────────

    def record_content(
        self,
        platform:        str,
        content_type:    str,
        engagement_rate: float,
        conversions:     int,
    ) -> None:
        self._content_performance.append({
            "platform":        platform,
            "content_type":    content_type,
            "engagement_rate": engagement_rate,
            "conversions":     conversions,
            "timestamp":       time.time(),
        })

    def best_platform(self) -> Optional[str]:
        if not self._content_performance:
            return None
        by_platform: Dict[str, List[float]] = {}
        for rec in self._content_performance:
            by_platform.setdefault(rec["platform"], []).append(rec["engagement_rate"])
        return max(by_platform, key=lambda p: sum(by_platform[p]) / len(by_platform[p]))

    def best_content_type(self) -> Optional[str]:
        if not self._content_performance:
            return None
        by_type: Dict[str, int] = {}
        for rec in self._content_performance:
            by_type[rec["content_type"]] = by_type.get(rec["content_type"], 0) + rec["conversions"]
        return max(by_type, key=lambda t: by_type[t])

    # ── funnel metrics layer ───────────────────────────────────────────────────

    def record_funnel(
        self,
        funnel_id:    str,
        funnel_type:  str,
        product_id:   str,
        estimated_cvr: float,
    ) -> None:
        self._funnel_metrics.append({
            "funnel_id":     funnel_id,
            "funnel_type":   funnel_type,
            "product_id":    product_id,
            "estimated_cvr": estimated_cvr,
            "timestamp":     time.time(),
        })

    def best_funnel_type(self) -> Optional[str]:
        if not self._funnel_metrics:
            return None
        by_type: Dict[str, List[float]] = {}
        for rec in self._funnel_metrics:
            by_type.setdefault(rec["funnel_type"], []).append(rec["estimated_cvr"])
        return max(by_type, key=lambda t: sum(by_type[t]) / len(by_type[t]))

    # ── growth log layer ───────────────────────────────────────────────────────

    def record_run(
        self,
        run_id:          str,
        mode:            str,
        content_pieces:  int,
        monthly_reach:   int,
        monthly_leads:   int,
    ) -> None:
        self._growth_logs.append({
            "run_id":         run_id,
            "mode":           mode,
            "content_pieces": content_pieces,
            "monthly_reach":  monthly_reach,
            "monthly_leads":  monthly_leads,
            "timestamp":      time.time(),
        })

    def total_content_produced(self) -> int:
        return sum(r["content_pieces"] for r in self._growth_logs)

    def peak_monthly_reach(self) -> int:
        if not self._growth_logs:
            return 0
        return max(r["monthly_reach"] for r in self._growth_logs)

    # ── summary ────────────────────────────────────────────────────────────────

    def summary(self) -> Dict[str, Any]:
        return {
            "content_records":   len(self._content_performance),
            "funnel_records":    len(self._funnel_metrics),
            "growth_runs":       len(self._growth_logs),
            "best_platform":     self.best_platform(),
            "best_content_type": self.best_content_type(),
            "best_funnel_type":  self.best_funnel_type(),
        }

    # ── persistence ────────────────────────────────────────────────────────────

    def save(self) -> None:
        if not self._path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self._path)), exist_ok=True)
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump({
                "content_performance": self._content_performance,
                "funnel_metrics":      self._funnel_metrics,
                "growth_logs":         self._growth_logs,
            }, f, indent=2)

    def _load(self) -> None:
        with open(self._path, encoding="utf-8") as f:
            data = json.load(f)
        self._content_performance = data.get("content_performance", [])
        self._funnel_metrics      = data.get("funnel_metrics",      [])
        self._growth_logs         = data.get("growth_logs",         [])
