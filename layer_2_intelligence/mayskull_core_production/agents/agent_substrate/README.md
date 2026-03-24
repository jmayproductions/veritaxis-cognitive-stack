# AgentSubstrate v1.0.0

**Complete Agent Infrastructure System for S_TIER_LLM_CORE**

AgentSubstrate provides production-grade infrastructure for multi-agent AI systems including identity management, role-based access control, memory isolation, lifecycle management, trust modeling, reputation scoring, governance integration, and collaboration protocols.

## 🎯 Overview

AgentSubstrate is NOT just agent tooling - it's an **operating system layer for multi-agent civilizations**. It transforms S_TIER_LLM_CORE into an agent-native AI OS with complete governance, security, and coordination capabilities.

### Key Features

- **🔐 Cryptographic Identity**: SHA-256 IDs, Ed25519 keys, signature verification, replay protection
- **👥 Role-Based Access Control**: 10 built-in roles with authority levels (0-10) and resource limits
- **🔒 Permission Engine**: RBAC/ABAC enforcement with time-bound and conditional permissions
- **🧠 Memory Isolation**: Per-agent vaults with 5 isolation levels (NONE→MAXIMUM)
- **♻️ Lifecycle Management**: Complete state machine (spawn→activate→suspend→evolve→retire)
- **🛡️ Trust Modeling**: Multi-factor trust scores (reliability, security, compliance, performance)
- **⭐ Reputation System**: 6-tier reputation (NOVICE→MASTER) with achievements and peer ratings
- **📋 Governance Integration**: Policy compliance, violation tracking, risk assessment
- **🤝 Collaboration Protocols**: 6 modes (INDEPENDENT/COOPERATIVE/COMPETITIVE/HIERARCHICAL/CONSENSUS/SWARM)
- **🚀 Intelligent Routing**: Capability-based, trust-based, and load-balanced agent selection

## 📁 Architecture

```
agent_substrate/
├── schemas.py                  # Complete type system (8 enums, 20 dataclasses)
├── agent_identity.py           # Cryptographic identity & authentication
├── agent_registry.py           # Central agent directory & discovery
├── agent_roles.py              # Role taxonomy & capabilities
├── agent_permissions.py        # Permission engine (RBAC/ABAC)
├── agent_memory.py             # Memory isolation & vaults
├── agent_lifecycle.py          # Lifecycle state machine
├── agent_trust.py              # Trust scoring & verification
├── agent_reputation.py         # Reputation & achievements
├── agent_governance.py         # Compliance & policy enforcement
├── agent_collaboration.py      # Multi-agent coordination
├── agent_router.py             # Intelligent agent routing
├── config.yaml                 # Complete configuration
└── README.md                   # This file
```

## 🚀 Quick Start

### 1. Identity & Registration

```python
from agent_substrate import (
    AgentIdentitySystem,
    AgentRegistry,
    AgentRolesSystem,
    MemoryIsolation,
)

# Create identity system
identity_system = AgentIdentitySystem()

# Create agent identity
identity = await identity_system.create_identity(
    agent_type="specialist",
    parent_id=None,
)

# Register agent
registry = AgentRegistry()
await registry.register_agent(
    identity=identity,
    config=AgentConfiguration(
        max_memory_mb=10240,
        max_concurrent_tasks=5,
        allowed_domains=["data_analysis", "visualization"],
    ),
)

print(f"Agent created: {identity.agent_id}")
```

### 2. Roles & Permissions

```python
from agent_substrate import AgentRolesSystem, AgentPermissionsSystem
from agent_substrate.schemas import PermissionAction, PermissionScope

# Assign role
roles = AgentRolesSystem()
await roles.assign_role(
    agent_id=identity.agent_id,
    role=AgentRole.SPECIALIST,
)

# Grant permission
permissions = AgentPermissionsSystem()
await permissions.grant_permission(
    agent_id=identity.agent_id,
    resource_type="model",
    resource_id="gpt-4",
    action=PermissionAction.EXECUTE,
    scope=PermissionScope.RESOURCE,
    granted_by="orchestrator",
    expires_in_hours=24,
)

# Check permission
result = await permissions.check_permission(
    agent_id=identity.agent_id,
    resource_type="model",
    resource_id="gpt-4",
    action=PermissionAction.EXECUTE,
)
print(f"Has permission: {result['allowed']}")
```

### 3. Memory Management

