# Integrations Module

**Unified integration layer for S_TIER_LLM_CORE addon ecosystem**

Version: 1.0.0 | Status: ✅ Production Ready

---

## 🎯 Purpose

The `integrations/` module provides pre-built adapters that wire addon modules into S_TIER_LLM_CORE. Instead of manually integrating each addon, use these factory functions for instant setup.

---

## 📦 Available Adapters (9 Total)

| Adapter | Connects | Purpose |
|---------|----------|---------|
| `thinking_adapter` | Thinking Module → Agents | Multi-paradigm reasoning |
| `degradation_adapter` | GDE → Providers | Graceful failure handling |
| `critique_adapter` | Self-Critique → Agents | Output validation |
| `learning_adapter` | Learning Loop → Agents | Self-improvement |
| `decision_adapter` | DecisionOS + ITT++ → Agents | Governance |
| `rag_adapter` | RAG Pipeline → Agents | Retrieval-augmented generation |
| `ingestor_adapter` | Universal Ingestor → Pipeline | Document processing |
| `ffap_adapter` | FFAP → Components | Failure-first patterns |
| `conflict_adapter` | Conflict Resolution → Multi-agent | Inter-agent disputes |

---

## 🚀 Quick Start

### One-Liner Setup

```python
from integrations import create_full_stack_agent

agent = create_full_stack_agent(base_agent)
```

### Standard Production Setup

```python
from integrations import create_hardened_agent

agent = create_hardened_agent(
    base_agent,
    enable_degradation=True,
    enable_critique=True,
)
```

### RAG-Enhanced Agent

```python
from integrations import RAGAdapter, create_rag_agent

# Quick setup
rag_agent = create_rag_agent(base_agent, rag_pipeline)

# Or with configuration
adapter = RAGAdapter(rag_pipeline)
enhanced = adapter.wrap(base_agent)
```

### Failure-First Protected Component

```python
from integrations import FFAPAdapter, failure_first

# Wrap a component
adapter = FFAPAdapter()
safe_component = adapter.wrap(risky_component)

# Or use decorator
@failure_first(adapter)
async def risky_operation():
    ...
```

### Conflict Resolution

```python
from integrations import ConflictAdapter

adapter = ConflictAdapter()
adapter.set_priority("agent_1", 10)
adapter.set_priority("agent_2", 5)

# Claim resource with auto-resolution
resolution = await adapter.claim_resource("agent_1", "database_lock")
```

---

## 📁 Module Structure

```
integrations/
├── __init__.py            # Main exports (9 adapters)
├── thinking_adapter.py    # Thinking Module integration
├── degradation_adapter.py # GDE integration
├── critique_adapter.py    # Self-Critique integration
├── learning_adapter.py    # Learning Loop integration
├── decision_adapter.py    # DecisionOS integration
├── rag_adapter.py         # RAG pipeline integration
├── ingestor_adapter.py    # Universal Ingestor integration
├── ffap_adapter.py        # FFAP failure-first patterns
├── conflict_adapter.py    # Conflict resolution
├── factory.py             # Factory functions
└── README.md              # This file
```

---

## 🧪 Testing

```bash
pytest tests/test_integrations.py -v
```

---

## 🔗 See Also

- [INTEGRATION_GUIDE.md](../INTEGRATION_GUIDE.md) - Full integration documentation
- [ADDON_REGISTRY.yaml](../ADDON_REGISTRY.yaml) - Central addon registry
- [FULL_LLM_STACK_AUDIT_REPORT.md](../FULL_LLM_STACK_AUDIT_REPORT.md) - Stack audit

---

*Part of the S_TIER_LLM_CORE Ecosystem*
