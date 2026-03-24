"""
Test Suite for Decision Narration System

Comprehensive tests for decision_core.py and narrator.py
"""

import pytest
import json
from datetime import datetime
from typing import Dict, Any

from explainability.decision_core import (
    DecisionExplainer,
    DecisionPath,
    Alternative,
    ConfidenceScore,
    RiskFlag,
    Evidence,
    ReasoningStep,
    ConfidenceLevel,
    UncertaintyType,
    RiskLevel,
    RiskCategory,
    RejectionReason
)
from explainability.narrator import ExplanationNarrator, StructuredExplainer


class TestConfidenceScore:
    """Test ConfidenceScore class"""
    
    def test_confidence_creation(self):
        """Test basic confidence score creation"""
        conf = ConfidenceScore(
            value=0.85,
            level=ConfidenceLevel.HIGH,
            uncertainties={UncertaintyType.DATA: 0.10},
            lower_bound=0.75,
            upper_bound=0.95
        )
        assert conf.value == 0.85
        assert conf.level == ConfidenceLevel.HIGH
        assert conf.uncertainties[UncertaintyType.DATA] == 0.10
    
    def test_confidence_validation(self):
        """Test confidence value validation"""
        with pytest.raises(ValueError):
            ConfidenceScore(value=1.5, level=ConfidenceLevel.HIGH)
        
        with pytest.raises(ValueError):
            ConfidenceScore(value=-0.1, level=ConfidenceLevel.LOW)
    
    def test_confidence_bounds(self):
        """Test confidence bounds validation"""
        with pytest.raises(ValueError):
            ConfidenceScore(
                value=0.8,
                level=ConfidenceLevel.HIGH,
                lower_bound=0.9,  # Invalid: lower > value
                upper_bound=0.95
            )
    
    def test_total_uncertainty(self):
        """Test total uncertainty calculation"""
        conf = ConfidenceScore(
            value=0.85,
            level=ConfidenceLevel.HIGH,
            uncertainties={
                UncertaintyType.DATA: 0.05,
                UncertaintyType.MODEL: 0.03,
                UncertaintyType.EPISTEMIC: 0.02
            }
        )
        assert conf.get_total_uncertainty() == 0.10
    
    def test_uncertainty_breakdown(self):
        """Test uncertainty breakdown formatting"""
        conf = ConfidenceScore(
            value=0.85,
            level=ConfidenceLevel.HIGH,
            uncertainties={
                UncertaintyType.DATA: 0.05,
                UncertaintyType.MODEL: 0.03
            }
        )
        breakdown = conf.get_uncertainty_breakdown()
        assert "Data quality" in breakdown
        assert "5.0%" in breakdown


class TestRiskFlag:
    """Test RiskFlag class"""
    
    def test_risk_creation(self):
        """Test basic risk flag creation"""
        risk = RiskFlag(
            risk_id="risk_001",
            category=RiskCategory.SAFETY,
            level=RiskLevel.HIGH,
            description="Safety concern identified",
            likelihood=0.7,
            severity=0.8
        )
        assert risk.risk_id == "risk_001"
        assert risk.category == RiskCategory.SAFETY
        assert risk.level == RiskLevel.HIGH
    
    def test_risk_score_calculation(self):
        """Test risk score calculation"""
        risk = RiskFlag(
            risk_id="risk_001",
            category=RiskCategory.SAFETY,
            level=RiskLevel.HIGH,
            description="Test risk",
            likelihood=0.5,
            severity=0.8
        )
        assert risk.get_risk_score() == 0.4  # 0.5 * 0.8
    
    def test_risk_validation(self):
        """Test risk probability validation"""
        with pytest.raises(ValueError):
            RiskFlag(
                risk_id="risk_001",
                category=RiskCategory.SAFETY,
                level=RiskLevel.HIGH,
                description="Test",
                likelihood=1.5,  # Invalid
                severity=0.8
            )


class TestAlternative:
    """Test Alternative class"""
    
    def test_alternative_creation(self):
        """Test alternative creation"""
        alt = Alternative(
            alternative_id="alt_001",
            description="Alternative path",
            rejection_reason=RejectionReason.LOWER_CONFIDENCE,
            rejection_explanation="Lower confidence than chosen path",
            closeness_score=0.6
        )
        assert alt.alternative_id == "alt_001"
        assert alt.rejection_reason == RejectionReason.LOWER_CONFIDENCE
        assert alt.closeness_score == 0.6
    
    def test_alternative_with_procons(self):
        """Test alternative with pros/cons"""
        alt = Alternative(
            alternative_id="alt_001",
            description="Alternative",
            rejection_reason=RejectionReason.HIGHER_RISK,
            pros=["Pro 1", "Pro 2"],
            cons=["Con 1", "Con 2", "Con 3"]
        )
        assert len(alt.pros) == 2
        assert len(alt.cons) == 3


