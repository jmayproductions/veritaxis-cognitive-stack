# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_INTELLIGENCE_TESTBED - Provider Bridge
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class ProviderInfo:
    """Information about a provider."""
    name: str
    provider_type: str
    model: Optional[str] = None
    available: bool = False
    latency_ms: Optional[float] = None
    error: Optional[str] = None


class ProviderBridge:
    """
    Bridge for LLM provider testing.
    
    Provides unified access to various LLM providers
    for comparative testing.
    """
    
    def __init__(self):
        self._providers: Dict[str, Any] = {}
        self._default_provider: Optional[str] = None
        self._test_results: Dict[str, List[Dict]] = {}
    
    def register_provider(
        self,
        name: str,
        provider: Any,
        set_default: bool = False,
    ) -> None:
        """Register an LLM provider for testing."""
        self._providers[name] = provider
        
        if set_default or not self._default_provider:
            self._default_provider = name
    
    def get_provider(self, name: Optional[str] = None) -> Optional[Any]:
        """Get a provider by name or default."""
        if name:
            return self._providers.get(name)
        elif self._default_provider:
            return self._providers.get(self._default_provider)
        return None
    
    async def check_availability(self) -> Dict[str, ProviderInfo]:
        """Check availability of all providers."""
        import time
        
        results = {}
        
        for name, provider in self._providers.items():
            info = ProviderInfo(name=name, provider_type=type(provider).__name__)
            
            try:
                start = time.time()
                
                # Try to get model info
                if hasattr(provider, 'model'):
                    info.model = provider.model
                elif hasattr(provider, 'model_name'):
                    info.model = provider.model_name
                
                # Check availability
                if hasattr(provider, 'is_available'):
                    info.available = await provider.is_available()
                elif hasattr(provider, 'health_check'):
                    info.available = await provider.health_check()
                elif hasattr(provider, 'ping'):
                    info.available = await provider.ping()
                else:
                    # Try a simple completion
                    if hasattr(provider, 'complete'):
                        await provider.complete("test")
                        info.available = True
                    elif hasattr(provider, 'generate'):
                        await provider.generate("test")
                        info.available = True
                    else:
                        info.available = True  # Assume available
                
                info.latency_ms = (time.time() - start) * 1000
                
            except Exception as e:
                info.available = False
                info.error = str(e)
            
            results[name] = info
        
        return results
    
    async def run_prompt(
        self,
        prompt: str,
        provider_name: Optional[str] = None,
        **kwargs,
    ) -> Optional[str]:
        """Run a prompt through a provider."""
        provider = self.get_provider(provider_name)
        
        if not provider:
            return None
        
        try:
            if hasattr(provider, 'complete'):
                return await provider.complete(prompt, **kwargs)
            elif hasattr(provider, 'generate'):
                return await provider.generate(prompt, **kwargs)
            elif hasattr(provider, 'chat'):
                messages = [{"role": "user", "content": prompt}]
                return await provider.chat(messages, **kwargs)
            elif hasattr(provider, '__call__'):
                return await provider(prompt, **kwargs)
            else:
                return None
        except Exception:
            return None
    
    async def compare_providers(
        self,
        prompt: str,
        provider_names: Optional[List[str]] = None,
    ) -> Dict[str, Dict[str, Any]]:
        """Compare responses from multiple providers."""
        import time
        
        if provider_names is None:
            provider_names = list(self._providers.keys())
        
        results = {}
        
        for name in provider_names:
            start = time.time()
            response = await self.run_prompt(prompt, name)
            elapsed = time.time() - start
            
            results[name] = {
                "response": response,
                "latency_ms": elapsed * 1000,
                "success": response is not None,
            }
        
        return results
    
    def record_test_result(
        self,
        provider_name: str,
        test_name: str,
        passed: bool,
        **details,
    ) -> None:
        """Record a test result for a provider."""
        if provider_name not in self._test_results:
            self._test_results[provider_name] = []
        
        self._test_results[provider_name].append({
            "test": test_name,
            "passed": passed,
            **details,
        })
    
    def get_provider_report(self, provider_name: str) -> Dict[str, Any]:
        """Get test report for a provider."""
        results = self._test_results.get(provider_name, [])
        
        total = len(results)
        passed = sum(1 for r in results if r["passed"])
        
        return {
            "provider": provider_name,
            "total_tests": total,
            "passed": passed,
            "failed": total - passed,
            "pass_rate": passed / total if total > 0 else 0,
            "results": results,
        }
    
    def get_all_reports(self) -> Dict[str, Dict[str, Any]]:
        """Get test reports for all providers."""
        return {
            name: self.get_provider_report(name)
            for name in self._providers
        }
    
    @property
    def providers(self) -> List[str]:
        """List of registered provider names."""
        return list(self._providers.keys())
