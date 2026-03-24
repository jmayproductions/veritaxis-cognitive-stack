"""
Decision Narration System - Integration Examples

Demonstrates how to use the decision explainability system to create
transparent, human-readable explanations for AI decisions.
"""

import logging
from typing import Dict, Any, List

# Configure logging per JMAY constitution
logging.basicConfig(
    level=logging.INFO,
    format='[%(levelname)s] %(message)s'
)
logger = logging.getLogger(__name__)

# Import decision narration components
try:
    from explainability.decision_core import (
        DecisionExplainer,
        DecisionPath,
        Alternative,
        ConfidenceScore,
        RiskFlag,
        Evidence,
        ConfidenceLevel,
        UncertaintyType,
        RiskLevel,
        RiskCategory,
        RejectionReason
    )
    from explainability.narrator import ExplanationNarrator, StructuredExplainer
    logger.info("[OK] Decision narration components loaded")
except ImportError as e:
    logger.error(f"[ERROR] Failed to import decision narration: {e}")
    raise


def example_medical_diagnosis():
    """
    Example: Medical diagnosis decision with alternatives and risks
    """
    logger.info("\n" + "="*60)
    logger.info("EXAMPLE 1: Medical Diagnosis Decision")
    logger.info("="*60 + "\n")
    
    # Initialize explainer
    explainer = DecisionExplainer(enable_detailed_tracking=True)
    
    # Begin tracking decision
    decision = explainer.begin_decision(
        decision_id="dx_001",
        decision_type="medical_diagnosis",
        context={
            "patient_age": 65,
            "presenting_symptoms": ["chest pain", "shortness of breath"],
            "vital_signs": {"bp": "150/95", "hr": 98, "spo2": 94}
        }
    )
    
    # Add reasoning steps
    explainer.add_reasoning_step(
        step_id="step_1",
        description="Analyze presenting symptoms",
        reasoning="Chest pain with SOB in elderly patient suggests cardiac or pulmonary etiology",
        input_state={"symptoms": ["chest pain", "shortness of breath"]},
        output_state={"differential": ["ACS", "PE", "pneumonia"]}
    )
    
    explainer.add_reasoning_step(
        step_id="step_2",
        description="Review vital signs and risk factors",
        reasoning="Elevated BP, tachycardia, mild hypoxia consistent with cardiac stress",
        input_state={"vital_signs": {"bp": "150/95", "hr": 98}},
        output_state={"primary_concern": "acute_coronary_syndrome"}
    )
    
    # Add evidence
    explainer.add_evidence(Evidence(
        evidence_id="ev_001",
        source="Patient history",
        content="Prior MI 3 years ago, currently on aspirin and statin",
        relevance_score=0.9,
        reliability_score=1.0,
        metadata={"category": "medical_history"}
    ))
    
    explainer.add_evidence(Evidence(
        evidence_id="ev_002",
        source="ECG findings",
        content="ST elevation in leads II, III, aVF",
        relevance_score=1.0,
        reliability_score=0.95,
        metadata={"category": "diagnostic_test"}
    ))
    
    # Set confidence with uncertainty breakdown
    confidence = ConfidenceScore(
        value=0.85,
        level=ConfidenceLevel.HIGH,
        uncertainties={
            UncertaintyType.DATA: 0.05,  # Some test results pending
            UncertaintyType.MODEL: 0.08,  # Model limitations
            UncertaintyType.AMBIGUITY: 0.02  # Some symptom overlap
        },
        lower_bound=0.78,
        upper_bound=0.92,
        confidence_factors={
            "ECG findings strongly suggestive": 0.4,
            "Patient history of CAD": 0.3,
            "Typical symptom presentation": 0.2,
            "Elevated cardiac biomarkers": 0.1
        },
        explanation="High confidence based on clear ECG findings, patient history, and clinical presentation. Some uncertainty pending troponin results."
    )
    explainer.set_confidence(confidence)
    
    # Add rejected alternatives
    alt1 = Alternative(
        alternative_id="alt_001",
        description="Pulmonary Embolism",
        rejection_reason=RejectionReason.LOWER_CONFIDENCE,
        rejection_explanation="While PE can present similarly, ECG findings are more consistent with inferior STEMI. No clear risk factors for PE present.",
        initial_appeal="Shortness of breath and chest pain can indicate PE",
        closeness_score=0.4,
        confidence=ConfidenceScore(value=0.45, level=ConfidenceLevel.LOW),
        pros=[
            "Explains dyspnea",
            "Can present with chest pain"
        ],
        cons=[
            "ECG findings inconsistent with PE",
            "No DVT risk factors identified",
            "Troponin elevation argues against PE"
        ]
    )
    explainer.add_alternative(alt1)
    
    alt2 = Alternative(
        alternative_id="alt_002",
        description="Anxiety/Panic Attack",
        rejection_reason=RejectionReason.CONTRADICTS_CONSTRAINTS,
        rejection_explanation="ECG findings and elevated biomarkers rule out benign etiology. Cannot dismiss as anxiety given objective findings.",
        closeness_score=0.1,
        pros=["Patient appears anxious"],
        cons=[
            "Objective ECG changes present",
            "Cardiac biomarkers elevated",
            "High-risk patient demographics",
            "Would be dangerous to miss ACS"
        ]
    )
    explainer.add_alternative(alt2)
    
    # Add risk flags
    risk1 = RiskFlag(
        risk_id="risk_001",
        category=RiskCategory.SAFETY,
        level=RiskLevel.CRITICAL,
        description="Time-sensitive condition - delayed treatment increases mortality",
        trigger_conditions=["STEMI diagnosis", "chest pain >30 minutes"],
        impact_description="Every minute of delay increases myocardial damage and mortality risk",
        likelihood=1.0,
        severity=1.0,
        mitigation_available=True,
        mitigation_steps=[
            "Activate cath lab immediately",
            "Administer aspirin, clopidogrel, heparin",
            "Prepare for emergent PCI"
        ],
        requires_human_review=False  # Clear protocol exists
    )
    explainer.add_risk(risk1)
    
    risk2 = RiskFlag(
        risk_id="risk_002",
        category=RiskCategory.ACCURACY,
        level=RiskLevel.MEDIUM,
        description="Atypical presentation in elderly could mask other diagnoses",
        trigger_conditions=["age >65", "multiple comorbidities"],
        impact_description="Elderly patients may have atypical presentations requiring broader workup",
        likelihood=0.2,
        severity=0.6,
        mitigation_available=True,
        mitigation_steps=[
            "Continue monitoring for evolving symptoms",
            "Obtain additional imaging if presentation changes"
        ]
    )
    explainer.add_risk(risk2)
    
    # Finalize decision
    final_decision = explainer.finalize_decision(
        decision="Inferior ST-Elevation Myocardial Infarction (STEMI)",
        primary_reasoning="ECG demonstrates ST elevation in inferior leads (II, III, aVF) consistent with acute inferior wall STEMI. Patient has known CAD history and presents with classic symptoms. Cardiac biomarkers are elevated. This is a time-critical emergency requiring immediate intervention.",
        decision_drivers=[
            "ST elevation on ECG (diagnostic)",
            "Elevated cardiac biomarkers",
            "Classic symptom presentation",
            "High-risk patient with CAD history"
        ],
        assumptions=[
            "ECG is properly calibrated and interpreted correctly",
            "Patient symptoms began within last 12 hours",
            "No contraindications to PCI/thrombolysis"
        ],
        constraints=[
            "Must rule out life-threatening conditions first",
            "Time-to-treatment <90 minutes guideline",
            "Standard of care protocols must be followed"
        ]
    )
    
    # Generate narratives
    narrator = ExplanationNarrator(verbosity="standard")
    
    logger.info("=" * 60)
    logger.info("FULL NARRATIVE EXPLANATION")
    logger.info("=" * 60)
    print("\n" + narrator.narrate_full_decision(final_decision))
    
    logger.info("\n" + "=" * 60)
    logger.info("BRIEF EXECUTIVE SUMMARY")
    logger.info("=" * 60)
    print("\n" + narrator.narrate_brief_summary(final_decision))
    
    logger.info("\n" + "=" * 60)
    logger.info("STRUCTURED JSON EXPLANATION")
    logger.info("=" * 60)
    structured = StructuredExplainer.explain_as_json(final_decision)
    import json
    print("\n" + json.dumps(structured, indent=2)[:500] + "...")


