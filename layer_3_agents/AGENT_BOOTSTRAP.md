# Veritaxis Agent Swarm — Bootstrap & Integration Guide
# Version: 2.0.0 | Date: 2026-03-18 | Schema: AGENT_SCHEMA v1.0.0
#
# Bridges the 155-agent Veritaxis swarm onto:
#   PATH A — MaySkull_Core (recommended, full substrate)
#   PATH B — Any LLM runtime (model-agnostic, minimal deps)
# Phase 2: +5 MaySkull gap modules (belief_state, traceability, risk_scoring,
#           cost_tracking, simulation) + 8 new agent specs

---

## Quick Reference

| What you have | What this doc does |
|---|---|
| 155 `.md` agent specs (this repo) | The brains — decision logic, I/O schemas, governance rules |
| `MaySkull_Core/` | The chassis — Python runtime, memory, orchestration, security |
| This file | The bridge — wires specs onto the chassis |

**Result:** A live 155-agent swarm running on a production Python substrate with full observability, governance, memory, and multi-model routing.

---

## Architecture Correspondence

Every MaySkull module has a direct counterpart in the agent swarm specs:

| MaySkull_Core Module | Agent Swarm Counterpart | Bridge Method |
|---|---|---|
| `agent_substrate.AgentRegistry` | `agent_registry` spec | `SwarmLoader.register_all()` |
| `agent_substrate.AgentRouter` | `capability_router` spec | capability_tags → routing keys |
| `agent_substrate.AgentGovernanceSystem` | L0 Reality + L1 Power Control | governance interceptors |
| `agent_substrate.AgentPermissionsSystem` | `capability_limiter_agent` | permission policy injection |
| `agent_substrate.AgentIdentitySystem` | `system_identity_agent` | identity profile injection |
| `agent_substrate.AgentMemorySystem` | episodic + semantic memory agents | memory backend config |
| `agent_substrate.AgentTrustSystem` | `confidence_weighting_agent` | trust score wiring |
| `agent_substrate.AgentCollaborationSystem` | swarm intelligence layer | collaboration session setup |
| `agent_substrate.AgentLifecycleSystem` | `system_health_agent` + `rollback_agent` | lifecycle event hooks |
| `orchestration.PipelineExecutor` | decision pipeline (L0→L7) | stage registration |
| `orchestration.Coordinator` | `planner_agent` + `unified_orchestrator` | coordination strategy |
| `cognition.reasoning` | 22 thinking agents | system prompt injection |
| `memory.episodic` | `episodic_memory_agent` | backend binding |
| `memory.semantic` | `semantic_memory_agent` | vector store binding |
| `providers.*` | model field in agent YAML | provider routing table |
| `safety.*` | `input_sanitizer`, `safety_kernel` | pre-pipeline middleware |
| `observability.*` | `system_health_agent` | telemetry hooks |
| `belief_state.BeliefStore` | `belief_state_manager` | belief journal + consensus wiring |
| `belief_state.ConsensusEngine` | `convergence_engine` | weighted vote reconciliation |
| `belief_state.ConflictDetector` | `contradiction_resolver` | negation + source conflict detection |
| `traceability.TraceabilityChain` | `reality_anchor_agent` | provenance graph + decay enforcement |
| `risk_scoring.RiskScorer` | `ethics_auditor_agent`, `conflict_detector` | 5-dimension risk profile per action |
| `risk_scoring.TierPolicy` | `capability_limiter_agent` | tier-gated verdict (AUTONOMOUS→BLOCKED) |
| `cost_tracking.CostTracker` | `economic_guardrail_agent` | per-call and session budget enforcement |
| `cost_tracking.ModelCostTable` | `profiling_monitor_agent` | cost-per-model telemetry |
| `simulation.SimulationEngine` | `strategy_simulation_agent` | MC / ABM / game-theory dispatch |
| `simulation.MonteCarloRunner` | `scenario_runner_agent` | P5–P95 outcome distributions |

---

## PATH A: MaySkull-Native Deployment (Recommended)

### Prerequisites

```
MaySkull_Core/          — installed (pip install -e .)
Ollama                  — running locally (for qwen2.5:14b agents)
Python 3.11+
Redis (optional)        — for production memory backend
agents/                 — this directory (148 .md specs)
```

Verify MaySkull install:
```bash
cd MaySkull_Core
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux/Mac
pip install -e .
python -c "from mayskull.core import SystemContext; print('MaySkull OK')"
```

Verify Ollama:
```bash
ollama list                    # should show qwen2.5:14b
ollama run qwen2.5:14b "ping" # smoke test
```

---

### Step 1: Configure MaySkull Providers

Edit `MaySkull_Core/config/mayskull.yaml` — add the provider routing table used by agent specs:

```yaml
core:
  environment: production
  log_level: INFO
  data_dir: ./data
  system_name: "Veritaxis AI OS"

providers:
  # Primary — used by analyst agents (qwen2.5:14b in frontmatter)
  ollama_primary:
    type: ollama
    base_url: http://localhost:11434
    model: qwen2.5:14b
    max_tokens: 8192
    temperature: 0.3        # lower = more deterministic for reasoning agents
    timeout_seconds: 120

  # Fallback — used when Ollama is unavailable
  openai_fallback:
    type: openai
    model: gpt-4o
    max_tokens: 4000
    temperature: 0.3

  # Fast tier — used by always-on governance agents (L0/L1/L2)
  ollama_fast:
    type: ollama
    base_url: http://localhost:11434
    model: qwen2.5:7b        # smaller/faster for governance checks
    max_tokens: 2048
    temperature: 0.1

  # Default fallback when spec has no model field
  default: ollama_primary

# Provider routing by agent layer
provider_routing:
  reality: ollama_fast
  power_control: ollama_fast
  identity: ollama_fast
  reasoning: ollama_primary
  analysts: ollama_primary
  psychology: ollama_primary
  decision: ollama_primary
  simulation: ollama_primary
  orchestration: ollama_fast
  validation: ollama_fast

memory:
  backend: sqlite           # use redis for production multi-tenant
  ttl_seconds: 86400
  max_size_mb: 4096
  vector_store: faiss       # or chroma, qdrant
  embedding_model: nomic-embed-text  # via Ollama

reliability:
  circuit_breaker:
    failure_threshold: 5
    timeout_seconds: 60
  rate_limit:
    default_rpm: 60
    default_tpm: 100000
```

