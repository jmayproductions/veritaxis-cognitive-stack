"""
ClusterAgent (MPSS-007, MPSS-005)
Builds narrative ecosystem clusters from NPV vectors.
Identifies echo chambers, populist blocs, and establishment clusters.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from layer_2_intelligence.mpss.models import MPSSRegistry, ClusterRecord
from layer_2_intelligence.mpss.scoring_engine import ClusterMapper


@dataclass
class ClusteringReport:
    clusters:  List[ClusterRecord] = field(default_factory=list)
    flags:     List[str]           = field(default_factory=list)

    def describe(self) -> dict:
        return {
            "agent":    "ClusterAgent",
            "clusters": len(self.clusters),
            "labels":   [c.label.value for c in self.clusters],
            "members":  {c.cluster_id: c.member_ids for c in self.clusters},
            "flags":    self.flags,
        }


class ClusterAgent:
    """Clusters outlets into narrative ecosystems using NPV proximity."""

    DEFAULT_K              = 4
    LOW_COHESION_THRESHOLD = 40.0

    def __init__(self, registry: MPSSRegistry) -> None:
        self.registry = registry
        self.mapper   = ClusterMapper(registry)
        self._result: Optional[ClusteringReport] = None

    def run(self) -> ClusteringReport:
        clusters = self.mapper.cluster(k=self.DEFAULT_K)
        flags: List[str] = []
        for c in clusters:
            if c.cohesion < self.LOW_COHESION_THRESHOLD:
                flags.append(f"LOW_COHESION:{c.cluster_id}:{c.cohesion}")
            if len(c.member_ids) == 1:
                flags.append(f"SINGLETON_CLUSTER:{c.cluster_id}:{c.member_ids[0]}")
        self._result = ClusteringReport(clusters, flags)
        return self._result

    def outlet_cluster_map(self) -> Dict[str, str]:
        """Maps outlet_id → cluster_id for every clustered outlet."""
        result: Dict[str, str] = {}
        for cid, cluster in self.registry.clusters.items():
            for oid in cluster.member_ids:
                result[oid] = cid
        return result

    def describe(self) -> dict:
        if self._result:
            return self._result.describe()
        return {"agent": "ClusterAgent", "status": "not_run"}
