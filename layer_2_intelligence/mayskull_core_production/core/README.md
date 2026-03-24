# mayskull.core

**The Sovereign LLM Operating Core**

A comprehensive, production-grade framework for building LLM-powered systems.

## ✨ Features

- 🤖 **Multi-Model Orchestration** - Route requests across providers (OpenAI, Anthropic, etc.)
- 🕵️ **Agent Systems** - ChatAgent, TaskAgent, ReActAgent with tool calling
- 📚 **RAG Pipelines** - Document indexing, semantic retrieval, context synthesis
- 🧠 **Memory Systems** - Working memory (LRU), Vector memory (embeddings)
- 🔧 **Tool Framework** - Web, File, Code execution tools
- 🔀 **Orchestration** - Pipeline execution, state machines, multi-agent coordination
- 🔒 **Security** - Prompt injection detection, PII protection, input sanitization
- 📊 **Observability** - Structured logging, distributed tracing, Prometheus metrics
- 🔌 **Plugin Architecture** - Extensible with custom plugins
- 🌐 **API Layer** - OpenAI-compatible REST API with streaming

## 📦 Installation

```bash
pip install s-tier-llm-core
```

With provider support:
```bash
pip install s-tier-llm-core[openai,anthropic]
```

All dependencies:
```bash
pip install s-tier-llm-core[all]
```

## 🚀 Quick Start

### Basic Chat

```python
import asyncio
from mayskull.core import OpenAIProvider, ChatAgent

async def main():
    # Initialize provider
    provider = OpenAIProvider(api_key="sk-...")
    
    # Create chat agent
    agent = ChatAgent(provider=provider, model="gpt-4o")
    
    async with agent.lifecycle():
        # Have a conversation
        response = await agent.chat("Hello! What can you do?")
        print(response)

asyncio.run(main())
```

### Task Agent with Tools

```python
from mayskull.core import TaskAgent, OpenAIProvider, WebFetchTool

async def main():
    provider = OpenAIProvider(api_key="sk-...")
    
    agent = TaskAgent(
        provider=provider,
        tools=[WebFetchTool()],
    )
    
    async with agent.lifecycle():
        result = await agent.execute_task(
            "Fetch the main content from python.org"
        )
        print(result)
```

### RAG Pipeline

```python
from mayskull.core import RAGPipeline, OpenAIProvider

async def main():
    provider = OpenAIProvider(api_key="sk-...")
    
    rag = RAGPipeline(provider=provider)
    
    async with rag.lifecycle():
        # Index documents
        await rag.index_document(
            content="Python is a programming language...",
            metadata={"source": "wiki"}
        )
        
        # Query
        result = await rag.query("What is Python?")
        print(result.answer)
        print(f"Sources: {result.sources}")
```

### Multi-Agent Coordination

```python
from mayskull.core import (
    AgentCoordinator,
    ChatAgent,
    CoordinationStrategy,
    OpenAIProvider,
)

async def main():
    provider = OpenAIProvider(api_key="sk-...")
    
    # Create specialized agents
    researcher = ChatAgent(
        provider=provider,
        system_prompt="You are a research expert.",
    )
    writer = ChatAgent(
        provider=provider,
        system_prompt="You are a technical writer.",
    )
    
    # Coordinate
    coordinator = AgentCoordinator(
        strategy=CoordinationStrategy.SEQUENTIAL
    )
    
    async with coordinator.lifecycle():
        coordinator.register(researcher, "researcher")
        coordinator.register(writer, "writer")
        
        result = await coordinator.delegate(
            "Research and write about quantum computing"
        )
```

## 🏗️ Architecture

```
mayskull.core/
├── core/           # Foundation layer (Result, Maybe, Registries)
├── providers/      # LLM provider adapters
├── memory/         # Memory systems
├── agents/         # Agent implementations
├── tools/          # Tool implementations
├── orchestration/  # Workflow systems
├── rag/            # RAG components
├── security/       # Security systems
├── observability/  # Logging, tracing, metrics
├── plugins/        # Plugin system
└── api/            # HTTP API layer
```

### Design Principles

1. **Protocol-Based Typing** - Structural subtyping via `typing.Protocol`
2. **Result Monads** - Explicit error handling with `Result[T, E]`
3. **Lifecycle Management** - Async context managers for all components
4. **Zero Circular Dependencies** - Clean layered architecture
5. **Production Ready** - Security, observability, resilience built-in

## 📖 Documentation

- [Getting Started Guide](docs/getting-started.md)
- [API Reference](docs/api-reference.md)
- [Architecture Overview](docs/architecture.md)
- [Security Guide](docs/security.md)

## 🔒 Security

Built-in protection against:
- Prompt injection attacks
- PII leakage
- Malicious input
- Unsafe code execution

```python
from mayskull.core import InjectionDetector, PIIProtector

detector = InjectionDetector()
result = detector.scan(user_input)
if result.is_threat:
    print(f"Blocked: {result.threat_type}")

protector = PIIProtector()
safe_text = protector.redact(text)
```

## 📊 Observability

```python
from mayskull.core import StructuredLogger, Tracer, MetricsCollector

# Logging
logger = StructuredLogger.get("my-service")
logger.info("Request processed", user_id="123", latency_ms=42)

# Tracing
tracer = Tracer("my-service")
async with tracer.start_span("process_request") as span:
    span.set_attribute("user_id", "123")
    # ... do work

# Metrics
metrics = MetricsCollector()
counter = metrics.counter("requests_total")
counter.inc()
print(metrics.to_prometheus())
```

## 🤝 Contributing

Contributions welcome! Please read our [Contributing Guide](CONTRIBUTING.md).

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.
