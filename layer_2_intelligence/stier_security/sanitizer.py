# ═══════════════════════════════════════════════════════════════════════════════
# S_TIER_LLM_CORE - Input Sanitizer
# ═══════════════════════════════════════════════════════════════════════════════
# Sanitizes and validates user input before processing.
# ═══════════════════════════════════════════════════════════════════════════════

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Any, ClassVar, Dict, List, Optional, Set

from ..core import (
    BaseModule,
    ExecutionContext,
    Result,
    Ok,
    Err,
    CoreValidationError,
)


# ═══════════════════════════════════════════════════════════════════════════════
# TYPES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class SanitizationConfig:
    """Configuration for input sanitization."""
    max_length: int = 100000
    min_length: int = 1
    strip_whitespace: bool = True
    normalize_unicode: bool = True
    remove_control_chars: bool = True
    remove_null_bytes: bool = True
    limit_newlines: Optional[int] = 100
    limit_consecutive_spaces: bool = True
    block_invisible_chars: bool = True
    allowed_chars: Optional[str] = None  # If set, only these chars allowed
    blocked_patterns: List[str] = field(default_factory=list)


@dataclass
class SanitizationResult:
    """Result from sanitization."""
    is_valid: bool
    sanitized_text: str
    original_text: str
    modifications: List[str]
    errors: List[str]


# ═══════════════════════════════════════════════════════════════════════════════
# INPUT SANITIZER
# ═══════════════════════════════════════════════════════════════════════════════

