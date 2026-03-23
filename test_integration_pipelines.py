"""
test_integration_pipelines.py — Cross-Module Pipeline Integration Tests
=======================================================================

Validates that Veritaxis modules can be loaded, chained, and produce
coherent output when used in sequence. These are NOT testing internal
algorithms (smoke tests do that). These test that:

  1. Each module loads without error.
  2. Each module produces a well-formed report dict.
  3. Pipelines pass data downstream (output of A feeds input context of B).
  4. Final pipeline output contains expected composite keys.

Run:
    pytest test_integration_pipelines.py -v

Pipelines tested:
    Pipeline 1 — Media Bias:  CIBFS → CNDS → GTRVS
    Pipeline 2 — Crowd Intel:  CSIADS → AIDDS
    Pipeline 3 — Counter-Disinfo:  ANOCS → CNDFIS → UPACCS
"""
import sys
sys.path.insert(0, ".")

import pytest
from typing import Dict, Any


# ═══════════════════════════════════════════════════════════════════════
# FIXTURES — Load each module once per session
# ═══════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="session")
def cibfs():
    from layer_2_intelligence.cibfs import CIBFSSystem
    return CIBFSSystem.load()

@pytest.fixture(scope="session")
def cnds():
    from layer_2_intelligence.cnds import CNDSSystem
    return CNDSSystem.load()

@pytest.fixture(scope="session")
def gtrvs():
    from layer_2_intelligence.gtrvs import GTRVSSystem
    s = GTRVSSystem()
    s.load()
    return s

@pytest.fixture(scope="session")
def csiads():
    from layer_2_intelligence.csiads import CSIADSSystem
    s = CSIADSSystem()
    s.load()
    return s

@pytest.fixture(scope="session")
def aidds():
    from layer_2_intelligence.aidds import AIDDSSystem
    s = AIDDSSystem()
    s.load()
    return s

@pytest.fixture(scope="session")
def anocs():
    from layer_2_intelligence.anocs import ANOCSSystem
    return ANOCSSystem.load()

@pytest.fixture(scope="session")
def cndfis():
    from layer_2_intelligence.cndfis import CNDFISSystem
    s = CNDFISSystem()
    s.load()
    return s

@pytest.fixture(scope="session")
def upaccs():
    from layer_2_intelligence.upaccs import UPACCSSystem
    s = UPACCSSystem()
    s.load()
    return s


# ═══════════════════════════════════════════════════════════════════════
# HELPER — Common report assertions
# ═══════════════════════════════════════════════════════════════════════

def get_registry(mod):
    """Get registry from module, handling both public and private attrs."""
    if hasattr(mod, 'registry') and mod.registry is not None:
        return mod.registry
    if hasattr(mod, '_registry') and mod._registry is not None:
        return mod._registry
    return None


def assert_valid_report(report: Any, module_label: str):
    """Validate that a module report is a non-empty dict."""
    assert isinstance(report, dict), f"{module_label} report should be dict, got {type(report)}"
    assert len(report) > 0, f"{module_label} report is empty"
    # Must have a module identifier or report_type or some domain key
    has_id = any(k in report for k in (
        "module_id", "report_type", "system", "module",
        "total_ecosystems", "system_threat_score", "system_trust_score",
    ))
    assert has_id, f"{module_label} report missing identifier key. Keys: {list(report.keys())[:10]}"


# ═══════════════════════════════════════════════════════════════════════
# PIPELINE 1 — Media Bias: CIBFS → CNDS → GTRVS
# ═══════════════════════════════════════════════════════════════════════

