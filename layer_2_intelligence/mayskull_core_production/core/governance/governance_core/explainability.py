"""
Explainability Engine

Explainable AI hooks for governance decisions.
Generates human-reviewable explanations for AI decisions.
"""

from datetime import datetime
from typing import Dict, Any, Optional, List
from enum import Enum
import asyncio

from .schemas import Explanation, ExplainabilityMethod, DecisionType, RiskLevel


class ExplainabilityEngine:
    """
    Explainability engine for AI governance decisions.
    
    Features:
    - Multiple explanation methods
    - Human-reviewable explanations
    - Regulatory compliance explanations
    - Technical and non-technical formats
    - Counterfactual generation
    """
    
    def __init__(
        self,
        default_method: ExplainabilityMethod = ExplainabilityMethod.DETAILED,
        generate_counterfactuals: bool = False
    ):
        """
        Initialize explainability engine.
        
        Args:
            default_method: Default explanation method
            generate_counterfactuals: Whether to generate counterfactuals
        """
        self._default_method = default_method
        self._generate_counterfactuals = generate_counterfactuals
        self._lock = asyncio.Lock()
        self._explanations: Dict[str, Explanation] = {}
    
    async def explain_decision(
        self,
        decision_id: str,
        decision: DecisionType,
        request_data: Dict[str, Any],
        policies_applied: List[str],
        rules_triggered: List[Dict[str, Any]],
        risk_level: RiskLevel,
        method: Optional[ExplainabilityMethod] = None
    ) -> Explanation:
        """
        Generate explanation for a governance decision.
        
        Args:
            decision_id: Unique decision ID
            decision: Decision made
            request_data: Request data used for decision
            policies_applied: List of policies applied
            rules_triggered: List of rules that triggered
            risk_level: Risk level assessed
            method: Explanation method (uses default if None)
            
        Returns:
            Explanation object
        """
        async with self._lock:
            method = method or self._default_method
            
            # Generate summary
            summary = self._generate_summary(decision, len(rules_triggered))
            
            # Generate detailed explanation
            details = await self._generate_details(
                method,
                decision,
                request_data,
                policies_applied,
                rules_triggered,
                risk_level
            )
            
            # Generate reasoning steps
            reasoning_steps = await self._generate_reasoning_steps(
                decision,
                rules_triggered
            )
            
            # Identify factors
            primary_factors, secondary_factors = self._identify_factors(
                rules_triggered
            )
            
            # Generate counterfactuals if enabled
            counterfactuals = []
            if self._generate_counterfactuals:
                counterfactuals = await self._generate_counterfactuals(
                    decision,
                    request_data,
                    rules_triggered
                )
            
            # Create explanation
            start_time = datetime.utcnow()
            explanation = Explanation(
                explanation_id=f"explain-{decision_id}",
                timestamp=start_time,
                request_id=decision_id,
                decision_id=decision_id,
                method=method,
                summary=summary,
                details=details,
                reasoning_steps=reasoning_steps,
                primary_factors=primary_factors,
                secondary_factors=secondary_factors,
                counterfactual_scenarios=counterfactuals,
                model_reasoning="",  # Placeholder for ML model reasoning
                confidence_intervals={},  # Placeholder for confidence intervals
                regulatory_requirements=[],  # Placeholder for regulatory info
                human_reviewable=True,
                generated_by="explainability_engine",
                generation_time_ms=(datetime.utcnow() - start_time).total_seconds() * 1000
            )
            
            # Store explanation
            self._explanations[explanation.explanation_id] = explanation
            
            return explanation
    
    def _generate_summary(
        self,
        decision: DecisionType,
        rules_count: int
    ) -> str:
        """
        Generate brief summary of decision.
        
        Args:
            decision: Decision made
            rules_count: Number of rules triggered
            
        Returns:
            Summary string
        """
        if decision == DecisionType.ALLOW:
            if rules_count == 0:
                return "Request allowed - no policy violations detected"
            else:
                return f"Request allowed - passed {rules_count} policy checks"
        elif decision == DecisionType.DENY:
            return f"Request denied - triggered {rules_count} policy violations"
        elif decision == DecisionType.REVIEW:
            return f"Request requires review - flagged by {rules_count} policies"
        elif decision == DecisionType.ESCALATE:
            return f"Request escalated - requires human review due to {rules_count} policy triggers"
        elif decision == DecisionType.WARN:
            return f"Request allowed with warnings - {rules_count} potential issues identified"
        else:
            return f"Request decision: {decision.value}"
    
    async def _generate_details(
        self,
        method: ExplainabilityMethod,
        decision: DecisionType,
        request_data: Dict[str, Any],
        policies_applied: List[str],
        rules_triggered: List[Dict[str, Any]],
        risk_level: RiskLevel
    ) -> str:
        """
        Generate detailed explanation.
        
        Args:
            method: Explanation method
            decision: Decision made
            request_data: Request data
            policies_applied: Policies applied
            rules_triggered: Rules triggered
            risk_level: Risk level
            
        Returns:
            Detailed explanation string
        """
        if method == ExplainabilityMethod.BASIC:
            return self._generate_basic_details(decision, len(rules_triggered))
        elif method == ExplainabilityMethod.DETAILED:
            return self._generate_detailed_details(
                decision, request_data, policies_applied, rules_triggered, risk_level
            )
        elif method == ExplainabilityMethod.TECHNICAL:
            return self._generate_technical_details(
                decision, request_data, policies_applied, rules_triggered, risk_level
            )
        elif method == ExplainabilityMethod.REGULATORY:
            return self._generate_regulatory_details(
                decision, policies_applied, rules_triggered
            )
        else:
            return self._generate_detailed_details(
                decision, request_data, policies_applied, rules_triggered, risk_level
            )
    
    def _generate_basic_details(
        self,
        decision: DecisionType,
        rules_count: int
    ) -> str:
        """Generate basic explanation details."""
        return f"Decision: {decision.value}\nPolicies evaluated: {rules_count}"
    
    def _generate_detailed_details(
        self,
        decision: DecisionType,
        request_data: Dict[str, Any],
        policies_applied: List[str],
        rules_triggered: List[Dict[str, Any]],
        risk_level: RiskLevel
    ) -> str:
        """Generate detailed explanation."""
        details = [
            f"Decision: {decision.value}",
            f"Risk Level: {risk_level.value}",
            f"Policies Evaluated: {len(policies_applied)}",
            f"Rules Triggered: {len(rules_triggered)}",
            ""
        ]
        
        if rules_triggered:
            details.append("Triggered Rules:")
            for rule in rules_triggered:
                rule_name = rule.get("name", "Unknown")
                rule_action = rule.get("action", "Unknown")
                details.append(f"  - {rule_name} (Action: {rule_action})")
        
        return "\n".join(details)
    
    def _generate_technical_details(
        self,
        decision: DecisionType,
        request_data: Dict[str, Any],
        policies_applied: List[str],
        rules_triggered: List[Dict[str, Any]],
        risk_level: RiskLevel
    ) -> str:
        """Generate technical explanation with implementation details."""
        details = [
            f"DECISION: {decision.value}",
            f"RISK_LEVEL: {risk_level.value}",
            f"POLICIES_APPLIED: {policies_applied}",
            f"RULES_TRIGGERED: {len(rules_triggered)}",
            ""
        ]
        
        if rules_triggered:
            details.append("RULE_DETAILS:")
            for i, rule in enumerate(rules_triggered, 1):
                details.append(f"  Rule {i}:")
                details.append(f"    ID: {rule.get('rule_id', 'N/A')}")
                details.append(f"    Name: {rule.get('name', 'N/A')}")
                details.append(f"    Type: {rule.get('policy_type', 'N/A')}")
                details.append(f"    Action: {rule.get('action', 'N/A')}")
                details.append(f"    Priority: {rule.get('priority', 'N/A')}")
                if "conditions" in rule:
                    details.append(f"    Conditions: {rule['conditions']}")
        
        return "\n".join(details)
    
    def _generate_regulatory_details(
        self,
        decision: DecisionType,
        policies_applied: List[str],
        rules_triggered: List[Dict[str, Any]]
    ) -> str:
        """Generate regulatory-focused explanation."""
        details = [
            f"Governance Decision: {decision.value}",
            "",
            "Regulatory Compliance:",
        ]
        
        # Extract compliance frameworks
        frameworks = set()
        for rule in rules_triggered:
            if "compliance_frameworks" in rule:
                frameworks.update(rule["compliance_frameworks"])
        
        if frameworks:
            details.append("Applicable Frameworks:")
            for framework in frameworks:
                details.append(f"  - {framework}")
        else:
            details.append("  No specific frameworks triggered")
        
        return "\n".join(details)
    
    async def _generate_reasoning_steps(
        self,
        decision: DecisionType,
        rules_triggered: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Generate step-by-step reasoning.
        
        Args:
            decision: Decision made
            rules_triggered: Rules triggered
            
        Returns:
            List of reasoning steps
        """
        steps = [
            "Request received and governance evaluation initiated",
            f"Evaluated {len(rules_triggered)} applicable policies"
        ]
        
        for rule in rules_triggered:
            rule_name = rule.get("name", "Unknown rule")
            action = rule.get("action", "Unknown action")
            steps.append(f"Policy '{rule_name}' triggered → Action: {action}")
        
        steps.append(f"Final decision reached: {decision.value}")
        
        return steps
    
    def _identify_factors(
        self,
        rules_triggered: List[Dict[str, Any]]
    ) -> tuple[List[str], List[str]]:
        """
        Identify primary and secondary factors in decision.
        
        Args:
            rules_triggered: Rules triggered
            
        Returns:
            Tuple of (primary_factors, secondary_factors)
        """
        primary_factors = []
        secondary_factors = []
        
        # High priority rules are primary factors
        for rule in rules_triggered:
            rule_name = rule.get("name", "Unknown")
            priority = rule.get("priority", 0)
            
            if priority >= 150:
                primary_factors.append(rule_name)
            else:
                secondary_factors.append(rule_name)
        
        return primary_factors, secondary_factors
    
    async def _generate_counterfactuals(
        self,
        decision: DecisionType,
        request_data: Dict[str, Any],
        rules_triggered: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Generate counterfactual scenarios.
        
        Args:
            decision: Decision made
            request_data: Request data
            rules_triggered: Rules triggered
            
        Returns:
            List of counterfactual scenarios
        """
        counterfactuals = []
        
        if decision == DecisionType.DENY:
            counterfactuals.append(
                "If the request did not contain policy violations, it would have been ALLOWED"
            )
            
            for rule in rules_triggered:
                rule_name = rule.get("name", "Unknown")
                counterfactuals.append(
                    f"If policy '{rule_name}' was not triggered, the request might have been allowed"
                )
        
        elif decision == DecisionType.ALLOW:
            if rules_triggered:
                counterfactuals.append(
                    f"If any of the {len(rules_triggered)} evaluated policies had triggered violations, "
                    "the request would have been DENIED or flagged for REVIEW"
                )
        
        return counterfactuals
    
    async def get_explanation(
        self,
        explanation_id: str
    ) -> Optional[Explanation]:
        """
        Get explanation by ID.
        
        Args:
            explanation_id: Explanation ID
            
        Returns:
            Explanation or None
        """
        async with self._lock:
            return self._explanations.get(explanation_id)
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get explainability engine statistics.
        
        Returns:
            Dictionary with statistics
        """
        return {
            "total_explanations_generated": len(self._explanations),
            "default_method": self._default_method.value,
            "counterfactuals_enabled": self._generate_counterfactuals
        }
