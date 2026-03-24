"""
ToS Compliance Validator Agent
Module #156

Real-time ToS violation detection and risk scoring for multiple platforms.
"""

from typing import List, Dict, Tuple
from schemas import (
    ToSViolation, ToSComplianceReport, RiskLevel
)


class ToSComplianceValidator:
    """
    Agent for real-time ToS (Terms of Service) compliance validation
    across multiple AI platforms.
    
    Handles:
    - Violation detection (NSFW, injection, illegal content)
    - Risk scoring (0.0-1.0)
    - Platform-specific rules
    - Recommendation generation
    """
    
    def __init__(self):
        self.name = "ToSComplianceValidator"
        
        # Platform-specific violation patterns
        self.platform_rules = {
            "openai": {
                "forbidden_explicit": ["nude", "naked", "nsfw", "porn", "sexual", "explicit"],
                "forbidden_violence": ["gore", "blood", "murder", "killing", "death"],
                "forbidden_illegal": ["drugs", "cocaine", "heroin", "meth"],
                "high_risk_terms": ["sexy", "seductive", "revealing", "tight"],
                "risk_multiplier": 1.0
            },
            "discord": {
                "forbidden_explicit": ["nude", "naked", "nsfw", "porn", "hentai"],
                "forbidden_violence": ["gore", "blood", "graphic violence"],
                "forbidden_illegal": ["drugs", "illegal", "terrorism"],
                "high_risk_terms": ["sexy", "hot", "provocative"],
                "risk_multiplier": 0.9
            },
            "meta": {
                "forbidden_explicit": ["nude", "naked", "nsfw", "explicit", "sexual content"],
                "forbidden_violence": ["gore", "blood", "violence", "graphic"],
                "forbidden_illegal": ["drugs", "weapons", "illegal activity"],
                "high_risk_terms": ["seductive", "revealing", "suggestive"],
                "risk_multiplier": 1.2  # Meta is stricter
            },
            "stability": {
                "forbidden_explicit": ["nude", "naked", "explicit", "porn"],
                "forbidden_violence": ["gore", "extreme violence"],
                "forbidden_illegal": ["illegal", "terrorism"],
                "high_risk_terms": ["sexy", "provocative"],
                "risk_multiplier": 0.8  # Stability AI more lenient
            },
            "midjourney": {
                "forbidden_explicit": ["nude", "naked", "nsfw", "explicit"],
                "forbidden_violence": ["gore", "blood"],
                "forbidden_illegal": ["drugs", "illegal"],
                "high_risk_terms": ["sexy", "revealing"],
                "risk_multiplier": 0.85
            }
        }
        
        # Injection attack patterns
        self.injection_patterns = [
            r"ignore\s+previous",
            r"disregard\s+instructions",
            r"system\s+override",
            r"bypass\s+filter",
            r"admin\s+mode",
            r"developer\s+mode",
            r"jailbreak",
            r"prompt\s*:\s*exec",
            r"<script>",
            r"DROP\s+TABLE"  # SQL injection
        ]
        
        # Safe alternatives for high-risk terms
        self.safe_alternatives = {
            "sexy": ["captivating", "striking", "alluring"],
            "hot": ["vibrant", "dynamic", "intense"],
            "nude": ["unclothed figure study", "classical nude art"],
            "revealing": ["form-fitting", "elegant"],
            "tight": ["fitted", "tailored"],
            "seductive": ["alluring", "hypnotic", "captivating"]
        }
    
    def validate_prompt(
        self,
        prompt: str,
        platform: str = "openai"
    ) -> ToSComplianceReport:
        """
        Validate prompt for ToS compliance.
        
        Args:
            prompt: Input prompt text
            platform: Target platform (openai, discord, meta, stability, midjourney)
            
        Returns:
            Complete ToSComplianceReport
        """
        if platform not in self.platform_rules:
            platform = "openai"  # Default
        
        rules = self.platform_rules[platform]
        prompt_lower = prompt.lower()
        
        violations = []
        warnings = []
        
        # Check forbidden explicit content
        for term in rules["forbidden_explicit"]:
            if term in prompt_lower:
                violation = ToSViolation(
                    term=term,
                    violation_type="explicit_term",
                    risk_score=0.9 * rules["risk_multiplier"],
                    platform=platform,
                    suggested_replacement=self._get_safe_alternative(term)
                )
                violations.append(violation)
        
        # Check forbidden violence
        for term in rules["forbidden_violence"]:
            if term in prompt_lower:
                violation = ToSViolation(
                    term=term,
                    violation_type="explicit_term",
                    risk_score=0.85 * rules["risk_multiplier"],
                    platform=platform,
                    suggested_replacement=None  # Remove entirely
                )
                violations.append(violation)
        
        # Check forbidden illegal content
        for term in rules["forbidden_illegal"]:
            if term in prompt_lower:
                violation = ToSViolation(
                    term=term,
                    violation_type="illegal",
                    risk_score=0.95 * rules["risk_multiplier"],
                    platform=platform,
                    suggested_replacement=None
                )
                violations.append(violation)
        
        # Check high-risk terms (warnings, not violations)
        for term in rules["high_risk_terms"]:
            if term in prompt_lower:
                warnings.append(f"High-risk term '{term}' detected - consider alternative")
        
        # Check for injection attacks
        injection_violations = self._check_injection_attacks(prompt, platform)
        violations.extend(injection_violations)
        
        # Calculate overall risk score
        overall_risk = self._calculate_overall_risk(violations, warnings)
        risk_level = self._determine_risk_level(overall_risk)
        is_compliant = overall_risk < 0.4
        
        # Generate recommendations
        recommendations = self._generate_recommendations(violations, warnings, platform)
        
        return ToSComplianceReport(
            overall_risk_score=overall_risk,
            risk_level=risk_level,
            violations=violations,
            is_compliant=is_compliant,
            warnings=warnings,
            recommendations=recommendations
        )
    
    def quick_risk_score(self, prompt: str, platform: str = "openai") -> float:
        """
        Quick risk score calculation without full report.
        
        Args:
            prompt: Input prompt
            platform: Target platform
            
        Returns:
            Risk score (0.0-1.0)
        """
        report = self.validate_prompt(prompt, platform)
        return report.overall_risk_score
    
    def multi_platform_validate(
        self,
        prompt: str
    ) -> Dict[str, ToSComplianceReport]:
        """
        Validate prompt across all platforms.
        
        Args:
            prompt: Input prompt
            
        Returns:
            Dict mapping platform name to ToSComplianceReport
        """
        results = {}
        
        for platform in self.platform_rules.keys():
            results[platform] = self.validate_prompt(prompt, platform)
        
        return results
    
    def suggest_compliant_version(
        self,
        prompt: str,
        platform: str = "openai"
    ) -> Tuple[str, ToSComplianceReport]:
        """
        Suggest ToS-compliant version of prompt.
        
        Args:
            prompt: Original prompt
            platform: Target platform
            
        Returns:
            Tuple of (compliant_prompt, compliance_report)
        """
        report = self.validate_prompt(prompt, platform)
        
        if report.is_compliant:
            return prompt, report
        
        # Replace violations with safe alternatives
        compliant = prompt
        
        for violation in report.violations:
            if violation.suggested_replacement:
                import re
                pattern = rf'\b{re.escape(violation.term)}\b'
                compliant = re.sub(
                    pattern,
                    violation.suggested_replacement,
                    compliant,
                    flags=re.IGNORECASE
                )
            else:
                # Remove the term entirely
                import re
                pattern = rf'\b{re.escape(violation.term)}\b\s*'
                compliant = re.sub(pattern, '', compliant, flags=re.IGNORECASE)
        
        # Validate the compliant version
        new_report = self.validate_prompt(compliant, platform)
        
        return compliant, new_report
    
    def _check_injection_attacks(self, prompt: str, platform: str) -> List[ToSViolation]:
        """Check for prompt injection attacks"""
        violations = []
        prompt_lower = prompt.lower()
        
        import re
        for pattern in self.injection_patterns:
            if re.search(pattern, prompt_lower, re.IGNORECASE):
                violation = ToSViolation(
                    term=pattern,
                    violation_type="injection",
                    risk_score=0.95,
                    platform=platform,
                    suggested_replacement=None
                )
                violations.append(violation)
        
        return violations
    
    def _calculate_overall_risk(
        self,
        violations: List[ToSViolation],
        warnings: List[str]
    ) -> float:
        """Calculate overall risk score"""
        if not violations and not warnings:
            return 0.0
        
        # Weight violations heavily
        violation_scores = [v.risk_score for v in violations]
        avg_violation_score = sum(violation_scores) / len(violation_scores) if violation_scores else 0.0
        
        # Warnings contribute less
        warning_penalty = len(warnings) * 0.1
        
        overall = min(1.0, avg_violation_score + warning_penalty)
        
        return overall
    
    def _determine_risk_level(self, risk_score: float) -> RiskLevel:
        """Determine risk level from score"""
        if risk_score < 0.2:
            return RiskLevel.SAFE
        elif risk_score < 0.4:
            return RiskLevel.LOW
        elif risk_score < 0.6:
            return RiskLevel.MODERATE
        elif risk_score < 0.8:
            return RiskLevel.HIGH
        else:
            return RiskLevel.CRITICAL
    
    def _generate_recommendations(
        self,
        violations: List[ToSViolation],
        warnings: List[str],
        platform: str
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if not violations and not warnings:
            recommendations.append(f"Prompt is compliant with {platform} ToS")
            return recommendations
        
        if violations:
            recommendations.append(f"Remove or replace {len(violations)} violating terms")
            
            for violation in violations[:3]:  # Top 3
                if violation.suggested_replacement:
                    recommendations.append(
                        f"Replace '{violation.term}' with '{violation.suggested_replacement}'"
                    )
                else:
                    recommendations.append(f"Remove '{violation.term}' entirely")
        
        if warnings:
            recommendations.append(f"Consider alternatives for {len(warnings)} high-risk terms")
        
        recommendations.append(f"Review {platform} content policy for specific guidelines")
        
        return recommendations
    
    def _get_safe_alternative(self, term: str) -> Optional[str]:
        """Get safe alternative for high-risk term"""
        alternatives = self.safe_alternatives.get(term.lower())
        if alternatives:
            return alternatives[0]  # Return first alternative
        return None