```python
from agent_substrate import AgentMemorySystem

# Create memory vault
memory = AgentMemorySystem()
await memory.create_vault(
    agent_id=identity.agent_id,
    isolation_level=MemoryIsolation.STRICT,
    quota_bytes=100 * 1024 * 1024,  # 100MB
)

# Store data
await memory.store(
    agent_id=identity.agent_id,
    key="task_context",
    value={"task_id": "task_123", "status": "in_progress"},
)

# Grant access to another agent
await memory.grant_access(
    vault_id=f"vault_{identity.agent_id}",
    grantee_id="agent_coordinator",
    allowed_keys=["task_context"],
    read_only=True,
)
```

### 4. Lifecycle Management

```python
from agent_substrate import AgentLifecycleSystem

# Create lifecycle manager
lifecycle = AgentLifecycleSystem()

# Spawn agent
await lifecycle.spawn_agent(
    agent_id=identity.agent_id,
    agent_type="specialist",
    config=AgentConfiguration(...),
)

# Activate agent
await lifecycle.activate(agent_id=identity.agent_id)

# Check state
state = await lifecycle.get_state(agent_id=identity.agent_id)
print(f"Agent state: {state.value}")

# Suspend for maintenance
await lifecycle.suspend(
    agent_id=identity.agent_id,
    reason="scheduled_maintenance",
)

# Resume
await lifecycle.resume(agent_id=identity.agent_id)
```

### 5. Trust & Reputation

```python
from agent_substrate import AgentTrustSystem, AgentReputationSystem

# Calculate trust
trust = AgentTrustSystem()
trust_result = await trust.calculate_trust(agent_id=identity.agent_id)
print(f"Trust score: {trust_result['score']:.3f} ({trust_result['level']})")

# Record interaction
await trust.record_interaction(
    agent_id=identity.agent_id,
    success=True,
    duration_ms=250,
)

# Calculate reputation
reputation = AgentReputationSystem()
rep_result = await reputation.calculate_reputation(agent_id=identity.agent_id)
print(f"Reputation: {rep_result['score']:.1f} ({rep_result['tier']})")

# Record achievement
await reputation.record_achievement(
    agent_id=identity.agent_id,
    achievement_type="hundred_tasks",
    description="Completed 100 tasks successfully",
)
```

### 6. Collaboration

```python
from agent_substrate import AgentCollaborationSystem
from agent_substrate.schemas import CollaborationMode

# Create collaboration session
collaboration = AgentCollaborationSystem()
session = await collaboration.create_session(
    session_name="data_analysis_team",
    mode=CollaborationMode.COOPERATIVE,
    participants=["agent_1", "agent_2", "agent_3"],
)

# Send message
await collaboration.send_message(
    session_id=session["session_id"],
    sender_id="agent_1",
    content={
        "type": "request",
        "action": "analyze_dataset",
        "dataset_id": "data_456",
    },
)

# Propose consensus
await collaboration.propose_consensus(
    session_id=session["session_id"],
    proposer_id="agent_1",
    proposal={"decision": "use_ensemble_model"},
)

# Vote
await collaboration.vote(
    proposal_id="prop_0",
    voter_id="agent_2",
    vote=True,
)
```

### 7. Agent Routing

```python
from agent_substrate import AgentRouter
from agent_substrate.schemas import TrustLevel

# Create router
router = AgentRouter()

# Register agents
await router.register_agent(
    agent_id="agent_specialist_1",
    capabilities=["data_analysis", "statistics", "visualization"],
    trust_level=TrustLevel.HIGH,
)

# Route task
decision = await router.route_task(
    task_type="data_analysis",
    required_capabilities=["data_analysis", "statistics"],
    min_trust_level=TrustLevel.HIGH,
    strategy="load",
)

print(f"Task routed to: {decision['agent_id']}")

# Release when done
await router.release_task(agent_id=decision["agent_id"])
```

## 🏗️ Built-in Roles

AgentSubstrate includes 10 production-ready roles:

| Role | Authority | Memory | Capabilities |
|------|-----------|--------|--------------|
| **ORCHESTRATOR** | 10 | Unlimited | agent_spawn, agent_control, resource_allocation, task_delegation, system_oversight |
| **COORDINATOR** | 8 | 5GB | coordination, communication, consensus_building, conflict_resolution |
| **PLANNER** | 7 | 5GB | planning, strategy, goal_setting, path_finding, optimization |
| **SPECIALIST** | 7 | 10GB | task_execution, problem_solving, domain_expertise, optimization |
| **ANALYST** | 6 | 5GB | data_analysis, statistical_analysis, visualization, insight_generation |
| **EXECUTOR** | 6 | 5GB | task_execution, implementation, automation, scripting |
| **VALIDATOR** | 6 | 3GB | validation, testing, verification, quality_check, compliance_check |
| **RESEARCHER** | 5 | 5GB | web_search, data_collection, analysis, synthesis, knowledge_extraction |
| **MONITOR** | 5 | 2GB | monitoring, metrics_collection, alerting, log_analysis, health_check |
| **RESPONDER** | 5 | 3GB | response_generation, real_time_processing, user_interaction |

