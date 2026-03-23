"""
UPACCS data loader — 8 canonical provenance profiles spanning 4 domains.
"""
from .models import (
    ArtifactRecord, ArtifactType,
    CCISRecord, ELDRecord, PCSRecord,
    ProvenanceFailureArchetype, RIRecord, TASRecord,
    UPACCSRegistry,
)


def build_registry() -> UPACCSRegistry:
    reg = UPACCSRegistry()

    # ── 1. satellite_imagery_2020 ── RAW_SIGNAL / intelligence / high integrity ──
    reg.add(
        ArtifactRecord(
            "sat_img_2020", "Satellite Imagery 2020",
            ArtifactType.RAW_SIGNAL, "intelligence", node_count=12,
        ),
        CCISRecord("sat_img_2020",
                   hash_continuity=95.0, signature_validity=92.0,
                   timestamp_consistency=97.0, access_audit_completeness=90.0),
        PCSRecord("sat_img_2020",
                  covered_nodes=11, required_nodes=12, evidence_quality_weight=0.95),
        RIRecord("sat_img_2020",
                 config_determinism=88.0, data_versioning=91.0,
                 environment_parity=85.0, seed_control=80.0),
        ELDRecord("sat_img_2020", path_lengths=[3.0, 4.0, 3.5]),
        TASRecord("sat_img_2020",
                  hash_mismatch=5.0, out_of_order_timestamps=3.0,
                  signature_gaps=4.0, access_pattern_anomalies=6.0),
    )

    # ── 2. financial_wire_transfer ── EVIDENCE_ARTIFACT / financial / strong CCIS ──
    reg.add(
        ArtifactRecord(
            "fin_wire_xfer", "Financial Wire Transfer",
            ArtifactType.EVIDENCE_ARTIFACT, "financial", node_count=8,
        ),
        CCISRecord("fin_wire_xfer",
                   hash_continuity=98.0, signature_validity=97.0,
                   timestamp_consistency=99.0, access_audit_completeness=96.0),
        PCSRecord("fin_wire_xfer",
                  covered_nodes=8, required_nodes=8, evidence_quality_weight=1.0),
        RIRecord("fin_wire_xfer",
                 config_determinism=92.0, data_versioning=94.0,
                 environment_parity=90.0, seed_control=88.0),
        ELDRecord("fin_wire_xfer", path_lengths=[2.0, 2.0, 3.0]),
        TASRecord("fin_wire_xfer",
                  hash_mismatch=2.0, out_of_order_timestamps=1.0,
                  signature_gaps=2.0, access_pattern_anomalies=3.0),
    )

    # ── 3. social_media_disinformation ── CLAIM / media / low PCS / missing origin ──
    reg.add(
        ArtifactRecord(
            "sm_disinfo", "Social Media Disinformation",
            ArtifactType.CLAIM, "media", node_count=20,
            failure_archetype=ProvenanceFailureArchetype.MISSING_ORIGIN,
        ),
        CCISRecord("sm_disinfo",
                   hash_continuity=10.0, signature_validity=5.0,
                   timestamp_consistency=20.0, access_audit_completeness=8.0),
        PCSRecord("sm_disinfo",
                  covered_nodes=4, required_nodes=20, evidence_quality_weight=0.3),
        RIRecord("sm_disinfo",
                 config_determinism=10.0, data_versioning=5.0,
                 environment_parity=12.0, seed_control=8.0),
        ELDRecord("sm_disinfo", path_lengths=[1.0]),
        TASRecord("sm_disinfo",
                  hash_mismatch=80.0, out_of_order_timestamps=70.0,
                  signature_gaps=75.0, access_pattern_anomalies=65.0),
    )

    # ── 4. classified_memo_leak ── DECISION / intelligence / broken chain ──
    reg.add(
        ArtifactRecord(
            "class_memo", "Classified Memo Leak",
            ArtifactType.DECISION, "intelligence", node_count=15,
            failure_archetype=ProvenanceFailureArchetype.BROKEN_CHAIN,
        ),
        CCISRecord("class_memo",
                   hash_continuity=30.0, signature_validity=20.0,
                   timestamp_consistency=35.0, access_audit_completeness=25.0),
        PCSRecord("class_memo",
                  covered_nodes=6, required_nodes=15, evidence_quality_weight=0.5),
        RIRecord("class_memo",
                 config_determinism=25.0, data_versioning=30.0,
                 environment_parity=20.0, seed_control=15.0),
        ELDRecord("class_memo", path_lengths=[8.0, 7.0, 9.0]),
        TASRecord("class_memo",
                  hash_mismatch=60.0, out_of_order_timestamps=55.0,
                  signature_gaps=65.0, access_pattern_anomalies=50.0),
    )

    # ── 5. court_testimony_record ── EVIDENCE_ARTIFACT / legal / high completeness ──
    reg.add(
        ArtifactRecord(
            "court_test", "Court Testimony Record",
            ArtifactType.EVIDENCE_ARTIFACT, "legal", node_count=10,
        ),
        CCISRecord("court_test",
                   hash_continuity=88.0, signature_validity=90.0,
                   timestamp_consistency=92.0, access_audit_completeness=85.0),
        PCSRecord("court_test",
                  covered_nodes=10, required_nodes=10, evidence_quality_weight=0.92),
        RIRecord("court_test",
                 config_determinism=80.0, data_versioning=82.0,
                 environment_parity=78.0, seed_control=75.0),
        ELDRecord("court_test", path_lengths=[4.0, 5.0, 4.5]),
        TASRecord("court_test",
                  hash_mismatch=8.0, out_of_order_timestamps=5.0,
                  signature_gaps=7.0, access_pattern_anomalies=10.0),
    )

    # ── 6. model_output_bias_detect ── MODEL_OUTPUT / ml / moderate RI / undocumented ──
    reg.add(
        ArtifactRecord(
            "ml_bias_out", "Model Output Bias Detection",
            ArtifactType.MODEL_OUTPUT, "ml", node_count=9,
            failure_archetype=ProvenanceFailureArchetype.UNDOCUMENTED_TRANSFORM,
        ),
        CCISRecord("ml_bias_out",
                   hash_continuity=65.0, signature_validity=60.0,
                   timestamp_consistency=70.0, access_audit_completeness=55.0),
        PCSRecord("ml_bias_out",
                  covered_nodes=6, required_nodes=9, evidence_quality_weight=0.75),
        RIRecord("ml_bias_out",
                 config_determinism=55.0, data_versioning=60.0,
                 environment_parity=50.0, seed_control=45.0),
        ELDRecord("ml_bias_out", path_lengths=[5.0, 6.0, 5.5]),
        TASRecord("ml_bias_out",
                  hash_mismatch=30.0, out_of_order_timestamps=25.0,
                  signature_gaps=35.0, access_pattern_anomalies=28.0),
    )

    # ── 7. blockchain_transaction ── MODEL_OUTPUT / financial / pristine CCIS ──
    reg.add(
        ArtifactRecord(
            "blockchain_tx", "Blockchain Transaction",
            ArtifactType.MODEL_OUTPUT, "financial", node_count=6,
        ),
        CCISRecord("blockchain_tx",
                   hash_continuity=100.0, signature_validity=100.0,
                   timestamp_consistency=100.0, access_audit_completeness=98.0),
        PCSRecord("blockchain_tx",
                  covered_nodes=6, required_nodes=6, evidence_quality_weight=1.0),
        RIRecord("blockchain_tx",
                 config_determinism=95.0, data_versioning=96.0,
                 environment_parity=94.0, seed_control=97.0),
        ELDRecord("blockchain_tx", path_lengths=[2.0, 2.0]),
        TASRecord("blockchain_tx",
                  hash_mismatch=0.0, out_of_order_timestamps=0.0,
                  signature_gaps=0.0, access_pattern_anomalies=1.0),
    )

    # ── 8. anonymous_tip_raw ── RAW_SIGNAL / intelligence / high TAS / access drift ──
    reg.add(
        ArtifactRecord(
            "anon_tip", "Anonymous Tip Raw Signal",
            ArtifactType.RAW_SIGNAL, "intelligence", node_count=5,
            failure_archetype=ProvenanceFailureArchetype.ACCESS_DRIFT,
        ),
        CCISRecord("anon_tip",
                   hash_continuity=15.0, signature_validity=10.0,
                   timestamp_consistency=20.0, access_audit_completeness=12.0),
        PCSRecord("anon_tip",
                  covered_nodes=2, required_nodes=5, evidence_quality_weight=0.4),
        RIRecord("anon_tip",
                 config_determinism=15.0, data_versioning=10.0,
                 environment_parity=12.0, seed_control=8.0),
        ELDRecord("anon_tip", path_lengths=[1.0, 2.0]),
        TASRecord("anon_tip",
                  hash_mismatch=90.0, out_of_order_timestamps=85.0,
                  signature_gaps=88.0, access_pattern_anomalies=92.0),
    )

    return reg