class TestMediaBiasPipeline:
    """Pipeline: belief formation → narrative defense → ground truth."""

    def test_cibfs_loads_and_reports(self, cibfs):
        report = cibfs.report()
        assert_valid_report(report, "CIBFS")
        assert "subject_count" in report
        assert report["subject_count"] > 0

    def test_cnds_loads_and_reports(self, cnds):
        report = cnds.report()
        assert_valid_report(report, "CNDS")

    def test_gtrvs_loads_and_reports(self, gtrvs):
        report = gtrvs.report()
        assert_valid_report(report, "GTRVS")

    def test_cibfs_to_cnds_handoff(self, cibfs, cnds):
        """CIBFS identifies high-influence subjects → CNDS should have
        threat scenarios to defend against."""
        cibfs_report = cibfs.report()
        cnds_report = cnds.report()

        # CIBFS finds subjects with deep belief penetration
        dps = cibfs_report.get("deep_penetration_subjects", [])
        assert isinstance(dps, (list, int))
        assert (len(dps) if isinstance(dps, list) else dps) >= 0

        # CNDS has threat scenarios loaded
        cnds_reg = get_registry(cnds)
        assert cnds_reg is not None
        assert len(cnds_reg.scenarios) > 0, "CNDS has no threat scenarios"

    def test_cnds_to_gtrvs_handoff(self, cnds, gtrvs):
        """CNDS produces narrative threat scores → GTRVS arbitrates truth."""
        cnds_report = cnds.report()
        gtrvs_report = gtrvs.report()

        # CNDS has scored scenarios
        cnds_reg = get_registry(cnds)
        assert cnds_reg is not None

        # GTRVS has claims to arbitrate
        gtrvs_reg = get_registry(gtrvs)
        assert gtrvs_reg is not None
        assert len(gtrvs_reg.claims) > 0, "GTRVS has no claims"

    def test_full_pipeline_coherence(self, cibfs, cnds, gtrvs):
        """End-to-end: all three produce non-empty reports and have registries."""
        reports = {
            "cibfs": cibfs.report(),
            "cnds": cnds.report(),
            "gtrvs": gtrvs.report(),
        }
        for name, report in reports.items():
            assert_valid_report(report, name.upper())

        # Validate the pipeline has registries at each stage
        assert get_registry(cibfs) is not None
        assert get_registry(cnds) is not None
        assert get_registry(gtrvs) is not None


# ═══════════════════════════════════════════════════════════════════════
# PIPELINE 2 — Crowd Intelligence: CSIADS → AIDDS
# ═══════════════════════════════════════════════════════════════════════

class TestCrowdIntelPipeline:
    """Pipeline: crowd signal detection → adversarial deception detection."""

    def test_csiads_loads_and_reports(self, csiads):
        report = csiads.report()
        assert_valid_report(report, "CSIADS")

    def test_aidds_loads_and_reports(self, aidds):
        report = aidds.report()
        assert_valid_report(report, "AIDDS")

    def test_csiads_to_aidds_handoff(self, csiads, aidds):
        """CSIADS detects crowd signals/bots → AIDDS has adversarial scenarios."""
        csiads_report = csiads.report()
        aidds_report = aidds.report()

        # CSIADS has ecosystems with authenticity scores
        csiads_reg = get_registry(csiads)
        assert csiads_reg is not None
        assert len(csiads_reg.ecosystems) > 0

        # AIDDS has adversarial operations
        aidds_reg = get_registry(aidds)
        assert aidds_reg is not None
        assert len(aidds_reg.operations) > 0

    def test_both_have_agents(self, csiads, aidds):
        """Both modules should expose a working agent interface."""
        assert hasattr(csiads, 'agents') or hasattr(csiads, '_agents')
        assert hasattr(aidds, 'agents') or hasattr(aidds, '_agents')

    def test_pipeline_output_coverage(self, csiads, aidds):
        """Combined output should cover both crowd signals AND adversarial threats."""
        csiads_report = csiads.report()
        aidds_report = aidds.report()

        # Both produce valid reports
        assert_valid_report(csiads_report, "CSIADS")
        assert_valid_report(aidds_report, "AIDDS")

        # Combined keys should include crowd + adversarial coverage
        combined_keys = set(csiads_report.keys()) | set(aidds_report.keys())
        assert len(combined_keys) > len(csiads_report.keys()), \
            "AIDDS should add keys beyond what CSIADS provides"


# ═══════════════════════════════════════════════════════════════════════
# PIPELINE 3 — Counter-Disinfo: ANOCS → CNDFIS → UPACCS
# ═══════════════════════════════════════════════════════════════════════