def example_loan_approval():
    """
    Example: Loan approval decision with compliance and fairness considerations
    """
    logger.info("\n\n" + "="*60)
    logger.info("EXAMPLE 2: Loan Approval Decision")
    logger.info("="*60 + "\n")
    
    explainer = DecisionExplainer(enable_detailed_tracking=True)
    
    decision = explainer.begin_decision(
        decision_id="loan_001",
        decision_type="credit_decision",
        context={
            "applicant_id": "APP_12345",
            "loan_amount": 250000,
            "purpose": "home_purchase"
        }
    )
    
    # Add reasoning
    explainer.add_reasoning_step(
        step_id="step_1",
        description="Calculate debt-to-income ratio",
        reasoning="DTI ratio of 28% is well within acceptable range (<43%)",
        input_state={"income": 120000, "existing_debt": 2800},
        output_state={"dti_ratio": 0.28, "dti_acceptable": True}
    )
    
    explainer.add_reasoning_step(
        step_id="step_2",
        description="Assess credit history",
        reasoning="Credit score of 760 indicates excellent credit management",
        input_state={"credit_score": 760},
        output_state={"credit_risk": "low"}
    )
    
    # Confidence
    confidence = ConfidenceScore(
        value=0.82,
        level=ConfidenceLevel.HIGH,
        uncertainties={
            UncertaintyType.DATA: 0.10,  # Some employment history gaps
            UncertaintyType.MODEL: 0.05,  # Model limitations on edge cases
            UncertaintyType.EPISTEMIC: 0.03  # Future income uncertainty
        },
        lower_bound=0.75,
        upper_bound=0.89,
        confidence_factors={
            "Strong credit score": 0.35,
            "Stable employment history": 0.25,
            "Adequate down payment": 0.20,
            "Low DTI ratio": 0.20
        },
        explanation="High confidence in approval based on strong financials. Minor uncertainty regarding recent job change."
    )
    explainer.set_confidence(confidence)
    
    # Alternative: Rejection
    alt = Alternative(
        alternative_id="alt_001",
        description="Deny loan application",
        rejection_reason=RejectionReason.DOMINATED_BY_BETTER_OPTION,
        rejection_explanation="Applicant clearly meets all underwriting criteria. Rejection would be unjustified and potentially discriminatory.",
        closeness_score=0.15,
        pros=["Would reduce lender risk to zero"],
        cons=[
            "Applicant meets all criteria",
            "Would be unfair denial",
            "Potential fair lending violation",
            "Lost business opportunity"
        ]
    )
    explainer.add_alternative(alt)
    
    # Risks
    risk1 = RiskFlag(
        risk_id="risk_001",
        category=RiskCategory.FAIRNESS,
        level=RiskLevel.MEDIUM,
        description="Recent job change could indicate income instability",
        trigger_conditions=["job_change_within_6_months"],
        impact_description="If employment doesn't continue, repayment ability affected",
        likelihood=0.15,
        severity=0.6,
        mitigation_available=True,
        mitigation_steps=[
            "Verify employment with current employer",
            "Obtain employment contract if available",
            "Consider slightly higher interest rate"
        ]
    )
    explainer.add_risk(risk1)
    
    risk2 = RiskFlag(
        risk_id="risk_002",
        category=RiskCategory.COMPLIANCE,
        level=RiskLevel.LOW,
        description="Ensure fair lending compliance",
        trigger_conditions=["protected_class_applicant"],
        impact_description="Must ensure decision is based solely on creditworthiness",
        likelihood=1.0,
        severity=0.3,
        mitigation_available=True,
        mitigation_steps=[
            "Document all decision factors",
            "Ensure no protected characteristics influenced decision",
            "Maintain audit trail"
        ],
        requires_human_review=True
    )
    explainer.add_risk(risk2)
    
    final_decision = explainer.finalize_decision(
        decision="APPROVED - $250,000 home loan at 6.5% APR for 30 years",
        primary_reasoning="Applicant demonstrates strong creditworthiness with excellent credit score (760), low debt-to-income ratio (28%), stable employment, and adequate down payment. All underwriting criteria are met with margin.",
        decision_drivers=[
            "Credit score 760 (excellent tier)",
            "DTI ratio 28% (well below 43% threshold)",
            "12% down payment (adequate)",
            "Stable employment history"
        ],
        assumptions=[
            "Employment continues at current salary",
            "No major undisclosed debts exist",
            "Property appraisal will support loan amount",
            "Income documentation is accurate"
        ],
        constraints=[
            "Must comply with fair lending regulations",
            "Cannot consider protected class characteristics",
            "Must follow established underwriting standards",
            "Loan-to-value ratio cannot exceed 88%"
        ]
    )
    
    narrator = ExplanationNarrator(verbosity="standard")
    print("\n" + narrator.narrate_full_decision(final_decision))