## 🔒 Isolation Levels

Memory isolation protects agent data:

- **NONE**: All memory shared (fastest, no protection)
- **SOFT**: Default isolation, easy sharing (development)
- **MEDIUM**: Explicit grants required (production default)
- **STRICT**: Encrypted, audited access (sensitive data)
- **MAXIMUM**: Complete isolation, no sharing (critical systems)

## 🛡️ Trust Levels

Trust levels determine agent authority:

- **UNTRUSTED** (0.0-0.3): New/problematic agents
- **LOW** (0.3-0.5): Limited capabilities
- **MEDIUM** (0.5-0.7): Standard operations
- **HIGH** (0.7-0.85): Sensitive operations
- **VERIFIED** (0.85-0.95): Critical systems
- **CRITICAL** (0.95-1.0): Core infrastructure

## ⭐ Reputation Tiers

Reputation reflects agent performance:

- **NOVICE** (0-25): New agents
- **APPRENTICE** (25-45): Learning agents
- **COMPETENT** (45-60): Reliable agents
- **PROFICIENT** (60-75): High-performing agents
- **EXPERT** (75-90): Domain experts
- **MASTER** (90-100): Elite agents

## 🤝 Collaboration Modes

Support for diverse coordination patterns:

- **INDEPENDENT**: No coordination
- **COOPERATIVE**: Agents help each other
- **COMPETITIVE**: Agents compete for resources
- **HIERARCHICAL**: Parent-child relationships
- **CONSENSUS**: Democratic decision-making
- **SWARM**: Emergent collective behavior

## 📊 Statistics & Monitoring

All systems provide comprehensive statistics:

```python
# Identity stats
identity_stats = await identity_system.get_statistics()
print(f"Active identities: {identity_stats['active_identities']}")
print(f"Auth success rate: {identity_stats['success_rate']:.2%}")

# Trust stats
trust_stats = await trust.get_statistics()
print(f"High trust agents: {trust_stats['high_trust']}")

# Reputation stats
rep_stats = await reputation.get_statistics()
print(f"Master tier agents: {rep_stats['master']}")

# Collaboration stats
collab_stats = await collaboration.get_statistics()
print(f"Active sessions: {collab_stats['active_sessions']}")
print(f"Consensus rate: {collab_stats['consensus_success_rate']:.2%}")

# Routing stats
routing_stats = await router.get_statistics()
print(f"Routing success rate: {routing_stats['success_rate']:.2%}")
```

## 🔗 Integration

AgentSubstrate integrates with all S_TIER_LLM_CORE modules:

### MemoryCore Integration
```python
# Agent memory backed by MemoryCore
from S_TIER_LLM_CORE.core.memory import MemoryCore

memory_core = MemoryCore()
# AgentMemorySystem automatically integrates
```

### GovernanceCore Integration
```python
# Agent governance enforces GovernanceCore policies
from S_TIER_LLM_CORE.core.governance import GovernanceCore

governance_core = GovernanceCore()
# AgentGovernanceSystem syncs policies
```

### EconomicsCore Integration
```python
# Track agent costs and ROI
from S_TIER_LLM_CORE.core.economics import EconomicsCore

economics = EconomicsCore()
# Route tasks based on cost efficiency
```

### CognitiveRouter Integration
```python
# Agent-aware routing
from S_TIER_LLM_CORE.core.cognitive_router import CognitiveRouter

cognitive_router = CognitiveRouter()
# AgentRouter extends cognitive routing
```

## 🎯 Use Cases

### 1. Multi-Agent Research Team
```python
# Spawn specialized agents
researcher = await spawn_agent("researcher", capabilities=["web_search", "analysis"])
analyst = await spawn_agent("analyst", capabilities=["data_analysis", "visualization"])
coordinator = await spawn_agent("coordinator", capabilities=["coordination", "synthesis"])

# Create collaborative session
session = await collaboration.create_session(
    session_name="research_project",
    mode=CollaborationMode.HIERARCHICAL,
    participants=[researcher, analyst, coordinator],
    leader_id=coordinator,
)
```