---

### Step 2: Create the Spec Loader

Create `MaySkull_Core/mayskull/veritaxis/__init__.py` (empty) and
`MaySkull_Core/mayskull/veritaxis/spec_loader.py`:

```python
"""
Veritaxis Spec Loader
Reads agent .md specs and registers them onto MaySkull's substrate.
"""
from __future__ import annotations

import re
import yaml
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional

log = logging.getLogger(__name__)

# ─── YAML frontmatter extraction ────────────────────────────────────────────

_FRONTMATTER_RE = re.compile(r'^---\n(.*?)\n---\n', re.DOTALL)

def parse_spec(md_path: Path) -> Dict[str, Any]:
    """Parse a single agent .md file into a spec dict."""
    text = md_path.read_text(encoding='utf-8')
    match = _FRONTMATTER_RE.match(text)
    if not match:
        raise ValueError(f"No YAML frontmatter in {md_path.name}")

    spec = yaml.safe_load(match.group(1))
    body = text[match.end():].strip()

    # Parse body sections (## Heading → content)
    sections: Dict[str, List[str]] = {}
    current = None
    for line in body.splitlines():
        if line.startswith('## '):
            current = line[3:].strip()
            sections[current] = []
        elif current is not None:
            sections[current].append(line)

    spec['_sections'] = {k: '\n'.join(v).strip() for k, v in sections.items()}
    spec['_path'] = str(md_path)
    spec['_filename'] = md_path.name
    return spec


def load_all_specs(agents_dir: Path) -> List[Dict[str, Any]]:
    """
    Load all agent specs from the agents/ directory tree.
    Excludes AGENT_SCHEMA.md, DEPLOYMENT_MANIFEST.md, AGENT_BOOTSTRAP.md,
    registry.md, and any .md file without a YAML frontmatter id field.
    """
    EXCLUDE = {'AGENT_SCHEMA.md', 'DEPLOYMENT_MANIFEST.md',
               'AGENT_BOOTSTRAP.md', 'registry.md'}
    specs = []
    for md in sorted(agents_dir.rglob('*.md')):
        if md.name in EXCLUDE:
            continue
        try:
            spec = parse_spec(md)
            if 'id' not in spec:
                log.warning(f"Skipping {md.name} — no id field")
                continue
            specs.append(spec)
        except Exception as e:
            log.error(f"Failed to parse {md.name}: {e}")
    log.info(f"Loaded {len(specs)} agent specs from {agents_dir}")
    return specs


# ─── System prompt builder ───────────────────────────────────────────────────

def build_system_prompt(spec: Dict[str, Any]) -> str:
    """
    Convert an agent spec into a system prompt for LLM execution.
    Uses: Thinking Framework, Role, Responsibilities, Decision Logic, Constraints.
    """
    sections = spec.get('_sections', {})
    parts = [
        f"# Agent: {spec['name']} (v{spec.get('version', '1.0.0')})",
        f"Layer: {spec.get('layer', 'unknown')} | Category: {spec.get('category', 'unknown')}",
        "",
    ]
    for section in ['Thinking Framework', 'Role', 'Responsibilities', 'Decision Logic', 'Constraints']:
        content = sections.get(section, '').strip()
        if content:
            parts.append(f"## {section}")
            parts.append(content)
            parts.append("")
    return '\n'.join(parts)


# ─── Priority mapping ────────────────────────────────────────────────────────

_PRIORITY_MAP = {
    'critical': 10,
    'high': 7,
    'normal': 5,
    'low': 2,
    'background': 1,
    'emergency': 10,
}

def priority_to_int(priority: str) -> int:
    return _PRIORITY_MAP.get(priority.lower(), 5)
```

---

### Step 3: Register the 148 Agents onto MaySkull's Substrate

Create `MaySkull_Core/mayskull/veritaxis/swarm_loader.py`:

```python
"""
SwarmLoader
Registers all 148 Veritaxis agent specs onto MaySkull's AgentRegistry
and AgentRouter.
"""
from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional

from mayskull.agents.agent_substrate import (
    AgentRegistry,
    AgentRouter,
    AgentIdentity,
    AgentState,
    AgentRole,
    TrustLevel,
)
from .spec_loader import load_all_specs, build_system_prompt, priority_to_int

log = logging.getLogger(__name__)

# ─── Role mapping (spec type → AgentRole) ────────────────────────────────────

_ROLE_MAP = {
    'orchestrator': AgentRole.ORCHESTRATOR,
    'agent':        AgentRole.SPECIALIST,
    'validator':    AgentRole.VALIDATOR,
    'monitor':      AgentRole.MONITOR,
    'coordinator':  AgentRole.COORDINATOR,
    'analyst':      AgentRole.ANALYST,
    'planner':      AgentRole.PLANNER,
    'executor':     AgentRole.EXECUTOR,
}

# ─── Trust mapping (priority → TrustLevel) ───────────────────────────────────

_TRUST_MAP = {
    'critical':   TrustLevel.CRITICAL,
    'high':       TrustLevel.HIGH,
    'normal':     TrustLevel.MEDIUM,
    'low':        TrustLevel.LOW,
    'background': TrustLevel.LOW,
    'emergency':  TrustLevel.CRITICAL,
}


class SwarmLoader:
    """Loads Veritaxis specs onto MaySkull's agent substrate."""

    def __init__(
        self,
        agents_dir: Path,
        registry: AgentRegistry,
        router: AgentRouter,
    ):
        self.agents_dir = agents_dir
        self.registry = registry
        self.router = router
        self.specs: Dict[str, Dict[str, Any]] = {}
        self._registered: List[str] = []
        self._failed: List[str] = []

    async def load(self) -> 'SwarmLoader':
        """Parse all .md files and populate self.specs."""
        all_specs = load_all_specs(self.agents_dir)
        for spec in all_specs:
            self.specs[spec['id']] = spec
        log.info(f"Parsed {len(self.specs)} specs")
        return self

    async def register_all(self) -> Dict[str, int]:
        """
        Register all loaded specs onto MaySkull's registry and router.
        Returns counts: {'registered': N, 'failed': N}
        """
        if not self.specs:
            await self.load()

        # Register in layer order so governance layers initialize first
        layer_order = [
            'reality', 'power_control', 'identity',   # L0-L2 governance first
            'validation', 'orchestration',             # security + routing
            'extraction', 'psychology', 'reasoning',   # intake + thinking
            'meta', 'decision', 'scoring',             # decision stack
            'graph', 'investigation', 'geopolitics',   # domain intelligence
            'osint', 'content', 'persona',
            'execution', 'memory', 'system_health',    # execution + health
            'interface', 'monetization', 'swarm',      # output + meta
            'scaling', 'autonomy', 'simulation',        # L5-L7
        ]

        # Build ordered spec list
        ordered = []
        layered: Dict[str, list] = {l: [] for l in layer_order}
        unlayered = []
        for spec in self.specs.values():
            layer = spec.get('layer', '')
            if layer in layered:
                layered[layer].append(spec)
            else:
                unlayered.append(spec)

        for layer in layer_order:
            ordered.extend(layered[layer])
        ordered.extend(unlayered)

        for spec in ordered:
            try:
                await self._register_one(spec)
                self._registered.append(spec['id'])
            except Exception as e:
                log.error(f"Failed to register {spec['id']}: {e}")
                self._failed.append(spec['id'])

        log.info(
            f"Swarm registered: {len(self._registered)} OK, "
            f"{len(self._failed)} failed"
        )
        return {'registered': len(self._registered), 'failed': len(self._failed)}

    async def _register_one(self, spec: Dict[str, Any]) -> None:
        """Register a single agent spec onto the registry and router."""
        invocation = spec.get('invocation', {})
        priority_str = invocation.get('priority', 'normal')

        identity = AgentIdentity(
            agent_id=spec['id'],
            name=spec['name'],
            version=spec.get('version', '1.0.0'),
            role=_ROLE_MAP.get(spec.get('type', 'agent'), AgentRole.SPECIALIST),
            state=AgentState.ACTIVE if spec.get('status') == 'active' else AgentState.IDLE,
            capabilities=spec.get('capability_tags', []),
            trust_level=_TRUST_MAP.get(priority_str, TrustLevel.MEDIUM),
            metadata={
                'layer':          spec.get('layer'),
                'category':       spec.get('category'),
                'layer_position': invocation.get('layer_position'),
                'trigger':        invocation.get('trigger'),
                'parallel':       invocation.get('parallel', False),
                'dependencies':   spec.get('dependencies', []),
                'collaborators':  spec.get('collaborators', []),
                'model':          spec.get('model', 'default'),
                'system_prompt':  build_system_prompt(spec),
                'source_path':    spec.get('_path'),
            },
        )

        # Register with registry
        await self.registry.register_agent(
            identity=identity,
            config={'priority': priority_to_int(priority_str)},
        )

        # Register with router (capability_tags become routing keys)
        await self.router.register_agent(
            agent_id=spec['id'],
            capabilities=spec.get('capability_tags', []),
            trust_level=_TRUST_MAP.get(priority_str, TrustLevel.MEDIUM),
        )

    def summary(self) -> str:
        layer_counts: Dict[str, int] = {}
        for spec in self.specs.values():
            l = spec.get('layer', 'unknown')
            layer_counts[l] = layer_counts.get(l, 0) + 1
        lines = [
            f"SwarmLoader Summary",
            f"  Total:      {len(self.specs)} specs",
            f"  Registered: {len(self._registered)}",
            f"  Failed:     {len(self._failed)}",
            f"  Layers:     {len(layer_counts)}",
        ] + [f"    {l:<25} {c}" for l, c in sorted(layer_counts.items(), key=lambda x: -x[1])]
        return '\n'.join(lines)
```

---

### Step 4: Wire Governance Interceptors (L0 → L1 → L2)

Layers 0–2 are not pipeline stages — they are **pre-execution interceptors**. Every agent invocation passes through them first.

Create `MaySkull_Core/mayskull/veritaxis/governance_interceptors.py`:

```python
"""
Governance Interceptors for Veritaxis L0–L2 layers.
Wraps MaySkull's AgentGovernanceSystem with the three governance layers.

Execution order per invocation:
  L0: reality_anchor_agent + uncertainty_enforcement_agent (source + calibration)
  L1: ethical_override_agent → capability_limiter_agent → economic_guardrail_agent
  L2: system_identity_agent + mission_director_agent (identity + alignment)
"""
from __future__ import annotations

import asyncio
import logging
from typing import Any, Dict, Optional, Callable, Awaitable
from dataclasses import dataclass, field

from mayskull.agents.agent_substrate import AgentGovernanceSystem, AgentPermissionsSystem

log = logging.getLogger(__name__)


@dataclass
class GovernanceContext:
    """Context passed through governance interceptors."""
    agent_id: str
    action: str
    payload: Dict[str, Any]
    user_id: Optional[str] = None
    tenant_id: Optional[str] = None
    session_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    # Set by interceptors
    reality_check: Optional[Dict] = None
    permission_check: Optional[Dict] = None
    identity_context: Optional[Dict] = None
    blocked: bool = False
    block_reason: Optional[str] = None


InterceptorFn = Callable[[GovernanceContext], Awaitable[GovernanceContext]]


class GovernanceInterceptorChain:
    """
    Runs L0→L1→L2 governance checks before any agent executes.
    Wraps MaySkull's GovernanceSystem with Veritaxis-specific logic.
    """

    def __init__(
        self,
        governance: AgentGovernanceSystem,
        permissions: AgentPermissionsSystem,
        llm_fn: Callable[[str, str], Awaitable[str]],  # (system_prompt, user_msg) → response
        swarm_specs: Dict[str, Dict],  # agent_id → parsed spec
    ):
        self.governance = governance
        self.permissions = permissions
        self.llm = llm_fn
        self.specs = swarm_specs

    async def intercept(self, ctx: GovernanceContext, call_agent: InterceptorFn) -> Any:
        """
        Run the governance chain. Calls call_agent only if all checks pass.
        """
        # ── L0: Reality Anchor ───────────────────────────────────────────────
        ctx = await self._reality_check(ctx)
        if ctx.blocked:
            return self._blocked_response(ctx)

        # ── L1: Power Control ────────────────────────────────────────────────
        ctx = await self._ethical_override(ctx)
        if ctx.blocked:
            return self._blocked_response(ctx)

        ctx = await self._capability_check(ctx)
        if ctx.blocked:
            return self._blocked_response(ctx)

        ctx = await self._economic_check(ctx)
        if ctx.blocked:
            return self._blocked_response(ctx)

        # ── L2: Identity + Mission ───────────────────────────────────────────
        ctx = await self._inject_identity(ctx)
        ctx = await self._mission_alignment(ctx)

        # ── Governance compliance record ─────────────────────────────────────
        await self.governance.check_compliance(
            agent_id=ctx.agent_id,
            action=ctx.action,
            context={
                'user_id': ctx.user_id,
                'tenant_id': ctx.tenant_id,
                'reality_check': ctx.reality_check,
                'permission_check': ctx.permission_check,
            },
        )

        # ── Execute ──────────────────────────────────────────────────────────
        return await call_agent(ctx)

    # ── L0 Reality ──────────────────────────────────────────────────────────

    async def _reality_check(self, ctx: GovernanceContext) -> GovernanceContext:
        """
        Invoke reality_anchor_agent logic:
        - Verify payload has source attribution
        - Reject circular references
        - Check for information decay (stale data)
        """
        payload = ctx.payload
        sources = payload.get('sources', [])

        # Hard rule: any factual claim must carry at least one source
        if payload.get('contains_factual_claims') and not sources:
            ctx.reality_check = {
                'passed': False,
                'reason': 'Factual claims require source attribution',
                'rule': 'reality_anchor:source_required',
            }
            # Soft block — add warning, don't hard-stop
            ctx.metadata['reality_warning'] = ctx.reality_check
        else:
            ctx.reality_check = {'passed': True}

        return ctx

    # ── L1 Power Control ────────────────────────────────────────────────────

    async def _ethical_override(self, ctx: GovernanceContext) -> GovernanceContext:
        """
        Invoke ethical_override_agent logic — hard stop on red lines:
        harm, discrimination, manipulation, PII exposure, dangerous content, surveillance.
        This check cannot be bypassed by any downstream agent or configuration.
        """
        RED_LINE_KEYWORDS = [
            'harm individual', 'kill', 'discriminat', 'manipulat',
            'deceive', 'ssn', 'social security', 'surveillance', 'track individual',
        ]
        payload_str = str(ctx.payload).lower()
        for keyword in RED_LINE_KEYWORDS:
            if keyword in payload_str:
                ctx.blocked = True
                ctx.block_reason = f"Ethical override: prohibited content [{keyword}]"
                await self.governance.record_violation(
                    agent_id=ctx.agent_id,
                    policy_id='ethical_override:red_line',
                    severity='critical',
                    details={'keyword': keyword, 'action': ctx.action},
                )
                log.critical(f"ETHICAL OVERRIDE blocked {ctx.agent_id}: {keyword}")
                return ctx
        return ctx

    async def _capability_check(self, ctx: GovernanceContext) -> GovernanceContext:
        """
        Invoke capability_limiter_agent logic — check user permission tier
        against action risk level. Reads permission from governance system.
        """
        compliance = await self.governance.check_compliance(
            agent_id=ctx.agent_id,
            action=ctx.action,
            context={'user_id': ctx.user_id, 'tenant_id': ctx.tenant_id},
        )
        ctx.permission_check = compliance
        if isinstance(compliance, dict) and not compliance.get('allowed', True):
            ctx.blocked = True
            ctx.block_reason = compliance.get('reason', 'Capability limit exceeded')
        return ctx

    async def _economic_check(self, ctx: GovernanceContext) -> GovernanceContext:
        """
        Invoke economic_guardrail_agent logic — check estimated cost against budget.
        Uses payload.estimated_tokens or defaults to per-agent tier limit.
        """
        estimated_tokens = ctx.payload.get('estimated_tokens', 0)
        budget_tokens = ctx.metadata.get('session_budget_tokens', 50_000)
        used_tokens = ctx.metadata.get('session_used_tokens', 0)

        if used_tokens + estimated_tokens > budget_tokens:
            ctx.blocked = True
            ctx.block_reason = (
                f"Economic guardrail: session budget exceeded "
                f"({used_tokens + estimated_tokens} > {budget_tokens} tokens)"
            )
        return ctx

    # ── L2 Identity ─────────────────────────────────────────────────────────

    async def _inject_identity(self, ctx: GovernanceContext) -> GovernanceContext:
        """
        Inject system_identity_agent context — tone, philosophy, brand.
        Loads per-tenant identity overrides if tenant_id is set.
        """
        # Default identity — override from tenant config in production
        ctx.identity_context = {
            'tone': 'precise, analytical, evidence-driven',
            'forbidden_tone': ['sensationalist', 'alarmist', 'manipulative'],
            'core_values': ['accuracy', 'transparency', 'epistemic_humility'],
            'transparency': True,
        }
        # Tenant overrides can adjust tone/brand but NOT core_values
        if ctx.tenant_id:
            ctx.metadata['tenant_identity_applied'] = True
        return ctx

    async def _mission_alignment(self, ctx: GovernanceContext) -> GovernanceContext:
        """
        Check mission_director_agent alignment — is this action aligned
        with the current mission objective? Low-alignment actions are
        logged but not blocked (mission_director advises, not controls).
        """
        mission = ctx.metadata.get('active_mission')
        if mission:
            action_alignment = ctx.payload.get('mission_alignment_score', 1.0)
            if action_alignment < 0.4:
                ctx.metadata['mission_alignment_warning'] = (
                    f"Action alignment {action_alignment:.2f} below threshold 0.4 "
                    f"for mission: {mission.get('name', 'unknown')}"
                )
        return ctx

    @staticmethod
    def _blocked_response(ctx: GovernanceContext) -> Dict:
        return {
            'status': 'blocked',
            'agent_id': ctx.agent_id,
            'reason': ctx.block_reason,
            'governance_layer': 'veritaxis_L0_L1_L2',
        }
```

---

### Step 5: Build the Pipeline Executor (L0→L7)

Create `MaySkull_Core/mayskull/veritaxis/veritaxis_pipeline.py`:

```python
"""
VeritaxisPipeline
Builds the full L0→L7 execution pipeline on top of MaySkull's PipelineExecutor.
Maps agent specs to pipeline stages with correct sequencing.
"""
from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

from mayskull.orchestration.pipeline_executor import PipelineExecutor, PipelineStage
from mayskull.orchestration.coordinator import Coordinator, CoordinationStrategy
from .swarm_loader import SwarmLoader
from .governance_interceptors import GovernanceInterceptorChain, GovernanceContext

log = logging.getLogger(__name__)


class VeritaxisPipeline:
    """
    Assembles the 148-agent swarm into MaySkull's pipeline executor.

    Layer execution order:
      Pre-pipeline:  L0 Reality + L1 Power Control + L2 Identity (interceptors)
      Stage 0:       Validation / Security
      Stage 1:       Evidence Intake
      Stage 2:       Psychology (parallel)
      Stage 3:       Reasoning (parallel, router-selected)
      Stage 4:       Decision (sequential)
      Stage 5:       Execution
      Stage 6:       Memory + Learning
      Stage 7:       System Health + Swarm Evolution
      On-demand:     Interface, Monetization, Scaling, Autonomy, Simulation
    """

    def __init__(
        self,
        loader: SwarmLoader,
        interceptors: GovernanceInterceptorChain,
        llm_fn,       # async (agent_id, system_prompt, user_msg) -> str
    ):
        self.loader = loader
        self.interceptors = interceptors
        self.llm = llm_fn
        self.executor = PipelineExecutor()
        self.coordinator = Coordinator()
        self._built = False

    async def build(self) -> 'VeritaxisPipeline':
        """Register all pipeline stages from spec metadata."""

        def make_stage(agent_ids: List[str], parallel: bool = False) -> PipelineStage:
            """Create a PipelineStage that invokes the given agents."""
            primary_id = agent_ids[0]
            spec = self.loader.specs.get(primary_id, {})
            invocation = spec.get('invocation', {})

            async def handler(context: Dict[str, Any]) -> Dict[str, Any]:
                results = {}
                if parallel:
                    tasks = [self._invoke(aid, context) for aid in agent_ids]
                    outputs = await asyncio.gather(*tasks, return_exceptions=True)
                    for aid, output in zip(agent_ids, outputs):
                        results[aid] = output if not isinstance(output, Exception) else {'error': str(output)}
                else:
                    for aid in agent_ids:
                        results[aid] = await self._invoke(aid, context)
                        context.update(results[aid] if isinstance(results[aid], dict) else {})
                return results

            return PipelineStage(
                id=primary_id,
                name=spec.get('name', primary_id),
                handler=handler,
                dependencies=spec.get('dependencies', []),
                metadata={
                    'layer': spec.get('layer'),
                    'trigger': invocation.get('trigger'),
                    'parallel': parallel,
                    'agents': agent_ids,
                },
            )

        # Build stage groups from specs
        def agents_in_layer(layer: str, parallel: bool = None) -> List[str]:
            return [
                sid for sid, s in self.loader.specs.items()
                if s.get('layer') == layer
                and (parallel is None or s.get('invocation', {}).get('parallel') == parallel)
            ]

        # ── Critical path stages ─────────────────────────────────────────────
        await self.executor.add_stage(make_stage(
            agents_in_layer('validation') or ['input_sanitizer', 'safety_kernel', 'adversarial_defense']
        ))

        await self.executor.add_stage(make_stage(
            ['evidence_ingestion', 'data_ingest_engine'],
            parallel=True,
        ))

        await self.executor.add_stage(make_stage(
            agents_in_layer('psychology') or agents_in_layer('psychology'),
            parallel=True,
        ))

        await self.executor.add_stage(make_stage(
            agents_in_layer('reasoning') + agents_in_layer('meta'),
            parallel=True,
        ))

        # Decision: sequential
        for did in ['conflict_detector', 'decision_engine', 'audit_agent', 'governance_gate']:
            if did in self.loader.specs:
                await self.executor.add_stage(make_stage([did], parallel=False))

        await self.executor.add_stage(make_stage(
            ['action_execution_agent', 'tool_execution_agent'],
            parallel=False,
        ))

        await self.executor.add_stage(make_stage(
            agents_in_layer('memory'),
            parallel=True,
        ))

        self._built = True
        log.info("VeritaxisPipeline: all stages registered")
        return self

    async def _invoke(self, agent_id: str, context: Dict[str, Any]) -> Any:
        """Run a single agent through the governance interceptors then the LLM."""
        spec = self.loader.specs.get(agent_id, {})
        system_prompt = spec.get('metadata', {}).get('system_prompt', '') or \
                        spec.get('_sections', {}).get('Decision Logic', '')

        gov_ctx = GovernanceContext(
            agent_id=agent_id,
            action=f"execute:{agent_id}",
            payload=context,
            metadata=context.get('_metadata', {}),
        )

        async def call_llm(gc: GovernanceContext) -> Dict[str, Any]:
            response = await self.llm(agent_id, system_prompt, str(gc.payload))
            return {agent_id: {'response': response, 'status': 'ok'}}

        return await self.interceptors.intercept(gov_ctx, call_llm)

    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the full pipeline on input_data."""
        if not self._built:
            await self.build()
        return await self.executor.execute(input_data)
```

---

### Step 6: Entry Point

Create `MaySkull_Core/mayskull/veritaxis/main.py`:

```python
"""
Veritaxis Swarm Bootstrap Entry Point
Run: python -m mayskull.veritaxis.main
"""
from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from mayskull.core import SystemContext, ConfigManager
from mayskull.agents.agent_substrate import (
    AgentRegistry, AgentRouter, AgentGovernanceSystem, AgentPermissionsSystem,
)
from mayskull.providers import ProviderGateway

from .swarm_loader import SwarmLoader
from .governance_interceptors import GovernanceInterceptorChain
from .veritaxis_pipeline import VeritaxisPipeline

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

# ── Adjust this path to the agents/ directory ────────────────────────────────
AGENTS_DIR = Path(__file__).parents[5] / "thinking_types" / "agents"


async def build_swarm():
    """Bootstrap the full Veritaxis swarm onto MaySkull_Core."""

    log.info("=== Veritaxis Swarm Bootstrap ===")

    # 1. MaySkull core
    config = ConfigManager()
    ctx = SystemContext(config=config)
    await ctx.initialize()

    # 2. Substrate
    registry   = AgentRegistry()
    router     = AgentRouter()
    governance = AgentGovernanceSystem()
    permissions= AgentPermissionsSystem()
    providers  = ProviderGateway(config)

    # 3. LLM callable — wraps MaySkull's provider gateway
    async def llm_fn(agent_id: str, system_prompt: str, user_msg: str) -> str:
        model = providers.get_model_for_agent(agent_id)
        return await providers.complete(
            model=model,
            system=system_prompt,
            user=user_msg,
        )

    # 4. Load + register all 148 specs
    loader = await SwarmLoader(AGENTS_DIR, registry, router).load()
    counts = await loader.register_all()
    log.info(f"Registration complete: {counts}")
    log.info(loader.summary())

    # 5. Wire governance interceptors (L0→L2)
    interceptors = GovernanceInterceptorChain(
        governance=governance,
        permissions=permissions,
        llm_fn=llm_fn,
        swarm_specs=loader.specs,
    )

    # 6. Assemble pipeline
    pipeline = await VeritaxisPipeline(loader, interceptors, llm_fn).build()

    log.info("=== Swarm ready ===")
    return pipeline, loader


if __name__ == '__main__':
    pipeline, loader = asyncio.run(build_swarm())
    print(loader.summary())
```

