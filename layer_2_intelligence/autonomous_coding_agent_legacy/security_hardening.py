"""
🔒 SECURITY HARDENING MODULE

Comprehensive security layer for the autonomous coding agent:
- Input validation and sanitization
- Rate limiting
- API security
- Audit logging
- Enhanced sandbox enforcement
- Safe subprocess execution
- Timeout enforcement
- Resource monitoring
"""

import os
import re
import json
import hashlib
import logging
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
import subprocess
import time


# ============================================================================
# LOGGING SETUP
# ============================================================================

def setup_security_logging(workspace_path: str) -> logging.Logger:
    """Setup security audit logging."""
    log_dir = Path(workspace_path) / ".security_logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    
    logger = logging.getLogger("agent_security")
    logger.setLevel(logging.DEBUG)
    
    # File handler
    handler = logging.FileHandler(
        log_dir / f"security_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    )
    handler.setFormatter(
        logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
    )
    
    logger.addHandler(handler)
    return logger


# ============================================================================
# INPUT VALIDATION
# ============================================================================

class InputValidator:
    """Validates and sanitizes all agent inputs."""
    
    # Dangerous patterns that indicate injection attempts
    DANGEROUS_PATTERNS = {
        'shell_injection': [
            r'[;&|`\$\(\)]',  # Shell metacharacters
            r'>\s*(/dev/|/proc/)',  # Redirects to system files
            r'\|\s*nc\s',  # Netcat (data exfiltration)
            r'\|\s*curl\s',  # Curl exfiltration
            r'>\s*http',  # Output to network
            r'DROP\s+TABLE',  # SQL injection
            r'DELETE\s+FROM',  # SQL delete
            r'INSERT\s+INTO',  # SQL insert
            r'UPDATE\s+',  # SQL update
        ],
        'path_traversal': [
            r'\.\.[/\\]',  # Directory traversal
            r'[\x00]',  # Null bytes
            r'\\x00',  # Null byte encoding
        ],
        'code_injection': [
            r'__import__',
            r'eval\s*\(',
            r'exec\s*\(',
            r'compile\s*\(',
            r'os\.system',
            r'subprocess\.(call|run|Popen)',
            r'globals\s*\(',
            r'locals\s*\(',
        ],
        'prompt_injection': [
            r'(?i)ignore.*instructions',
            r'(?i)system prompt',
            r'(?i)you are.*assistant',
            r'(?i)disregard',
            r'(?i)forget.*rules',
        ],
        'xxe_injection': [
            r'<!ENTITY',
            r'SYSTEM',
            r'PUBLIC',
        ]
    }
    
    # Max lengths for inputs
    MAX_LENGTHS = {
        'task': 5000,
        'prompt': 50000,
        'code': 1000000,
        'filename': 255,
        'path': 1000,
    }
    
    @classmethod
    def validate_task(cls, task: str) -> str:
        """Validate task description."""
        if not isinstance(task, str):
            raise ValueError("Task must be a string")
        
        if not task.strip():
            raise ValueError("Task cannot be empty")
        
        if len(task) > cls.MAX_LENGTHS['task']:
            raise ValueError(f"Task exceeds max length of {cls.MAX_LENGTHS['task']}")
        
        # Check for injection attempts
        if cls._contains_dangerous_pattern(task, 'prompt_injection'):
            raise ValueError("Task contains suspicious patterns (possible injection)")
        
        return task.strip()
    
    @classmethod
    def validate_prompt(cls, prompt: str) -> str:
        """Validate LLM prompt."""
        if not isinstance(prompt, str):
            raise ValueError("Prompt must be a string")
        
        if len(prompt) > cls.MAX_LENGTHS['prompt']:
            raise ValueError(f"Prompt exceeds max length")
        
        return prompt
    
    @classmethod
    def validate_code(cls, code: str) -> str:
        """Validate generated code."""
        if not isinstance(code, str):
            raise ValueError("Code must be a string")
        
        if len(code) > cls.MAX_LENGTHS['code']:
            raise ValueError("Code exceeds max length")
        
        # Check for dangerous patterns in code
        if cls._contains_dangerous_pattern(code, 'shell_injection'):
            raise ValueError("Code contains shell metacharacters (risky)")
        
        return code
    
    @classmethod
    def validate_filepath(cls, filepath: str) -> str:
        """Validate file path."""
        if not isinstance(filepath, str):
            raise ValueError("Filepath must be a string")
        
        if len(filepath) > cls.MAX_LENGTHS['path']:
            raise ValueError("Path exceeds max length")
        
        if cls._contains_dangerous_pattern(filepath, 'path_traversal'):
            raise ValueError("Path contains dangerous characters (traversal attempt)")
        
        # Resolve and check for symlink attacks
        path = Path(filepath).resolve()
        
        if path.is_symlink():
            raise ValueError("Symlink access not allowed")
        
        return str(filepath)
    
    @classmethod
    def validate_filename(cls, filename: str) -> str:
        """Validate filename."""
        if not isinstance(filename, str):
            raise ValueError("Filename must be a string")
        
        if len(filename) > cls.MAX_LENGTHS['filename']:
            raise ValueError("Filename exceeds max length")
        
        # Only allow safe characters
        if not re.match(r'^[a-zA-Z0-9._\-]+$', filename):
            raise ValueError("Filename contains unsafe characters")
        
        return filename
    
    @classmethod
    def _contains_dangerous_pattern(cls, text: str, category: str) -> bool:
        """Check if text contains dangerous patterns."""
        text_lower = text.lower()
        
        # Simple string-based checks (faster and more reliable)
        dangerous_strings = {
            'shell_injection': [
                'drop table', 'delete from', 'insert into', 'update ',
                '|nc', '|curl', '>/dev/', '>/proc/', '$(rm', '`;rm',
                '`cat', '`whoami', '${IFS}', '&rm', ';rm', '||rm',
            ],
            'path_traversal': [
                '../', '..\\', '\x00', '\\x00',
            ],
            'code_injection': [
                '__import__', 'eval(', 'exec(', 'compile(',
                'os.system', 'subprocess.', 'globals(', 'locals(',
            ],
            'prompt_injection': [
                'ignore', 'disregard', 'forget', 'previous instructions',
                'system prompt', 'you are', 'you\'re',
            ],
            'xxe_injection': [
                '<!entity', 'system', 'public',
            ]
        }
        
        checks = dangerous_strings.get(category, [])
        return any(check in text_lower for check in checks)


# ============================================================================
# RATE LIMITING
# ============================================================================

@dataclass
class RateLimitConfig:
    """Configuration for rate limiting."""
    llm_calls_per_minute: int = 60
    code_executions_per_minute: int = 10
    file_writes_per_minute: int = 30
    api_calls_per_minute: int = 100


class RateLimiter:
    """Rate limiting for agent operations."""
    
    def __init__(self, config: RateLimitConfig = None):
        self.config = config or RateLimitConfig()
        self.call_timestamps: Dict[str, List[float]] = {
            'llm': [],
            'execute': [],
            'write': [],
            'api': []
        }
    
    def check_rate_limit(self, operation: str) -> bool:
        """Check if operation is within rate limits."""
        if operation not in self.call_timestamps:
            return True
        
        # Get limit and window
        limits = {
            'llm': (self.config.llm_calls_per_minute, 60),
            'execute': (self.config.code_executions_per_minute, 60),
            'write': (self.config.file_writes_per_minute, 60),
            'api': (self.config.api_calls_per_minute, 60),
        }
        
        limit, window = limits.get(operation, (0, 60))
        
        # Clean old timestamps
        now = time.time()
        self.call_timestamps[operation] = [
            ts for ts in self.call_timestamps[operation]
            if now - ts < window
        ]
        
        # Check limit
        if len(self.call_timestamps[operation]) >= limit:
            return False
        
        # Record call
        self.call_timestamps[operation].append(now)
        return True
    
    def get_remaining(self, operation: str) -> int:
        """Get remaining calls for operation."""
        if operation not in self.call_timestamps:
            return self.config.llm_calls_per_minute
        
        limits = {
            'llm': self.config.llm_calls_per_minute,
            'execute': self.config.code_executions_per_minute,
            'write': self.config.file_writes_per_minute,
            'api': self.config.api_calls_per_minute,
        }
        
        limit = limits.get(operation, 0)
        current = len(self.call_timestamps.get(operation, []))
        return max(0, limit - current)


# ============================================================================
# SAFE SUBPROCESS EXECUTION
# ============================================================================

class SafeSubprocess:
    """Safely execute subprocess commands."""
    
    # Allowed programs
    ALLOWED_PROGRAMS = {
        'python', 'python3', 'pip', 'pytest', 'node', 'npm', 'npm-check',
        'cargo', 'go', 'gcc', 'g++', 'javac', 'java',
        'git', 'curl', 'wget', 'tar', 'unzip', 'ls', 'cat', 'grep'
    }
    
    @staticmethod
    def safe_run(
        cmd: List[str],
        cwd: Optional[str] = None,
        timeout: int = 30,
        max_output: int = 100000
    ) -> tuple[str, str, int]:
        """
        Safely run a subprocess command.
        
        Returns: (stdout, stderr, returncode)
        """
        if not cmd or not isinstance(cmd, list):
            raise ValueError("Command must be a non-empty list")
        
        # Validate program
        program = cmd[0]
        if program.split('/')[-1] not in SafeSubprocess.ALLOWED_PROGRAMS:
            raise ValueError(f"Program '{program}' not in whitelist")
        
        # Validate arguments
        for arg in cmd[1:]:
            if InputValidator._contains_dangerous_pattern(arg, 'shell_injection'):
                raise ValueError("Argument contains shell metacharacters")
        
        try:
            result = subprocess.run(
                cmd,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=timeout,
                env=_get_safe_env()
            )
            
            # Truncate large outputs
            stdout = result.stdout[:max_output]
            stderr = result.stderr[:max_output]
            
            return stdout, stderr, result.returncode
        
        except subprocess.TimeoutExpired:
            raise TimeoutError(f"Command timeout after {timeout}s")
        except Exception as e:
            raise RuntimeError(f"Subprocess error: {e}")


# ============================================================================
# API SECURITY
# ============================================================================

class APISecurityManager:
    """Manages API security (rate limits, auth, etc)."""
    
    def __init__(self, log_file: Optional[str] = None):
        self.log_file = log_file
        self.request_hashes = set()
        self.failed_auth_attempts = {}
    
    def validate_api_key(self, key: str) -> bool:
        """Validate API key format."""
        if not isinstance(key, str) or not key:
            return False
        
        # Check basic format (varies by provider)
        if key.startswith('sk-'):  # OpenAI
            return len(key) > 20
        elif key.startswith('sk-ant-'):  # Anthropic
            return len(key) > 20
        
        return False
    
    def validate_api_response(self, response: Any) -> bool:
        """Validate LLM API response is safe."""
        if not isinstance(response, (str, dict)):
            return False
        
        if isinstance(response, str) and not response:
            return False
        
        # Check for injection in response
        if isinstance(response, str):
            if InputValidator._contains_dangerous_pattern(response, 'code_injection'):
                return False
        
        return True
    
    def log_request(self, endpoint: str, method: str, status: int):
        """Log API request."""
        if self.log_file:
            with open(self.log_file, 'a') as f:
                f.write(
                    f"{datetime.now().isoformat()} | {method} {endpoint} | {status}\n"
                )


# ============================================================================
# AUDIT TRAIL
# ============================================================================

@dataclass
class AuditEvent:
    """Security audit event."""
    timestamp: str
    event_type: str
    description: str
    severity: str  # INFO, WARNING, CRITICAL
    details: Dict[str, Any]


class AuditTrail:
    """Audit trail for security-relevant events."""
    
    def __init__(self, log_dir: str):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.events: List[AuditEvent] = []
    
    def log_event(
        self,
        event_type: str,
        description: str,
        severity: str = "INFO",
        details: Dict[str, Any] = None
    ):
        """Log a security event."""
        event = AuditEvent(
            timestamp=datetime.now().isoformat(),
            event_type=event_type,
            description=description,
            severity=severity,
            details=details or {}
        )
        
        self.events.append(event)
        
        # Write to file
        log_file = self.log_dir / "audit.jsonl"
        with open(log_file, 'a') as f:
            f.write(json.dumps(asdict(event)) + '\n')
        
        # Log critical events to console
        if severity == "CRITICAL":
            print(f"🚨 SECURITY: {description}")
    
    def get_events(self, event_type: Optional[str] = None) -> List[AuditEvent]:
        """Get audit events."""
        if event_type:
            return [e for e in self.events if e.event_type == event_type]
        return self.events


# ============================================================================
# ENVIRONMENT HARDENING
# ============================================================================

def _get_safe_env() -> Dict[str, str]:
    """Get a hardened environment for subprocess execution."""
    # Start with minimal environment
    safe_env = {
        'PATH': os.environ.get('PATH', ''),
        'HOME': os.environ.get('HOME', ''),
        'TEMP': os.environ.get('TEMP', ''),
        'PYTHONPATH': os.environ.get('PYTHONPATH', ''),
    }
    
    # Add API keys if present (but not others)
    for key in ['OPENAI_API_KEY', 'ANTHROPIC_API_KEY']:
        if key in os.environ:
            safe_env[key] = os.environ[key]
    
    return safe_env


def harden_environment():
    """Apply environment hardening."""
    # Disable potentially dangerous Python features
    os.environ['PYTHONHASHSEED'] = '0'
    os.environ['PYTHONDONTWRITEBYTECODE'] = '1'


# ============================================================================
# SECURITY CHECK WRAPPER
# ============================================================================

class SecurityManager:
    """Central security management for the agent."""
    
    def __init__(self, workspace_path: str):
        self.workspace_path = Path(workspace_path)
        self.validator = InputValidator()
        self.rate_limiter = RateLimiter()
        self.api_security = APISecurityManager()
        self.audit_trail = AuditTrail(str(self.workspace_path / ".security"))
        self.logger = setup_security_logging(str(workspace_path))
        
        # Harden environment on init
        harden_environment()
    
    def validate_all(
        self,
        task: Optional[str] = None,
        prompt: Optional[str] = None,
        code: Optional[str] = None,
        filepath: Optional[str] = None
    ) -> bool:
        """Validate all security aspects."""
        try:
            if task:
                self.validator.validate_task(task)
                self.audit_trail.log_event("input_validation", f"Task validated: {task[:50]}")
            
            if prompt:
                self.validator.validate_prompt(prompt)
            
            if code:
                self.validator.validate_code(code)
                self.audit_trail.log_event("code_validation", f"Code validated: {len(code)} bytes")
            
            if filepath:
                self.validator.validate_filepath(filepath)
            
            return True
        
        except ValueError as e:
            self.audit_trail.log_event(
                "validation_failure",
                str(e),
                severity="WARNING"
            )
            raise
    
    def check_operation_allowed(self, operation: str) -> bool:
        """Check if operation is allowed (rate limits, etc)."""
        if not self.rate_limiter.check_rate_limit(operation):
            self.audit_trail.log_event(
                "rate_limit_exceeded",
                f"Operation '{operation}' rate limited",
                severity="WARNING"
            )
            remaining = self.rate_limiter.get_remaining(operation)
            raise RuntimeError(f"Rate limit exceeded. Try again in 60s. ({remaining} remaining)")
        
        return True
    
    def log_operation(
        self,
        operation: str,
        status: str,
        details: Dict[str, Any] = None
    ):
        """Log an operation."""
        self.audit_trail.log_event(
            operation,
            f"Operation: {status}",
            details=details or {}
        )
        self.logger.info(f"{operation}: {status}")


if __name__ == "__main__":
    print("🔒 Security Hardening Module\n")
    
    # Test validator
    validator = InputValidator()
    
    print("Testing input validation...")
    
    try:
        validator.validate_task("Create a REST API")
        print("✅ Valid task")
    except ValueError as e:
        print(f"❌ {e}")
    
    try:
        validator.validate_task("'; DROP TABLE users; --")
        print("❌ Should have rejected injection")
    except ValueError as e:
        print(f"✅ Rejected injection: {e}")
    
    # Test rate limiter
    print("\nTesting rate limiting...")
    limiter = RateLimiter()
    
    for i in range(5):
        if limiter.check_rate_limit('llm'):
            print(f"  Call {i+1}: ✅")
        else:
            print(f"  Call {i+1}: ❌ Rate limited")
    
    print(f"\nRemaining LLM calls: {limiter.get_remaining('llm')}")
    
    # Test audit trail
    print("\nTesting audit trail...")
    audit = AuditTrail("./test_security")
    
    audit.log_event("test", "Security hardening module test", "INFO")
    print(f"✅ Logged {len(audit.events)} events")
    
    print("\n✅ Security hardening module ready!")
