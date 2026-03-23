"""BlackSwanAgent — computes BSL, triggers alerts at watch/elevated/critical thresholds."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from layer_2_intelligence.bsews.scoring_engine import BlackSwanEngine
from layer_2_intelligence.bsews.models import BSEWSRegistry


@dataclass
class BSLReport:
    computed: List[Tuple[str, float]]
    alerts: Dict[str, List[str]]
    critical: List[str]
    elevated: List[str]
    watch: List[str]
    flags: List[str] = field(default_factory=list)


class BlackSwanAgent:
    KEY = "black_swan"

    def __init__(self, reg: BSEWSRegistry) -> None:
        self._engine = BlackSwanEngine(reg)
        self._reg    = reg

    def run(self) -> BSLReport:
        for sid in list(self._reg.bsl_records):
            self._engine.compute_bsl(sid)
        ranked   = self._engine.rank_by_bsl()
        alerts   = self._engine.get_alerts()
        critical = self._engine.critical_signals()
        elevated = self._engine.elevated_signals()
        watch    = alerts.get("watch", [])
        flags: List[str] = []
        if critical:
            flags.append(f"CRITICAL_BLACK_SWAN_SIGNAL:{','.join(critical)}")
        if len(elevated) >= 3:
            flags.append("ELEVATED_BSL_CLUSTER")
        return BSLReport(
            computed = ranked,
            alerts   = alerts,
            critical = critical,
            elevated = elevated,
            watch    = watch,
            flags    = flags,
        )

    def describe(self) -> dict:
        return {
            "agent":      "BlackSwanAgent",
            "key":        self.KEY,
            "role":       "Compute BSL composite; trigger alerts at 40/60/80 thresholds",
            "methods":    ["compute_bsl", "rank_by_bsl", "critical_signals", "get_alerts"],
            "thresholds": {"watch": 40, "elevated": 60, "critical": 80},
        }
