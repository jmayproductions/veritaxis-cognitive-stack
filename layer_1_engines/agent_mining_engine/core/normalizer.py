"""
Normalizer — converts raw entities into structured representations.

Each entity type maps to a canonical normalization schema.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List

from ..models import EntityType, ExtractedEntity


class Normalizer:
    """Normalize extracted entities into structured dicts."""

    def normalize(self, entity: ExtractedEntity) -> Dict[str, Any]:
        fn = {
            EntityType.ALGORITHM: self._algorithm,
            EntityType.CODE_BLOCK: self._code_block,
            EntityType.LOGIC_RULE: self._logic_rule,
            EntityType.REASONING_PATTERN: self._reasoning,
            EntityType.QUANTITATIVE_DATA: self._quantitative,
            EntityType.WORKFLOW: self._workflow,
            EntityType.SCHEMA: self._schema,
        }.get(entity.entity_type, self._generic)

        result = fn(entity.raw_excerpt)
        result["entity_type"] = entity.entity_type.value
        result["confidence"] = entity.confidence
        return result

    def normalize_all(self, entities: List[ExtractedEntity]) -> List[ExtractedEntity]:
        for e in entities:
            e.normalized = self.normalize(e)
        return entities

    def _algorithm(self, text: str) -> Dict[str, Any]:
        steps = re.findall(
            r"(?:step\s*\d+[:.)\s]|^\d+[:.]\s)(.+)",
            text, re.IGNORECASE | re.MULTILINE,
        )
        inputs = re.findall(r"input[s]?:?\s*(.+)", text, re.IGNORECASE)
        outputs = re.findall(r"output[s]?:?\s*(.+)", text, re.IGNORECASE)
        return {
            "representation": "stepwise_logic",
            "steps": [s.strip()[:200] for s in steps[:10]],
            "inputs": [i.strip()[:100] for i in inputs[:5]],
            "outputs": [o.strip()[:100] for o in outputs[:5]],
        }

    def _code_block(self, text: str) -> Dict[str, Any]:
        lang_m = re.match(r"```(\w+)", text)
        lang = lang_m.group(1) if lang_m else "unknown"
        code = re.sub(r"^```\w*\n?|```$", "", text, flags=re.MULTILINE).strip()
        imports = re.findall(r"^(?:import|from)\s+(\w+)", code, re.MULTILINE)
        functions = re.findall(r"(?:def|function)\s+(\w+)\s*\(", code)
        return {
            "representation": "code",
            "language": lang,
            "code": code[:2000],
            "dependencies": list(set(imports[:20])),
            "functions": list(set(functions[:20])),
        }

    def _logic_rule(self, text: str) -> Dict[str, Any]:
        rules = []
        for cond, action in re.findall(
            r"IF\s+(.+?)\s+THEN\s+(.+?)(?:\.|$)", text, re.IGNORECASE
        ):
            rules.append({"IF": cond.strip(), "THEN": action.strip()})
        for cond, action in re.findall(
            r"WHEN\s+(.+?)\s+THEN\s+(.+?)(?:\.|$)", text, re.IGNORECASE
        ):
            rules.append({"WHEN": cond.strip(), "THEN": action.strip()})
        triggers = re.findall(r"trigger:?\s*(.+)", text, re.IGNORECASE)
        return {
            "representation": "if_then_schema",
            "rules": rules[:20],
            "triggers": [t.strip()[:100] for t in triggers[:10]],
        }

    def _reasoning(self, text: str) -> Dict[str, Any]:
        pattern_types = []
        if re.search(r"\b(because|since|caused by|leads to)\b", text, re.I):
            pattern_types.append("causal")
        if re.search(r"\b(probability|likely|probable|chance)\b", text, re.I):
            pattern_types.append("probabilistic")
        if re.search(r"\b(all|every|some|none|if.*then)\b", text, re.I):
            pattern_types.append("deductive")
        if re.search(r"\b(correlat|associat|trend)\b", text, re.I):
            pattern_types.append("correlational")
        return {
            "representation": "reasoning_pattern",
            "pattern_types": pattern_types or ["general"],
            "excerpt": text[:400],
        }

    def _quantitative(self, text: str) -> Dict[str, Any]:
        numbers = re.findall(r"\b(\d+(?:\.\d+)?)\s*(%|ms|sec|kb|mb|gb|tokens)?\b", text)
        thresholds = re.findall(
            r"(?:threshold|min|max|score|weight)\s*[=:]\s*([\d.]+)", text, re.I
        )
        return {
            "representation": "numeric_schema",
            "values": [{"value": n, "unit": u} for n, u in numbers[:20]],
            "thresholds": [float(t) for t in thresholds[:10]],
        }

    def _workflow(self, text: str) -> Dict[str, Any]:
        arrow_chains = re.findall(r"(\w[\w\s]{0,30}?)(?:→|->)(\w[\w\s]{0,30}?)", text)
        nodes: List[str] = []
        edges = []
        for src, dst in arrow_chains:
            src, dst = src.strip(), dst.strip()
            if src not in nodes:
                nodes.append(src)
            if dst not in nodes:
                nodes.append(dst)
            edges.append({"from": src, "to": dst})
        stages = re.findall(r"(?:step|stage|phase)\s*\d+\s*[:.)\-]?\s*(.+)", text, re.I)
        return {
            "representation": "dag",
            "nodes": nodes[:20],
            "edges": edges[:30],
            "stages": [s.strip()[:100] for s in stages[:10]],
        }

    def _schema(self, text: str) -> Dict[str, Any]:
        kv = re.findall(r"^\s{0,4}(\w[\w_]*)\s*:\s*(.+)", text, re.MULTILINE)
        return {
            "representation": "json_schema",
            "fields": [{"field": k, "value": v.strip()[:100]} for k, v in kv[:30]],
        }

    def _generic(self, text: str) -> Dict[str, Any]:
        return {"representation": "raw", "excerpt": text[:500]}