class TestDecisionPath:
    """Test DecisionPath class"""
    
    def test_decision_path_creation(self):
        """Test basic decision path creation"""
        path = DecisionPath(
            decision_id="dec_001",
            decision_type="classification",
            decision="Class A",
            primary_reasoning="Strong evidence supports Class A"
        )
        assert path.decision_id == "dec_001"
        assert path.decision == "Class A"
        assert path.timestamp is not None
    
    def test_decision_path_with_reasoning(self):
        """Test decision path with reasoning steps"""
        step = ReasoningStep(
            step_id="step_1",
            description="Analyze features",
            reasoning="Features indicate Class A",
            input_state={"feature1": 0.8},
            output_state={"prediction": "A"}
        )
        
        path = DecisionPath(
            decision_id="dec_001",
            decision_type="classification",
            decision="Class A",
            primary_reasoning="Test",
            reasoning_steps=[step]
        )
        assert len(path.reasoning_steps) == 1
        assert path.reasoning_steps[0].step_id == "step_1"
    
    def test_decision_summary(self):
        """Test decision summary generation"""
        path = DecisionPath(
            decision_id="dec_001",
            decision_type="classification",
            decision="Class A",
            primary_reasoning="Strong evidence",
            confidence_score=ConfidenceScore(value=0.9, level=ConfidenceLevel.VERY_HIGH)
        )
        summary = path.get_summary()
        assert "dec_001" in summary
        assert "Class A" in summary
        assert "Very High" in summary


class TestDecisionExplainer:
    """Test DecisionExplainer orchestration"""
    
    def test_explainer_initialization(self):
        """Test explainer initialization"""
        explainer = DecisionExplainer(enable_detailed_tracking=True)
        assert explainer.enable_detailed_tracking is True
    
    def test_begin_decision(self):
        """Test beginning a decision"""
        explainer = DecisionExplainer()
        decision = explainer.begin_decision(
            decision_id="test_001",
            decision_type="test",
            context={"key": "value"}
        )
        assert decision.decision_id == "test_001"
        assert decision.context["key"] == "value"
    
    def test_add_reasoning_step(self):
        """Test adding reasoning steps"""
        explainer = DecisionExplainer()
        decision = explainer.begin_decision("test_001", "test")
        
        explainer.add_reasoning_step(
            step_id="step_1",
            description="Test step",
            reasoning="Test reasoning"
        )
        
        assert len(explainer._current_decision.reasoning_steps) == 1
    
    def test_add_evidence(self):
        """Test adding evidence"""
        explainer = DecisionExplainer()
        decision = explainer.begin_decision("test_001", "test")
        
        evidence = Evidence(
            evidence_id="ev_001",
            source="test_source",
            content="test content",
            relevance_score=0.9
        )
        explainer.add_evidence(evidence)
        
        assert len(explainer._current_decision.evidence) == 1
    
    def test_set_confidence(self):
        """Test setting confidence"""
        explainer = DecisionExplainer()
        decision = explainer.begin_decision("test_001", "test")
        
        confidence = ConfidenceScore(value=0.85, level=ConfidenceLevel.HIGH)
        explainer.set_confidence(confidence)
        
        assert explainer._current_decision.confidence_score.value == 0.85
    
    def test_add_alternative(self):
        """Test adding alternatives"""
        explainer = DecisionExplainer()
        decision = explainer.begin_decision("test_001", "test")
        
        alt = Alternative(
            alternative_id="alt_001",
            description="Alternative",
            rejection_reason=RejectionReason.LOWER_CONFIDENCE
        )
        explainer.add_alternative(alt)
        
        assert len(explainer._current_decision.alternatives) == 1
    
    def test_add_risk(self):
        """Test adding risk flags"""
        explainer = DecisionExplainer()
        decision = explainer.begin_decision("test_001", "test")
        
        risk = RiskFlag(
            risk_id="risk_001",
            category=RiskCategory.SAFETY,
            level=RiskLevel.HIGH,
            description="Test risk"
        )
        explainer.add_risk(risk)
        
        assert len(explainer._current_decision.risks) == 1
    
    def test_finalize_decision(self):
        """Test finalizing decision"""
        explainer = DecisionExplainer()
        explainer.begin_decision("test_001", "test")
        
        final = explainer.finalize_decision(
            decision="Final choice",
            primary_reasoning="Test reasoning",
            decision_drivers=["Driver 1", "Driver 2"]
        )
        
        assert final.decision == "Final choice"
        assert len(final.decision_drivers) == 2
    
    def test_finalize_without_begin_raises_error(self):
        """Test that finalize without begin raises error"""
        explainer = DecisionExplainer()
        
        with pytest.raises(RuntimeError):
            explainer.finalize_decision(
                decision="Test",
                primary_reasoning="Test"
            )