### 2. Autonomous Agent Ecosystem
```python
# Enable agent spawning
config = load_config("config.yaml")
config["features"]["agent_spawning"] = True

# Orchestrator spawns specialists as needed
orchestrator = await spawn_agent("orchestrator", role=AgentRole.ORCHESTRATOR)

# Orchestrator can spawn children
child_agent = await lifecycle.spawn_agent(
    agent_id=generate_id(),
    agent_type="specialist",
    config=child_config,
)
```

### 3. Trusted AI Agent Marketplace
```python
# Reputation-based agent selection
top_agents = await reputation.get_leaderboard(
    tier=ReputationTier.EXPERT,
    limit=10,
)

# Route to most trusted agent
decision = await router.route_task(
    task_type="sensitive_analysis",
    required_capabilities=["data_analysis"],
    min_trust_level=TrustLevel.VERIFIED,
    strategy="trust",
)
```

## 📝 Configuration

Configure via `config.yaml`:

```yaml
# Enable/disable features
features:
  agent_spawning: true
  agent_evolution: true
  multi_agent_coordination: true
  trust_decay: true

# Tune trust parameters
trust:
  decay_rate: 0.01
  min_interactions_for_trust: 10

# Set resource limits
roles:
  specialist:
    max_memory_mb: 10240
    max_cpu_cores: 4
```

## 🔧 Advanced Features

### Custom Roles
```python
# Create custom role
custom_role = await roles.create_custom_role(
    role_name="DataEngineer",
    capabilities=["data_pipeline", "etl", "database_management"],
    authority_level=6,
    resource_limits={"max_memory_mb": 8192},
)
```

### Conditional Permissions
```python
# Grant permission with conditions
await permissions.grant_permission(
    agent_id="agent_123",
    resource_type="database",
    resource_id="prod_db",
    action=PermissionAction.READ,
    scope=PermissionScope.RESOURCE,
    granted_by="admin",
    conditions={"time_of_day": ["09:00", "17:00"], "department": "analytics"},
)
```

### Lifecycle Hooks
```python
# Register transition hook
async def on_agent_activated(agent_id, from_state, to_state):
    print(f"Agent {agent_id} activated!")
    await initialize_agent_resources(agent_id)

lifecycle.register_hook(
    from_state=AgentState.INITIALIZING,
    to_state=AgentState.ACTIVE,
    hook=on_agent_activated,
)
```

## 📈 Performance

- **Async Operations**: All methods are async for high concurrency
- **Lock Management**: Fine-grained locking for minimal contention
- **Batch Operations**: Support for bulk operations
- **Caching**: Intelligent caching of frequently accessed data
- **Statistics**: Real-time metrics with minimal overhead

## 🔐 Security

- **Cryptographic Identity**: SHA-256 IDs, Ed25519 keys
- **Replay Protection**: Nonce-based authentication
- **Time-Bound Credentials**: Automatic expiration
- **Memory Encryption**: Simulated encryption for sensitive data
- **Audit Trails**: Complete logging of all operations
- **Policy Enforcement**: Automatic governance compliance

## 📚 API Reference

See individual module docstrings for complete API documentation:

- `agent_identity.py`: Identity & authentication
- `agent_registry.py`: Agent registration & discovery
- `agent_roles.py`: Role management
- `agent_permissions.py`: Permission control
- `agent_memory.py`: Memory isolation
- `agent_lifecycle.py`: State management
- `agent_trust.py`: Trust modeling
- `agent_reputation.py`: Reputation scoring
- `agent_governance.py`: Compliance & governance
- `agent_collaboration.py`: Multi-agent coordination
- `agent_router.py`: Intelligent routing

## 🚀 Roadmap

- [ ] Real Ed25519 cryptography (replace simulation)
- [ ] Distributed agent registry (multi-node)
- [ ] Advanced policy engine (CEL/Rego)
- [ ] Agent migration & checkpointing
- [ ] Federated learning integration
- [ ] Agent marketplace protocols
- [ ] Cross-platform agent identity
- [ ] Quantum-resistant cryptography

## 📄 License

Part of S_TIER_LLM_CORE - Flagship AI Operating Kernel

## 🤝 Contributing

AgentSubstrate is production-grade infrastructure. Contributions should maintain:
- Type safety (full type hints)
- Async support (all operations)
- Security (cryptographic best practices)
- Performance (minimal overhead)
- Documentation (comprehensive docstrings)

---

**AgentSubstrate v1.0.0** - Transforming S_TIER_LLM_CORE into an agent-native AI operating system with complete governance, security, and collaboration infrastructure.