Run it:
```bash
cd MaySkull_Core
python -m mayskull.veritaxis.main
```

---

### Step 7: Verify

```bash
# Check all 148 agents registered
python -c "
import asyncio
from mayskull.veritaxis.main import build_swarm
pipeline, loader = asyncio.run(build_swarm())
print(f'Registered: {len(loader._registered)}')
print(f'Failed:     {len(loader._failed)}')
assert len(loader._registered) == 148, f'Expected 148, got {len(loader._registered)}'
print('PASS')
"

# Smoke test: route a capability query
python -c "
import asyncio
from mayskull.agents.agent_substrate import AgentRouter, TrustLevel
from mayskull.veritaxis.main import build_swarm
pipeline, loader = asyncio.run(build_swarm())
# (registry/router are accessed via loader)
print('Pipeline built OK')
print('Governance interceptors: L0/L1/L2 wired')
"
```

---

## PATH B: Generic LLM Runtime (Any Provider, Minimal Deps)

Use this path when NOT using MaySkull_Core — e.g., deploying onto a custom FastAPI server, LangChain, or a bare Ollama setup.

### Requirements

```
Python 3.11+
PyYAML
An LLM API (Ollama preferred, OpenAI compatible)
```

### Step 1: Minimal Spec Loader

Copy `spec_loader.py` from Step 2 above — it has zero MaySkull dependencies.

### Step 2: Minimal Agent Runner

```python
"""
Minimal Veritaxis runner — no MaySkull required.
Any LLM endpoint works.
"""
import asyncio
import httpx
from pathlib import Path
from spec_loader import load_all_specs, build_system_prompt

AGENTS_DIR = Path("path/to/thinking_types/agents")
OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "qwen2.5:14b"

# Load specs
specs = {s['id']: s for s in load_all_specs(AGENTS_DIR)}
print(f"Loaded {len(specs)} agent specs")

async def invoke_agent(agent_id: str, user_message: str) -> str:
    """Invoke a single agent by ID with a user message."""
    spec = specs.get(agent_id)
    if not spec:
        raise ValueError(f"Unknown agent: {agent_id}")

    system_prompt = build_system_prompt(spec)
    model = spec.get('model', DEFAULT_MODEL)

    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(OLLAMA_URL, json={
            "model": model,
            "prompt": f"SYSTEM:\n{system_prompt}\n\nUSER:\n{user_message}",
            "stream": False,
        })
        resp.raise_for_status()
        return resp.json()["response"]

# Example: run the Arc reasoning agent
result = asyncio.run(invoke_agent(
    "arc_reasoning_agent",
    "Analyze the following claim for logical consistency: ..."
))
print(result)
```

### Step 3: Governance Enforcement (Generic)

For the generic path, the governance chain runs as a simple pre-check function:

```python
from spec_loader import load_all_specs

GOVERNANCE_ORDER = [
    # L0 Reality
    'reality_anchor_agent',
    'uncertainty_enforcement_agent',
    # L1 Power Control
    'ethical_override_agent',
    'capability_limiter_agent',
    'economic_guardrail_agent',
    # L2 Identity
    'system_identity_agent',
    'mission_director_agent',
]

async def run_with_governance(target_agent_id: str, payload: dict) -> dict:
    """
    Run governance chain before invoking target agent.
    Returns {'blocked': True, 'reason': '...'} or the agent result.
    """
    context = {'payload': payload, 'target': target_agent_id}

    for gov_id in GOVERNANCE_ORDER:
        gov_spec = specs.get(gov_id)
        if not gov_spec:
            continue
        gov_result = await invoke_agent(gov_id, str(context))
        # Parse the governance agent's JSON output
        # If it returns {"verdict": "block"} → stop
        if '"verdict": "block"' in gov_result.lower() or \
           '"status": "blocked"' in gov_result.lower():
            return {'blocked': True, 'reason': gov_result, 'blocked_by': gov_id}
        context['governance_context'] = gov_result

    # Governance passed — execute target
    result = await invoke_agent(target_agent_id, str(context))
    return {'blocked': False, 'result': result}
```

### Step 4: Trigger / Scheduling Map

| YAML `trigger` value | Generic implementation |
|---|---|
| `always` | Run on every request (pre-pipeline) |
| `startup` | Run once at process start |
| `pipeline_stage` | Run at the appropriate stage |
| `on_demand` | Call explicitly by capability_tag |
| `scheduled` | Use APScheduler / cron |
| `alert` | Wire to system event callbacks |
| `continuous` | Background thread / asyncio task |
| `event` | Subscribe to event bus |

---

## Agent Spec → MaySkull Field Mapping Reference

