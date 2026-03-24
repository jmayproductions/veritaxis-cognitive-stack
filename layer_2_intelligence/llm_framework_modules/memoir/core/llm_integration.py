"""
LLM Integration Adapter for MEMOIR Engine

Connects MEMOIR to external LLM providers or local models

⚠️  NOTE ⚠️
LLMAdapter is abstract. Subclasses (OpenAIAdapter, AnthropicAdapter, etc.) provide implementations.
"""

import asyncio
from typing import Dict, Optional, Any
from pathlib import Path


class LLMAdapter:
    """
    Base adapter for LLM integration
    """
    
    def __init__(self, provider: str = "openai", **kwargs):
        """
        Initialize LLM adapter
        
        Args:
            provider: LLM provider (openai, anthropic, ollama, etc.)
            **kwargs: Provider-specific configuration
        """
        self.provider = provider
        self.config = kwargs
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """
        Generate text from prompt
        
        Args:
            prompt: Input prompt
            **kwargs: Generation parameters
            
        Returns:
            Generated text
        """
        raise NotImplementedError(
            f"LLMAdapter.generate() is abstract. "
            f"{self.__class__.__name__} must implement generate(). "
            f"Current provider: {self.provider}"
        )
    
    def generate_sync(self, prompt: str, **kwargs) -> str:
        """Synchronous wrapper for generate"""
        return asyncio.run(self.generate(prompt, **kwargs))


class OpenAIAdapter(LLMAdapter):
    """OpenAI API adapter"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4", **kwargs):
        super().__init__("openai", **kwargs)
        self.api_key = api_key
        self.model = model
    
    async def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7, **kwargs) -> str:
        """Generate using OpenAI API"""
        try:
            import openai
            
            if self.api_key:
                openai.api_key = self.api_key
            
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
                **kwargs
            )
            
            return response.choices[0].message.content.strip()
        
        except ImportError:
            return "[OpenAI library not installed. Run: pip install openai]"
        except Exception as e:
            return f"[OpenAI Error: {e}]"


class AnthropicAdapter(LLMAdapter):
    """Anthropic Claude adapter"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-sonnet", **kwargs):
        super().__init__("anthropic", **kwargs)
        self.api_key = api_key
        self.model = model
    
    async def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7, **kwargs) -> str:
        """Generate using Anthropic API"""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=self.api_key)
            
            response = client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[{"role": "user", "content": prompt}],
                **kwargs
            )
            
            return response.content[0].text.strip()
        
        except ImportError:
            return "[Anthropic library not installed. Run: pip install anthropic]"
        except Exception as e:
            return f"[Anthropic Error: {e}]"


class OllamaAdapter(LLMAdapter):
    """Ollama local LLM adapter"""
    
    def __init__(self, model: str = "llama2", host: str = "http://localhost:11434", **kwargs):
        super().__init__("ollama", **kwargs)
        self.model = model
        self.host = host
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Generate using Ollama"""
        try:
            import httpx
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.host}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False,
                        **kwargs
                    },
                    timeout=60.0
                )
                
                if response.status_code == 200:
                    return response.json()["response"].strip()
                else:
                    return f"[Ollama Error: {response.status_code}]"
        
        except ImportError:
            return "[httpx library not installed. Run: pip install httpx]"
        except Exception as e:
            return f"[Ollama Error: {e}]"


class MockAdapter(LLMAdapter):
    """Mock adapter for testing"""
    
    def __init__(self, **kwargs):
        super().__init__("mock", **kwargs)
    
    async def generate(self, prompt: str, **kwargs) -> str:
        """Return mock response"""
        return """The rain traced patterns across the workshop windows, each drop a memory waiting to be caught. 
I stood there with sawdust on my hands and mistakes in my wake, understanding finally that 
mastery isn't about perfection — it's about showing up with better questions each time."""


class MemoirLLMIntegration:
    """
    High-level integration layer for MEMOIR + LLM
    """
    
    def __init__(self, adapter: Optional[LLMAdapter] = None):
        """
        Initialize integration
        
        Args:
            adapter: LLM adapter instance (uses MockAdapter if None)
        """
        self.adapter = adapter or MockAdapter()
    
    async def generate_narrative(
        self, 
        memories: list[str],
        tone: str,
        tone_prompt: str,
        style_rules: list[str]
    ) -> str:
        """
        Generate narrative from memories with tone
        
        Args:
            memories: List of raw memories
            tone: Tone preset name
            tone_prompt: Full tone prompt
            style_rules: List of style rules
            
        Returns:
            Generated narrative
        """
        full_prompt = f"""{tone_prompt}

Raw Memories:
{chr(10).join(f"{i}. {m}" for i, m in enumerate(memories, 1))}

Instructions:
- Write a cohesive narrative (1-3 paragraphs)
- Maintain {tone} tone throughout
- Use sensory details and emotional authenticity
- Keep the voice human and flawed
- End with impact

Narrative:"""
        
        return await self.adapter.generate(full_prompt)
    
    async def generate_title(self, narrative: str, tone: str) -> str:
        """Generate chapter title"""
        prompt = f"""Generate a concise, evocative title (3-7 words) for this memoir chapter.
Style: {tone}

Narrative excerpt:
{narrative[:400]}...

Respond with ONLY the title, no quotes or explanation.

Title:"""
        
        title = await self.adapter.generate(prompt, max_tokens=20, temperature=0.8)
        return title.strip().strip('"').strip("'")
    
    async def generate_reflection(self, narrative: str, tone: str) -> str:
        """Generate reflective closing line"""
        prompt = f"""Generate a single reflective closing line (one sentence) for this memoir passage.
Style: {tone}
The line should land quietly but with impact.

Narrative:
{narrative}

Respond with ONLY the closing line.

Closing line:"""
        
        reflection = await self.adapter.generate(prompt, max_tokens=50, temperature=0.7)
        return reflection.strip()
    
    def generate_narrative_sync(self, memories: list[str], tone: str, tone_prompt: str, style_rules: list[str]) -> str:
        """Synchronous wrapper"""
        return asyncio.run(self.generate_narrative(memories, tone, tone_prompt, style_rules))
    
    def generate_title_sync(self, narrative: str, tone: str) -> str:
        """Synchronous wrapper"""
        return asyncio.run(self.generate_title(narrative, tone))
    
    def generate_reflection_sync(self, narrative: str, tone: str) -> str:
        """Synchronous wrapper"""
        return asyncio.run(self.generate_reflection(narrative, tone))


# Convenience factory function
def create_llm_adapter(provider: str = "mock", **kwargs) -> LLMAdapter:
    """
    Create LLM adapter by provider name
    
    Args:
        provider: Provider name (openai, anthropic, ollama, mock)
        **kwargs: Provider-specific configuration
        
    Returns:
        LLM adapter instance
    """
    adapters = {
        "openai": OpenAIAdapter,
        "anthropic": AnthropicAdapter,
        "ollama": OllamaAdapter,
        "mock": MockAdapter
    }
    
    adapter_class = adapters.get(provider.lower())
    if not adapter_class:
        raise ValueError(f"Unknown provider: {provider}. Available: {list(adapters.keys())}")
    
    return adapter_class(**kwargs)
