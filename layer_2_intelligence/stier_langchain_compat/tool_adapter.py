# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - LangChain Tool Adapter
# ═══════════════════════════════════════════════════════════════════════════════
# Adapts S_TIER_LLM_CORE tools to LangChain Tool interface.
# ═══════════════════════════════════════════════════════════════════════════════

"""
LangChain Tool Adapter

Provides a LangChain-compatible Tool interface for S_TIER_LLM_CORE tools.
This enables S_TIER tools to be used in LangChain agents and chains.

Usage:
    from S_TIER_LLM_CORE.langchain_compat import S_TierTool
    from S_TIER_LLM_CORE.core import BaseTool
    
    # Wrap a S_TIER tool for LangChain
    class MyTool(BaseTool):
        def execute(self, input_str: str) -> str:
            return f"Processed: {input_str}"
    
    s_tier_tool = MyTool(name="my_tool", description="My tool")
    langchain_tool = S_TierTool.from_s_tier_tool(s_tier_tool)
    
    # Use in LangChain agent
    from langchain.agents import initialize_agent
    agent = initialize_agent([langchain_tool], llm, agent="zero-shot-react")
"""

from typing import Any, Optional, Type, Callable
from pydantic import BaseModel

try:
    from langchain.tools import BaseTool as LangChainBaseTool
    from langchain.callbacks.manager import CallbackManagerForToolRun
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    # Provide minimal stub
    class LangChainBaseTool:  # type: ignore
        """Stub for LangChain BaseTool."""
        pass


class S_TierTool(LangChainBaseTool):
    """
    LangChain-compatible Tool adapter for S_TIER_LLM_CORE tools.
    
    This class wraps S_TIER_LLM_CORE tools to work with LangChain agents
    and chains. It provides:
    - Drop-in compatibility with LangChain tools
    - Automatic schema conversion
    - Async support
    
    Attributes:
        name: Tool name
        description: Tool description
        s_tier_tool: The underlying S_TIER tool instance
    """
    
    name: str
    description: str
    s_tier_tool: Optional[Any] = None
    
    def __init__(
        self,
        name: str,
        description: str,
        func: Optional[Callable] = None,
        s_tier_tool: Optional[Any] = None,
        **kwargs: Any,
    ):
        """
        Initialize S_TierTool.
        
        Args:
            name: Tool name
            description: Tool description
            func: Optional function to execute (if not using s_tier_tool)
            s_tier_tool: S_TIER BaseTool instance
            **kwargs: Additional arguments passed to BaseTool
        """
        if not LANGCHAIN_AVAILABLE:
            raise ImportError(
                "LangChain is not installed. Install with: "
                "pip install langchain"
            )
        
        super().__init__(name=name, description=description, **kwargs)
        
        self.s_tier_tool = s_tier_tool
        self._func = func
    
    def _run(
        self,
        query: str,
        run_manager: Optional[Any] = None,
    ) -> str:
        """
        Execute the tool.
        
        Args:
            query: Input string for the tool
            run_manager: Callback manager (LangChain internal)
            
        Returns:
            Tool execution result as string
        """
        if self.s_tier_tool is not None:
            # Use S_TIER tool
            result = self.s_tier_tool.execute(query)
            return str(result)
        elif self._func is not None:
            # Use provided function
            return str(self._func(query))
        else:
            raise NotImplementedError("Either s_tier_tool or func must be provided")
    
    async def _arun(
        self,
        query: str,
        run_manager: Optional[Any] = None,
    ) -> str:
        """
        Async execute the tool.
        
        Args:
            query: Input string for the tool
            run_manager: Callback manager (LangChain internal)
            
        Returns:
            Tool execution result as string
        """
        # For now, use sync version
        return self._run(query, run_manager=run_manager)
    
    @classmethod
    def from_s_tier_tool(
        cls,
        tool: Any,
    ) -> "S_TierTool":
        """
        Create a LangChain tool from a S_TIER tool.
        
        Args:
            tool: S_TIER BaseTool instance
            
        Returns:
            S_TierTool instance wrapping the S_TIER tool
        """
        return cls(
            name=tool.name,
            description=tool.description,
            s_tier_tool=tool,
        )
    
    @classmethod
    def from_function(
        cls,
        func: Callable[[str], str],
        name: str,
        description: str,
    ) -> "S_TierTool":
        """
        Create a LangChain tool from a function.
        
        Args:
            func: Function that takes a string and returns a string
            name: Tool name
            description: Tool description
            
        Returns:
            S_TierTool instance wrapping the function
        """
        return cls(
            name=name,
            description=description,
            func=func,
        )


__all__ = ["S_TierTool"]
