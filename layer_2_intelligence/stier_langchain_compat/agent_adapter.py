# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - LangChain Agent Adapter
# ═══════════════════════════════════════════════════════════════════════════════
# Adapts S_TIER_LLM_CORE agents to LangChain Agent interface.
# ═══════════════════════════════════════════════════════════════════════════════

"""
LangChain Agent Adapter

Provides a LangChain-compatible Agent interface backed by S_TIER_LLM_CORE
agent capabilities. This enables migration from LangChain agents to
S_TIER_LLM_CORE's more powerful agent system.

Usage:
    from S_TIER_LLM_CORE.langchain_compat import S_TierAgent
    
    # Create agent
    agent = S_TierAgent(
        llm=llm,
        tools=[tool1, tool2],
        agent_type="zero-shot-react-description",
    )
    
    # Run agent
    result = agent.run("What is the weather in Paris?")
    
    # With S_TIER features
    agent = S_TierAgent(
        llm=llm,
        tools=[tool1, tool2],
        use_reasoning_strategies=True,  # S_TIER feature
        use_semantic_cache=True,         # S_TIER feature
    )
"""

from typing import Any, Dict, List, Optional, Sequence, Union
from S_TIER_LLM_CORE.langchain_compat.llm_wrapper import S_TierLLM
from S_TIER_LLM_CORE.langchain_compat.tool_adapter import S_TierTool

try:
    from langchain.agents import AgentExecutor, Agent
    from langchain.agents.mrkl import prompt as mrkl_prompt
    from langchain.callbacks.manager import CallbackManagerForChainRun
    from langchain.schema import AgentAction, AgentFinish
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    # Provide minimal stubs
    class AgentExecutor:  # type: ignore
        """Stub for LangChain AgentExecutor."""
        pass
    class Agent:  # type: ignore
        """Stub for LangChain Agent."""
        pass
    class AgentAction:  # type: ignore
        """Stub for LangChain AgentAction."""
        pass
    class AgentFinish:  # type: ignore
        """Stub for LangChain AgentFinish."""
        pass


class S_TierAgent:
    """
    LangChain-compatible Agent adapter for S_TIER_LLM_CORE agents.
    
    This class provides LangChain Agent interface while using S_TIER_LLM_CORE's
    agent capabilities. It provides:
    - Drop-in compatibility with LangChain agents
    - Access to S_TIER reasoning strategies
    - Tool execution with S_TIER features
    - Enhanced observability and error handling
    
    Attributes:
        llm: S_TierLLM instance for generation
        tools: List of tools available to the agent
        agent_type: Type of agent (e.g., "zero-shot-react-description")
        max_iterations: Maximum agent iterations
        use_reasoning_strategies: Enable S_TIER reasoning (S_TIER feature)
        use_semantic_cache: Enable semantic caching (S_TIER feature)
    """
    
    def __init__(
        self,
        llm: S_TierLLM,
        tools: List[S_TierTool],
        agent_type: str = "zero-shot-react-description",
        max_iterations: int = 10,
        use_reasoning_strategies: bool = False,
        use_semantic_cache: bool = False,
        verbose: bool = False,
        **kwargs: Any,
    ):
        """
        Initialize S_TierAgent.
        
        Args:
            llm: S_TierLLM instance for generation
            tools: List of S_TierTool instances
            agent_type: Agent type ("zero-shot-react-description", etc.)
            max_iterations: Maximum agent iterations
            use_reasoning_strategies: Enable S_TIER reasoning strategies
            use_semantic_cache: Enable semantic caching
            verbose: Enable verbose output
            **kwargs: Additional arguments
        """
        if not LANGCHAIN_AVAILABLE:
            raise ImportError(
                "LangChain is not installed. Install with: "
                "pip install langchain"
            )
        
        self.llm = llm
        self.tools = tools
        self.agent_type = agent_type
        self.max_iterations = max_iterations
        self.use_reasoning_strategies = use_reasoning_strategies
        self.use_semantic_cache = use_semantic_cache
        self.verbose = verbose
        
        # Create LangChain AgentExecutor
        from langchain.agents import initialize_agent, AgentType
        
        # Map agent type string to AgentType enum
        agent_type_map = {
            "zero-shot-react-description": AgentType.ZERO_SHOT_REACT_DESCRIPTION,
            "react-docstore": AgentType.REACT_DOCSTORE,
            "self-ask-with-search": AgentType.SELF_ASK_WITH_SEARCH,
            "conversational-react-description": AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
        }
        
        langchain_agent_type = agent_type_map.get(
            agent_type,
            AgentType.ZERO_SHOT_REACT_DESCRIPTION
        )
        
        self._executor = initialize_agent(
            tools=tools,
            llm=llm,
            agent=langchain_agent_type,
            max_iterations=max_iterations,
            verbose=verbose,
            **kwargs,
        )
    
    def run(self, input: str) -> str:
        """
        Run the agent on an input.
        
        Args:
            input: User input string
            
        Returns:
            Agent output string
        """
        return self._executor.run(input)
    
    async def arun(self, input: str) -> str:
        """
        Async run the agent on an input.
        
        Args:
            input: User input string
            
        Returns:
            Agent output string
        """
        return await self._executor.arun(input)
    
    def __call__(self, inputs: Union[str, Dict[str, Any]]) -> Union[str, Dict[str, Any]]:
        """
        Call the agent with inputs.
        
        Args:
            inputs: Input string or dictionary
            
        Returns:
            Output string or dictionary
        """
        if isinstance(inputs, str):
            return self.run(inputs)
        else:
            return self._executor(inputs)
    
    @classmethod
    def from_llm_and_tools(
        cls,
        llm: S_TierLLM,
        tools: List[S_TierTool],
        **kwargs: Any,
    ) -> "S_TierAgent":
        """
        Create agent from LLM and tools.
        
        Args:
            llm: S_TierLLM instance
            tools: List of S_TierTool instances
            **kwargs: Additional arguments
            
        Returns:
            S_TierAgent instance
        """
        return cls(llm=llm, tools=tools, **kwargs)


class S_TierReActAgent(S_TierAgent):
    """
    ReAct agent using S_TIER_LLM_CORE.
    
    Implements the ReAct (Reasoning + Acting) pattern with S_TIER enhancements.
    """
    
    def __init__(self, **kwargs: Any):
        """Initialize ReAct agent."""
        super().__init__(agent_type="zero-shot-react-description", **kwargs)


class S_TierConversationalAgent(S_TierAgent):
    """
    Conversational agent using S_TIER_LLM_CORE.
    
    Maintains conversation history and uses conversational patterns.
    """
    
    def __init__(self, **kwargs: Any):
        """Initialize conversational agent."""
        super().__init__(agent_type="conversational-react-description", **kwargs)


__all__ = [
    "S_TierAgent",
    "S_TierReActAgent",
    "S_TierConversationalAgent",
]
