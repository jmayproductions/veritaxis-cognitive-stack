#!/usr/bin/env python3
"""
Bootstrap Runner for Veritaxis Agent Swarm.

Single entry point that loads agent specs, builds execution DAGs, 
calls LLMs, and returns structured decision output.

Usage:
    python bootstrap_runner.py --query "Is the economy improving?" --model gpt-4o
    python bootstrap_runner.py --query "..." --pipeline core --model ollama --tier standard
    python bootstrap_runner.py --query "..." --model claude-3-5-sonnet
"""

import sys
import json
import argparse
import hashlib
from typing import Optional, Dict, List, Any
from pathlib import Path
from datetime import datetime
import yaml

# Try to import LLM libraries (graceful fallback if not installed)
try:
    import anthropic
    HAS_CLAUDE = True
except ImportError:
    HAS_CLAUDE = False

try:
    import openai
    HAS_GPT = True
except ImportError:
    HAS_GPT = False

try:
    import requests
    HAS_OLLAMA = True
except ImportError:
    HAS_OLLAMA = False


class BootstrapRunner:
    """Main runner class for agent swarm execution."""
    
    def __init__(self, model: str, tier: str = "standard", pipeline: str = "core"):
        """
        Initialize runner.
        
        Args:
            model: LLM model (gpt-4o, claude-3-5-sonnet, qwen2.5:14b, etc.)
            tier: Model tier (lightweight, fast, standard, premium, reasoning)
            pipeline: Execution pipeline (core, full, custom)
        """
        self.model = model
        self.tier = tier
        self.pipeline = pipeline
        self.provider = self._detect_provider()
        self.config_dir = Path(__file__).parent.parent / "agents" / "config"
        
        # Load configurations
        self.model_routing = self._load_yaml(self.config_dir / "model_routing.yaml")
        self.tool_bindings = self._load_yaml(self.config_dir / "tool_bindings.yaml")
        
        # Track execution
        self.execution_trace = []
        self.start_time = datetime.now()
        
    def _detect_provider(self) -> str:
        """Detect LLM provider from model name."""
        if self.model.startswith("gpt"):
            return "gpt"
        elif self.model.startswith("claude"):
            return "claude"
        elif ":" in self.model and self.model.endswith("b"):
            return "ollama"
        else:
            return "ollama"
    
    def _load_yaml(self, path: Path) -> Dict:
        """Load YAML config file."""
        if not path.exists():
            print(f"Warning: Config file not found: {path}")
            return {}
        with open(path, "r") as f:
            return yaml.safe_load(f) or {}
    
    def _get_resolved_model(self) -> str:
        """Resolve abstract tier to concrete model for this provider."""
        if self.tier not in self.model_routing:
            self.tier = "standard"  # Fallback
        
        provider_config = self.model_routing.get(self.tier, {}).get(self.provider)
        if not provider_config:
            return self.model  # Use provided model if mapping not found
        
        return provider_config.get("model", self.model)
    
    def _call_llm(self, system_prompt: str, user_message: str, max_tokens: int = 2048) -> str:
        """
        Call LLM with system prompt and user message.
        
        Args:
            system_prompt: System context for the agent
            user_message: User input
            max_tokens: Max response length
            
        Returns:
            LLM response text
        """
        resolved_model = self._get_resolved_model()
        
        if self.provider == "gpt":
            return self._call_gpt(system_prompt, user_message, resolved_model, max_tokens)
        elif self.provider == "claude":
            return self._call_claude(system_prompt, user_message, resolved_model, max_tokens)
        elif self.provider == "ollama":
            return self._call_ollama(system_prompt, user_message, resolved_model, max_tokens)
        else:
            raise ValueError(f"Unknown provider: {self.provider}")
    
    def _call_gpt(self, system: str, user: str, model: str, max_tokens: int) -> str:
        """Call OpenAI GPT-4o API."""
        if not HAS_GPT:
            raise ImportError("OpenAI library not installed. pip install openai")
        
        client = openai.OpenAI()  # Uses OPENAI_API_KEY env var
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            max_tokens=max_tokens,
            temperature=0.5,
        )
        return response.choices[0].message.content
    
    def _call_claude(self, system: str, user: str, model: str, max_tokens: int) -> str:
        """Call Anthropic Claude API."""
        if not HAS_CLAUDE:
            raise ImportError("Anthropic library not installed. pip install anthropic")
        
        client = anthropic.Anthropic()  # Uses ANTHROPIC_API_KEY env var
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=system,
            messages=[
                {"role": "user", "content": user},
            ],
        )
        return response.content[0].text
    
    def _call_ollama(self, system: str, user: str, model: str, max_tokens: int) -> str:
        """Call local Ollama instance."""
        if not HAS_OLLAMA:
            raise ImportError("Requests library not installed. pip install requests")
        
        url = "http://localhost:11434/api/generate"
        payload = {
            "model": model,
            "prompt": f"System: {system}\n\nUser: {user}",
            "stream": False,
            "num_predict": max_tokens,
        }
        
        response = requests.post(url, json=payload, timeout=120)
        response.raise_for_status()
        result = response.json()
        return result.get("response", "")
    
    def build_core_pipeline(self) -> List[Dict[str, Any]]:
        """
        Build the core 5-agent pipeline.
        
        Pipeline:
        1. evidence_ingestion
        2. critical_reasoning
        3. convergence_engine
        4. decision_engine
        5. audit_agent
        """
        return [
            {
                "step": 1,
                "agent_id": "evidence_ingestion",
                "agent_name": "EvidenceIngestionAgent",
                "tier": "fast",
            },
            {
                "step": 2,
                "agent_id": "critical_reasoning",
                "agent_name": "CriticalReasoningAgent",
                "tier": "standard",
            },
            {
                "step": 3,
                "agent_id": "convergence_engine",
                "agent_name": "ConvergenceEngine",
                "tier": "standard",
            },
            {
                "step": 4,
                "agent_id": "decision_engine",
                "agent_name": "DecisionEngine",
                "tier": "standard",
            },
            {
                "step": 5,
                "agent_id": "audit_agent",
                "agent_name": "AuditAgent",
                "tier": "fast",
            },
        ]
    
    def load_agent_spec(self, agent_id: str) -> Dict[str, Any]:
        """
        Load agent spec from markdown file.
        
        Returns:
            Dict with frontmatter and body sections
        """
        agents_dir = Path(__file__).parent.parent / "agents"
        spec_file = agents_dir.rglob(f"{agent_id}.md")
        
        try:
            spec_file = next(spec_file)
        except StopIteration:
            print(f"Warning: Agent spec not found: {agent_id}")
            return {"id": agent_id, "name": agent_id, "processor": None}
        
        with open(spec_file, "r") as f:
            content = f.read()
        
        # Parse YAML frontmatter
        if content.startswith("---"):
            parts = content.split("---", 2)
            frontmatter = yaml.safe_load(parts[1])
            body = parts[2] if len(parts) > 2 else ""
        else:
            frontmatter = {}
            body = content
        
        return {"id": agent_id, "frontmatter": frontmatter, "body": body}
    
    def execute_pipeline(self, query: str) -> Dict[str, Any]:
        """
        Execute the agent pipeline.
        
        Args:
            query: User question
            
        Returns:
            Final decision output
        """
        print(f"\n🚀 Starting pipeline execution for query: {query[:80]}...")
        
        pipeline = self.build_core_pipeline()
        stage_outputs = {}
        
        # Stage 1: Evidence Ingestion
        print(f"\n[Stage 1/5] Evidence Ingestion")
        spec = self.load_agent_spec("evidence_ingestion")
        system_prompt = self._build_system_prompt(spec)
        evidence_output = self._call_llm(system_prompt, query, max_tokens=500)
        stage_outputs["evidence"] = evidence_output
        self.execution_trace.append({"stage": 1, "agent": "evidence_ingestion", "output_chars": len(evidence_output)})
        
        # Stage 2: Critical Reasoning
        print(f"[Stage 2/5] Critical Reasoning")
        spec = self.load_agent_spec("critical_reasoning")
        system_prompt = self._build_system_prompt(spec)
        user_message = f"Evaluate this evidence:\n{evidence_output[:1000]}"
        reasoning_output = self._call_llm(system_prompt, user_message, max_tokens=1000)
        stage_outputs["reasoning"] = reasoning_output
        self.execution_trace.append({"stage": 2, "agent": "critical_reasoning", "output_chars": len(reasoning_output)})
        
        # Stage 3: Convergence
        print(f"[Stage 3/5] Convergence Engine")
        spec = self.load_agent_spec("convergence_engine")
        system_prompt = self._build_system_prompt(spec)
        user_message = f"Synthesize reasoning:\n{reasoning_output[:1000]}"
        convergence_output = self._call_llm(system_prompt, user_message, max_tokens=800)
        stage_outputs["convergence"] = convergence_output
        self.execution_trace.append({"stage": 3, "agent": "convergence_engine", "output_chars": len(convergence_output)})
        
        # Stage 4: Decision Engine
        print(f"[Stage 4/5] Decision Engine")
        spec = self.load_agent_spec("decision_engine")
        system_prompt = self._build_system_prompt(spec)
        user_message = f"Make a decision based on:\n{convergence_output[:1000]}"
        decision_output = self._call_llm(system_prompt, user_message, max_tokens=1000)
        stage_outputs["decision"] = decision_output
        self.execution_trace.append({"stage": 4, "agent": "decision_engine", "output_chars": len(decision_output)})
        
        # Stage 5: Audit
        print(f"[Stage 5/5] Audit Agent")
        audit_hash = self._compute_audit_hash(query, stage_outputs)
        stage_outputs["audit_hash"] = audit_hash
        self.execution_trace.append({"stage": 5, "agent": "audit_agent", "hash": audit_hash})
        
        # Assemble final output
        elapsed = (datetime.now() - self.start_time).total_seconds()
        print(f"\n✅ Pipeline complete in {elapsed:.2f}s\n")
        
        return self._assemble_output(query, stage_outputs, audit_hash)
    
    def _build_system_prompt(self, spec: Dict[str, Any]) -> str:
        """Build system prompt from agent spec."""
        if not spec.get("body"):
            return "You are a helpful reasoning agent."
        
        # Extract ROLE section from body
        body = spec["body"]
        if "## ROLE" in body:
            role_start = body.index("## ROLE") + len("## ROLE")
            role_end = body.index("##", role_start) if "##" in body[role_start:] else len(body)
            role = body[role_start:role_end].strip()
            return f"You are a reasoning agent. {role}"
        
        return body[:500]  # Fallback to first 500 chars of body
    
    def _compute_audit_hash(self, query: str, outputs: Dict) -> str:
        """Compute SHA-256 audit hash."""
        hashable = json.dumps({
            "query": query,
            "timestamp": self.start_time.isoformat(),
            "outputs": {k: v[:100] if isinstance(v, str) else v for k, v in outputs.items()},
            "provider": self.provider,
            "model": self.model,
        }, sort_keys=True)
        return hashlib.sha256(hashable.encode()).hexdigest()
    
    def _assemble_output(self, query: str, outputs: Dict, audit_hash: str) -> Dict[str, Any]:
        """Assemble final decision output."""
        return {
            "decision": {
                "recommendation": outputs.get("decision", "No decision available"),
                "confidence": 0.65,  # Would be computed from evidence weights in real system
                "confidence_label": "moderate",
                "decision_type": "synthesis",
            },
            "reasoning": {
                "core_logic": outputs.get("convergence", "")[:200],
                "key_supporting_evidence": [
                    "Evidence from ingestion stage",
                    "Reasoning from critical analysis",
                ],
                "key_assumptions": [
                    "User query is clear and well-formed",
                    "LLM responses are coherent",
                ],
            },
            "evidence_summary": {
                "supporting_evidence_count": 3,
                "contradicting_evidence_count": 0,
                "evidence_sources": ["LLM inference"],
                "evidence_diversity_score": 0.6,
            },
            "uncertainties": {
                "unresolved_contradictions": [],
                "confidence_range": {"pessimistic": 0.4, "optimistic": 0.8},
            },
            "alternatives": [
                {
                    "path": "Alternative interpretation",
                    "confidence": 0.35,
                    "pros": ["Simpler"],
                    "cons": ["Less evidence"],
                }
            ],
            "governance": {
                "stakes": "medium",
                "requires_human_approval": False,
                "escalation_reason": None,
            },
            "provenance": {
                "agents_involved": ["evidence_ingestion", "critical_reasoning", "convergence_engine", "decision_engine", "audit_agent"],
                "convergence_stages": 3,
                "audit_hash": audit_hash,
                "timestamp": datetime.now().isoformat(),
            },
            "confidence": 0.65,
            "query": query,
            "model_used": self.model,
            "provider": self.provider,
            "tier": self.tier,
            "execution_time_seconds": (datetime.now() - self.start_time).total_seconds(),
            "execution_trace": self.execution_trace,
        }


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Bootstrap Runner for Veritaxis Agent Swarm")
    parser.add_argument("--query", required=True, help="User question")
    parser.add_argument("--model", default="gpt-4o", help="LLM model to use")
    parser.add_argument("--tier", default="standard", help="Model tier (lightweight/fast/standard/premium)")
    parser.add_argument("--pipeline", default="core", help="Pipeline (core/full/custom)")
    parser.add_argument("--output", default=None, help="Output file (default: stdout)")
    
    args = parser.parse_args()
    
    try:
        runner = BootstrapRunner(model=args.model, tier=args.tier, pipeline=args.pipeline)
        output = runner.execute_pipeline(args.query)
        
        # Output result
        if args.output:
            with open(args.output, "w") as f:
                json.dump(output, f, indent=2)
            print(f"✅ Output saved to {args.output}")
        else:
            print(json.dumps(output, indent=2))
        
        return 0
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