class TestExplanationNarrator:
    """Test ExplanationNarrator class"""
    
    def setup_method(self):
        """Setup test decision path"""
        self.decision = DecisionPath(
            decision_id="test_001",
            decision_type="classification",
            decision="Option A",
            primary_reasoning="Strong evidence supports Option A",
            confidence_score=ConfidenceScore(
                value=0.85,
                level=ConfidenceLevel.HIGH,
                uncertainties={UncertaintyType.DATA: 0.10}
            ),
            reasoning_steps=[
                ReasoningStep(
                    step_id="step_1",
                    description="Analyze input",
                    reasoning="Input features indicate Option A"
                )
            ],
            alternatives=[
                Alternative(
                    alternative_id="alt_001",
                    description="Option B",
                    rejection_reason=RejectionReason.LOWER_CONFIDENCE,
                    rejection_explanation="Lower confidence than Option A"
                )
            ],
            risks=[
                RiskFlag(
                    risk_id="risk_001",
                    category=RiskCategory.ACCURACY,
                    level=RiskLevel.MEDIUM,
                    description="Some uncertainty in input data"
                )
            ]
        )
    
    def test_narrator_initialization(self):
        """Test narrator initialization"""
        narrator = ExplanationNarrator(verbosity="standard")
        assert narrator.verbosity == "standard"
    
    def test_narrate_full_decision(self):
        """Test full decision narration"""
        narrator = ExplanationNarrator(verbosity="standard")
        narrative = narrator.narrate_full_decision(self.decision)
        
        assert "Option A" in narrative
        assert "HIGH" in narrative
        assert "Option B" in narrative
        assert len(narrative) > 100
    
    def test_narrate_brief_summary(self):
        """Test brief summary"""
        narrator = ExplanationNarrator(verbosity="brief")
        summary = narrator.narrate_brief_summary(self.decision)
        
        assert "Option A" in summary
        assert len(summary) < 500  # Brief should be short
    
    def test_narrate_confidence(self):
        """Test confidence narration"""
        narrator = ExplanationNarrator()
        confidence_text = narrator._narrate_confidence(self.decision)
        
        assert "HIGH" in confidence_text
        assert "85%" in confidence_text
    
    def test_narrate_alternatives(self):
        """Test alternatives narration"""
        narrator = ExplanationNarrator()
        alt_text = narrator._narrate_alternatives(self.decision)
        
        assert "Option B" in alt_text
        assert "rejected" in alt_text.lower()
    
    def test_narrate_risks(self):
        """Test risks narration"""
        narrator = ExplanationNarrator()
        risk_text = narrator._narrate_risks(self.decision)
        
        assert "MEDIUM" in risk_text
        assert "uncertainty" in risk_text.lower()
    
    def test_different_verbosity_levels(self):
        """Test different verbosity levels produce different outputs"""
        brief = ExplanationNarrator(verbosity="brief")
        standard = ExplanationNarrator(verbosity="standard")
        detailed = ExplanationNarrator(verbosity="detailed")
        
        brief_text = brief.narrate_full_decision(self.decision)
        standard_text = standard.narrate_full_decision(self.decision)
        detailed_text = detailed.narrate_full_decision(self.decision)
        
        # Detailed should be longest
        assert len(detailed_text) >= len(standard_text) >= len(brief_text)
    
    def test_narrate_comparison(self):
        """Test decision comparison"""
        narrator = ExplanationNarrator()
        alt = self.decision.alternatives[0]
        
        comparison = narrator.narrate_comparison(self.decision, alt)
        
        assert "Option A" in comparison
        assert "Option B" in comparison
        assert "CHOSEN" in comparison
        assert "REJECTED" in comparison