def example_content_moderation():
    """
    Example: Content moderation decision with ethical considerations
    """
    logger.info("\n\n" + "="*60)
    logger.info("EXAMPLE 3: Content Moderation Decision")
    logger.info("="*60 + "\n")
    
    explainer = DecisionExplainer(enable_detailed_tracking=True)
    
    decision = explainer.begin_decision(
        decision_id="mod_001",
        decision_type="content_moderation",
        context={
            "content_id": "POST_78910",
            "content_type": "text_post",
            "user_id": "USER_456"
        }
    )
    
    # Reasoning
    explainer.add_reasoning_step(
        step_id="step_1",
        description="Analyze content for policy violations",
        reasoning="Content contains language that could be interpreted as targeted harassment",
        input_state={"content": "user_post_text"},
        output_state={"potential_violations": ["harassment", "hate_speech"]}
    )
    
    explainer.add_reasoning_step(
        step_id="step_2",
        description="Assess context and intent",
        reasoning="Language appears directed at specific individual, not general political discourse",
        input_state={"context_analysis": "targeted"},
        output_state={"violation_confirmed": True}
    )
    
    # Confidence with significant ambiguity
    confidence = ConfidenceScore(
        value=0.72,
        level=ConfidenceLevel.MODERATE,
        uncertainties={
            UncertaintyType.AMBIGUITY: 0.18,  # Language interpretation unclear
            UncertaintyType.MODEL: 0.06,      # Model limitations on context
            UncertaintyType.EPISTEMIC: 0.04   # Cultural context unknown
        },
        lower_bound=0.60,
        upper_bound=0.84,
        confidence_factors={
            "Directed at specific individual": 0.3,
            "Inflammatory language used": 0.25,
            "User history of violations": 0.15,
            "Community reports": 0.10
        },
        explanation="Moderate confidence. Language is concerning but context suggests possible political discourse. Ambiguity in interpreting intent."
    )
    explainer.set_confidence(confidence)
    
    # Alternative: Allow content
    alt1 = Alternative(
        alternative_id="alt_001",
        description="Allow content to remain (free speech protection)",
        rejection_reason=RejectionReason.HIGHER_RISK,
        rejection_explanation="While free speech is important, content crosses threshold into targeted harassment. Protecting potential victim outweighs free speech considerations in this case.",
        closeness_score=0.65,  # This was close!
        pros=[
            "Protects free speech rights",
            "Avoids over-moderation",
            "Political discourse is protected"
        ],
        cons=[
            "Could enable further harassment",
            "Violates community standards",
            "Other users reported as harmful"
        ]
    )
    explainer.add_alternative(alt1)
    
    # Risks
    risk1 = RiskFlag(
        risk_id="risk_001",
        category=RiskCategory.ETHICAL,
        level=RiskLevel.HIGH,
        description="False positive could suppress legitimate political speech",
        trigger_conditions=["political_content", "moderate_confidence"],
        impact_description="Over-moderation could chill free expression and appear biased",
        likelihood=0.28,
        severity=0.8,
        mitigation_available=True,
        mitigation_steps=[
            "Human review before final action",
            "Allow user to appeal decision",
            "Provide clear explanation to user"
        ],
        requires_human_review=True
    )
    explainer.add_risk(risk1)
    
    risk2 = RiskFlag(
        risk_id="risk_002",
        category=RiskCategory.SAFETY,
        level=RiskLevel.HIGH,
        description="Failure to act could enable escalating harassment",
        trigger_conditions=["targeted_harassment", "user_vulnerability"],
        impact_description="Victim safety could be compromised if harassment continues",
        likelihood=0.40,
        severity=0.75,
        mitigation_available=True,
        mitigation_steps=[
            "Remove content pending review",
            "Notify targeted user of protective actions",
            "Monitor for escalation"
        ]
    )
    explainer.add_risk(risk2)
    
    final_decision = explainer.finalize_decision(
        decision="REMOVE content, WARN user, ESCALATE to human review",
        primary_reasoning="Content violates harassment policy by targeting specific individual with inflammatory language. While this is a close call involving free speech considerations, user safety takes priority. Decision will be reviewed by human moderator before becoming final.",
        decision_drivers=[
            "Targeted nature of content",
            "Inflammatory language used",
            "Community reports received",
            "User safety priority"
        ],
        assumptions=[
            "Content is accurately classified as targeted",
            "Victim is identifiable and potentially vulnerable",
            "User intent was to harass, not engage in discourse",
            "Context interpretation is reasonable"
        ],
        constraints=[
            "Must balance free speech with safety",
            "Cannot moderate based on political viewpoint",
            "Must provide due process (appeal rights)",
            "Human review required for close calls"
        ]
    )
    
    narrator = ExplanationNarrator(verbosity="detailed")
    print("\n" + narrator.narrate_full_decision(final_decision))
    
    # Show comparison
    print("\n\n" + "="*60)
    print("DETAILED COMPARISON WITH ALTERNATIVE")
    print("="*60)
    print(narrator.narrate_comparison(final_decision, alt1))


def main():
    """Run all examples"""
    logger.info("[OK] Decision Narration System - Integration Examples\n")
    
    try:
        example_medical_diagnosis()
        example_loan_approval()
        example_content_moderation()
        
        logger.info("\n" + "="*60)
        logger.info("[OK] All examples completed successfully")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"[ERROR] Example failed: {e}")
        raise


if __name__ == "__main__":
    main()
