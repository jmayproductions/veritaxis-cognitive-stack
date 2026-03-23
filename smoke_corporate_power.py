"""smoke_corporate_power.py — Corporate Power module smoke tests."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pytest


@pytest.fixture(scope="module")
def contract_anomaly_detector():
    from layer_2_intelligence.corporate_power import ContractAnomalyDetector
    return ContractAnomalyDetector()


@pytest.fixture(scope="module")
def corporate_power_analyzer():
    from layer_2_intelligence.corporate_power import CorporatePowerAnalyzer
    return CorporatePowerAnalyzer()


@pytest.fixture(scope="module")
def sample_contracts():
    from layer_2_intelligence.corporate_power import ContractRecord
    return [
        ContractRecord(value_mn=15.0, vendor="TechCorp", year=2024, no_bid=False, revolving_door_linked=False),
        ContractRecord(value_mn=8.5, vendor="DefenseCo", year=2024, no_bid=True, revolving_door_linked=True),
        ContractRecord(value_mn=22.0, vendor="TechCorp", year=2023, no_bid=False, revolving_door_linked=False),
    ]


# ── Instantiation ─────────────────────────────────────────────────────

class TestInstantiation:
    def test_contract_anomaly_detector_loads(self, contract_anomaly_detector):
        assert contract_anomaly_detector is not None

    def test_corporate_power_analyzer_loads(self, corporate_power_analyzer):
        assert corporate_power_analyzer is not None


# ── ContractAnomalyDetector ───────────────────────────────────────────

class TestContractAnomalyDetector:
    def test_analyze_with_contracts(self, contract_anomaly_detector, sample_contracts):
        result = contract_anomaly_detector.analyze("entity_1", sample_contracts)
        assert result is not None

    def test_result_has_entity_id(self, contract_anomaly_detector, sample_contracts):
        result = contract_anomaly_detector.analyze("entity_1", sample_contracts)
        assert result.entity_id == "entity_1"

    def test_result_has_anomaly_score(self, contract_anomaly_detector, sample_contracts):
        result = contract_anomaly_detector.analyze("entity_1", sample_contracts)
        assert hasattr(result, "anomaly_score")
        assert isinstance(result.anomaly_score, (int, float))

    def test_result_has_flags(self, contract_anomaly_detector, sample_contracts):
        result = contract_anomaly_detector.analyze("entity_1", sample_contracts)
        assert hasattr(result, "flags")

    def test_result_has_no_bid_fraction(self, contract_anomaly_detector, sample_contracts):
        result = contract_anomaly_detector.analyze("entity_1", sample_contracts)
        assert hasattr(result, "no_bid_fraction")
        assert 0.0 <= result.no_bid_fraction <= 1.0

    def test_result_has_revolving_door_fraction(self, contract_anomaly_detector, sample_contracts):
        result = contract_anomaly_detector.analyze("entity_1", sample_contracts)
        assert hasattr(result, "revolving_door_fraction")
        assert 0.0 <= result.revolving_door_fraction <= 1.0

    def test_empty_contracts_list(self, contract_anomaly_detector):
        result = contract_anomaly_detector.analyze("entity_2", [])
        assert result.entity_id == "entity_2"

    def test_single_contract(self, contract_anomaly_detector):
        from layer_2_intelligence.corporate_power import ContractRecord
        cr = ContractRecord(value_mn=5.0, vendor="VendorA", year=2025, no_bid=False, revolving_door_linked=False)
        result = contract_anomaly_detector.analyze("entity_3", [cr])
        assert result is not None


# ── CorporatePowerAnalyzer ────────────────────────────────────────────

class TestCorporatePowerAnalyzer:
    def test_has_analyze_entity(self, corporate_power_analyzer):
        assert hasattr(corporate_power_analyzer, "analyze_entity")

    def test_has_analyze_all(self, corporate_power_analyzer):
        assert hasattr(corporate_power_analyzer, "analyze_all")

    def test_has_rank_by_influence(self, corporate_power_analyzer):
        assert hasattr(corporate_power_analyzer, "rank_by_influence")


# ── Corporate Agent Classes ───────────────────────────────────────────

class TestCorporateAgents:
    def test_blackrock_agent_importable(self):
        from layer_2_intelligence.corporate_power import BlackRockAgent
        assert BlackRockAgent is not None

    def test_amazon_agent_importable(self):
        from layer_2_intelligence.corporate_power import AmazonAgent
        assert AmazonAgent is not None

    def test_boeing_agent_importable(self):
        from layer_2_intelligence.corporate_power import BoeingAgent
        assert BoeingAgent is not None

    def test_esg_contradiction_analyzer_importable(self):
        from layer_2_intelligence.corporate_power import ESGContradictionAnalyzer
        assert ESGContradictionAnalyzer is not None


# ── Module Exports ────────────────────────────────────────────────────

class TestExports:
    def test_contract_record_importable(self):
        from layer_2_intelligence.corporate_power import ContractRecord
        assert ContractRecord is not None

    def test_contract_anomaly_result_importable(self):
        from layer_2_intelligence.corporate_power import ContractAnomalyResult
        assert ContractAnomalyResult is not None

    def test_export_count(self):
        import layer_2_intelligence.corporate_power as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        assert len(exports) >= 20


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