class InputSanitizer(BaseModule[str, SanitizationResult]):
    """
    Sanitizes and validates user input.
    
    Features:
    - Length limits
    - Unicode normalization
    - Control character removal
    - Pattern blocking
    
    Example:
        sanitizer = InputSanitizer()
        
        async with sanitizer.lifecycle() as s:
            result = await s.sanitize("Hello\x00World!")
            print(result.sanitized_text)  # "HelloWorld!"
    """
    
    MODULE_NAME: ClassVar[str] = "InputSanitizer"
    MODULE_VERSION: ClassVar[str] = "1.0.0"
    PROVIDED_CAPABILITIES: ClassVar[Set[str]] = {"security", "sanitization"}
    
    def __init__(
        self,
        config: Optional[SanitizationConfig] = None,
        **kwargs,
    ):
        """
        Initialize the sanitizer.
        
        Args:
            config: Sanitization configuration
            **kwargs: Additional BaseModule arguments
        """
        super().__init__(**kwargs)
        
        self._config = config or SanitizationConfig()
        self._compiled_blocked: List[re.Pattern] = []
    
    async def _on_initialize(self) -> None:
        """Compile blocked patterns."""
        self._compiled_blocked = [
            re.compile(pattern, re.IGNORECASE | re.MULTILINE)
            for pattern in self._config.blocked_patterns
        ]
    
    async def sanitize(
        self,
        text: str,
        config: Optional[SanitizationConfig] = None,
    ) -> SanitizationResult:
        """
        Sanitize input text.
        
        Args:
            text: Text to sanitize
            config: Optional override config
            
        Returns:
            Sanitization result
        """
        cfg = config or self._config
        modifications = []
        errors = []
        sanitized = text
        
        # Length check
        if len(sanitized) > cfg.max_length:
            sanitized = sanitized[:cfg.max_length]
            modifications.append(f"Truncated to {cfg.max_length} chars")
        
        if len(sanitized) < cfg.min_length:
            errors.append(f"Text too short (min: {cfg.min_length})")
        
        # Remove null bytes
        if cfg.remove_null_bytes:
            if '\x00' in sanitized:
                sanitized = sanitized.replace('\x00', '')
                modifications.append("Removed null bytes")
        
        # Remove control characters
        if cfg.remove_control_chars:
            original_len = len(sanitized)
            sanitized = self._remove_control_chars(sanitized)
            if len(sanitized) != original_len:
                modifications.append("Removed control characters")
        
        # Block invisible characters
        if cfg.block_invisible_chars:
            original_len = len(sanitized)
            sanitized = self._remove_invisible_chars(sanitized)
            if len(sanitized) != original_len:
                modifications.append("Removed invisible characters")
        
        # Unicode normalization
        if cfg.normalize_unicode:
            normalized = unicodedata.normalize('NFKC', sanitized)
            if normalized != sanitized:
                sanitized = normalized
                modifications.append("Normalized Unicode")
        
        # Strip whitespace
        if cfg.strip_whitespace:
            stripped = sanitized.strip()
            if stripped != sanitized:
                sanitized = stripped
                modifications.append("Stripped whitespace")
        
        # Limit consecutive spaces
        if cfg.limit_consecutive_spaces:
            collapsed = re.sub(r' {2,}', ' ', sanitized)
            if collapsed != sanitized:
                sanitized = collapsed
                modifications.append("Collapsed multiple spaces")
        
        # Limit newlines
        if cfg.limit_newlines:
            lines = sanitized.split('\n')
            if len(lines) > cfg.limit_newlines:
                sanitized = '\n'.join(lines[:cfg.limit_newlines])
                modifications.append(f"Limited to {cfg.limit_newlines} lines")
        
        # Check allowed characters
        if cfg.allowed_chars is not None:
            filtered = ''.join(c for c in sanitized if c in cfg.allowed_chars)
            if filtered != sanitized:
                sanitized = filtered
                modifications.append("Filtered to allowed characters")
        
        # Check blocked patterns
        for i, compiled in enumerate(self._compiled_blocked):
            if compiled.search(sanitized):
                errors.append(f"Blocked pattern {i + 1} detected")
        
        is_valid = len(errors) == 0 and len(sanitized) >= cfg.min_length
        
        result = SanitizationResult(
            is_valid=is_valid,
            sanitized_text=sanitized,
            original_text=text,
            modifications=modifications,
            errors=errors,
        )
        
        if modifications:
            await self._emit_event("input_sanitized", {
                "modification_count": len(modifications),
                "original_length": len(text),
                "sanitized_length": len(sanitized),
            })
        
        return result
    
    def _remove_control_chars(self, text: str) -> str:
        """Remove control characters except common whitespace."""
        # Keep: newline (\n), carriage return (\r), tab (\t), space
        return ''.join(
            c for c in text
            if c in '\n\r\t ' or (ord(c) >= 32 and ord(c) != 127)
        )
    
    def _remove_invisible_chars(self, text: str) -> str:
        """Remove invisible/zero-width characters."""
        # Zero-width and invisible Unicode characters
        invisible = set([
            '\u200b',  # Zero-width space
            '\u200c',  # Zero-width non-joiner
            '\u200d',  # Zero-width joiner
            '\ufeff',  # BOM / Zero-width no-break space
            '\u2060',  # Word joiner
            '\u2061',  # Function application
            '\u2062',  # Invisible times
            '\u2063',  # Invisible separator
            '\u2064',  # Invisible plus
            '\u180e',  # Mongolian vowel separator
        ])
        
        return ''.join(c for c in text if c not in invisible)
    
    async def validate(
        self,
        text: str,
    ) -> Result[str, Exception]:
        """
        Validate and sanitize input, returning error if invalid.
        
        Args:
            text: Text to validate
            
        Returns:
            Result with sanitized text or validation error
        """
        result = await self.sanitize(text)
        
        if result.is_valid:
            return Ok(result.sanitized_text)
        else:
            return Err(CoreValidationError(
                f"Input validation failed: {', '.join(result.errors)}"
            ))
    
    async def _execute(
        self,
        input: str,
        context: ExecutionContext,
    ) -> Result[SanitizationResult, Exception]:
        """Execute via BaseModule interface."""
        result = await self.sanitize(input)
        return Ok(result)
