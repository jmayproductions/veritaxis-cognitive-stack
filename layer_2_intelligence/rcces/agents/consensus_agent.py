"""
ConsensusAgent — Maps the Consensus Surface between fractured groups.
Finds where groups ALREADY agree: shared facts, shared concerns, shared incentives.
This is where real alignment starts — the gold.
"""

from typing import List, Dict
from ..schemas import (
    ConsensusSurface,
    ConsensusAnalysis,
)


class ConsensusAgent:
    """
    Maps the Consensus Surface Map (CSM) between belief clusters.

    Consensus score = len(shared items) / len(union of all items)
    This is a Jaccard-style measure: 0.0 (no overlap) to 1.0 (identical ground).

    The CSM reveals:
    - Shared facts: what both groups accept as true
    - Shared concerns: what both groups worry about
    - Shared incentives: what both groups want
    """

    def find_consensus(
        self,
        group_a_id: str,
        group_b_id: str,
        beliefs_a: List[str],
        beliefs_b: List[str],
        concerns_a: List[str],
        concerns_b: List[str],
        incentives_a: List[str],
        incentives_b: List[str]
    ) -> ConsensusSurface:
        """
        Find consensus surface between two groups.

        Args:
            group_a_id: Identifier of first group
            group_b_id: Identifier of second group
            beliefs_a: Core belief strings of group A
            beliefs_b: Core belief strings of group B
            concerns_a: Concern strings of group A
            concerns_b: Concern strings of group B
            incentives_a: Incentive/interest strings of group A
            incentives_b: Incentive/interest strings of group B

        Returns:
            ConsensusSurface with shared elements and consensus_score.
        """
        shared_facts = sorted(set(beliefs_a) & set(beliefs_b))
        shared_concerns = sorted(set(concerns_a) & set(concerns_b))
        shared_incentives = sorted(set(incentives_a) & set(incentives_b))

        # Union of ALL items from both groups across all categories
        all_a = set(beliefs_a) | set(concerns_a) | set(incentives_a)
        all_b = set(beliefs_b) | set(concerns_b) | set(incentives_b)
        union_all = all_a | all_b

        # Total shared items across all categories (not double-counted)
        shared_all = (set(beliefs_a) & set(beliefs_b)) | \
                     (set(concerns_a) & set(concerns_b)) | \
                     (set(incentives_a) & set(incentives_b))

        consensus_score = len(shared_all) / max(1, len(union_all))

        return ConsensusSurface(
            group_a_id=group_a_id,
            group_b_id=group_b_id,
            shared_facts=shared_facts,
            shared_concerns=shared_concerns,
            shared_incentives=shared_incentives,
            consensus_score=consensus_score
        )

    def analyze(self, groups: List[Dict]) -> ConsensusAnalysis:
        """
        Map consensus surfaces for all group pairs.

        Args:
            groups: List of group dicts with keys:
                - id (str): group identifier
                - beliefs (List[str]): core belief statements
                - concerns (List[str]): concerns the group holds
                - incentives (List[str]): material/interest motivations

        Returns:
            ConsensusAnalysis with all surfaces, global topics, and average score.
        """
        surfaces: List[ConsensusSurface] = []

        for i in range(len(groups)):
            for j in range(i + 1, len(groups)):
                a, b = groups[i], groups[j]
                surface = self.find_consensus(
                    a["id"], b["id"],
                    a.get("beliefs", []), b.get("beliefs", []),
                    a.get("concerns", []), b.get("concerns", []),
                    a.get("incentives", []), b.get("incentives", [])
                )
                surfaces.append(surface)

        if not surfaces:
            return ConsensusAnalysis(
                consensus_surfaces=[],
                global_consensus_topics=[],
                average_consensus_score=0.0
            )

        avg_score = sum(s.consensus_score for s in surfaces) / len(surfaces)

        # Global consensus topics: topics shared across multiple surfaces (or all if only 1 surface)
        if len(surfaces) == 1:
            s = surfaces[0]
            all_shared = s.shared_facts + s.shared_concerns + s.shared_incentives
            seen: set = set()
            global_topics: List[str] = []
            for t in all_shared:
                if t not in seen:
                    seen.add(t)
                    global_topics.append(t)
        else:
            topic_counts: Dict[str, int] = {}
            for s in surfaces:
                for t in s.shared_facts + s.shared_concerns + s.shared_incentives:
                    topic_counts[t] = topic_counts.get(t, 0) + 1
            # Topics in 2+ surfaces, ordered by frequency
            global_topics = sorted(
                [t for t, c in topic_counts.items() if c >= 2],
                key=lambda t: -topic_counts[t]
            )
            # Fallback: any shared topic if nothing appears in 2+ surfaces
            if not global_topics:
                fallback: set = set()
                for s in surfaces:
                    for t in s.shared_facts + s.shared_concerns + s.shared_incentives:
                        fallback.add(t)
                global_topics = list(fallback)[:5]

        return ConsensusAnalysis(
            consensus_surfaces=surfaces,
            global_consensus_topics=global_topics,
            average_consensus_score=avg_score
        )
