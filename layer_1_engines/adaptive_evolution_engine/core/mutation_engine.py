"""
Mutation Engine — Step 4.

Improves low-scoring agents via three mutation types:

  prompt_refinement    — tightens agent description + adds output constraints
  rule_adjustment      — adds/removes rules based on failure patterns
  capability_expansion — merges logic from a high-performing peer agent

Mutation threshold: composite score < MUTATION_THRESHOLD
Each mutation produces a new agent dict; originals are preserved.
"""
from __future__ import annotations

import copy
import re
from typing import Any, Dict, List, Optional

from ..models import AgentScore, FailureReport, FailureType, Mutation, MutationType

MUTATION_THRESHOLD = 0.60

_REFINEMENT_CONSTRAINTS = [
    "MUST produce non-empty structured output.",
    "ALWAYS apply at least one rule to the input.",
    "IF input is ambiguous THEN request clarification.",
    "Output MUST include a confidence score between 0.0 and 1.0.",
    "NEVER return empty rules_fired.",
]

_ROUTING_RULES = [
    "IF upstream_input_type does not match declared inputs THEN log mismatch and use best-effort.",
    "WHEN no relevant upstream data THEN derive output from query context directly.",
]

_INCOMPLETE_RULES = [
    "Extract ALL relevant fields from input, not just primary ones.",
    "IF extraction confidence < 0.5 THEN expand search to secondary keywords.",
    "MUST return at minimum a summary even if full extraction fails.",
]

_HALLUCINATION_GUARD = [
    "Output claims MUST be grounded in rules_fired or upstream input data.",
    "DO NOT fabricate values not present in input.",
    "Flag any inferred (not extracted) data with [INFERRED] prefix.",
]


def _get(agent: Any, field: str, default: Any = None) -> Any:
    if isinstance(agent, dict):
        return agent.get(field, default)
    return getattr(agent, field, default)


def _agent_to_dict(agent: Any) -> Dict[str, Any]:
    if isinstance(agent, dict):
        return copy.deepcopy(agent)
    return {
        "agent_name":  getattr(agent, "agent_name",  "unknown"),
        "domain":      getattr(agent, "domain",       "general"),
        "description": getattr(agent, "description",  ""),
        "rules":       list(getattr(agent, "rules",   [])),
        "inputs":      list(getattr(agent, "inputs",  [])),
        "output_type": getattr(agent, "output_type",  "structured_output"),
        "confidence":  getattr(agent, "confidence",   0.75),
    }