class TestStructuredExplainer:
    """Test StructuredExplainer class"""
    
    def setup_method(self):
        """Setup test decision"""
        self.decision = DecisionPath(
            decision_id="test_001",
            decision_type="test",
            decision="Test decision",
            primary_reasoning="Test reasoning",
            confidence_score=ConfidenceScore(value=0.8, level=ConfidenceLevel.HIGH)
        )
    
    def test_explain_as_json(self):
        """Test JSON explanation"""
        json_output = StructuredExplainer.explain_as_json(self.decision)
        
        assert json_output["decision_id"] == "test_001"
        assert json_output["decision"] == "Test decision"
        assert "confidence" in json_output
    
    def test_explain_confidence(self):
        """Test confidence explanation in JSON"""
        conf_output = StructuredExplainer.explain_confidence(self.decision.confidence_score)
        
        assert conf_output["value"] == 0.8
        assert conf_output["level"] == "HIGH"
    
    def test_explain_risks(self):
        """Test risks explanation in JSON"""
        self.decision.risks = [
            RiskFlag(
                risk_id="risk_001",
                category=RiskCategory.SAFETY,
                level=RiskLevel.HIGH,
                description="Test risk"
            )
        ]
        
        risks_output = StructuredExplainer.explain_risks(self.decision.risks)
        
        assert len(risks_output) == 1
        assert risks_output[0]["risk_id"] == "risk_001"
    
    def test_json_serializable(self):
        """Test that output is JSON serializable"""
        json_output = StructuredExplainer.explain_as_json(self.decision)
        
        # Should not raise exception
        json_str = json.dumps(json_output)
        assert len(json_str) > 0


class TestIntegration:
    """Integration tests for complete workflows"""
    
    def test_complete_decision_workflow(self):
        """Test complete decision-making workflow"""
        # Create explainer
        explainer = DecisionExplainer(enable_detailed_tracking=True)
        
        # Begin decision
        decision = explainer.begin_decision(
            decision_id="int_001",
            decision_type="test",
            context={"test": True}
        )
        
        # Add reasoning
        explainer.add_reasoning_step(
            step_id="step_1",
            description="Step 1",
            reasoning="Reasoning for step 1"
        )
        
        # Add evidence
        explainer.add_evidence(Evidence(
            evidence_id="ev_001",
            source="test",
            content="test evidence",
            relevance_score=0.9
        ))
        
        # Set confidence
        explainer.set_confidence(ConfidenceScore(
            value=0.85,
            level=ConfidenceLevel.HIGH
        ))
        
        # Add alternative
        explainer.add_alternative(Alternative(
            alternative_id="alt_001",
            description="Alternative",
            rejection_reason=RejectionReason.LOWER_CONFIDENCE
        ))
        
        # Add risk
        explainer.add_risk(RiskFlag(
            risk_id="risk_001",
            category=RiskCategory.ACCURACY,
            level=RiskLevel.LOW,
            description="Minor risk"
        ))
        
        # Finalize
        final = explainer.finalize_decision(
            decision="Final decision",
            primary_reasoning="Complete reasoning"
        )
        
        # Verify complete decision
        assert final.decision == "Final decision"
        assert len(final.reasoning_steps) == 1
        assert len(final.evidence) == 1
        assert final.confidence_score.value == 0.85
        assert len(final.alternatives) == 1
        assert len(final.risks) == 1
    
    def test_narration_workflow(self):
        """Test complete narration workflow"""
        # Create decision
        explainer = DecisionExplainer()
        explainer.begin_decision("nar_001", "test")
        explainer.set_confidence(ConfidenceScore(value=0.8, level=ConfidenceLevel.HIGH))
        decision = explainer.finalize_decision(
            decision="Test decision",
            primary_reasoning="Test reasoning"
        )
        
        # Create narrator
        narrator = ExplanationNarrator(verbosity="standard")
        
        # Generate all narrative types
        full = narrator.narrate_full_decision(decision)
        brief = narrator.narrate_brief_summary(decision)
        
        # Verify outputs
        assert len(full) > 0
        assert len(brief) > 0
        assert "Test decision" in full
        assert "Test decision" in brief
    
    def test_structured_explanation_workflow(self):
        """Test structured explanation workflow"""
        # Create decision
        explainer = DecisionExplainer()
        explainer.begin_decision("struct_001", "test")
        explainer.set_confidence(ConfidenceScore(value=0.75, level=ConfidenceLevel.MODERATE))
        decision = explainer.finalize_decision(
            decision="Structured test",
            primary_reasoning="Structured reasoning"
        )
        
        # Generate structured explanation
        structured = StructuredExplainer.explain_as_json(decision)
        
        # Verify structure
        assert "decision_id" in structured
        assert "decision" in structured
        assert "confidence" in structured
        
        # Verify JSON serializable
        json_str = json.dumps(structured)
        assert len(json_str) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
