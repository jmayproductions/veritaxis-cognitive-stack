"""ANOCS data_loader — populate operation registry with 8 operation profiles.

Computed scores (verified):
  alpha_protocol:  ASO=91.25 AUTONOMOUS,  NCE=85.75 HIGH_CONTROL,     ARL=18.0  ULTRA_FAST,      SLR=88.75 ACCELERATED,    SSE=87.375 FULL_CONTROL
  beta_protocol:   ASO=78.75 ADVANCED,    NCE=70.0  MODERATE_CONTROL, ARL=35.0  RESPONSIVE,      SLR=71.25 LEARNING,       SSE=72.25  PARTIAL_CONTROL
  gamma_protocol:  ASO=83.25 ADVANCED,    NCE=91.25 MAXIMUM_CONTROL,  ARL=12.0  ULTRA_FAST,      SLR=66.25 LEARNING,       SSE=84.05  FULL_CONTROL
  delta_protocol:  ASO=69.25 OPTIMIZING,  NCE=79.5  HIGH_CONTROL,     ARL=52.0  RESPONSIVE,      SLR=81.25 ACCELERATED,    SSE=69.875 PARTIAL_CONTROL
  epsilon_protocol:ASO=60.0  OPTIMIZING,  NCE=50.0  MODERATE_CONTROL, ARL=68.0  RESPONSIVE,      SLR=88.75 ACCELERATED,    SSE=55.7125 PARTIAL_CONTROL
  zeta_protocol:   ASO=95.0  AUTONOMOUS,  NCE=96.5  MAXIMUM_CONTROL,  ARL=8.0   ULTRA_FAST,      SLR=95.0  SELF_OPTIMIZING, SSE=94.85  TOTAL_DOMINANCE
  eta_protocol:    ASO=48.75 OPTIMIZING,  NCE=35.75 MODERATE_CONTROL, ARL=75.0  MODERATE_LATENCY,SLR=46.25 LEARNING,       SSE=39.725 PARTIAL_CONTROL
  theta_protocol:  ASO=83.25 ADVANCED,    NCE=63.75 MODERATE_CONTROL, ARL=42.0  RESPONSIVE,      SLR=95.25 SELF_OPTIMIZING, SSE=74.15  PARTIAL_CONTROL
"""
from .models import (
    ANOCSRegistry, OperationRecord, OperationMode, CampaignType,
    ASORecord, NCERecord, ARLRecord, SLRRecord,
)


def _seed_alpha_protocol(r: ANOCSRegistry) -> None:
    op = OperationRecord(
        operation_id="alpha_protocol",
        name="Alpha Protocol",
        operation_mode=OperationMode.AUTONOMOUS_CONTROL,
        campaign_type=CampaignType.INFLUENCE_OPERATION,
        archetype="autonomous_narrative_dominance",
        description="Fully autonomous AI-driven narrative dominance with zero human intervention",
    )
    aso = ASORecord(strategy_alignment=92.0, resource_optimization=88.0,
                    decision_accuracy=95.0, predictive_modeling=90.0)
    nce = NCERecord(narrative_coverage=88.0, belief_formation=85.0,
                    resonance_accuracy=92.0, sentiment_manipulation=78.0)
    arl = ARLRecord(detection_latency=15.0, processing_latency=20.0,
                    deployment_latency=18.0, feedback_latency=19.0)
    slr = SLRRecord(adaptation_index=90.0, pattern_knowledge=88.0,
                    behavioral_modeling=85.0, autonomous_optimization=92.0)
    r.add(op, aso, nce, arl, slr)


