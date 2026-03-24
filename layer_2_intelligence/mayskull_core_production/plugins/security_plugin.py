"""
Security Plugin Base Class

Base class for security plugins (e.g., input validation, output sanitization, PII detection).
"""

from typing import Any, Dict, List, Optional
from abc import abstractmethod
import logging

from .base import Plugin
from .types import PluginType, SecurityPluginProtocol

logger = logging.getLogger(__name__)


class SecurityPlugin(Plugin, SecurityPluginProtocol):
    """Base class for security plugins.
    
    Security plugins provide:
    - Input validation and sanitization
    - Output content filtering
    - PII (Personally Identifiable Information) detection
    - Prompt injection prevention
    - Content moderation
    
    Subclasses must implement:
    - check_input(): Validate and check input safety
    - check_output(): Validate and check output safety
    - sanitize(): Sanitize/redact sensitive content
    """
    
    def __init__(self, manifest: Optional[Any] = None, config: Optional[Dict[str, Any]] = None):
        """Initialize security plugin.
        
        Args:
            manifest: Plugin manifest (can be None for testing)
            config: Plugin configuration dict
        """
        if manifest is None:
            from .base import PluginManifest, PluginType as PT
            manifest = PluginManifest(
                name="test-security",
                version="1.0.0",
                author="test",
                description="Test security plugin",
                type=PT.SECURITY,
                entry_point="test:TestSecurity"
            )
        config = config or {}
        super().__init__(manifest, config)
        self._plugin_type = PluginType.SECURITY
        
        # Security-specific config
        self.enforce_input: bool = True
        self.enforce_output: bool = True
        self.block_on_violation: bool = False
        self.redact_pii: bool = True
        self.allowed_domains: List[str] = []
        self.blocked_patterns: List[str] = []
        
    def validate_config(self) -> None:
        """Validate security configuration.
        
        Raises:
            PluginConfigError: If configuration is invalid
        """
        super().validate_config()
        
        # Extract security config
        security_config = self.config.get('security', {})
        
        # Enforcement flags
        self.enforce_input = security_config.get('enforce_input', True)
        self.enforce_output = security_config.get('enforce_output', True)
        self.block_on_violation = security_config.get('block_on_violation', False)
        self.redact_pii = security_config.get('redact_pii', True)
        
        # Allowed domains
        allowed = security_config.get('allowed_domains', [])
        if not isinstance(allowed, list):
            raise ValueError(f"allowed_domains must be list, got: {type(allowed)}")
        self.allowed_domains = allowed
        
        # Blocked patterns
        blocked = security_config.get('blocked_patterns', [])
        if not isinstance(blocked, list):
            raise ValueError(f"blocked_patterns must be list, got: {type(blocked)}")
        self.blocked_patterns = blocked
        
        logger.debug(
            f"Security config validated: enforce_in={self.enforce_input}, "
            f"enforce_out={self.enforce_output}, block={self.block_on_violation}, "
            f"redact_pii={self.redact_pii}"
        )
    
    @abstractmethod
    def check_input(self, content: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Check input content for security issues.
        
        Args:
            content: Input content to check
            context: Optional context dict
            
        Returns:
            Dict with:
            - safe: bool - whether input is safe
            - violations: List[str] - list of violations found
            - score: float - safety score (0-1, higher is safer)
            - metadata: Dict - additional metadata
            
        Raises:
            PluginError: If check fails
        """
        pass
    
    @abstractmethod
    def check_output(self, content: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Check output content for security issues.
        
        Args:
            content: Output content to check
            context: Optional context dict
            
        Returns:
            Dict with:
            - safe: bool - whether output is safe
            - violations: List[str] - list of violations found
            - score: float - safety score (0-1, higher is safer)
            - metadata: Dict - additional metadata
            
        Raises:
            PluginError: If check fails
        """
        pass
    
    @abstractmethod
    def sanitize(self, content: str, mode: str = "redact") -> str:
        """Sanitize content by removing/redacting sensitive information.
        
        Args:
            content: Content to sanitize
            mode: Sanitization mode (redact, remove, mask)
            
        Returns:
            Sanitized content
            
        Raises:
            PluginError: If sanitization fails
        """
        pass
    
    def detect_pii(self, content: str) -> List[Dict[str, Any]]:
        """Detect personally identifiable information.
        
        Optional method for PII detection.
        
        Args:
            content: Content to analyze
            
        Returns:
            List of detected PII entities with:
            - type: PII type (email, phone, ssn, etc.)
            - value: Detected value
            - start: Start position
            - end: End position
        """
        return []
    
    def detect_prompt_injection(self, content: str) -> bool:
        """Detect potential prompt injection attempts.
        
        Optional method for prompt injection detection.
        
        Args:
            content: Content to analyze
            
        Returns:
            True if prompt injection detected
        """
        return False
    
    def validate_url(self, url: str) -> bool:
        """Validate URL against allowed domains.
        
        Optional method for URL validation.
        
        Args:
            url: URL to validate
            
        Returns:
            True if URL is safe
        """
        if not self.allowed_domains:
            return True
        
        from urllib.parse import urlparse
        
        try:
            parsed = urlparse(url)
            domain = parsed.netloc
            
            # Check against allowed domains
            for allowed in self.allowed_domains:
                if domain == allowed or domain.endswith(f".{allowed}"):
                    return True
            
            return False
        except Exception as e:
            logger.warning(f"URL validation failed: {e}")
            return False
    
    def check_content_moderation(self, content: str) -> Dict[str, Any]:
        """Check content against moderation rules.
        
        Optional method for content moderation.
        
        Args:
            content: Content to moderate
            
        Returns:
            Dict with moderation results:
            - flagged: bool
            - categories: List[str] of flagged categories
            - scores: Dict[str, float] of category scores
        """
        return {
            "flagged": False,
            "categories": [],
            "scores": {},
        }
    
    def get_security_report(self) -> Dict[str, Any]:
        """Get security statistics and report.
        
        Optional method for monitoring.
        
        Returns:
            Dict with security metrics
        """
        return {
            "enforce_input": self.enforce_input,
            "enforce_output": self.enforce_output,
            "block_on_violation": self.block_on_violation,
            "redact_pii": self.redact_pii,
        }
    
    def _create_violation(
        self,
        violation_type: str,
        description: str,
        severity: str = "medium"
    ) -> Dict[str, Any]:
        """Create a violation dict.
        
        Args:
            violation_type: Type of violation
            description: Description
            severity: Severity (low, medium, high, critical)
            
        Returns:
            Violation dict
        """
        return {
            "type": violation_type,
            "description": description,
            "severity": severity,
        }
