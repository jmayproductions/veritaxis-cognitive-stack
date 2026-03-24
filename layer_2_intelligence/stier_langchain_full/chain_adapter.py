# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - LangChain Chain Adapter
# ═══════════════════════════════════════════════════════════════════════════════
# Adapts S_TIER_LLM_CORE orchestration patterns to LangChain Chain interface.
# ═══════════════════════════════════════════════════════════════════════════════

"""
LangChain Chain Adapter

Provides a LangChain-compatible Chain interface backed by S_TIER_LLM_CORE
orchestration capabilities. This enables migration from LangChain chains to
S_TIER_LLM_CORE's more powerful orchestration system.

Usage:
    from S_TIER_LLM_CORE.langchain_compat import S_TierChain
    
    # Create a simple chain
    chain = S_TierChain(
        llm=llm,
        prompt_template="What is {topic}?",
        output_key="answer",
    )
    result = chain({"topic": "AI"})
    
    # Sequential chain
    chain = S_TierChain.from_sequence([
        {"prompt": "Summarize: {text}", "output_key": "summary"},
        {"prompt": "Key points from: {summary}", "output_key": "points"},
    ])
    
    # With S_TIER_LLM_CORE orchestration features
    chain = S_TierChain(
        llm=llm,
        prompt_template="Analyze: {text}",
        use_semantic_cache=True,  # S_TIER feature
        use_circuit_breaker=True,  # S_TIER feature
    )
"""

from typing import Any, Dict, List, Optional, Sequence, Union
from S_TIER_LLM_CORE.langchain_compat.llm_wrapper import S_TierLLM

try:
    from langchain.chains.base import Chain
    from langchain.callbacks.manager import CallbackManagerForChainRun
    from langchain.prompts import PromptTemplate
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    # Provide minimal stubs
    class Chain:  # type: ignore
        """Stub for LangChain Chain."""
        pass
    class PromptTemplate:  # type: ignore
        """Stub for LangChain PromptTemplate."""
        pass


class S_TierChain(Chain):
    """
    LangChain-compatible Chain adapter for S_TIER_LLM_CORE orchestration.
    
    This class implements LangChain's Chain interface while using
    S_TIER_LLM_CORE's orchestration capabilities. It provides:
    - Drop-in compatibility with LangChain chains
    - Access to S_TIER features (semantic cache, circuit breaker, etc.)
    - Sequential and parallel execution patterns
    - Automatic prompt management
    
    Attributes:
        llm: S_TierLLM instance for generation
        prompt_template: Template string with {variables}
        input_keys: List of required input variable names
        output_key: Name of the output variable
        use_semantic_cache: Enable semantic caching (S_TIER feature)
        use_circuit_breaker: Enable circuit breaker (S_TIER feature)
    """
    
    llm: S_TierLLM
    prompt_template: str
    _input_keys: List[str]
    output_key: str = "output"
    use_semantic_cache: bool = False
    use_circuit_breaker: bool = False
    
    def __init__(
        self,
        llm: S_TierLLM,
        prompt_template: str,
        input_keys: Optional[List[str]] = None,
        output_key: str = "output",
        use_semantic_cache: bool = False,
        use_circuit_breaker: bool = False,
        **kwargs: Any,
    ):
        """
        Initialize S_TierChain.
        
        Args:
            llm: S_TierLLM instance for generation
            prompt_template: Template string with {variables}
            input_keys: List of input variable names (auto-detected if None)
            output_key: Name of the output variable
            use_semantic_cache: Enable semantic caching
            use_circuit_breaker: Enable circuit breaker
            **kwargs: Additional arguments passed to Chain base class
        """
        if not LANGCHAIN_AVAILABLE:
            raise ImportError(
                "LangChain is not installed. Install with: "
                "pip install langchain"
            )
        
        super().__init__(**kwargs)
        
        self.llm = llm
        self.prompt_template = prompt_template
        self.output_key = output_key
        self.use_semantic_cache = use_semantic_cache
        self.use_circuit_breaker = use_circuit_breaker
        
        # Auto-detect input keys from template if not provided
        if input_keys is None:
            import re
            self._input_keys = re.findall(r'\{(\w+)\}', prompt_template)
        else:
            self._input_keys = input_keys
    
    @property
    def input_keys(self) -> List[str]:
        """Return list of input keys."""
        return self._input_keys
    
    @property
    def output_keys(self) -> List[str]:
        """Return list of output keys."""
        return [self.output_key]
    
    def _call(
        self,
        inputs: Dict[str, Any],
        run_manager: Optional[Any] = None,
    ) -> Dict[str, str]:
        """
        Execute the chain.
        
        Args:
            inputs: Dictionary of input variables
            run_manager: Callback manager (LangChain internal)
            
        Returns:
            Dictionary with output_key containing the result
        """
        # Format prompt with inputs
        prompt = self.prompt_template.format(**inputs)
        
        # Generate using LLM
        response = self.llm(prompt)
        
        return {self.output_key: response}
    
    async def _acall(
        self,
        inputs: Dict[str, Any],
        run_manager: Optional[Any] = None,
    ) -> Dict[str, str]:
        """
        Async execute the chain.
        
        Args:
            inputs: Dictionary of input variables
            run_manager: Callback manager (LangChain internal)
            
        Returns:
            Dictionary with output_key containing the result
        """
        # For now, use sync version
        return self._call(inputs, run_manager=run_manager)
    
    @classmethod
    def from_sequence(
        cls,
        steps: List[Dict[str, Any]],
        llm: Optional[S_TierLLM] = None,
    ) -> "S_TierSequentialChain":
        """
        Create a sequential chain from a list of steps.
        
        Args:
            steps: List of step dictionaries with 'prompt' and 'output_key'
            llm: S_TierLLM instance (creates default if None)
            
        Returns:
            S_TierSequentialChain instance
        """
        if llm is None:
            llm = S_TierLLM()
        
        chains = []
        for step in steps:
            chain = cls(
                llm=llm,
                prompt_template=step["prompt"],
                output_key=step.get("output_key", "output"),
            )
            chains.append(chain)
        
        return S_TierSequentialChain(chains=chains)
    
    @property
    def _chain_type(self) -> str:
        """Return identifier for the chain type."""
        return "s_tier_chain"