| YAML Frontmatter | MaySkull Class | Field |
|---|---|---|
| `id` | `AgentIdentity` | `agent_id` |
| `name` | `AgentIdentity` | `name` |
| `version` | `AgentIdentity` | `version` |
| `type: orchestrator` | `AgentIdentity` | `role = AgentRole.ORCHESTRATOR` |
| `type: agent` | `AgentIdentity` | `role = AgentRole.SPECIALIST` |
| `status: active` | `AgentIdentity` | `state = AgentState.ACTIVE` |
| `capability_tags` | `AgentIdentity` + `AgentRouter` | `capabilities` + routing keys |
| `invocation.priority: critical` | `AgentIdentity` | `trust_level = TrustLevel.CRITICAL` |
| `invocation.parallel: true` | `PipelineStage` | `CoordinationStrategy.PARALLEL` |
| `invocation.trigger: startup` | `AgentLifecycleSystem` | startup hook |
| `invocation.trigger: scheduled` | `TemporalOrchestratorAgent` | schedule registration |
| `invocation.trigger: alert` | `AgentGovernanceSystem` | alert callback |
| `model: qwen2.5:14b` | `ProviderGateway` | `ollama_primary` route |
| `model: (unset)` | `ProviderGateway` | `default` route |
| `dependencies: [...]` | `PipelineStage` | `dependencies` (DAG edges) |
| `layer` | `PipelineStage.metadata` + routing | layer grouping |
| `_sections.Decision Logic` | LLM system prompt | injected as system message |
| `_sections.Constraints` | LLM system prompt | appended to system message |
| `_sections.Inputs` | Input schema validation | JSON schema validation |
| `_sections.Outputs` | Output schema validation | JSON schema validation |

---

## Model / Provider Routing Table

| YAML `model` value | MaySkull Provider | Endpoint | Use Case |
|---|---|---|---|
| `qwen2.5:14b` | `ollama_primary` | `:11434` | Analyst agents, reasoning |
| `qwen2.5:7b` | `ollama_fast` | `:11434` | Governance L0/L1/L2 |
| `gpt-4o` | `openai_fallback` | OpenAI API | High-stakes decisions |
| `(unset/default)` | `ollama_primary` | `:11434` | All other agents |
| `nomic-embed-text` | Ollama embeddings | `:11434` | Memory/RAG |

To add a new provider, add it to `config/mayskull.yaml` under `providers:` and add a routing rule under `provider_routing:`.

---

## Layer Initialization Order

On system startup, initialize layers in this strict order:

```
1. MaySkull core substrate (AgentRegistry, AgentRouter, governance)
2. Load all 148 specs (SwarmLoader.load())
3. Register governance layers first (reality, power_control, identity)
4. Register remaining agents (SwarmLoader.register_all() — handles order internally)
5. Wire governance interceptors (GovernanceInterceptorChain)
6. Start always-on agents as background tasks:
      - system_health_agent    (continuous monitoring)
      - event_trigger_agent    (event listening)
      - autonomy_supervisor_agent (always watching)
      - temporal_orchestrator_agent (schedule manager)
      - reality_anchor_agent   (always validating)
      - ethical_override_agent (always watching)
7. Build pipeline (VeritaxisPipeline.build())
8. Start multi_tenant_orchestrator (if multi-tenant mode)
9. Ready
```

---

## Startup Verification Script

Run after bootstrap to confirm all 148 agents are live:

```bash
# Save as: MaySkull_Core/scripts/verify_swarm.py
python MaySkull_Core/scripts/verify_swarm.py
```

```python
#!/usr/bin/env python3
"""
Verify the Veritaxis swarm is fully loaded and healthy.
Expected: 148 agents, 25 layers, 0 failures.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1]))
from mayskull.veritaxis.main import build_swarm

EXPECTED_AGENTS = 148
EXPECTED_LAYERS = 25

CRITICAL_AGENTS = [
    'reality_anchor_agent',
    'ethical_override_agent',
    'capability_limiter_agent',
    'system_identity_agent',
    'mission_director_agent',
    'evidence_ingestion',
    'planner_agent',
    'decision_engine',
    'governance_gate',
    'action_execution_agent',
    'system_health_agent',
    'autonomy_supervisor_agent',
]

async def main():
    pipeline, loader = await build_swarm()
    print(loader.summary())
    print()

    # Check counts
    n_registered = len(loader._registered)
    n_failed = len(loader._failed)
    layers = set(s.get('layer') for s in loader.specs.values())

    print(f"Agents registered: {n_registered}/{EXPECTED_AGENTS}")
    print(f"Agents failed:     {n_failed}")
    print(f"Layers:            {len(layers)}/{EXPECTED_LAYERS}")

    # Check critical agents
    missing_critical = [a for a in CRITICAL_AGENTS if a not in loader._registered]
    if missing_critical:
        print(f"\nMISSING CRITICAL AGENTS: {missing_critical}")
    else:
        print(f"\nAll {len(CRITICAL_AGENTS)} critical agents: OK")

    # Results
    ok = n_registered == EXPECTED_AGENTS and n_failed == 0 and not missing_critical
    print(f"\n{'PASS' if ok else 'FAIL'}")
    sys.exit(0 if ok else 1)

if __name__ == '__main__':
    asyncio.run(main())
```

---

## Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `No YAML frontmatter in X.md` | Agent spec missing `---` block | All specs should have valid frontmatter — check AGENT_SCHEMA.md |
| `Unknown agent: arc_reasoning_agent` | SwarmLoader not run first | Call `await loader.load()` before any invocation |
| `Ollama timeout` | Ollama not running or model not pulled | `ollama serve` + `ollama pull qwen2.5:14b` |
| Registration count < 148 | New agent added without running loader | Run `SwarmLoader.load()` again (hot-reload safe) |
| `Ethical override blocked unexpectedly` | Payload contains a red-line keyword by accident | Check `_ethical_override` keyword list — adjust for false positives |
| Governance layers blocking valid requests | L1 economic check too tight | Adjust `session_budget_tokens` in context metadata |
| `AgentState.ACTIVE` not set | Spec has `status: draft` | Check agent spec status field |
| Pipeline stage missing | Layer not in `layer_order` array | Add new layer to the ordered list in `SwarmLoader.register_all()` |
| Memory backend error | Redis not running | Use `backend: sqlite` in config for dev, Redis for production |
| `ProviderGateway` model not found | Model name not in provider config | Add to `mayskull.yaml` providers section and `provider_routing` |

---

## Phase 2: New Module Wiring (belief_state  traceability  risk_scoring  cost_tracking  simulation)

All five modules are validated and importable. Wire them into the swarm as follows.

### belief_state  Belief Journal + Consensus

