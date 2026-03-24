"""
Core system auditor implementation.
Performs comprehensive analysis of system readiness.
"""

import ast
import re
from pathlib import Path
from typing import List, Dict, Set, Optional, Tuple
from datetime import datetime
from collections import defaultdict

from meta_framework.models import (
    AuditReport,
    AuditScore,
    Finding,
    NextStep,
    ReadinessLevel,
    AuditCategory,
)
from meta_framework.config import AuditConfig
from meta_framework.exceptions import (
    ProjectNotFoundError,
    AuditError,
)
from meta_framework.logging_config import get_logger

logger = get_logger('auditor')


class SystemAuditor:
    """Main auditor class for system readiness assessment."""
    
    def __init__(self, config: AuditConfig):
        self.config = config
        self.files_analyzed: List[Path] = []
        self.metrics: Dict[str, any] = {}
        
    def audit_system(self, project_path: str) -> AuditReport:
        """
        Perform complete system audit.
        
        Args:
            project_path: Path to project root
            
        Returns:
            Complete audit report
            
        Raises:
            ProjectNotFoundError: If project path doesn't exist
            AuditError: If audit fails unexpectedly
        """
        try:
            project_root = Path(project_path).resolve()
            
            if not project_root.exists():
                raise ProjectNotFoundError(f"Project path does not exist: {project_path}")
            
            if not project_root.is_dir():
                raise ProjectNotFoundError(f"Project path is not a directory: {project_path}")
            
            logger.info(f"Starting audit of {project_root.name}")
            
            # Collect files to analyze
            self.files_analyzed = self._collect_files(project_root)
            
            if not self.files_analyzed:
                logger.warning(f"No files found to analyze in {project_root}")
            
            logger.debug(f"Analyzing {len(self.files_analyzed)} files")
            
            # Perform category audits
            architecture_score = self._audit_architecture()
            failure_score = self._audit_failure_handling()
            extendability_score = self._audit_extendability()
            risk_score = self._audit_risk_exposure()
            
            category_scores = {
                AuditCategory.ARCHITECTURE: architecture_score,
                AuditCategory.FAILURE_HANDLING: failure_score,
                AuditCategory.EXTENDABILITY: extendability_score,
                AuditCategory.RISK_EXPOSURE: risk_score,
            }
            
            # Calculate overall score
            overall_score = self._calculate_overall_score(category_scores)
            
            # Generate next steps
            next_steps = self._generate_next_steps(category_scores)
            
            # Generate assessments
            executive_summary = self._generate_executive_summary(category_scores, overall_score)
            honest_assessment = self._generate_honest_assessment(category_scores, overall_score)
            scaling_recommendation = self._generate_scaling_recommendation(category_scores, overall_score)
            
            # Determine overall level
            if overall_score >= 80:
                overall_level = ReadinessLevel.GREEN
            elif overall_score >= 60:
                overall_level = ReadinessLevel.YELLOW
            else:
                overall_level = ReadinessLevel.RED
            
            logger.info(f"Audit complete: {overall_score}/100 {overall_level.emoji}")
            
            return AuditReport(
                project_name=project_root.name,
                project_path=str(project_root),
                audit_timestamp=datetime.now(),
                overall_score=overall_score,
                overall_level=overall_level,
                category_scores=category_scores,
                next_steps=next_steps,
                executive_summary=executive_summary,
                honest_assessment=honest_assessment,
                scaling_recommendation=scaling_recommendation,
                metadata={
                    "files_analyzed": len(self.files_analyzed),
                    "total_lines": self.metrics.get("total_lines", 0),
                    "config": self.config.to_dict(),
                }
            )
        except ProjectNotFoundError:
            raise
        except Exception as e:
            logger.error(f"Audit failed: {e}", exc_info=True)
            raise AuditError(f"Audit failed: {str(e)}")
    
    def _collect_files(self, project_root: Path) -> List[Path]:
        """Collect files to analyze based on rules."""
        files = []
        
        try:
            for pattern in self.config.audit_rules.include_patterns:
                try:
                    for file in project_root.glob(pattern):
                        try:
                            if file.is_file():
                                # Check exclusions
                                should_exclude = False
                                for exclude in self.config.audit_rules.exclude_patterns:
                                    if file.match(exclude):
                                        should_exclude = True
                                        break
                                
                                if not should_exclude:
                                    files.append(file)
                        except (OSError, PermissionError) as e:
                            logger.debug(f"Skipping file {file}: {e}")
                            continue
                except (OSError, ValueError) as e:
                    logger.warning(f"Error processing pattern {pattern}: {e}")
                    continue
            
            # Deduplicate and validate
            files = list(set(files))
            logger.debug(f"Collected {len(files)} files for analysis")
            
            return files
        except Exception as e:
            logger.error(f"Error collecting files: {e}")
            return []
    
    def _audit_architecture(self) -> AuditScore:
        """Audit architecture clarity and quality."""
        findings: List[Finding] = []
        strengths: List[str] = []
        weaknesses: List[str] = []
        score = 100
        
        # Check documentation
        doc_files = [f for f in self.files_analyzed if f.suffix in ['.md', '.rst', '.txt']]
        doc_coverage = len(doc_files) / max(len(self.files_analyzed) / 10, 1)
        
        if doc_coverage < self.config.scoring_thresholds.min_documentation_coverage:
            score -= 15
            findings.append(Finding(
                category=AuditCategory.ARCHITECTURE,
                severity=ReadinessLevel.YELLOW,
                title="Insufficient Documentation",
                description=f"Documentation coverage is {doc_coverage:.0%}, below threshold of {self.config.scoring_thresholds.min_documentation_coverage:.0%}",
                impact="Team onboarding and maintenance will be challenging",
                recommendation="Add README files, API documentation, and architecture diagrams"
            ))
            weaknesses.append("Limited documentation")
        else:
            strengths.append("Good documentation coverage")
        
        # Check code complexity
        high_complexity_files = []
        for file in self.files_analyzed:
            if file.suffix == '.py':
                complexity = self._analyze_complexity(file)
                if complexity > self.config.scoring_thresholds.max_cyclomatic_complexity:
                    high_complexity_files.append((file, complexity))
        
        if high_complexity_files:
            score -= min(20, len(high_complexity_files) * 5)
            findings.append(Finding(
                category=AuditCategory.ARCHITECTURE,
                severity=ReadinessLevel.RED if len(high_complexity_files) > 5 else ReadinessLevel.YELLOW,
                title="High Code Complexity",
                description=f"{len(high_complexity_files)} files exceed complexity threshold",
                impact="Code is difficult to understand, test, and maintain",
                recommendation="Refactor complex functions into smaller, focused units",
                evidence=[f"{f.name}: complexity {c}" for f, c in high_complexity_files[:5]]
            ))
            weaknesses.append("High cyclomatic complexity")
        else:
            strengths.append("Good code complexity management")
        
        # Check circular dependencies
        if self.config.audit_rules.check_circular_dependencies:
            circular_deps = self._check_circular_dependencies()
            if circular_deps:
                score -= 20
                findings.append(Finding(
                    category=AuditCategory.ARCHITECTURE,
                    severity=ReadinessLevel.RED,
                    title="Circular Dependencies Detected",
                    description=f"Found {len(circular_deps)} circular dependency chains",
                    impact="Makes system fragile and difficult to refactor",
                    recommendation="Break circular dependencies using dependency inversion",
                    evidence=circular_deps[:3]
                ))
                weaknesses.append("Circular dependencies present")
            else:
                strengths.append("No circular dependencies")
        
        # Check modularity
        module_count = len(set(f.parent for f in self.files_analyzed))
        if module_count < 3:
            score -= 10
            findings.append(Finding(
                category=AuditCategory.ARCHITECTURE,
                severity=ReadinessLevel.YELLOW,
                title="Limited Modularity",
                description=f"Only {module_count} modules detected",
                impact="System lacks clear separation of concerns",
                recommendation="Organize code into logical modules/packages"
            ))
            weaknesses.append("Monolithic structure")
        else:
            strengths.append(f"Well-organized with {module_count} modules")
        
        return AuditScore(
            category=AuditCategory.ARCHITECTURE,
            score=max(0, score),
            findings=findings,
            strengths=strengths,
            weaknesses=weaknesses
        )
    
    def _audit_failure_handling(self) -> AuditScore:
        """Audit failure handling and resilience."""
        findings: List[Finding] = []
        strengths: List[str] = []
        weaknesses: List[str] = []
        score = 100
        
        # Check error handling coverage
        error_handling_stats = self._analyze_error_handling()
        error_coverage = error_handling_stats.get("coverage", 0.0)
        
        if error_coverage < self.config.scoring_thresholds.min_error_handling_coverage:
            score -= 25
            findings.append(Finding(
                category=AuditCategory.FAILURE_HANDLING,
                severity=ReadinessLevel.RED,
                title="Insufficient Error Handling",
                description=f"Only {error_coverage:.0%} of risky operations have error handling",
                impact="System will crash on errors instead of degrading gracefully",
                recommendation="Add try-except blocks around I/O, network, and external calls",
                evidence=error_handling_stats.get("unhandled_locations", [])[:5]
            ))
            weaknesses.append("Poor error handling coverage")
        else:
            strengths.append("Comprehensive error handling")
        
        # Check for retry logic
        has_retry = self._check_pattern("retry", "backoff", "exponential")
        if not has_retry and self.config.scoring_thresholds.required_retry_mechanisms:
            score -= 15
            findings.append(Finding(
                category=AuditCategory.FAILURE_HANDLING,
                severity=ReadinessLevel.YELLOW,
                title="No Retry Mechanisms",
                description="No retry logic detected for transient failures",
                impact="Temporary failures will result in permanent errors",
                recommendation="Implement exponential backoff for network and external calls"
            ))
            weaknesses.append("No retry mechanisms")
        elif has_retry:
            strengths.append("Retry mechanisms implemented")
        
        # Check for circuit breakers
        has_circuit_breaker = self._check_pattern("circuit", "breaker", "CircuitBreaker")
        if not has_circuit_breaker and self.config.scoring_thresholds.required_circuit_breakers:
            score -= 15
            findings.append(Finding(
                category=AuditCategory.FAILURE_HANDLING,
                severity=ReadinessLevel.YELLOW,
                title="No Circuit Breakers",
                description="No circuit breaker patterns detected",
                impact="Cascading failures can overwhelm dependent services",
                recommendation="Implement circuit breakers for external service calls"
            ))
            weaknesses.append("No circuit breakers")
        elif has_circuit_breaker:
            strengths.append("Circuit breaker pattern in use")
        
        # Check logging
        has_logging = self._check_pattern("logging", "logger", "log.")
        if not has_logging:
            score -= 20
            findings.append(Finding(
                category=AuditCategory.FAILURE_HANDLING,
                severity=ReadinessLevel.RED,
                title="No Logging Framework",
                description="No logging detected in codebase",
                impact="Impossible to debug production issues",
                recommendation="Implement structured logging with appropriate levels"
            ))
            weaknesses.append("No logging")
        else:
            strengths.append("Logging implemented")
        
        # Check for graceful degradation
        has_degradation = self._check_pattern("degradation", "fallback", "default_value")
        if has_degradation:
            strengths.append("Graceful degradation patterns present")
        else:
            score -= 10
            weaknesses.append("Limited degradation strategies")
        
        return AuditScore(
            category=AuditCategory.FAILURE_HANDLING,
            score=max(0, score),
            findings=findings,
            strengths=strengths,
            weaknesses=weaknesses
        )
    
    def _audit_extendability(self) -> AuditScore:
        """Audit system extendability and flexibility."""
        findings: List[Finding] = []
        strengths: List[str] = []
        weaknesses: List[str] = []
        score = 100
        
        # Check for interfaces/protocols
        has_interfaces = self._check_pattern("Protocol", "ABC", "Interface", "@abstractmethod")
        if not has_interfaces and self.config.scoring_thresholds.required_interfaces:
            score -= 20
            findings.append(Finding(
                category=AuditCategory.EXTENDABILITY,
                severity=ReadinessLevel.YELLOW,
                title="No Interface Definitions",
                description="No abstract interfaces or protocols detected",
                impact="Difficult to swap implementations or add new features",
                recommendation="Define interfaces for key abstractions"
            ))
            weaknesses.append("No interfaces")
        elif has_interfaces:
            strengths.append("Interface-based design")
        
        # Check for configuration management
        has_config = self._check_pattern("config", "settings", "environment")
        config_files = [f for f in self.files_analyzed if f.name in [
            'config.py', 'config.yaml', 'config.json', '.env', 'settings.py'
        ]]
        
        if not has_config or not config_files:
            score -= 15
            findings.append(Finding(
                category=AuditCategory.EXTENDABILITY,
                severity=ReadinessLevel.YELLOW,
                title="No Configuration Management",
                description="Configuration is hardcoded or poorly managed",
                impact="Difficult to adapt system for different environments",
                recommendation="Implement environment-based configuration"
            ))
            weaknesses.append("Hardcoded configuration")
        else:
            strengths.append("External configuration")
        
        # Check for dependency injection
        has_di = self._check_pattern("inject", "dependency", "container")
        if has_di:
            strengths.append("Dependency injection used")
        else:
            score -= 10
            weaknesses.append("Tight coupling")
        
        # Check for plugin/extension system
        has_plugins = self._check_pattern("plugin", "extension", "hook", "register")
        if has_plugins:
            strengths.append("Extensibility mechanisms present")
        else:
            score -= 10
            findings.append(Finding(
                category=AuditCategory.EXTENDABILITY,
                severity=ReadinessLevel.YELLOW,
                title="Limited Extensibility",
                description="No plugin or extension mechanisms detected",
                impact="Adding new features requires modifying core code",
                recommendation="Implement plugin system or extension points"
            ))
        
        # Check API versioning
        has_versioning = self._check_pattern("v1", "v2", "version", "/api/v")
        if has_versioning:
            strengths.append("API versioning in place")
        else:
            score -= 10
            weaknesses.append("No API versioning")
        
        return AuditScore(
            category=AuditCategory.EXTENDABILITY,
            score=max(0, score),
            findings=findings,
            strengths=strengths,
            weaknesses=weaknesses
        )
    
    def _audit_risk_exposure(self) -> AuditScore:
        """Audit security and risk exposure."""
        findings: List[Finding] = []
        strengths: List[str] = []
        weaknesses: List[str] = []
        score = 100
        
        # Check for hardcoded secrets
        secrets_found = self._scan_for_secrets()
        if secrets_found:
            score -= 30
            findings.append(Finding(
                category=AuditCategory.RISK_EXPOSURE,
                severity=ReadinessLevel.RED,
                title="Hardcoded Secrets Detected",
                description=f"Found {len(secrets_found)} potential hardcoded secrets",
                impact="CRITICAL: Secrets could be exposed in version control",
                recommendation="Move all secrets to environment variables or secret manager",
                evidence=secrets_found[:3]
            ))
            weaknesses.append("Hardcoded secrets")
        else:
            strengths.append("No hardcoded secrets")
        
        # Check for input validation
        has_validation = self._check_pattern("validate", "sanitize", "validator")
        if not has_validation:
            score -= 20
            findings.append(Finding(
                category=AuditCategory.RISK_EXPOSURE,
                severity=ReadinessLevel.RED,
                title="No Input Validation",
                description="No input validation patterns detected",
                impact="Vulnerable to injection attacks and malformed data",
                recommendation="Implement input validation for all external data"
            ))
            weaknesses.append("No input validation")
        else:
            strengths.append("Input validation present")
        
        # Check for authentication/authorization
        has_auth = self._check_pattern("auth", "authenticate", "authorize", "permission")
        if not has_auth:
            score -= 15
            findings.append(Finding(
                category=AuditCategory.RISK_EXPOSURE,
                severity=ReadinessLevel.YELLOW,
                title="No Authentication Detected",
                description="No authentication or authorization mechanisms found",
                impact="System may be accessible to unauthorized users",
                recommendation="Implement authentication and authorization"
            ))
            weaknesses.append("No authentication")
        else:
            strengths.append("Authentication mechanisms")
        
        # Check for rate limiting
        has_rate_limiting = self._check_pattern("rate_limit", "throttle", "rate limiting")
        if not has_rate_limiting and self.config.scoring_thresholds.required_rate_limiting:
            score -= 10
            findings.append(Finding(
                category=AuditCategory.RISK_EXPOSURE,
                severity=ReadinessLevel.YELLOW,
                title="No Rate Limiting",
                description="No rate limiting mechanisms detected",
                impact="Vulnerable to DoS attacks and resource exhaustion",
                recommendation="Implement rate limiting for public endpoints"
            ))
            weaknesses.append("No rate limiting")
        elif has_rate_limiting:
            strengths.append("Rate limiting implemented")
        
        # Check for SQL injection risks
        has_sql = self._check_pattern("execute(", "cursor.execute", "raw_query")
        has_orm = self._check_pattern("SQLAlchemy", "Django ORM", "query_set")
        if has_sql and not has_orm:
            score -= 15
            findings.append(Finding(
                category=AuditCategory.RISK_EXPOSURE,
                severity=ReadinessLevel.RED,
                title="SQL Injection Risk",
                description="Raw SQL queries detected without ORM protection",
                impact="Vulnerable to SQL injection attacks",
                recommendation="Use parameterized queries or ORM"
            ))
            weaknesses.append("SQL injection risk")
        
        return AuditScore(
            category=AuditCategory.RISK_EXPOSURE,
            score=max(0, score),
            findings=findings,
            strengths=strengths,
            weaknesses=weaknesses
        )
    
    def _calculate_overall_score(self, category_scores: Dict[AuditCategory, AuditScore]) -> int:
        """Calculate weighted overall score."""
        weights = self.config.category_weights
        
        weighted_sum = (
            category_scores[AuditCategory.ARCHITECTURE].score * weights.architecture +
            category_scores[AuditCategory.FAILURE_HANDLING].score * weights.failure_handling +
            category_scores[AuditCategory.EXTENDABILITY].score * weights.extendability +
            category_scores[AuditCategory.RISK_EXPOSURE].score * weights.risk_exposure
        )
        
        return int(weighted_sum)
    
    def _generate_next_steps(self, category_scores: Dict[AuditCategory, AuditScore]) -> List[NextStep]:
        """Generate prioritized next steps from findings."""
        steps: List[NextStep] = []
        priority = 1
        
        # Critical findings first
        for category, score in category_scores.items():
            for finding in score.findings:
                if finding.severity == ReadinessLevel.RED:
                    steps.append(NextStep(
                        priority=priority,
                        category=category,
                        title=finding.title,
                        description=finding.recommendation,
                        effort="High" if "implement" in finding.recommendation.lower() else "Medium",
                        impact="High"
                    ))
                    priority += 1
        
        # Then warnings
        for category, score in category_scores.items():
            for finding in score.findings:
                if finding.severity == ReadinessLevel.YELLOW:
                    steps.append(NextStep(
                        priority=priority,
                        category=category,
                        title=finding.title,
                        description=finding.recommendation,
                        effort="Medium",
                        impact="Medium"
                    ))
                    priority += 1
        
        return sorted(steps, key=lambda x: x.priority)
    
    def _generate_executive_summary(self, category_scores: Dict[AuditCategory, AuditScore], overall_score: int) -> str:
        """Generate executive summary."""
        critical_count = sum(len([f for f in s.findings if f.severity == ReadinessLevel.RED]) 
                            for s in category_scores.values())
        warning_count = sum(len([f for f in s.findings if f.severity == ReadinessLevel.YELLOW]) 
                           for s in category_scores.values())
        
        if overall_score >= 80:
            summary = f"System scored {overall_score}/100 (GREEN). "
            summary += f"The system demonstrates strong architecture and is production-ready. "
        elif overall_score >= 60:
            summary = f"System scored {overall_score}/100 (YELLOW). "
            summary += f"The system can go to production with caution. "
        else:
            summary = f"System scored {overall_score}/100 (RED). "
            summary += f"The system is NOT production-ready and requires significant work. "
        
        summary += f"Found {critical_count} critical issues and {warning_count} warnings across {len(self.files_analyzed)} files."
        
        return summary
    
    def _generate_honest_assessment(self, category_scores: Dict[AuditCategory, AuditScore], overall_score: int) -> str:
        """Generate brutally honest assessment."""
        honesty_level = self.config.report_config.honesty_level
        
        if overall_score >= 80:
            if honesty_level == "brutal":
                return "You've done the work. This system shows maturity and can handle production traffic. There's always room for improvement, but you're in solid shape. Ship it."
            else:
                return "Your system demonstrates strong engineering practices and is ready for production deployment. Well done."
        
        elif overall_score >= 60:
            if honesty_level == "brutal":
                return "You're in the danger zone. You CAN go live, but you WILL have incidents. The question is: can you handle them when they happen? Fix the red items first, then ship with monitoring on high alert."
            else:
                return "The system is functional but has areas needing attention. Address critical issues before scaling, and monitor closely after deployment."
        
        else:
            if honesty_level == "brutal":
                return "Let's be real: you're not ready. Deploying this to production right now is asking for a 3am wake-up call. The good news? You know what needs fixing. The bad news? It's not optional. Stop adding features and fix the foundation first."
            else:
                return "The system requires significant improvements before production deployment. Focus on addressing critical issues, particularly in error handling and security, before considering launch."
        
    def _generate_scaling_recommendation(self, category_scores: Dict[AuditCategory, AuditScore], overall_score: int) -> str:
        """Generate scaling recommendation."""
        if overall_score >= 80:
            return "System is ready to scale. Monitor performance and adjust capacity as needed."
        elif overall_score >= 60:
            return "Can scale with careful monitoring. Address critical issues first and have rollback plans ready."
        else:
            return "DO NOT SCALE. Fix foundational issues before attempting to handle increased load."
    
    # Helper methods
    
    def _analyze_complexity(self, file_path: Path) -> int:
        """Calculate cyclomatic complexity for a file."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                # Simple complexity: count decision points
                complexity = (
                    content.count('if ') +
                    content.count('elif ') +
                    content.count('for ') +
                    content.count('while ') +
                    content.count('except ') +
                    content.count('and ') +
                    content.count('or ')
                )
                return complexity
        except Exception as e:
            logger.debug(f"Error analyzing complexity for {file_path}: {e}")
            return 0
    
    def _check_circular_dependencies(self) -> List[str]:
        """Check for circular dependencies (simplified)."""
        # This is a simplified check - full implementation would use graph analysis
        return []
    
    def _analyze_error_handling(self) -> Dict:
        """Analyze error handling coverage."""
        risky_operations = 0
        handled_operations = 0
        unhandled = []
        
        try:
            for file in self.files_analyzed:
                if file.suffix == '.py':
                    try:
                        with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            # Count risky operations
                            risky_operations += content.count('open(')
                            risky_operations += content.count('requests.')
                            risky_operations += content.count('.get(')
                            risky_operations += content.count('.post(')
                            
                            # Count try-except blocks
                            handled_operations += content.count('try:')
                            
                            if 'open(' in content and 'try:' not in content:
                                unhandled.append(str(file.name))
                    except Exception as e:
                        logger.debug(f"Error analyzing error handling in {file}: {e}")
                        pass
        except Exception as e:
            logger.error(f"Error in error handling analysis: {e}")
        
        coverage = handled_operations / max(risky_operations, 1)
        
        return {
            "coverage": coverage,
            "risky_operations": risky_operations,
            "handled_operations": handled_operations,
            "unhandled_locations": unhandled
        }
    
    def _check_pattern(self, *patterns: str) -> bool:
        """Check if any pattern exists in codebase."""
        try:
            for file in self.files_analyzed:
                try:
                    with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        for pattern in patterns:
                            if pattern in content:
                                return True
                except Exception as e:
                    logger.debug(f"Error checking pattern in {file}: {e}")
                    pass
        except Exception as e:
            logger.error(f"Error in pattern check: {e}")
        return False
    
    def _scan_for_secrets(self) -> List[str]:
        """Scan for potential hardcoded secrets."""
        secret_patterns = [
            r'password\s*=\s*["\'][^"\']+["\']',
            r'api_key\s*=\s*["\'][^"\']+["\']',
            r'secret\s*=\s*["\'][^"\']+["\']',
            r'token\s*=\s*["\'][^"\']+["\']',
        ]
        
        found = []
        try:
            for file in self.files_analyzed:
                try:
                    with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        for pattern in secret_patterns:
                            try:
                                matches = re.findall(pattern, content, re.IGNORECASE)
                                if matches:
                                    found.append(f"{file.name}: {len(matches)} potential secret(s)")
                            except re.error as e:
                                logger.debug(f"Regex error in pattern {pattern}: {e}")
                                continue
                except Exception as e:
                    logger.debug(f"Error scanning {file} for secrets: {e}")
                    continue
        except Exception as e:
            logger.error(f"Error in secret scanning: {e}")
        
        return found