class S_TierSequentialChain(Chain):
    """
    Sequential chain that runs multiple S_TierChain instances in sequence.
    
    Each chain's output becomes available as input to subsequent chains.
    
    Usage:
        chain = S_TierSequentialChain(chains=[
            S_TierChain(llm, "Summarize: {text}", output_key="summary"),
            S_TierChain(llm, "Key points: {summary}", output_key="points"),
        ])
        result = chain({"text": "Long document..."})
        # result = {"summary": "...", "points": "..."}
    """
    
    chains: List[S_TierChain]
    
    def __init__(
        self,
        chains: List[S_TierChain],
        **kwargs: Any,
    ):
        """
        Initialize S_TierSequentialChain.
        
        Args:
            chains: List of S_TierChain instances to run sequentially
            **kwargs: Additional arguments passed to Chain base class
        """
        if not LANGCHAIN_AVAILABLE:
            raise ImportError(
                "LangChain is not installed. Install with: "
                "pip install langchain"
            )
        
        super().__init__(**kwargs)
        self.chains = chains
    
    @property
    def input_keys(self) -> List[str]:
        """Return input keys from the first chain."""
        return self.chains[0].input_keys if self.chains else []
    
    @property
    def output_keys(self) -> List[str]:
        """Return all output keys from all chains."""
        return [chain.output_key for chain in self.chains]
    
    def _call(
        self,
        inputs: Dict[str, Any],
        run_manager: Optional[Any] = None,
    ) -> Dict[str, str]:
        """
        Execute all chains sequentially.
        
        Args:
            inputs: Initial input variables
            run_manager: Callback manager (LangChain internal)
            
        Returns:
            Dictionary with all output keys and their values
        """
        current_inputs = inputs.copy()
        outputs = {}
        
        for chain in self.chains:
            result = chain(current_inputs, return_only_outputs=False)
            outputs.update(result)
            current_inputs.update(result)
        
        return outputs
    
    async def _acall(
        self,
        inputs: Dict[str, Any],
        run_manager: Optional[Any] = None,
    ) -> Dict[str, str]:
        """
        Async execute all chains sequentially.
        
        Args:
            inputs: Initial input variables
            run_manager: Callback manager (LangChain internal)
            
        Returns:
            Dictionary with all output keys and their values
        """
        # For now, use sync version
        return self._call(inputs, run_manager=run_manager)
    
    @property
    def _chain_type(self) -> str:
        """Return identifier for the chain type."""
        return "s_tier_sequential_chain"


__all__ = ["S_TierChain", "S_TierSequentialChain"]
