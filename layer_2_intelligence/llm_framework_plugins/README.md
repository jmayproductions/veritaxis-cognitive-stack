# LLM Framework - Modular Adapter System

## Overview

The LLM Framework uses a **modular adapter architecture** that allows you to layer different capabilities into your system based on your needs and subscription tier.

## Architecture

```
llm_framework/
├── core/              # Core LLM functionality (always included)
├── plugins/           # Modular adapter system
│   ├── plugin_manager.py    # Dynamic loading and tier management
│   ├── registry.json         # Available adapters catalog
│   └── available/            # Adapter implementations
│       ├── vision_adapter.py
│       ├── agent_orchestrator.py
│       ├── audio_adapter.py
│       └── ...
```

## Quick Start

```python
from llm_framework.plugins import PluginManager

# Initialize with your tier
manager = PluginManager(tier="pro")

# Load adapters
vision = manager.load_plugin("vision_adapter")
agents = manager.load_plugin("agent_orchestrator")

# Use them
image = vision.generate_image(prompt="a beautiful landscape")
result = agents.execute_workflow([...])
```

## Available Adapters

### Core (Free Tier)
- ✅ **Core LLM Gateway** - Multi-provider LLM access
- ✅ **Core RAG Pipeline** - Vector search and retrieval

### Starter Tier ($29/mo)
- ✅ **Agent Orchestrator** - Multi-agent coordination
- ✅ **Workflow Builder** - LangGraph integration
- ✅ **Security Guardrails** - Content moderation
- ✅ **Slack Integration** - Deploy to Slack
- ✅ **Discord Integration** - Deploy to Discord

### Pro Tier ($99/mo)
- ✅ **Vision Adapter** - Image generation & CV
- ✅ **Agent Supervisor** - Hierarchical agents
- ✅ **Advanced Analytics** - Deep insights
- ✅ **PII Detection** - Privacy compliance
- ✅ **Audio Transcription** - Speech-to-text
- ✅ **Data Pipeline** - ETL for training data
- ✅ **Zapier Integration** - 5000+ app connections

### Unlimited Tier ($299/mo)
- ✅ **Video Adapter** - Video understanding
- ✅ **All Pro features** - Everything included
- ✅ **Priority support** - Fast response times
- ✅ **Higher rate limits** - Unlimited usage

### Enterprise (Custom)
- ✅ **Custom adapters** - Bespoke development
- ✅ **White-label** - Your branding
- ✅ **SLA guarantees** - Uptime commitments
- ✅ **Dedicated support** - Direct engineering access

## Creating Custom Adapters

```python
from llm_framework.plugins import Plugin, PluginMetadata, PluginTier, PluginCategory

class MyCustomAdapter(Plugin):
    metadata = PluginMetadata(
        id="my_adapter",
        name="My Custom Adapter",
        version="1.0.0",
        description="Does something awesome",
        category=PluginCategory.CUSTOM,
        tier=PluginTier.PRO,
        author="Your Name",
        license="Apache-2.0",
        dependencies=["core_llm"],
        tags=["custom", "awesome"],
    )
    
    def load(self):
        # Initialize your adapter
        pass
    
    def my_method(self):
        # Your functionality
        pass
```

## Adapter Categories

- **CORE**: Always included framework functionality
- **AGENTS**: AI agent systems and orchestration
- **VISION**: Image generation and computer vision
- **AUDIO**: Speech and audio processing
- **VIDEO**: Video understanding and analysis
- **DATA**: Data pipelines and processing
- **WORKFLOWS**: Workflow and state machine builders
- **INTEGRATIONS**: Third-party service connections
- **ANALYTICS**: Monitoring and insights
- **SECURITY**: Safety and compliance
- **CUSTOM**: Bespoke enterprise adapters

## Tier Management

```python
# Check current tier
manager.get_tier_info()

# List available adapters for your tier
available = manager.list_available()

# Check if you can access an adapter
can_use = manager.can_access_plugin("vision_adapter")

# Upgrade tier
manager.upgrade_tier("unlimited")
```

## Adapter Loading

```python
# Load adapter (automatic tier check)
adapter = manager.load_plugin("vision_adapter")

# Get loaded adapter
adapter = manager.get_plugin("vision_adapter")

# List loaded adapters
loaded = manager.list_loaded()

# Unload adapter
manager.unload_plugin("vision_adapter")
```

## Examples

### Vision Adapter
```python
vision = manager.load_plugin("vision_adapter")

# Generate image
image = vision.generate_image(
    prompt="a serene mountain landscape",
    model="stable-diffusion-xl",
    width=1024,
    height=1024
)

# Detect objects
objects = vision.detect_objects(image_url="...")

# Extract text (OCR)
text = vision.extract_text(image_url="...")
```

### Agent Orchestrator
```python
agents = manager.load_plugin("agent_orchestrator")

# Create agents
agents.create_agent(
    name="researcher",
    role="researcher",
    system_prompt="You are a research specialist"
)

agents.create_agent(
    name="writer",
    role="writer",
    system_prompt="You are a technical writer"
)

# Execute workflow
results = agents.execute_workflow([
    {"agent": "researcher", "task": "Research quantum computing"},
    {"agent": "writer", "task": "Write an article"},
])
```

## License Validation

The plugin system integrates with the marketplace licensing layer for automatic license checking:

```python
from llm_framework.plugins import PluginManager

# Initialize with license key
manager = PluginManager(
    tier="pro",
    license_key="your-license-key-here"
)

# Plugins automatically validate license
adapter = manager.load_plugin("vision_adapter")
```

## Pricing

| Tier | Monthly | Adapters | Support |
|------|---------|----------|---------|
| **Free** | $0 | Core only (2) | Community |
| **Starter** | $29 | Core + Starter (7) | Email |
| **Pro** | $99 | Core + Pro (14) | Priority |
| **Unlimited** | $299 | All adapters (16) | Phone |
| **Enterprise** | Custom | Custom + All | Dedicated |

## À La Carte

Individual adapters can also be purchased separately:
- Most adapters: Included in tier
- Enterprise adapters: Custom pricing
- Custom development: Starting at $5,000

## Documentation

Full adapter documentation: https://docs.llm-framework.io/adapters

## Support

- Community: Discord & GitHub Discussions
- Email: support@llm-framework.io
- Enterprise: Direct engineering access
