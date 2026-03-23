# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - LangChain LLM Wrapper
# ═══════════════════════════════════════════════════════════════════════════════
# Wraps S_TIER_LLM_CORE providers to implement LangChain's BaseLLM interface.
# ═══════════════════════════════════════════════════════════════════════════════

"""
LangChain LLM Wrapper

Provides a LangChain-compatible LLM interface backed by S_TIER_LLM_CORE providers.
This enables drop-in replacement for LangChain LLMs while benefiting from
S_TIER_LLM_CORE's advanced features.

Usage:
    from S_TIER_LLM_CORE.langchain_compat import S_TierLLM
    
    # Basic usage
    llm = S_TierLLM(provider="openai", model="gpt-4")
    response = llm("What is the meaning of life?")
    
    # Batch generation
    responses = llm.generate(["Question 1?", "Question 2?"])
    
    # With configuration
    llm = S_TierLLM(
        provider="anthropic",
        model="claude-3-5-sonnet-20241022",
        temperature=0.7,
        max_tokens=2000,
    )
    
    # Use in LangChain chains
    from langchain.chains import LLMChain
    from langchain.prompts import PromptTemplate
    
    prompt = PromptTemplate(
        input_variables=["product"],
        template="What is a good name for a company that makes {product}?",
    )
    chain = LLMChain(llm=llm, prompt=prompt)
    chain.run("colorful socks")
"""

from typing import Any, List, Optional, Dict, Mapping
from S_TIER_LLM_CORE.core import get_config
from S_TIER_LLM_CORE.providers import OpenAIProvider, AnthropicProvider

try:
    from langchain.llms.base import LLM
    from langchain.schema import Generation, LLMResult
    from langchain.callbacks.manager import CallbackManagerForLLMRun
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    # Provide minimal stubs for type checking
    class LLM:  # type: ignore
        """Stub for LangChain LLM when not installed."""
        pass
    
    class Generation:  # type: ignore
        """Stub for LangChain Generation."""
        def __init__(self, text: str, **kwargs: Any):
            self.text = text
    
    class LLMResult:  # type: ignore
        """Stub for LangChain LLMResult."""
        def __init__(self, generations: List[List[Generation]], **kwargs: Any):
            self.generations = generations


