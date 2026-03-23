"""
LLM Integration Adapter for MEMOIR Engine.
Ported from Parmenion/Agents/MEMOIR/core/llm_integration.py
"""

import asyncio
from typing import List, Optional


class LLMAdapter:
    def __init__(self, provider: str = "mock", **kwargs):
        self.provider = provider
        self.config = kwargs

    async def generate(self, prompt: str, **kwargs) -> str:
        raise NotImplementedError("Subclasses must implement generate()")

    def generate_sync(self, prompt: str, **kwargs) -> str:
        return asyncio.run(self.generate(prompt, **kwargs))


class MockAdapter(LLMAdapter):
    def __init__(self, **kwargs):
        super().__init__("mock", **kwargs)

    async def generate(self, prompt: str, **kwargs) -> str:
        return (
            "The rain traced patterns across the workshop windows, each drop a memory waiting to be caught. "
            "I stood there with sawdust on my hands and mistakes in my wake, understanding finally that "
            "mastery isn't about perfection — it's about showing up with better questions each time."
        )


class OpenAIAdapter(LLMAdapter):
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4", **kwargs):
        super().__init__("openai", **kwargs)
        self.api_key = api_key
        self.model = model

    async def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7, **kwargs) -> str:
        try:
            import openai
            if self.api_key:
                openai.api_key = self.api_key
            response = await openai.ChatCompletion.acreate(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
                **kwargs,
            )
            return response.choices[0].message.content.strip()
        except ImportError:
            return "[OpenAI library not installed]"
        except Exception as e:
            return f"[OpenAI Error: {e}]"


class AnthropicAdapter(LLMAdapter):
    def __init__(self, api_key: Optional[str] = None, model: str = "claude-sonnet-4-6", **kwargs):
        super().__init__("anthropic", **kwargs)
        self.api_key = api_key
        self.model = model

    async def generate(self, prompt: str, max_tokens: int = 500, temperature: float = 0.7, **kwargs) -> str:
        try:
            import anthropic
            client = anthropic.Anthropic(api_key=self.api_key)
            response = client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": prompt}],
                **kwargs,
            )
            return response.content[0].text.strip()
        except ImportError:
            return "[Anthropic library not installed]"
        except Exception as e:
            return f"[Anthropic Error: {e}]"


class OllamaAdapter(LLMAdapter):
    def __init__(self, model: str = "llama2", host: str = "http://localhost:11434", **kwargs):
        super().__init__("ollama", **kwargs)
        self.model = model
        self.host = host

    async def generate(self, prompt: str, **kwargs) -> str:
        try:
            import httpx
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.host}/api/generate",
                    json={"model": self.model, "prompt": prompt, "stream": False, **kwargs},
                    timeout=60.0,
                )
                if response.status_code == 200:
                    return response.json()["response"].strip()
                return f"[Ollama Error: {response.status_code}]"
        except ImportError:
            return "[httpx not installed]"
        except Exception as e:
            return f"[Ollama Error: {e}]"


class MemoirLLMIntegration:
    def __init__(self, adapter: Optional[LLMAdapter] = None):
        self.adapter = adapter or MockAdapter()

    async def generate_narrative(
        self, memories: List[str], tone: str, tone_prompt: str, style_rules: List[str]
    ) -> str:
        full_prompt = (
            f"{tone_prompt}\n\nRaw Memories:\n"
            + "\n".join(f"{i}. {m}" for i, m in enumerate(memories, 1))
            + f"\n\nInstructions:\n- Write a cohesive narrative (1-3 paragraphs)\n"
            f"- Maintain {tone} tone throughout\n- Use sensory details and emotional authenticity\n"
            f"- Keep the voice human and flawed\n- End with impact\n\nNarrative:"
        )
        return await self.adapter.generate(full_prompt)

    async def generate_title(self, narrative: str, tone: str) -> str:
        prompt = (
            f"Generate a concise, evocative title (3-7 words) for this memoir chapter.\n"
            f"Style: {tone}\n\nNarrative excerpt:\n{narrative[:400]}...\n\n"
            f"Respond with ONLY the title, no quotes or explanation.\n\nTitle:"
        )
        title = await self.adapter.generate(prompt, max_tokens=20, temperature=0.8)
        return title.strip().strip('"').strip("'")

    async def generate_reflection(self, narrative: str, tone: str) -> str:
        prompt = (
            f"Generate a single reflective closing line (one sentence) for this memoir passage.\n"
            f"Style: {tone}\nThe line should land quietly but with impact.\n\n"
            f"Narrative:\n{narrative}\n\nRespond with ONLY the closing line.\n\nClosing line:"
        )
        reflection = await self.adapter.generate(prompt, max_tokens=50, temperature=0.7)
        return reflection.strip()

    def generate_narrative_sync(self, memories: List[str], tone: str, tone_prompt: str, style_rules: List[str]) -> str:
        return asyncio.run(self.generate_narrative(memories, tone, tone_prompt, style_rules))

    def generate_title_sync(self, narrative: str, tone: str) -> str:
        return asyncio.run(self.generate_title(narrative, tone))

    def generate_reflection_sync(self, narrative: str, tone: str) -> str:
        return asyncio.run(self.generate_reflection(narrative, tone))


def create_llm_adapter(provider: str = "mock", **kwargs) -> LLMAdapter:
    adapters = {
        "openai": OpenAIAdapter,
        "anthropic": AnthropicAdapter,
        "ollama": OllamaAdapter,
        "mock": MockAdapter,
    }
    adapter_class = adapters.get(provider.lower())
    if not adapter_class:
        raise ValueError(f"Unknown provider: {provider}. Available: {list(adapters.keys())}")
    return adapter_class(**kwargs)
