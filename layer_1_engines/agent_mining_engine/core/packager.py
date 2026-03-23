"""
Agent Packager — exports AgentSpec objects as Markdown, JSON, or hybrid.

Output format matches the Veritaxis agent file convention.
"""
from __future__ import annotations

import json
from typing import Any, Dict

from ..models import AgentSpec


class AgentPackager:
    """Render agents as Veritaxis-format markdown or JSON."""

    def to_md(self, agent: AgentSpec) -> str:
        inputs_str = "\n".join(f"- {i}" for i in agent.inputs)
        rules_str = "\n".join(f"- {r}" for r in agent.rules)
        sources = ", ".join(agent.source_entities[:5])

        return (
            f"# AGENT: {agent.agent_name}\n\n"
            f"## Metadata\n"
            f"- **Domain:** {agent.domain}\n"
            f"- **Confidence:** {agent.confidence:.2f}\n"
            f"- **Source entities:** {sources}\n"
            f"- **Description:** {agent.description}\n\n"
            f"## ROLE\n{agent.description}\n\n"
            f"## INPUTS\n{inputs_str}\n\n"
            f"## OUTPUT\n{agent.output_type}\n\n"
            f"## RULES\n{rules_str}\n\n"
            f"## FAIL-SAFES\n"
            f"- IF confidence < 0.5 → flag for human review\n"
            f"- IF input missing required field → raise validation error\n"
            f"- IF rule conflict detected → escalate to conflict_resolution engine\n\n"
            f"## LOG DESTINATION\n"
            f"agent_logs/{agent.agent_name.lower()}.log\n"
        )

    def to_json(self, agent: AgentSpec) -> Dict[str, Any]:
        return {
            "agent_name": agent.agent_name,
            "domain": agent.domain,
            "confidence": agent.confidence,
            "inputs": agent.inputs,
            "output_type": agent.output_type,
            "rules": agent.rules,
            "source_entities": agent.source_entities,
            "description": agent.description,
            "fail_safes": [
                "low_confidence_guard",
                "input_validation",
                "conflict_escalation",
            ],
            "log_destination": f"agent_logs/{agent.agent_name.lower()}.log",
        }

    def to_json_string(self, agent: AgentSpec, indent: int = 2) -> str:
        return json.dumps(self.to_json(agent), indent=indent)

    def to_hybrid(self, agent: AgentSpec) -> Dict[str, str]:
        return {"md": self.to_md(agent), "json": self.to_json_string(agent)}