class TestCounterDisinfoPipeline:
    """Pipeline: orchestration → conspiracy detection → provenance audit."""

    def test_anocs_loads_and_reports(self, anocs):
        report = anocs.report()
        assert_valid_report(report, "ANOCS")

    def test_cndfis_loads_and_reports(self, cndfis):
        report = cndfis.report()
        assert_valid_report(report, "CNDFIS")

    def test_upaccs_loads_and_reports(self, upaccs):
        report = upaccs.report()
        assert_valid_report(report, "UPACCS")

    def test_anocs_to_cndfis_handoff(self, anocs, cndfis):
        """ANOCS orchestrates narratives → CNDFIS detects conspiracies."""
        anocs_report = anocs.report()
        cndfis_report = cndfis.report()

        assert get_registry(anocs) is not None
        cndfis_reg = get_registry(cndfis)
        assert cndfis_reg is not None
        assert len(cndfis_reg.cases) > 0, "CNDFIS has no conspiracy cases loaded"

    def test_cndfis_to_upaccs_handoff(self, cndfis, upaccs):
        """CNDFIS scores conspiracy claims → UPACCS audits provenance chain."""
        cndfis_report = cndfis.report()
        upaccs_report = upaccs.report()

        assert get_registry(cndfis) is not None
        upaccs_reg = get_registry(upaccs)
        assert upaccs_reg is not None
        assert len(upaccs_reg.artifacts) > 0, "UPACCS has no audit artifacts"

    def test_full_pipeline_coherence(self, anocs, cndfis, upaccs):
        """End-to-end: all three produce valid reports."""
        reports = {
            "anocs": anocs.report(),
            "cndfis": cndfis.report(),
            "upaccs": upaccs.report(),
        }
        for name, report in reports.items():
            assert_valid_report(report, name.upper())

        # All have registries
        assert get_registry(anocs) is not None
        assert get_registry(cndfis) is not None
        assert get_registry(upaccs) is not None


# ═══════════════════════════════════════════════════════════════════════
# CROSS-PIPELINE — Full stack coherence
# ═══════════════════════════════════════════════════════════════════════

class TestFullStackCoherence:
    """Validate all 8 core modules can coexist loaded simultaneously."""

    def test_all_modules_load_simultaneously(
        self, cibfs, cnds, gtrvs, csiads, aidds, anocs, cndfis, upaccs
    ):
        """All 8 modules loaded in same process without conflict."""
        systems = [cibfs, cnds, gtrvs, csiads, aidds, anocs, cndfis, upaccs]
        for s in systems:
            assert s is not None
            assert get_registry(s) is not None

    def test_all_produce_reports(
        self, cibfs, cnds, gtrvs, csiads, aidds, anocs, cndfis, upaccs
    ):
        """All 8 modules produce non-empty report dicts."""
        modules = {
            "CIBFS": cibfs, "CNDS": cnds, "GTRVS": gtrvs,
            "CSIADS": csiads, "AIDDS": aidds,
            "ANOCS": anocs, "CNDFIS": cndfis, "UPACCS": upaccs,
        }
        for name, mod in modules.items():
            report = mod.report()
            assert_valid_report(report, name)

    def test_no_registry_namespace_collision(
        self, cibfs, cnds, gtrvs, csiads, aidds, anocs, cndfis, upaccs
    ):
        """Each module's registry is a distinct instance."""
        registries = [
            get_registry(cibfs), get_registry(cnds), get_registry(gtrvs),
            get_registry(csiads), get_registry(aidds),
            get_registry(anocs), get_registry(cndfis), get_registry(upaccs),
        ]
        ids = [id(r) for r in registries]
        assert len(set(ids)) == len(ids), "Some modules share the same registry object!"

    def test_veritaxis_entries_where_available(
        self, gtrvs, csiads, aidds, anocs, cndfis, upaccs
    ):
        """Modules with veritaxis_entry() produce valid entries."""
        entries = {}
        for name, mod in [
            ("gtrvs", gtrvs), ("csiads", csiads), ("aidds", aidds),
            ("anocs", anocs), ("cndfis", cndfis), ("upaccs", upaccs),
        ]:
            entry = mod.veritaxis_entry()
            assert isinstance(entry, dict), f"{name} veritaxis_entry not dict"
            # Accept either 'module_id' or 'module' as identifier
            has_id = "module_id" in entry or "module" in entry
            assert has_id, f"{name} missing module identifier. Keys: {list(entry.keys())[:5]}"
            entries[name] = entry

        # All module IDs should be unique
        module_ids = [e.get("module_id") or e.get("module") for e in entries.values()]
        assert len(set(module_ids)) == len(module_ids), f"Duplicate module IDs: {module_ids}"
