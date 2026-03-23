"""SIBND — Scoring Engine."""
from __future__ import annotations
from typing import Dict, List, Tuple
from .models import SIBNDRegistry


class SIBNDEngine:
    def __init__(self, registry: SIBNDRegistry) -> None:
        self.r = registry

    def rank_by_bps(self) -> List[Tuple[str, float]]:
        return sorted(((n, r.bps) for n, r in self.r.bps_records.items()), key=lambda x: x[1], reverse=True)
    def rank_by_ci(self) -> List[Tuple[str, float]]:
        return sorted(((n, r.ci) for n, r in self.r.ci_records.items()), key=lambda x: x[1], reverse=True)
    def rank_by_nd(self) -> List[Tuple[str, float]]:
        return sorted(((n, r.nd) for n, r in self.r.nd_records.items()), key=lambda x: x[1], reverse=True)

    def confirmed_bot_networks(self)   -> List[str]: return [r.network_id for r in self.r.get_confirmed_bots()]
    def highly_coordinated_networks(self) -> List[str]: return [r.network_id for r in self.r.get_highly_coordinated()]
    def highly_dense_networks(self)    -> List[str]: return [r.network_id for r in self.r.get_highly_dense()]

    def validate_all(self) -> Dict:
        return {
            "bps": {"record_count": len(self.r.bps_records), "confirmed_count": len(self.r.get_confirmed_bots())},
            "ci":  {"record_count": len(self.r.ci_records),  "highly_coordinated_count": len(self.r.get_highly_coordinated())},
            "nd":  {"record_count": len(self.r.nd_records),  "highly_dense_count": len(self.r.get_highly_dense())},
        }

    def sibnd_report(self) -> Dict:
        return {
            "report_type": "CIAB",
            "full_name": "Coordinated Inauthentic Activity Brief",
            "module": "sibnd",
            "network_count": len(self.r.networks),
            "confirmed_bot_networks": self.confirmed_bot_networks(),
            "highly_coordinated": self.highly_coordinated_networks(),
            "highly_dense": self.highly_dense_networks(),
            "state_sponsored_count": len(self.r.get_state_sponsored()),
            "top_by_bps": [{"network_id": n, "bps": v} for n, v in self.rank_by_bps()[:3]],
        }

    def veritaxis_entry(self) -> Dict:
        return {
            "module_id": "sibnd", "full_name": "Synthetic Influence & Bot Network Detection",
            "layer": "layer_2_intelligence", "stack_position": 10,
            "algorithms": 3, "agents": 3, "output": "CIAB",
            "integration": ["bsews", "cmes"],
        }