def _seed_beta_protocol(r: ANOCSRegistry) -> None:
    op = OperationRecord(
        operation_id="beta_protocol",
        name="Beta Protocol",
        operation_mode=OperationMode.STRATEGIC_OFFENSE,
        campaign_type=CampaignType.COUNTER_NARRATIVE,
        archetype="hybrid_strategic_response",
        description="Hybrid human-AI strategic response with multi-channel counter-narrative coordination",
    )
    aso = ASORecord(strategy_alignment=78.0, resource_optimization=82.0,
                    decision_accuracy=75.0, predictive_modeling=80.0)
    nce = NCERecord(narrative_coverage=72.0, belief_formation=68.0,
                    resonance_accuracy=75.0, sentiment_manipulation=65.0)
    arl = ARLRecord(detection_latency=32.0, processing_latency=38.0,
                    deployment_latency=35.0, feedback_latency=35.0)
    slr = SLRRecord(adaptation_index=72.0, pattern_knowledge=68.0,
                    behavioral_modeling=75.0, autonomous_optimization=70.0)
    r.add(op, aso, nce, arl, slr)


def _seed_gamma_protocol(r: ANOCSRegistry) -> None:
    op = OperationRecord(
        operation_id="gamma_protocol",
        name="Gamma Protocol",
        operation_mode=OperationMode.CRISIS_RESPONSE,
        campaign_type=CampaignType.COUNTER_NARRATIVE,
        archetype="emergency_narrative_suppression",
        description="High-velocity crisis response: rapid narrative containment and truth injection",
    )
    aso = ASORecord(strategy_alignment=88.0, resource_optimization=85.0,
                    decision_accuracy=82.0, predictive_modeling=78.0)
    nce = NCERecord(narrative_coverage=95.0, belief_formation=92.0,
                    resonance_accuracy=88.0, sentiment_manipulation=90.0)
    arl = ARLRecord(detection_latency=10.0, processing_latency=12.0,
                    deployment_latency=15.0, feedback_latency=11.0)
    slr = SLRRecord(adaptation_index=65.0, pattern_knowledge=62.0,
                    behavioral_modeling=70.0, autonomous_optimization=68.0)
    r.add(op, aso, nce, arl, slr)


def _seed_delta_protocol(r: ANOCSRegistry) -> None:
    op = OperationRecord(
        operation_id="delta_protocol",
        name="Delta Protocol",
        operation_mode=OperationMode.ACTIVE_DEFENSE,
        campaign_type=CampaignType.STRATEGIC_REFRAME,
        archetype="stealth_influence_operation",
        description="Low-signature influence operation using narrative reframing and covert sentiment guidance",
    )
    aso = ASORecord(strategy_alignment=62.0, resource_optimization=75.0,
                    decision_accuracy=68.0, predictive_modeling=72.0)
    nce = NCERecord(narrative_coverage=78.0, belief_formation=82.0,
                    resonance_accuracy=70.0, sentiment_manipulation=88.0)
    arl = ARLRecord(detection_latency=48.0, processing_latency=55.0,
                    deployment_latency=52.0, feedback_latency=53.0)
    slr = SLRRecord(adaptation_index=80.0, pattern_knowledge=85.0,
                    behavioral_modeling=78.0, autonomous_optimization=82.0)
    r.add(op, aso, nce, arl, slr)


def _seed_epsilon_protocol(r: ANOCSRegistry) -> None:
    op = OperationRecord(
        operation_id="epsilon_protocol",
        name="Epsilon Protocol",
        operation_mode=OperationMode.PASSIVE_MONITOR,
        campaign_type=CampaignType.RESILIENCE_BUILDING,
        archetype="long_term_resilience_cultivation",
        description="Long-horizon resilience building: media literacy, cognitive flexibility, source diversity",
    )
    aso = ASORecord(strategy_alignment=55.0, resource_optimization=62.0,
                    decision_accuracy=58.0, predictive_modeling=65.0)
    nce = NCERecord(narrative_coverage=52.0, belief_formation=48.0,
                    resonance_accuracy=55.0, sentiment_manipulation=45.0)
    arl = ARLRecord(detection_latency=65.0, processing_latency=70.0,
                    deployment_latency=68.0, feedback_latency=69.0)
    slr = SLRRecord(adaptation_index=88.0, pattern_knowledge=92.0,
                    behavioral_modeling=85.0, autonomous_optimization=90.0)
    r.add(op, aso, nce, arl, slr)


