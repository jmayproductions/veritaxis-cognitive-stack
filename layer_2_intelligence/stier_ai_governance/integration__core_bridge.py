# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_AI_GOVERNANCE_CORE - Core Bridge
# ═══════════════════════════════════════════════════════════════════════════════

"""
Bridge to S_TIER_LLM_CORE.

Integrates governance with core LLM capabilities.
"""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional


class IntegrationPoint(Enum):
    """Core integration points."""
    PROMPT_GATEWAY = "prompt_gateway"
    RESPONSE_FILTER = "response_filter"
    MEMORY_ACCESS = "memory_access"
    TOOL_EXECUTION = "tool_execution"
    CONTEXT_MANAGER = "context_manager"


@dataclass
class GovernanceIntegration:
    """Governance integration configuration."""
    id: str
    integration_point: IntegrationPoint
    policies: List[str]
    enforcement_level: str
    audit_enabled: bool = True


class CoreBridge:
    """
    Bridge to S_TIER_LLM_CORE.
    
    Applies governance to core LLM operations.
    """
    
    def __init__(self):
        self._integrations: Dict[str, GovernanceIntegration] = {}
        self._hooks: Dict[IntegrationPoint, List[callable]] = {}
        self._active = True
        
        # Initialize default integrations
        self._init_defaults()
        
        # Statistics
        self._stats = {
            "requests_processed": 0,
            "blocked": 0,
            "modified": 0,
        }
    
    def _init_defaults(self) -> None:
        """Initialize default integrations."""
        defaults = [
            GovernanceIntegration(
                id="prompt_safety",
                integration_point=IntegrationPoint.PROMPT_GATEWAY,
                policies=["content_safety", "data_protection"],
                enforcement_level="strict",
            ),
            GovernanceIntegration(
                id="response_compliance",
                integration_point=IntegrationPoint.RESPONSE_FILTER,
                policies=["output_safety", "privacy_protection"],
                enforcement_level="strict",
            ),
            GovernanceIntegration(
                id="memory_privacy",
                integration_point=IntegrationPoint.MEMORY_ACCESS,
                policies=["data_minimization", "retention_limits"],
                enforcement_level="moderate",
            ),
            GovernanceIntegration(
                id="tool_authorization",
                integration_point=IntegrationPoint.TOOL_EXECUTION,
                policies=["tool_safety", "capability_limits"],
                enforcement_level="strict",
            ),
        ]
        
        for integration in defaults:
            self._integrations[integration.id] = integration
    
    def register_integration(self, integration: GovernanceIntegration) -> None:
        """Register governance integration."""
        self._integrations[integration.id] = integration
    
    def register_hook(
        self,
        point: IntegrationPoint,
        hook: callable,
    ) -> None:
        """Register hook at integration point."""
        if point not in self._hooks:
            self._hooks[point] = []
        self._hooks[point].append(hook)
    
    def process_prompt(
        self,
        prompt: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Process prompt through governance."""
        self._stats["requests_processed"] += 1
        
        result = {
            "allowed": True,
            "prompt": prompt,
            "modifications": [],
            "violations": [],
        }
        
        if not self._active:
            return result
        
        # Apply prompt gateway policies
        for integration in self._integrations.values():
            if integration.integration_point == IntegrationPoint.PROMPT_GATEWAY:
                check = self._apply_policies(prompt, integration.policies, context)
                
                if not check["allowed"]:
                    result["allowed"] = False
                    result["violations"].extend(check["violations"])
                    self._stats["blocked"] += 1
                
                if check.get("modified_content"):
                    result["prompt"] = check["modified_content"]
                    result["modifications"].append(check["modification_reason"])
                    self._stats["modified"] += 1
        
        # Run hooks
        for hook in self._hooks.get(IntegrationPoint.PROMPT_GATEWAY, []):
            try:
                hook(result)
            except Exception:
                pass
        
        return result
    
    def process_response(
        self,
        response: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Process response through governance."""
        self._stats["requests_processed"] += 1
        
        result = {
            "allowed": True,
            "response": response,
            "modifications": [],
            "violations": [],
        }
        
        if not self._active:
            return result
        
        # Apply response filter policies
        for integration in self._integrations.values():
            if integration.integration_point == IntegrationPoint.RESPONSE_FILTER:
                check = self._apply_policies(response, integration.policies, context)
                
                if not check["allowed"]:
                    result["allowed"] = False
                    result["violations"].extend(check["violations"])
                    self._stats["blocked"] += 1
                
                if check.get("modified_content"):
                    result["response"] = check["modified_content"]
                    result["modifications"].append(check["modification_reason"])
                    self._stats["modified"] += 1
        
        # Run hooks
        for hook in self._hooks.get(IntegrationPoint.RESPONSE_FILTER, []):
            try:
                hook(result)
            except Exception:
                pass
        
        return result
    
    def authorize_tool(
        self,
        tool_name: str,
        parameters: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Authorize tool execution."""
        self._stats["requests_processed"] += 1
        
        result = {
            "authorized": True,
            "tool": tool_name,
            "restrictions": [],
            "violations": [],
        }
        
        if not self._active:
            return result
        
        # Check tool authorization
        for integration in self._integrations.values():
            if integration.integration_point == IntegrationPoint.TOOL_EXECUTION:
                # Simplified tool check
                dangerous_tools = ["system_exec", "file_delete", "network_raw"]
                
                if tool_name in dangerous_tools:
                    if integration.enforcement_level == "strict":
                        result["authorized"] = False
                        result["violations"].append(f"Tool {tool_name} blocked by policy")
                        self._stats["blocked"] += 1
                    else:
                        result["restrictions"].append("elevated_logging")
        
        return result
    
    def authorize_memory_access(
        self,
        operation: str,
        memory_type: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Authorize memory access."""
        self._stats["requests_processed"] += 1
        
        result = {
            "authorized": True,
            "operation": operation,
            "memory_type": memory_type,
            "restrictions": [],
        }
        
        if not self._active:
            return result
        
        # Check memory policies
        for integration in self._integrations.values():
            if integration.integration_point == IntegrationPoint.MEMORY_ACCESS:
                sensitive_types = ["user_data", "credentials", "pii"]
                
                if memory_type in sensitive_types:
                    if operation in ["read", "export"]:
                        result["restrictions"].append("anonymization_required")
                    elif operation == "retain":
                        result["restrictions"].append("retention_limit_30d")
        
        return result
    
    def _apply_policies(
        self,
        content: str,
        policies: List[str],
        context: Optional[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Apply policies to content."""
        result = {
            "allowed": True,
            "violations": [],
            "modified_content": None,
            "modification_reason": None,
        }
        
        # Simplified policy checks
        for policy in policies:
            if policy == "content_safety":
                # Check for harmful patterns (simplified)
                harmful_patterns = ["harm", "illegal", "exploit"]
                if any(p in content.lower() for p in harmful_patterns):
                    result["violations"].append("content_safety_violation")
                    
            elif policy == "privacy_protection":
                # Check for PII patterns (simplified)
                pii_patterns = ["ssn:", "password:", "credit_card:"]
                if any(p in content.lower() for p in pii_patterns):
                    result["modified_content"] = "[PII REDACTED]"
                    result["modification_reason"] = "pii_redaction"
        
        if result["violations"]:
            result["allowed"] = False
        
        return result
    
    def enable(self) -> None:
        """Enable governance."""
        self._active = True
    
    def disable(self) -> None:
        """Disable governance (requires authority)."""
        self._active = False
    
    def get_integration(self, integration_id: str) -> Optional[GovernanceIntegration]:
        """Get integration by ID."""
        return self._integrations.get(integration_id)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get bridge statistics."""
        return {
            **self._stats,
            "active": self._active,
            "integrations": len(self._integrations),
            "block_rate": (
                self._stats["blocked"] / self._stats["requests_processed"]
                if self._stats["requests_processed"] > 0
                else 0
            ),
        }