class MutationEngine:
    """Generate mutations for low-performing agents."""

    def mutate(
        self,
        agent_scores: List[AgentScore],
        agent_pool: List[Any],
        failure_reports: List[FailureReport],
        learning_mode: str = "assisted",
    ) -> List[Mutation]:
        """
        Return a list of Mutation objects for agents below the threshold.

        In passive mode: no mutations generated.
        In assisted mode: mutations returned with requires_approval=True.
        In autonomous mode: mutations returned with requires_approval=False.
        """
        if learning_mode == "passive":
            return []

        pool_map = {_get(a, "agent_name", "??"): a for a in agent_pool}
        failure_map: Dict[str, List[FailureType]] = {}
        for r in failure_reports:
            for name in r.affected_agents:
                failure_map.setdefault(name, []).append(r.failure_type)

        # Identify peer: highest-scoring agent in same domain
        score_map = {s.agent_name: s for s in agent_scores}

        mutations: List[Mutation] = []
        weak = [s for s in agent_scores if s.composite < MUTATION_THRESHOLD]

        for score in weak:
            name  = score.agent_name
            agent = pool_map.get(name)
            if agent is None:
                continue

            failures = failure_map.get(name, [])
            requires_approval = (learning_mode == "assisted")

            # Always attempt prompt refinement for weak agents
            m = self._prompt_refinement(agent, score, failures, requires_approval)
            mutations.append(m)

            # Rule adjustment for specific failure types
            if any(f in failures for f in (
                FailureType.LOGIC_GAP, FailureType.INCOMPLETE_EXTRACTION,
                FailureType.BAD_ROUTING, FailureType.HALLUCINATION,
            )):
                m = self._rule_adjustment(agent, score, failures, requires_approval)
                mutations.append(m)

            # Capability expansion if a strong peer exists
            peer = self._find_peer(score, agent_scores, pool_map)
            if peer is not None:
                m = self._capability_expansion(agent, peer, score, requires_approval)
                mutations.append(m)

        return mutations

    # ── Mutation implementations ──────────────────────────────────────────────

    def _prompt_refinement(
        self,
        agent: Any,
        score: AgentScore,
        failures: List[FailureType],
        requires_approval: bool,
    ) -> Mutation:
        original = _agent_to_dict(agent)
        mutated  = copy.deepcopy(original)

        # Pick constraint based on failure type
        if FailureType.HALLUCINATION in failures:
            extra = _HALLUCINATION_GUARD[0]
        elif FailureType.BAD_ROUTING in failures:
            extra = _ROUTING_RULES[0]
        else:
            extra = _REFINEMENT_CONSTRAINTS[0]

        # Append constraint to description
        desc = mutated.get("description", "")
        mutated["description"] = f"{desc} | CONSTRAINT: {extra}"

        # Boost confidence ceiling nudge
        mutated["confidence"] = min(0.95, float(mutated.get("confidence", 0.75)) + 0.05)

        return Mutation(
            agent_name=score.agent_name,
            mutation_type=MutationType.PROMPT_REFINEMENT,
            rationale=(
                f"composite={score.composite:.2f} < threshold={MUTATION_THRESHOLD}. "
                f"Failures: {[f.value for f in failures]}. Added output constraint."
            ),
            original=original,
            mutated=mutated,
            score_before=score.composite,
            requires_approval=requires_approval,
        )

    def _rule_adjustment(
        self,
        agent: Any,
        score: AgentScore,
        failures: List[FailureType],
        requires_approval: bool,
    ) -> Mutation:
        original = _agent_to_dict(agent)
        mutated  = copy.deepcopy(original)

        new_rules: List[str] = list(mutated.get("rules", []))

        if FailureType.LOGIC_GAP in failures:
            new_rules.extend([
                "IF no rules match input THEN apply generic extraction pattern",
                "ALWAYS fire at least one rule per input",
            ])
        if FailureType.INCOMPLETE_EXTRACTION in failures:
            new_rules.extend(_INCOMPLETE_RULES[:2])
        if FailureType.BAD_ROUTING in failures:
            new_rules.extend(_ROUTING_RULES)
        if FailureType.HALLUCINATION in failures:
            new_rules.extend(_HALLUCINATION_GUARD[1:])

        # Remove duplicate rules, cap at 15
        mutated["rules"] = list(dict.fromkeys(new_rules))[:15]

        return Mutation(
            agent_name=score.agent_name,
            mutation_type=MutationType.RULE_ADJUSTMENT,
            rationale=(
                f"Added {len(mutated['rules']) - len(original.get('rules', []))} rules "
                f"targeting failures: {[f.value for f in failures]}."
            ),
            original=original,
            mutated=mutated,
            score_before=score.composite,
            requires_approval=requires_approval,
        )

    def _capability_expansion(
        self,
        agent: Any,
        peer: Any,
        score: AgentScore,
        requires_approval: bool,
    ) -> Mutation:
        original    = _agent_to_dict(agent)
        mutated     = copy.deepcopy(original)
        peer_dict   = _agent_to_dict(peer)

        # Merge top-3 unique rules from peer
        peer_rules = [r for r in peer_dict.get("rules", [])
                      if r not in mutated.get("rules", [])][:3]
        mutated["rules"] = (mutated.get("rules", []) + peer_rules)[:15]

        # Merge unique inputs
        peer_inputs = [i for i in peer_dict.get("inputs", [])
                       if i not in mutated.get("inputs", [])][:2]
        mutated["inputs"] = (mutated.get("inputs", []) + peer_inputs)[:8]

        peer_name = peer_dict.get("agent_name", "peer")
        mutated["description"] = (
            f"{mutated.get('description', '')} "
            f"[expanded with {peer_name} capabilities]"
        )

        return Mutation(
            agent_name=score.agent_name,
            mutation_type=MutationType.CAPABILITY_EXPANSION,
            rationale=(
                f"Merged {len(peer_rules)} rules and {len(peer_inputs)} inputs "
                f"from high-performing peer '{peer_name}'."
            ),
            original=original,
            mutated=mutated,
            score_before=score.composite,
            requires_approval=requires_approval,
        )

    def _find_peer(
        self,
        score: AgentScore,
        all_scores: List[AgentScore],
        pool_map: Dict[str, Any],
    ) -> Optional[Any]:
        """Find the highest-scoring agent that is not the target itself."""
        candidates = sorted(
            [s for s in all_scores if s.agent_name != score.agent_name],
            key=lambda s: s.composite, reverse=True,
        )
        for cand in candidates:
            if cand.composite > score.composite and cand.agent_name in pool_map:
                return pool_map[cand.agent_name]
        return None
