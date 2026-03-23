"""
MEL Memory — persistent revenue, product, and pricing history.

Three layers:
  revenue_logs    — per-run revenue projections
  product_history — products created and their market-fit scores
  pricing_tests   — strategies and ARPU results
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List, Optional


class MELMemory:
    """Persistent store for MEL runs."""

    def __init__(self, persist_path: Optional[str] = None) -> None:
        self._path            = persist_path
        self._revenue_logs:    List[Dict] = []
        self._product_history: List[Dict] = []
        self._pricing_tests:   List[Dict] = []

        if persist_path and os.path.isfile(persist_path):
            self._load()

    # ── revenue layer ──────────────────────────────────────────────────────────

    def record_revenue(
        self,
        product_id: str,
        scenario: str,
        monthly: float,
        annual: float,
    ) -> None:
        self._revenue_logs.append({
            "product_id":       product_id,
            "scenario":         scenario,
            "monthly_revenue":  monthly,
            "annual_revenue":   annual,
            "timestamp":        time.time(),
        })

    def top_revenue_products(self, n: int = 3) -> List[Dict]:
        by_product: Dict[str, float] = {}
        for log in self._revenue_logs:
            pid = log["product_id"]
            by_product[pid] = max(by_product.get(pid, 0.0), log["annual_revenue"])
        sorted_products = sorted(by_product.items(), key=lambda x: x[1], reverse=True)
        return [{"product_id": pid, "annual_revenue": rev} for pid, rev in sorted_products[:n]]

    # ── product layer ──────────────────────────────────────────────────────────

    def record_product(
        self,
        product_id: str,
        name: str,
        product_type: str,
        market_fit: float,
    ) -> None:
        self._product_history.append({
            "product_id":       product_id,
            "name":             name,
            "product_type":     product_type,
            "market_fit_score": market_fit,
            "timestamp":        time.time(),
        })

    def best_product_type(self) -> Optional[str]:
        if not self._product_history:
            return None
        by_type: Dict[str, List[float]] = {}
        for p in self._product_history:
            by_type.setdefault(p["product_type"], []).append(p["market_fit_score"])
        return max(by_type, key=lambda t: sum(by_type[t]) / len(by_type[t]))

    # ── pricing layer ──────────────────────────────────────────────────────────

    def record_pricing_test(self, product_id: str, strategy: str, arpu: float) -> None:
        self._pricing_tests.append({
            "product_id": product_id,
            "strategy":   strategy,
            "arpu":       arpu,
            "timestamp":  time.time(),
        })

    def best_strategy(self) -> Optional[str]:
        """Return strategy with the highest mean ARPU."""
        if not self._pricing_tests:
            return None
        by_strat: Dict[str, List[float]] = {}
        for pt in self._pricing_tests:
            by_strat.setdefault(pt["strategy"], []).append(pt["arpu"])
        return max(by_strat, key=lambda s: sum(by_strat[s]) / len(by_strat[s]))

    # ── summary ────────────────────────────────────────────────────────────────

    def summary(self) -> Dict[str, Any]:
        return {
            "products_created": len(self._product_history),
            "revenue_logs":     len(self._revenue_logs),
            "pricing_tests":    len(self._pricing_tests),
            "best_product_type": self.best_product_type(),
            "best_strategy":    self.best_strategy(),
        }

    # ── persistence ────────────────────────────────────────────────────────────

    def save(self) -> None:
        if not self._path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self._path)), exist_ok=True)
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump({
                "revenue_logs":    self._revenue_logs,
                "product_history": self._product_history,
                "pricing_tests":   self._pricing_tests,
            }, f, indent=2)

    def _load(self) -> None:
        with open(self._path, encoding="utf-8") as f:
            data = json.load(f)
        self._revenue_logs    = data.get("revenue_logs",    [])
        self._product_history = data.get("product_history", [])
        self._pricing_tests   = data.get("pricing_tests",   [])