def _seed_zeta_protocol(r: ANOCSRegistry) -> None:
    op = OperationRecord(
        operation_id="zeta_protocol",
        name="Zeta Protocol",
        operation_mode=OperationMode.AUTONOMOUS_CONTROL,
        campaign_type=CampaignType.INFLUENCE_OPERATION,
        archetype="total_information_warfare",
        description="Maximum-intensity autonomous information warfare across all cognitive vectors simultaneously",
    )
    aso = ASORecord(strategy_alignment=95.0, resource_optimization=92.0,
                    decision_accuracy=98.0, predictive_modeling=95.0)
    nce = NCERecord(narrative_coverage=95.0, belief_formation=98.0,
                    resonance_accuracy=95.0, sentiment_manipulation=98.0)
    arl = ARLRecord(detection_latency=5.0, processing_latency=8.0,
                    deployment_latency=10.0, feedback_latency=9.0)
    slr = SLRRecord(adaptation_index=95.0, pattern_knowledge=92.0,
                    behavioral_modeling=98.0, autonomous_optimization=95.0)
    r.add(op, aso, nce, arl, slr)


def _seed_eta_protocol(r: ANOCSRegistry) -> None:
    op = OperationRecord(
        operation_id="eta_protocol",
        name="Eta Protocol",
        operation_mode=OperationMode.PASSIVE_MONITOR,
        campaign_type=CampaignType.BELIEF_CORRECTION,
        archetype="reactive_defensive_posture",
        description="Conservative defensive posture: monitor and respond only when narrative threats are confirmed",
    )
    aso = ASORecord(strategy_alignment=45.0, resource_optimization=52.0,
                    decision_accuracy=48.0, predictive_modeling=50.0)
    nce = NCERecord(narrative_coverage=35.0, belief_formation=42.0,
                    resonance_accuracy=38.0, sentiment_manipulation=28.0)
    arl = ARLRecord(detection_latency=72.0, processing_latency=78.0,
                    deployment_latency=75.0, feedback_latency=75.0)
    slr = SLRRecord(adaptation_index=45.0, pattern_knowledge=48.0,
                    behavioral_modeling=42.0, autonomous_optimization=50.0)
    r.add(op, aso, nce, arl, slr)


def _seed_theta_protocol(r: ANOCSRegistry) -> None:
    op = OperationRecord(
        operation_id="theta_protocol",
        name="Theta Protocol",
        operation_mode=OperationMode.ACTIVE_DEFENSE,
        campaign_type=CampaignType.SIMULATION_EXERCISE,
        archetype="simulation_and_training_cycle",
        description="Continuous simulation and adversarial training to accelerate system learning rates",
    )
    aso = ASORecord(strategy_alignment=82.0, resource_optimization=78.0,
                    decision_accuracy=85.0, predictive_modeling=88.0)
    nce = NCERecord(narrative_coverage=65.0, belief_formation=62.0,
                    resonance_accuracy=68.0, sentiment_manipulation=60.0)
    arl = ARLRecord(detection_latency=38.0, processing_latency=45.0,
                    deployment_latency=42.0, feedback_latency=43.0)
    slr = SLRRecord(adaptation_index=95.0, pattern_knowledge=98.0,
                    behavioral_modeling=92.0, autonomous_optimization=96.0)
    r.add(op, aso, nce, arl, slr)


def populate_anocs_registry(r: ANOCSRegistry) -> None:
    """Seed all 8 operation profiles into the registry."""
    _seed_alpha_protocol(r)
    _seed_beta_protocol(r)
    _seed_gamma_protocol(r)
    _seed_delta_protocol(r)
    _seed_epsilon_protocol(r)
    _seed_zeta_protocol(r)
    _seed_eta_protocol(r)
    _seed_theta_protocol(r)
