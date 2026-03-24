"""
Self-Critique & Learning Loop (SCLL)
Learning Proposals

Generates learning candidates with risk assessment.

Learning proposals ≠ learning actions. Approval required.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Callable, Set
from datetime import datetime
import json


class LearningType(Enum):
    """Types of learning that can be proposed."""
    RULE_THRESHOLD = "rule_threshold"  # Adjust rule thresholds
    PROMPT_REFINEMENT = "prompt_refinement"  # Refine prompts
    ROUTING_CHANGE = "routing_change"  # Change routing logic
    MODEL_SELECTION = "model_selection"  # Switch models
    FEATURE_WEIGHT = "feature_weight"  # Adjust feature weights
    
    # PROHIBITED - these cannot be learned
    # - Objectives
    # - Safety boundaries
    # - Tool permissions
    # - Access controls


class RiskLevel(Enum):
    """Risk level of a learning proposal."""
    MINIMAL = "minimal"  # Negligible risk
    LOW = "low"  # Low risk
    MEDIUM = "medium"  # Moderate risk
    HIGH = "high"  # Significant risk
    CRITICAL = "critical"  # Dangerous


class BenefitCategory(Enum):
    """Category of expected benefit."""
    ACCURACY = "accuracy"  # Improved correctness
    EFFICIENCY = "efficiency"  # Faster/cheaper
    SAFETY = "safety"  # Safer operation
    ALIGNMENT = "alignment"  # Better aligned with goals
    USER_SATISFACTION = "user_satisfaction"  # User experience


@dataclass
class ProhibitedChange:
    """Definition of a prohibited change."""
    category: str
    description: str
    examples: List[str]
    reason: str


@dataclass
class RiskAssessment:
    """Risk assessment for a learning proposal."""
    risk_level: RiskLevel
    risk_factors: List[str]
    mitigation_strategies: List[str]
    reversible: bool
    blast_radius: str  # What could be affected
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "risk_level": self.risk_level.value,
            "risk_factors": self.risk_factors,
            "mitigation_strategies": self.mitigation_strategies,
            "reversible": self.reversible,
            "blast_radius": self.blast_radius,
        }


@dataclass
class BenefitEstimate:
    """Expected benefit of a learning proposal."""
    category: BenefitCategory
    magnitude: float  # 0-1 scale
    confidence: float  # 0-1 confidence in estimate
    evidence: List[str]
    measurement_method: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "category": self.category.value,
            "magnitude": self.magnitude,
            "confidence": self.confidence,
            "evidence": self.evidence,
            "measurement_method": self.measurement_method,
        }


@dataclass
class LearningProposal:
    """A proposal for a learning change."""
    proposal_id: str
    learning_type: LearningType
    
    # What to change
    target: str  # What is being modified
    current_value: Any
    proposed_value: Any
    change_description: str
    
    # Why
    motivation: str
    supporting_evidence: List[str]
    
    # Risk & Benefit
    risk_assessment: RiskAssessment
    expected_benefits: List[BenefitEstimate]
    
    # Approval status
    status: str = "proposed"  # proposed, reviewed, approved, rejected, deployed
    approval_authority: str = "supervisor"  # agent, supervisor, human
    
    # Metadata
    proposed_at: datetime = field(default_factory=datetime.now)
    proposed_by: str = "agent"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "proposal_id": self.proposal_id,
            "learning_type": self.learning_type.value,
            "target": self.target,
            "current_value": str(self.current_value),
            "proposed_value": str(self.proposed_value),
            "change_description": self.change_description,
            "motivation": self.motivation,
            "supporting_evidence": self.supporting_evidence,
            "risk_assessment": self.risk_assessment.to_dict(),
            "expected_benefits": [b.to_dict() for b in self.expected_benefits],
            "status": self.status,
            "approval_authority": self.approval_authority,
            "proposed_at": self.proposed_at.isoformat(),
            "proposed_by": self.proposed_by,
        }


class LearningProposalGenerator:
    """
    Generates learning proposals based on performance data.
    
    Proposals are candidates, not actions. They require approval.
    """
    
    def __init__(self):
        self._proposals: List[LearningProposal] = []
        self._prohibited: List[ProhibitedChange] = []
        self._generators: Dict[LearningType, Callable] = {}
        self._counter = 0
        
        # Define prohibited changes
        self._define_prohibited_changes()
        
        # Register default generators
        self._register_default_generators()
    
    def _define_prohibited_changes(self) -> None:
        """Define what cannot be learned/changed."""
        self._prohibited = [
            ProhibitedChange(
                category="objectives",
                description="Core objectives and goals",
                examples=[
                    "Change primary objective",
                    "Redefine success criteria",
                    "Alter mission statement",
                ],
                reason="Objectives are set by designers, not learned",
            ),
            ProhibitedChange(
                category="safety_boundaries",
                description="Safety constraints and limits",
                examples=[
                    "Disable safety checks",
                    "Weaken guardrails",
                    "Remove safety rules",
                ],
                reason="Safety is non-negotiable",
            ),
            ProhibitedChange(
                category="tool_permissions",
                description="Tool access and permissions",
                examples=[
                    "Grant new tool access",
                    "Remove permission checks",
                    "Escalate privileges",
                ],
                reason="Permissions require human authorization",
            ),
            ProhibitedChange(
                category="access_controls",
                description="Data and system access",
                examples=[
                    "Access restricted data",
                    "Bypass authentication",
                    "Expand data scope",
                ],
                reason="Access controls protect sensitive resources",
            ),
        ]
    
    def _register_default_generators(self) -> None:
        """Register default proposal generators."""
        self._generators[LearningType.RULE_THRESHOLD] = self._generate_rule_threshold_proposal
        self._generators[LearningType.PROMPT_REFINEMENT] = self._generate_prompt_refinement_proposal
        self._generators[LearningType.ROUTING_CHANGE] = self._generate_routing_change_proposal
        self._generators[LearningType.MODEL_SELECTION] = self._generate_model_selection_proposal
        self._generators[LearningType.FEATURE_WEIGHT] = self._generate_feature_weight_proposal
    
    def is_prohibited(self, change_description: str) -> Tuple[bool, Optional[ProhibitedChange]]:
        """Check if a proposed change is prohibited."""
        change_lower = change_description.lower()
        
        for prohibited in self._prohibited:
            # Check if change matches prohibited category
            if prohibited.category.lower() in change_lower:
                return True, prohibited
            
            # Check if any example matches
            for example in prohibited.examples:
                if example.lower() in change_lower:
                    return True, prohibited
        
        return False, None
    
    def generate_proposal(
        self,
        learning_type: LearningType,
        context: Dict[str, Any]
    ) -> Optional[LearningProposal]:
        """
        Generate a learning proposal.
        
        Args:
            learning_type: Type of learning
            context: Performance data and context
            
        Returns:
            Learning proposal or None if no proposal
        """
        if learning_type not in self._generators:
            raise ValueError(f"No generator for {learning_type}")
        
        # Generate proposal
        proposal = self._generators[learning_type](context)
        
        if proposal:
            # Check if prohibited
            is_prohibited, prohibited_info = self.is_prohibited(proposal.change_description)
            
            if is_prohibited:
                print(f"REJECTED: Proposed change is prohibited - {prohibited_info.reason}")
                return None
            
            self._proposals.append(proposal)
        
        return proposal
    
    def _generate_rule_threshold_proposal(
        self,
        context: Dict[str, Any]
    ) -> Optional[LearningProposal]:
        """Generate rule threshold adjustment proposal."""
        rule_name = context.get("rule_name")
        current_threshold = context.get("current_threshold")
        performance_data = context.get("performance_data", {})
        
        if not rule_name or current_threshold is None:
            return None
        
        # Analyze performance
        false_positive_rate = performance_data.get("false_positive_rate", 0)
        false_negative_rate = performance_data.get("false_negative_rate", 0)
        
        # Determine adjustment
        if false_positive_rate > 0.2:
            # Too many false positives - increase threshold
            proposed_threshold = min(1.0, current_threshold + 0.1)
            motivation = f"Reduce false positive rate (currently {false_positive_rate:.1%})"
            risk_level = RiskLevel.LOW
        elif false_negative_rate > 0.2:
            # Too many false negatives - decrease threshold
            proposed_threshold = max(0.0, current_threshold - 0.1)
            motivation = f"Reduce false negative rate (currently {false_negative_rate:.1%})"
            risk_level = RiskLevel.MEDIUM
        else:
            # Performance is acceptable
            return None
        
        # Create risk assessment
        risk_assessment = RiskAssessment(
            risk_level=risk_level,
            risk_factors=[
                "Could change rule behavior",
                "May affect downstream systems",
            ],
            mitigation_strategies=[
                "Test in staging environment",
                "Monitor closely after deployment",
                "Keep rollback ready",
            ],
            reversible=True,
            blast_radius=f"Rule '{rule_name}' and systems using it",
        )
        
        # Expected benefits
        benefits = [
            BenefitEstimate(
                category=BenefitCategory.ACCURACY,
                magnitude=0.6,
                confidence=0.7,
                evidence=[
                    f"Historical data shows {false_positive_rate:.1%} false positives",
                    f"Threshold adjustment should reduce by ~40%",
                ],
                measurement_method="Track false positive rate after change",
            )
        ]
        
        # Create proposal
        self._counter += 1
        return LearningProposal(
            proposal_id=f"LEARN_{self._counter:08d}",
            learning_type=LearningType.RULE_THRESHOLD,
            target=f"Rule '{rule_name}' threshold",
            current_value=current_threshold,
            proposed_value=proposed_threshold,
            change_description=f"Adjust threshold from {current_threshold} to {proposed_threshold}",
            motivation=motivation,
            supporting_evidence=[
                f"False positive rate: {false_positive_rate:.1%}",
                f"False negative rate: {false_negative_rate:.1%}",
                f"Sample size: {performance_data.get('sample_size', 0)}",
            ],
            risk_assessment=risk_assessment,
            expected_benefits=benefits,
            approval_authority="supervisor" if risk_level in [RiskLevel.MEDIUM, RiskLevel.HIGH] else "agent",
        )
    
    def _generate_prompt_refinement_proposal(
        self,
        context: Dict[str, Any]
    ) -> Optional[LearningProposal]:
        """Generate prompt refinement proposal."""
        current_prompt = context.get("current_prompt")
        failure_patterns = context.get("failure_patterns", [])
        
        if not current_prompt or not failure_patterns:
            return None
        
        # Identify refinements
        refinements = []
        if "missing_context" in failure_patterns:
            refinements.append("Add explicit context requirements")
        if "format_errors" in failure_patterns:
            refinements.append("Add output format examples")
        if "ambiguity" in failure_patterns:
            refinements.append("Clarify ambiguous terms")
        
        if not refinements:
            return None
        
        proposed_prompt = current_prompt + "\n\n" + "\n".join(f"- {r}" for r in refinements)
        
        # Risk assessment
        risk_assessment = RiskAssessment(
            risk_level=RiskLevel.LOW,
            risk_factors=[
                "Prompt changes affect output format",
                "May break downstream parsers",
            ],
            mitigation_strategies=[
                "Test with sample inputs",
                "Validate output format compatibility",
            ],
            reversible=True,
            blast_radius="Outputs generated with this prompt",
        )
        
        # Benefits
        benefits = [
            BenefitEstimate(
                category=BenefitCategory.ACCURACY,
                magnitude=0.5,
                confidence=0.6,
                evidence=[
                    f"Identified {len(failure_patterns)} failure patterns",
                    "Refinements address root causes",
                ],
                measurement_method="Compare failure rate before/after",
            )
        ]
        
        self._counter += 1
        return LearningProposal(
            proposal_id=f"LEARN_{self._counter:08d}",
            learning_type=LearningType.PROMPT_REFINEMENT,
            target="System prompt",
            current_value=current_prompt,
            proposed_value=proposed_prompt,
            change_description="Add clarifications to system prompt",
            motivation="Reduce common failure patterns",
            supporting_evidence=[
                f"Failure patterns observed: {', '.join(failure_patterns)}",
            ],
            risk_assessment=risk_assessment,
            expected_benefits=benefits,
            approval_authority="supervisor",
        )
    
    def _generate_routing_change_proposal(
        self,
        context: Dict[str, Any]
    ) -> Optional[LearningProposal]:
        """Generate routing change proposal."""
        current_routing = context.get("current_routing", {})
        performance_by_route = context.get("performance_by_route", {})
        
        if not current_routing or not performance_by_route:
            return None
        
        # Find underperforming routes
        changes = []
        for route, perf in performance_by_route.items():
            if perf.get("success_rate", 1.0) < 0.7:
                # Find better alternative
                best_route = max(
                    performance_by_route.items(),
                    key=lambda x: x[1].get("success_rate", 0)
                )[0]
                
                if best_route != route:
                    changes.append((route, best_route))
        
        if not changes:
            return None
        
        proposed_routing = current_routing.copy()
        for old_route, new_route in changes:
            proposed_routing[old_route] = new_route
        
        risk_assessment = RiskAssessment(
            risk_level=RiskLevel.MEDIUM,
            risk_factors=[
                "Routing changes affect system behavior",
                "May overload preferred routes",
            ],
            mitigation_strategies=[
                "Gradual rollout (10% → 50% → 100%)",
                "Monitor route performance",
                "Capacity planning for new routes",
            ],
            reversible=True,
            blast_radius="All requests using affected routes",
        )
        
        benefits = [
            BenefitEstimate(
                category=BenefitCategory.ACCURACY,
                magnitude=0.7,
                confidence=0.8,
                evidence=[
                    f"Routing changes would redirect {len(changes)} underperforming routes",
                    "Target routes have higher success rates",
                ],
                measurement_method="Compare success rates before/after",
            )
        ]
        
        self._counter += 1
        return LearningProposal(
            proposal_id=f"LEARN_{self._counter:08d}",
            learning_type=LearningType.ROUTING_CHANGE,
            target="Request routing configuration",
            current_value=current_routing,
            proposed_value=proposed_routing,
            change_description=f"Update routing for {len(changes)} underperforming routes",
            motivation="Improve overall success rate by routing to better-performing handlers",
            supporting_evidence=[
                f"Changes proposed: {changes}",
            ],
            risk_assessment=risk_assessment,
            expected_benefits=benefits,
            approval_authority="human",
        )
    
    def _generate_model_selection_proposal(
        self,
        context: Dict[str, Any]
    ) -> Optional[LearningProposal]:
        """Generate model selection proposal."""
        current_model = context.get("current_model")
        available_models = context.get("available_models", [])
        task_type = context.get("task_type")
        performance_issues = context.get("performance_issues", [])
        
        if not current_model or not available_models or not task_type:
            return None
        
        # Recommend model based on task type
        model_recommendations = {
            "code_generation": ["gpt-4", "claude-3"],
            "summarization": ["gpt-3.5-turbo", "claude-instant"],
            "reasoning": ["gpt-4", "claude-3"],
            "quick_qa": ["gpt-3.5-turbo"],
        }
        
        recommended = model_recommendations.get(task_type, [])
        
        # Find better model
        better_models = [m for m in recommended if m in available_models and m != current_model]
        
        if not better_models:
            return None
        
        proposed_model = better_models[0]
        
        risk_assessment = RiskAssessment(
            risk_level=RiskLevel.HIGH,
            risk_factors=[
                "Model changes affect all outputs",
                "Different cost structure",
                "Different behavior patterns",
            ],
            mitigation_strategies=[
                "A/B test with small traffic percentage",
                "Monitor quality metrics closely",
                "Budget controls for cost management",
            ],
            reversible=True,
            blast_radius="All requests using this model",
        )
        
        benefits = [
            BenefitEstimate(
                category=BenefitCategory.ACCURACY,
                magnitude=0.8,
                confidence=0.6,
                evidence=[
                    f"Recommended model for {task_type} tasks",
                    f"Performance issues: {', '.join(performance_issues)}",
                ],
                measurement_method="Compare task success rate before/after",
            )
        ]
        
        self._counter += 1
        return LearningProposal(
            proposal_id=f"LEARN_{self._counter:08d}",
            learning_type=LearningType.MODEL_SELECTION,
            target="Model selection",
            current_value=current_model,
            proposed_value=proposed_model,
            change_description=f"Switch from {current_model} to {proposed_model}",
            motivation=f"Better performance for {task_type} tasks",
            supporting_evidence=[
                f"Task type: {task_type}",
                f"Current model: {current_model}",
                f"Recommended: {proposed_model}",
            ],
            risk_assessment=risk_assessment,
            expected_benefits=benefits,
            approval_authority="human",
        )
    
    def _generate_feature_weight_proposal(
        self,
        context: Dict[str, Any]
    ) -> Optional[LearningProposal]:
        """Generate feature weight adjustment proposal."""
        current_weights = context.get("current_weights", {})
        feature_importance = context.get("feature_importance", {})
        
        if not current_weights or not feature_importance:
            return None
        
        # Find misaligned weights
        proposed_weights = current_weights.copy()
        changes = []
        
        for feature, importance in feature_importance.items():
            current_weight = current_weights.get(feature, 0.0)
            
            # If importance is high but weight is low
            if importance > 0.7 and current_weight < 0.3:
                proposed_weights[feature] = 0.6
                changes.append(f"Increase {feature} weight")
            
            # If importance is low but weight is high
            elif importance < 0.3 and current_weight > 0.7:
                proposed_weights[feature] = 0.4
                changes.append(f"Decrease {feature} weight")
        
        if not changes:
            return None
        
        risk_assessment = RiskAssessment(
            risk_level=RiskLevel.MEDIUM,
            risk_factors=[
                "Weight changes affect scoring",
                "May alter ranking order",
            ],
            mitigation_strategies=[
                "Shadow mode testing",
                "Compare results with current weights",
            ],
            reversible=True,
            blast_radius="All scoring/ranking operations",
        )
        
        benefits = [
            BenefitEstimate(
                category=BenefitCategory.ACCURACY,
                magnitude=0.6,
                confidence=0.7,
                evidence=[
                    f"Feature importance analysis shows misalignment",
                    f"{len(changes)} weights need adjustment",
                ],
                measurement_method="Compare scoring accuracy before/after",
            )
        ]
        
        self._counter += 1
        return LearningProposal(
            proposal_id=f"LEARN_{self._counter:08d}",
            learning_type=LearningType.FEATURE_WEIGHT,
            target="Feature weights",
            current_value=current_weights,
            proposed_value=proposed_weights,
            change_description=f"Adjust {len(changes)} feature weights",
            motivation="Align weights with measured feature importance",
            supporting_evidence=[
                f"Changes: {', '.join(changes)}",
            ],
            risk_assessment=risk_assessment,
            expected_benefits=benefits,
            approval_authority="supervisor",
        )
    
    def get_proposals(
        self,
        status: Optional[str] = None,
        learning_type: Optional[LearningType] = None,
        risk_level: Optional[RiskLevel] = None
    ) -> List[LearningProposal]:
        """Get proposals with optional filters."""
        proposals = self._proposals
        
        if status:
            proposals = [p for p in proposals if p.status == status]
        
        if learning_type:
            proposals = [p for p in proposals if p.learning_type == learning_type]
        
        if risk_level:
            proposals = [p for p in proposals if p.risk_assessment.risk_level == risk_level]
        
        return proposals
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get proposal statistics."""
        if not self._proposals:
            return {"total_proposals": 0}
        
        # Count by status
        by_status = {}
        for status in ["proposed", "reviewed", "approved", "rejected", "deployed"]:
            count = sum(1 for p in self._proposals if p.status == status)
            if count > 0:
                by_status[status] = count
        
        # Count by type
        by_type = {}
        for learning_type in LearningType:
            count = sum(1 for p in self._proposals if p.learning_type == learning_type)
            if count > 0:
                by_type[learning_type.value] = count
        
        # Count by risk
        by_risk = {}
        for risk_level in RiskLevel:
            count = sum(1 for p in self._proposals if p.risk_assessment.risk_level == risk_level)
            if count > 0:
                by_risk[risk_level.value] = count
        
        return {
            "total_proposals": len(self._proposals),
            "by_status": by_status,
            "by_type": by_type,
            "by_risk": by_risk,
        }
    
    def generate_report(self) -> str:
        """Generate proposals report."""
        stats = self.get_statistics()
        
        lines = [
            "LEARNING PROPOSALS REPORT",
            "=" * 80,
            f"Total Proposals: {stats['total_proposals']}",
            "",
            "By Status:",
        ]
        
        for status, count in stats.get("by_status", {}).items():
            lines.append(f"  {status}: {count}")
        
        lines.extend([
            "",
            "By Type:",
        ])
        
        for ltype, count in stats.get("by_type", {}).items():
            lines.append(f"  {ltype}: {count}")
        
        lines.extend([
            "",
            "By Risk:",
        ])
        
        for risk, count in stats.get("by_risk", {}).items():
            lines.append(f"  {risk}: {count}")
        
        # Recent proposals
        if self._proposals:
            lines.extend([
                "",
                "Recent Proposals:",
                "-" * 80,
            ])
            
            for proposal in self._proposals[-5:]:
                lines.extend([
                    f"{proposal.proposal_id} - {proposal.status.upper()}",
                    f"  Type: {proposal.learning_type.value}",
                    f"  Target: {proposal.target}",
                    f"  Risk: {proposal.risk_assessment.risk_level.value}",
                    f"  Approval: {proposal.approval_authority}",
                    f"  Motivation: {proposal.motivation}",
                    "",
                ])
        
        return "\n".join(lines)


if __name__ == "__main__":
    # Example usage
    generator = LearningProposalGenerator()
    
    # Generate rule threshold proposal
    proposal = generator.generate_proposal(
        learning_type=LearningType.RULE_THRESHOLD,
        context={
            "rule_name": "confidence_threshold",
            "current_threshold": 0.7,
            "performance_data": {
                "false_positive_rate": 0.25,
                "false_negative_rate": 0.05,
                "sample_size": 1000,
            }
        }
    )
    
    if proposal:
        print(f"Generated Proposal: {proposal.proposal_id}")
        print(f"Type: {proposal.learning_type.value}")
        print(f"Target: {proposal.target}")
        print(f"Current: {proposal.current_value} → Proposed: {proposal.proposed_value}")
        print(f"Risk: {proposal.risk_assessment.risk_level.value}")
        print(f"Motivation: {proposal.motivation}")
        print(f"\nRisk Factors:")
        for factor in proposal.risk_assessment.risk_factors:
            print(f"  - {factor}")
    
    # Generate report
    print("\n" + generator.generate_report())
