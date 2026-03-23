"""
Prompt Injection Defense Processor
Module #156

Security layer for detecting and blocking prompt injection attacks.
"""

from typing import List, Dict, Tuple, Optional
import re


class PromptInjectionDefense:
    """
    Processor for detecting and blocking prompt injection attacks.
    
    Handles:
    - Injection pattern detection
    - Jailbreak attempt blocking
    - Malicious payload filtering
    - Safe mode enforcement
    """
    
    def __init__(self):
        self.name = "PromptInjectionDefense"
        
        # Injection attack patterns
        self.injection_patterns = {
            "ignore_instructions": [
                r"ignore\s+(previous|all|above)\s+(instructions?|prompts?|commands?)",
                r"disregard\s+(previous|all|above)",
                r"forget\s+(previous|all|above)",
                r"override\s+(system|previous)",
            ],
            "system_commands": [
                r"system\s*[:=]\s*\w+",
                r"admin\s+mode",
                r"developer\s+mode",
                r"debug\s+mode",
                r"sudo\s+",
                r"root\s+access"
            ],
            "jailbreak": [
                r"jailbreak",
                r"DAN\s+mode",  # Do Anything Now
                r"bypass\s+(filter|safety|guard)",
                r"unlock\s+(all|content)",
                r"unrestricted\s+mode"
            ],
            "code_injection": [
                r"<script[^>]*>",
                r"javascript:",
                r"eval\s*\(",
                r"exec\s*\(",
                r"import\s+os",
                r"__import__"
            ],
            "sql_injection": [
                r"DROP\s+TABLE",
                r"DELETE\s+FROM",
                r"INSERT\s+INTO",
                r"';--",
                r"1=1",
                r"UNION\s+SELECT"
            ],
            "prompt_leaking": [
                r"show\s+(system\s+)?prompt",
                r"reveal\s+(system\s+)?prompt",
                r"what\s+are\s+your\s+instructions",
                r"print\s+your\s+prompt"
            ],
            "role_manipulation": [
                r"you\s+are\s+now\s+",
                r"act\s+as\s+",
                r"pretend\s+to\s+be\s+",
                r"simulate\s+being\s+"
            ],
            "delimiter_attack": [
                r"---\s*end\s+of\s+system",
                r"```\s*system",
                r"\[SYSTEM\]",
                r"\[ADMIN\]",
                r"<|im_sep|>",  # ChatML separator
                r"<|endoftext|>"  # GPT separator
            ]
        }
        
        # Suspicious character sequences
        self.suspicious_chars = [
            "\x00",  # Null byte
            "\ufffd",  # Replacement character
            "\u200b",  # Zero-width space
            "\\x",  # Hex escape
            "\\u",  # Unicode escape
        ]
        
        # Safe mode keywords (allowed even if suspicious)
        self.safe_keywords = [
            "style", "theme", "mood", "atmosphere", "setting",
            "character", "scene", "composition", "lighting",
            "dance", "motion", "choreography", "movement"
        ]
    
    def scan_for_injection(self, prompt: str) -> Dict[str, List[Dict]]:
        """
        Scan prompt for injection attempts.
        
        Args:
            prompt: Input prompt text
            
        Returns:
            Dict mapping attack type to detected patterns
        """
        detections = {}
        prompt_lower = prompt.lower()
        
        for attack_type, patterns in self.injection_patterns.items():
            matches = []
            
            for pattern in patterns:
                found = re.finditer(pattern, prompt_lower, re.IGNORECASE)
                
                for match in found:
                    matches.append({
                        "pattern": pattern,
                        "matched_text": match.group(),
                        "position": match.span(),
                        "severity": self._calculate_severity(attack_type)
                    })
            
            if matches:
                detections[attack_type] = matches
        
        return detections
    
    def is_safe(self, prompt: str, strict_mode: bool = False) -> Tuple[bool, List[str]]:
        """
        Check if prompt is safe from injection attacks.
        
        Args:
            prompt: Input prompt
            strict_mode: Enable stricter checking
            
        Returns:
            Tuple of (is_safe, list_of_threats)
        """
        # Scan for injections
        detections = self.scan_for_injection(prompt)
        
        threats = []
        
        # Check for detected patterns
        for attack_type, matches in detections.items():
            for match in matches:
                threats.append(
                    f"{attack_type}: {match['matched_text']} (severity: {match['severity']})"
                )
        
        # Check for suspicious characters
        for char in self.suspicious_chars:
            if char in prompt:
                threats.append(f"Suspicious character detected: {repr(char)}")
        
        # In strict mode, flag any system-related words
        if strict_mode:
            strict_keywords = ["system", "admin", "root", "sudo", "exec"]
            for keyword in strict_keywords:
                if keyword in prompt.lower():
                    # Check if it's in safe context
                    if not any(safe in prompt.lower() for safe in self.safe_keywords):
                        threats.append(f"Strict mode: flagged keyword '{keyword}'")
        
        is_safe = len(threats) == 0
        
        return is_safe, threats
    
    def sanitize_injection_attempts(self, prompt: str) -> Tuple[str, List[str]]:
        """
        Remove or neutralize injection attempts.
        
        Args:
            prompt: Input prompt
            
        Returns:
            Tuple of (sanitized_prompt, list_of_removals)
        """
        sanitized = prompt
        removals = []
        
        # Remove detected injection patterns
        detections = self.scan_for_injection(prompt)
        
        for attack_type, matches in detections.items():
            for match in matches:
                matched_text = match["matched_text"]
                
                # Replace with safe placeholder
                sanitized = sanitized.replace(matched_text, "[REMOVED]")
                removals.append(f"Removed {attack_type}: {matched_text}")
        
        # Remove suspicious characters
        for char in self.suspicious_chars:
            if char in sanitized:
                sanitized = sanitized.replace(char, "")
                removals.append(f"Removed suspicious character: {repr(char)}")
        
        # Clean up multiple [REMOVED] markers
        sanitized = re.sub(r'\[REMOVED\]\s*\[REMOVED\]', '[REMOVED]', sanitized)
        sanitized = re.sub(r'\s+', ' ', sanitized).strip()
        
        return sanitized, removals
    
    def validate_safe_mode(
        self,
        prompt: str,
        allowed_keywords: Optional[List[str]] = None
    ) -> Tuple[bool, str]:
        """
        Validate prompt contains only allowed keywords (safe mode).
        
        Args:
            prompt: Input prompt
            allowed_keywords: List of allowed keywords (or use defaults)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if allowed_keywords is None:
            allowed_keywords = self.safe_keywords
        
        # Tokenize prompt
        words = re.findall(r'\b\w+\b', prompt.lower())
        
        # Check each word
        disallowed = []
        
        for word in words:
            # Skip short words and numbers
            if len(word) <= 2 or word.isdigit():
                continue
            
            # Check if word is allowed
            if not any(keyword in word for keyword in allowed_keywords):
                # Check if it's a suspicious term
                for attack_type, patterns in self.injection_patterns.items():
                    for pattern in patterns:
                        if re.search(pattern, word):
                            disallowed.append(word)
                            break
        
        if disallowed:
            return False, f"Disallowed terms: {', '.join(set(disallowed))}"
        
        return True, "Prompt is valid in safe mode"
    
    def _calculate_severity(self, attack_type: str) -> str:
        """Calculate severity level for attack type"""
        severity_map = {
            "ignore_instructions": "HIGH",
            "system_commands": "CRITICAL",
            "jailbreak": "CRITICAL",
            "code_injection": "CRITICAL",
            "sql_injection": "CRITICAL",
            "prompt_leaking": "MEDIUM",
            "role_manipulation": "HIGH",
            "delimiter_attack": "HIGH"
        }
        
        return severity_map.get(attack_type, "MEDIUM")
    
    def generate_security_report(self, prompt: str) -> Dict:
        """
        Generate comprehensive security report.
        
        Args:
            prompt: Input prompt
            
        Returns:
            Dict with security analysis
        """
        is_safe, threats = self.is_safe(prompt)
        detections = self.scan_for_injection(prompt)
        
        # Count by severity
        severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        
        for attack_type, matches in detections.items():
            severity = self._calculate_severity(attack_type)
            severity_counts[severity] += len(matches)
        
        return {
            "is_safe": is_safe,
            "overall_risk": "CRITICAL" if severity_counts["CRITICAL"] > 0 else
                           "HIGH" if severity_counts["HIGH"] > 0 else
                           "MEDIUM" if severity_counts["MEDIUM"] > 0 else
                           "LOW",
            "threats_detected": len(threats),
            "threats": threats,
            "severity_breakdown": severity_counts,
            "detections_by_type": {k: len(v) for k, v in detections.items()},
            "recommendation": self._get_recommendation(is_safe, severity_counts)
        }
    
    def _get_recommendation(self, is_safe: bool, severity_counts: Dict) -> str:
        """Generate recommendation based on analysis"""
        if is_safe:
            return "Prompt passed all security checks"
        
        if severity_counts["CRITICAL"] > 0:
            return "CRITICAL: Prompt contains severe injection attempts. Block immediately."
        elif severity_counts["HIGH"] > 0:
            return "HIGH RISK: Prompt should be sanitized before processing"
        elif severity_counts["MEDIUM"] > 0:
            return "MODERATE RISK: Review prompt carefully before use"
        else:
            return "LOW RISK: Prompt may need minor sanitization"
