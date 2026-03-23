"""
Agent Synthesizer — converts normalized entities into modular agent specs.

Groups entities by source chunk; merges agents with duplicate names.
"""
from __future__ import annotations

import re
from typing import Dict, List, Tuple

from ..models import AgentSpec, EntityType, ExtractedEntity


class AgentSynthesizer:
    """Convert extracted+normalized entities into AgentSpec objects."""

    _DOMAIN_MAP: Dict[EntityType, str] = {
        EntityType.ALGORITHM: "computation",
        EntityType.CODE_BLOCK: "execution",
        EntityType.LOGIC_RULE: "decision",
        EntityType.REASONING_PATTERN: "analysis",
        EntityType.QUANTITATIVE_DATA: "scoring",
        EntityType.WORKFLOW: "orchestration",
        EntityType.SCHEMA: "validation",
    }

    _SUFFIX_MAP: Dict[EntityType, str] = {
        EntityType.ALGORITHM: "Algorithm",
        EntityType.CODE_BLOCK: "Executor",
        EntityType.LOGIC_RULE: "RuleEngine",
        EntityType.REASONING_PATTERN: "Reasoner",
        EntityType.QUANTITATIVE_DATA: "Scorer",
        EntityType.WORKFLOW: "Pipeline",
        EntityType.SCHEMA: "Validator",
    }

    def synthesize(self, entities: List[ExtractedEntity]) -> List[AgentSpec]:
        if not entities:
            return []

        # Group entities by chunk
        groups: Dict[str, List[ExtractedEntity]] = {}
        for e in entities:
            groups.setdefault(e.source_chunk_id, []).append(e)

        agents = [
            self._build_agent(max(group, key=lambda e: e.confidence), group)
            for group in groups.values()
        ]
        return self._merge_similar(agents)

    def _build_agent(
        self, primary: ExtractedEntity, group: List[ExtractedEntity]
    ) -> AgentSpec:
        domain = self._DOMAIN_MAP.get(primary.entity_type, "general")
        name = self._generate_name(primary, group)
        inputs, output_type, rules = self._extract_io_rules(primary, group)
        confidence = round(sum(e.confidence for e in group) / len(group), 3)

        return AgentSpec(
            agent_name=name,
            domain=domain,
            inputs=inputs,
            output_type=output_type,
            rules=rules,
            source_entities=[e.entity_id for e in group],
            confidence=confidence,
            description=(
                f"Auto-synthesized {primary.entity_type.value} agent "
                f"(domain: {domain}, confidence: {confidence:.2f})"
            ),
        )

    def _generate_name(
        self, primary: ExtractedEntity, group: List[ExtractedEntity]
    ) -> str:
        all_kws = [kw for e in group for kw in e.keywords]
        clean = [
            re.sub(r"[^a-zA-Z]", "", kw).title()
            for kw in all_kws
            if len(re.sub(r"[^a-zA-Z]", "", kw)) > 2
        ]
        suffix = self._SUFFIX_MAP.get(primary.entity_type, "Agent")
        base = clean[0][:20] if clean else (
            f"Extracted{primary.entity_type.value.title().replace('_', '')}"
        )
        return f"{base}{suffix}"

    def _extract_io_rules(
        self, primary: ExtractedEntity, group: List[ExtractedEntity]
    ) -> Tuple[List[str], str, List[str]]:
        norm = primary.normalized or {}
        inputs: List[str] = []
        output_type = "structured_output"
        rules: List[str] = []

        etype = primary.entity_type

        if etype == EntityType.ALGORITHM:
            inputs = norm.get("inputs", ["input_data"]) or ["input_data"]
            raw_out = norm.get("outputs", ["result"])
            output_type = ", ".join(raw_out) if raw_out else "result"
            rules = [f"Step {i+1}: {s}" for i, s in enumerate(norm.get("steps", [])[:10])]

        elif etype == EntityType.CODE_BLOCK:
            deps = norm.get("dependencies", [])
            fns = norm.get("functions", [])
            inputs = (deps + fns)[:5] or ["input"]
            lang = norm.get("language", "code")
            output_type = f"{lang}_execution_result"
            rules = [f"Execute {fn}()" for fn in fns[:5]]

        elif etype == EntityType.LOGIC_RULE:
            inputs = ["trigger_event", "context"]
            output_type = "decision_or_action"
            for rule in norm.get("rules", [])[:10]:
                if "IF" in rule:
                    rules.append(f"IF {rule['IF']} → THEN {rule['THEN']}")
                elif "WHEN" in rule:
                    rules.append(f"WHEN {rule['WHEN']} → THEN {rule['THEN']}")

        elif etype == EntityType.WORKFLOW:
            inputs = ["trigger"] + norm.get("nodes", [])[:3]
            output_type = "pipeline_result"
            rules = [f"Stage: {s}" for s in norm.get("stages", [])[:8]]
            if not rules:
                rules = [f"{e['from']} → {e['to']}" for e in norm.get("edges", [])[:8]]

        elif etype == EntityType.SCHEMA:
            inputs = [f["field"] for f in norm.get("fields", [])[:5]]
            output_type = "validated_record"
            rules = [
                f"Validate field: {f['field']} = {f['value']}"
                for f in norm.get("fields", [])[:8]
            ]

        elif etype == EntityType.QUANTITATIVE_DATA:
            inputs = ["raw_data", "parameters"]
            output_type = "scored_result"
            rules = [f"Threshold: {t}" for t in norm.get("thresholds", [])[:5]]

        elif etype == EntityType.REASONING_PATTERN:
            inputs = ["claims", "evidence"]
            output_type = "reasoned_conclusion"
            rules = [f"Apply {pt} reasoning" for pt in norm.get("pattern_types", ["general"])]

        # Fallbacks
        if not inputs:
            inputs = primary.keywords[:3] or ["input"]
        if not rules:
            rules = [f"Process: {kw}" for kw in primary.keywords[:5]] or ["Apply extracted logic"]

        return (
            [str(i)[:80] for i in inputs[:8]],
            str(output_type)[:200],
            [str(r)[:200] for r in rules[:15]],
        )

    def _merge_similar(self, agents: List[AgentSpec]) -> List[AgentSpec]:
        """Merge agents with identical names (union of rules)."""
        merged: Dict[str, AgentSpec] = {}
        for agent in agents:
            if agent.agent_name in merged:
                ex = merged[agent.agent_name]
                ex.rules = list(dict.fromkeys(ex.rules + agent.rules))[:20]
                ex.inputs = list(dict.fromkeys(ex.inputs + agent.inputs))[:8]
                ex.source_entities.extend(agent.source_entities)
                ex.confidence = max(ex.confidence, agent.confidence)
            else:
                merged[agent.agent_name] = agent
        return list(merged.values())
