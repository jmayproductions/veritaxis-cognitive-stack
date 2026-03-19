"""
Ollama Runtime
===============

Local inference via Ollama server.
Supports: LLaMA, Mistral, Phi, Gemma, CodeLlama, etc.
"""

import json
import requests
from typing import Any, Dict, Generator, List, Optional, Union

from .base import BaseRuntime, RuntimeConfig, GenerateResult, DeviceType


class OllamaRuntime(BaseRuntime):
    """
    Ollama local inference backend.
    
    Usage:
        runtime = OllamaRuntime(model_id="llama3:8b")
        result = runtime.generate("Explain quantum computing")
        print(result.text)
        
        # Streaming
        for token in runtime.generate_stream("Write a haiku"):
            print(token, end="", flush=True)
    """
    
    DEFAULT_URL = "http://localhost:11434"
    
    def __init__(
        self,
        model_id: str = "llama3:8b",
        base_url: Optional[str] = None,
        **kwargs
    ):
        config = RuntimeConfig(
            model_id=model_id,
            base_url=base_url or self.DEFAULT_URL,
            device=DeviceType.AUTO,
            **kwargs
        )
        super().__init__(config)
        self.base_url = config.base_url
        self.model = model_id
    
    def generate(
        self,
        prompt: str,
        *,
        schema: Optional[Dict[str, Any]] = None,
        stream: bool = False,
        max_tokens: int = 512,
        temperature: float = 0.7,
        stop: Optional[List[str]] = None,
        system: Optional[str] = None,
        **kwargs
    ) -> Union[GenerateResult, Generator[str, None, GenerateResult]]:
        """Generate completion via Ollama."""
        
        if stream:
            return self.generate_stream(
                prompt, max_tokens=max_tokens, temperature=temperature, 
                stop=stop, system=system, **kwargs
            )
        
        # Build request
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
            }
        }
        
        if system:
            payload["system"] = system
        if stop:
            payload["options"]["stop"] = stop
        
        # Handle structured output via format
        if schema:
            payload["format"] = "json"
            prompt = f"{prompt}\n\nRespond with valid JSON matching this schema:\n{json.dumps(schema)}"
            payload["prompt"] = prompt
        
        try:
            response, latency_ms = self._time_operation(
                requests.post,
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.config.timeout_seconds
            )
            response.raise_for_status()
            data = response.json()
            
            text = data.get("response", "")
            parsed = None
            
            if schema:
                try:
                    parsed = json.loads(text)
                except json.JSONDecodeError:
                    pass
            
            return GenerateResult(
                text=text,
                model=self.model,
                tokens_used=data.get("eval_count", 0) + data.get("prompt_eval_count", 0),
                latency_ms=latency_ms,
                finish_reason="stop" if data.get("done") else "length",
                parsed=parsed,
                metadata={
                    "eval_duration": data.get("eval_duration"),
                    "context": data.get("context"),
                }
            )
            
        except requests.RequestException as e:
            return GenerateResult(
                text=f"Error: {e}",
                model=self.model,
                tokens_used=0,
                latency_ms=0,
                finish_reason="error",
                metadata={"error": str(e)}
            )
    
    def generate_stream(
        self,
        prompt: str,
        *,
        max_tokens: int = 512,
        temperature: float = 0.7,
        stop: Optional[List[str]] = None,
        system: Optional[str] = None,
        **kwargs
    ) -> Generator[str, None, GenerateResult]:
        """Stream tokens from Ollama."""
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": True,
            "options": {
                "num_predict": max_tokens,
                "temperature": temperature,
            }
        }
        
        if system:
            payload["system"] = system
        if stop:
            payload["options"]["stop"] = stop
        
        full_text = ""
        tokens_used = 0
        start_time = __import__("time").perf_counter()
        
        try:
            with requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                stream=True,
                timeout=self.config.timeout_seconds
            ) as response:
                response.raise_for_status()
                
                for line in response.iter_lines():
                    if line:
                        data = json.loads(line)
                        token = data.get("response", "")
                        full_text += token
                        tokens_used = data.get("eval_count", tokens_used)
                        yield token
                        
                        if data.get("done"):
                            break
            
            latency_ms = (__import__("time").perf_counter() - start_time) * 1000
            
            return GenerateResult(
                text=full_text,
                model=self.model,
                tokens_used=tokens_used,
                latency_ms=latency_ms,
                finish_reason="stop",
            )
            
        except requests.RequestException as e:
            return GenerateResult(
                text=full_text,
                model=self.model,
                tokens_used=tokens_used,
                latency_ms=0,
                finish_reason="error",
                metadata={"error": str(e)}
            )
    
    def embed(self, text: Union[str, List[str]]) -> List[List[float]]:
        """Generate embeddings via Ollama."""
        texts = [text] if isinstance(text, str) else text
        embeddings = []
        
        for t in texts:
            response = requests.post(
                f"{self.base_url}/api/embeddings",
                json={"model": self.model, "prompt": t},
                timeout=self.config.timeout_seconds
            )
            response.raise_for_status()
            embeddings.append(response.json()["embedding"])
        
        return embeddings
    
    def health_check(self) -> bool:
        """Check if Ollama is running."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except requests.RequestException:
            return False
    
    def list_models(self) -> List[str]:
        """List available models in Ollama."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            response.raise_for_status()
            models = response.json().get("models", [])
            return [m["name"] for m in models]
        except requests.RequestException:
            return []
    
    def pull_model(self, model_name: str) -> bool:
        """Pull a model from Ollama registry."""
        try:
            response = requests.post(
                f"{self.base_url}/api/pull",
                json={"name": model_name},
                timeout=600  # Models can take a while
            )
            return response.status_code == 200
        except requests.RequestException:
            return False