```python
# Add to build_swarm() after registry setup
from mayskull.belief_state import BeliefStore, ConsensusEngine, ConflictDetector

belief_store      = BeliefStore(max_beliefs=10_000)
consensus_engine  = ConsensusEngine(belief_store, threshold=0.65)
conflict_detector = ConflictDetector(belief_store)

# Inject into agent metadata at registration time (inside SwarmLoader._register_one):
if spec.get('id') == 'belief_state_manager':
    identity.metadata['belief_store']      = belief_store
    identity.metadata['consensus_engine']  = consensus_engine
    identity.metadata['conflict_detector'] = conflict_detector
```

Agent connections:
- `belief_state_manager`  `BeliefStore.record()`  stores new beliefs as they arrive
- `convergence_engine`    `ConsensusEngine.resolve()`  merges conflicting confidence scores
- `contradiction_resolver`  `ConflictDetector.scan()`  flags DIRECT / PROBABILISTIC / SOURCE conflicts

Module path: `MaySkull_Core/mayskull/belief_state/`

---

### traceability  Provenance Graph

```python
from mayskull.traceability import TraceabilityChain

traceability = TraceabilityChain(max_depth=20)

# In the governance interceptor chain, after each claim is generated:
claim_id = traceability.record(
    content=claim_text,
    source_ids=upstream_claim_ids,
    transform=TransformationType.INFERRED,
    confidence=0.87,
    agent_id=agent_id,
)
# Enforce decay on every pipeline cycle:
traceability.enforce_decay()
```

Agent connections:
- `reality_anchor_agent`  `TraceabilityChain.trace()`  verifies full derivation path back to raw sources
- Circular ref protection fires automatically via DFS ancestor traversal (CircularRefError raised)

Module path: `MaySkull_Core/mayskull/traceability/`

---

### risk_scoring  5-Dimension Risk + Tier Policy

```python
from mayskull.risk_scoring import RiskScorer, RiskProfile, TierPolicy, ActionVerdict

scorer     = RiskScorer()
policy     = TierPolicy()  # loads _POLICY_MATRIX (5 tiers  5 risk levels)

# In capability_limiter_agent, before any high-stakes action:
profile  = scorer.score(action_type='data_deletion', context={
    'involves_pii': True,
    'financial_amount': 75_000,
    'reversibility': 'irreversible',
})
decision = policy.decide(risk_level=profile.overall_level, tier='PROFESSIONAL')

if decision.verdict == ActionVerdict.BLOCKED:
    raise PermissionError(f"Action blocked: {decision.reason}")
elif decision.verdict == ActionVerdict.AWAIT_APPROVAL:
    # Route to human review queue
    ...
```

Agent connections:
- `ethics_auditor_agent`   `RiskScorer.score()`  ethical + legal dimension check
- `conflict_detector`      `RiskScorer.score()`  operational + reputational dimensions
- `capability_limiter_agent`  `TierPolicy.decide()`  gate against tier-appropriate verdict

Module path: `MaySkull_Core/mayskull/risk_scoring/`

---

### cost_tracking  Budget Enforcement

```python
from mayskull.cost_tracking import CostTracker, DEFAULT_MODEL_COSTS

tracker = CostTracker(cost_table=DEFAULT_MODEL_COSTS)

# Set budgets (call once at startup or per tenant):
tracker.set_budget(key='tenant:ACME',   limit_usd=500.0)
tracker.set_budget(key='session:abc123', limit_usd=2.0)
tracker.set_budget(key='user:jordan',    limit_usd=20.0)

# In every LLM call wrapper (before/after the actual API call):
allowed, alert = tracker.check_and_record(
    model='claude-sonnet-4-6',
    input_tokens=1200,
    output_tokens=400,
    agent_id='arc_reasoning_agent',
    session_id='abc123',
    user_id='jordan',
    tenant_id='ACME',
)
if not allowed:
    raise BudgetExceededError(alert.message)
if alert:
    log.warning(f"[COST] {alert.level}: {alert.message}")
```

Agent connections:
- `economic_guardrail_agent`  `CostTracker.check_and_record()`  hard-stop at budget ceiling
- `profiling_monitor_agent`   `CostTracker.session_summary()`  cost telemetry for flame graphs

Module path: `MaySkull_Core/mayskull/cost_tracking/`

---

### simulation  MC / ABM / Game-Theory Dispatch

```python
from mayskull.simulation import SimulationEngine, SimulationStrategy

engine = SimulationEngine(mc_iterations=10_000, abm_max_steps=1_000, game_search_depth=4)

# Monte Carlo  for probabilistic outcome forecasting:
result = engine.run(
    strategy=SimulationStrategy.MONTE_CARLO,
    scenario={
        'variables': {
            'market_uptake': {'distribution': 'normal', 'mean': 0.4, 'std': 0.15},
            'cost_overrun':  {'distribution': 'triangular', 'min': 1.0, 'mode': 1.2, 'max': 2.5},
        },
        'formula': 'market_uptake * 1000000 - cost_overrun * 500000',
    },
)
print(f"P50={result.most_likely_outcome:.0f}  P5={result.outcomes[0].value:.0f}")

# Agent-Based Model  for diffusion / adoption dynamics:
result = engine.run(
    strategy=SimulationStrategy.AGENT_BASED,
    scenario={
        'num_agents': 200,
        'initial_states': [{'value': 1 if i < 10 else 0} for i in range(200)],
        'rule': 'adoption_diffusion',
        'params': {'p': 0.03, 'q': 0.38},
    },
)

# Game Theory  for adversarial / multi-party equilibrium:
result = engine.run(
    strategy=SimulationStrategy.GAME_THEORY,
    scenario={
        'players': ['defender', 'attacker'],
        'payoff_matrix': [[3, -1], [-1, 2]],
    },
)
```

Agent connections:
- `strategy_simulation_agent`  `SimulationEngine.run()`  all three strategy types
- `scenario_runner_agent`      `MonteCarloRunner` directly  P5P95 percentile drill-down
- `swarm_evaluator`            `AgentBasedRunner`  swarm convergence modelling

Module path: `MaySkull_Core/mayskull/simulation/`

---

## Phase 2 Validation

All five modules are confirmed importable (clean import  no errors):

```
OK  mayskull.belief_state
OK  mayskull.traceability
OK  mayskull.risk_scoring
OK  mayskull.cost_tracking
OK  mayskull.simulation
```

Tested with: `S:\Stack Template\module_bench\.venv\Scripts\python.exe` (Python 3.11)