class S_TierLLM(LLM):
    """
    LangChain-compatible LLM wrapper for S_TIER_LLM_CORE providers.
    
    This class implements LangChain's BaseLLM interface while using
    S_TIER_LLM_CORE providers under the hood. It provides:
    - Drop-in compatibility with LangChain chains and agents
    - Access to S_TIER_LLM_CORE's advanced features (caching, retry, etc.)
    - Automatic configuration from config_manager
    - Support for OpenAI and Anthropic providers
    
    Attributes:
        provider (str): Provider name ("openai" or "anthropic")
        model (str): Model name (e.g., "gpt-4", "claude-3-5-sonnet-20241022")
        temperature (float): Sampling temperature (0.0-2.0)
        max_tokens (int): Maximum tokens to generate
        top_p (float): Nucleus sampling parameter
        frequency_penalty (float): Frequency penalty (OpenAI only)
        presence_penalty (float): Presence penalty (OpenAI only)
    """
    
    provider: str = "openai"
    model: str = "gpt-4"
    temperature: float = 0.7
    max_tokens: int = 2000
    top_p: float = 1.0
    frequency_penalty: float = 0.0
    presence_penalty: float = 0.0
    
    def __init__(
        self,
        provider: str = "openai",
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        top_p: Optional[float] = None,
        frequency_penalty: Optional[float] = None,
        presence_penalty: Optional[float] = None,
        **kwargs: Any,
    ):
        """
        Initialize S_TierLLM wrapper.
        
        Args:
            provider: Provider name ("openai" or "anthropic")
            model: Model name (uses config default if not specified)
            temperature: Sampling temperature (uses config default if not specified)
            max_tokens: Maximum tokens (uses config default if not specified)
            top_p: Nucleus sampling parameter
            frequency_penalty: Frequency penalty (OpenAI only)
            presence_penalty: Presence penalty (OpenAI only)
            **kwargs: Additional arguments passed to LangChain LLM base class
        """
        if not LANGCHAIN_AVAILABLE:
            raise ImportError(
                "LangChain is not installed. Install with: "
                "pip install langchain"
            )
        
        super().__init__(**kwargs)
        
        self.provider = provider
        
        # Load configuration
        config = get_config()
        provider_config = config.config.providers
        
        if provider == "openai":
            self.model = model or provider_config.openai.model
            self.temperature = temperature if temperature is not None else provider_config.openai.temperature
            self.max_tokens = max_tokens or provider_config.openai.max_tokens
            self._provider_instance = OpenAIProvider(
                api_key=provider_config.openai.api_key,
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
        elif provider == "anthropic":
            self.model = model or provider_config.anthropic.model
            self.temperature = temperature if temperature is not None else provider_config.anthropic.temperature
            self.max_tokens = max_tokens or provider_config.anthropic.max_tokens
            self._provider_instance = AnthropicProvider(
                api_key=provider_config.anthropic.api_key,
                model=self.model,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
        else:
            raise ValueError(f"Unsupported provider: {provider}. Use 'openai' or 'anthropic'")
        
        self.top_p = top_p or 1.0
        self.frequency_penalty = frequency_penalty or 0.0
        self.presence_penalty = presence_penalty or 0.0
    
    @property
    def _llm_type(self) -> str:
        """Return identifier for the LLM type."""
        return f"s_tier_{self.provider}"
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> str:
        """
        Call the LLM with a prompt.
        
        Args:
            prompt: The prompt to generate from
            stop: List of stop sequences
            run_manager: Callback manager (LangChain internal)
            **kwargs: Additional generation parameters
            
        Returns:
            Generated text string
        """
        # Prepare generation parameters
        params = {
            "temperature": kwargs.get("temperature", self.temperature),
            "max_tokens": kwargs.get("max_tokens", self.max_tokens),
            "top_p": kwargs.get("top_p", self.top_p),
        }
        
        if self.provider == "openai":
            params["frequency_penalty"] = kwargs.get("frequency_penalty", self.frequency_penalty)
            params["presence_penalty"] = kwargs.get("presence_penalty", self.presence_penalty)
        
        if stop:
            params["stop"] = stop
        
        # Generate using S_TIER_LLM_CORE provider
        response = self._provider_instance.generate(
            prompt=prompt,
            **params
        )
        
        return response.content if hasattr(response, 'content') else str(response)
    
    def _generate(
        self,
        prompts: List[str],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> LLMResult:
        """
        Generate responses for multiple prompts.
        
        Args:
            prompts: List of prompts to generate from
            stop: List of stop sequences
            run_manager: Callback manager (LangChain internal)
            **kwargs: Additional generation parameters
            
        Returns:
            LLMResult containing generations for each prompt
        """
        generations = []
        
        for prompt in prompts:
            text = self._call(prompt, stop=stop, run_manager=run_manager, **kwargs)
            generations.append([Generation(text=text)])
        
        return LLMResult(generations=generations)
    
    async def _acall(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> str:
        """
        Async call the LLM with a prompt.
        
        Args:
            prompt: The prompt to generate from
            stop: List of stop sequences
            run_manager: Callback manager (LangChain internal)
            **kwargs: Additional generation parameters
            
        Returns:
            Generated text string
        """
        # For now, use sync version (can be enhanced with async provider methods)
        return self._call(prompt, stop=stop, run_manager=run_manager, **kwargs)
    
    async def _agenerate(
        self,
        prompts: List[str],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> LLMResult:
        """
        Async generate responses for multiple prompts.
        
        Args:
            prompts: List of prompts to generate from
            stop: List of stop sequences
            run_manager: Callback manager (LangChain internal)
            **kwargs: Additional generation parameters
            
        Returns:
            LLMResult containing generations for each prompt
        """
        # For now, use sync version (can be enhanced with async provider methods)
        return self._generate(prompts, stop=stop, run_manager=run_manager, **kwargs)
    
    @property
    def _identifying_params(self) -> Mapping[str, Any]:
        """Get identifying parameters for the LLM."""
        return {
            "provider": self.provider,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "top_p": self.top_p,
        }


__all__ = ["S_TierLLM"]
