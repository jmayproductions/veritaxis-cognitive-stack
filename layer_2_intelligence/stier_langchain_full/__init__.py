# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - LangChain Compatibility Layer
# ═══════════════════════════════════════════════════════════════════════════════
# Provides adapters and wrappers to make S_TIER_LLM_CORE compatible with
# LangChain APIs, enabling seamless migration for existing LangChain users.
# ═══════════════════════════════════════════════════════════════════════════════

"""
LangChain Compatibility Layer

This package provides adapters that make S_TIER_LLM_CORE compatible with
LangChain's API, enabling seamless migration for existing LangChain users.

Features:
- LLM wrappers implementing LangChain's BaseLLM interface
- Chain adapters converting orchestration patterns to LangChain chains
- Tool adapters for LangChain tool compatibility
- Memory adapters for LangChain memory systems
- Agent adapters for LangChain agent patterns

Usage:
    from S_TIER_LLM_CORE.langchain_compat import (
        S_TierLLM,
        S_TierChain,
        S_TierTool,
        S_TierMemory,
        S_TierAgent,
    )
    
    # Use as drop-in replacement for LangChain components
    llm = S_TierLLM(provider="openai", model="gpt-4")
    response = llm.generate(["What is AI?"])

Migration Guide:
    See LANGCHAIN_MIGRATION.md for comprehensive migration instructions
    and code examples.

Note:
    This compatibility layer is optional. It's only needed if you're
    migrating from LangChain. New projects should use the native
    S_TIER_LLM_CORE API for full feature access.
"""

from typing import List, Dict, Any, Optional

__all__ = [
    "S_TierLLM",
    "S_TierChain",
    "S_TierTool",
    "S_TierMemory",
    "S_TierAgent",
]

# Lazy imports to avoid requiring langchain as a dependency
def __getattr__(name: str) -> Any:
    """Lazy import compatibility components."""
    if name == "S_TierLLM":
        from .llm_wrapper import S_TierLLM
        return S_TierLLM
    elif name == "S_TierChain":
        from .chain_adapter import S_TierChain
        return S_TierChain
    elif name == "S_TierTool":
        from .tool_adapter import S_TierTool
        return S_TierTool
    elif name == "S_TierMemory":
        from .memory_adapter import S_TierMemory
        return S_TierMemory
    elif name == "S_TierAgent":
        from .agent_adapter import S_TierAgent
        return S_TierAgent
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
