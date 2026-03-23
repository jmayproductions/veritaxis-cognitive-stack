"""smoke_financial_systems.py — Financial Systems module smoke tests."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import pytest


@pytest.fixture(scope="module")
def contract_record():
    from layer_2_intelligence.financial_systems import ContractRecord, Institution
    return ContractRecord(
        contract_id="c1",
        agency="DoD",
        award_date="2024-01-01",
        award_value_usd=1_500_000.0,
        vendor="TechCorp Inc",
        institution=Institution.BLACKROCK,
    )


@pytest.fixture(scope="module")
def position_record():
    from layer_2_intelligence.financial_systems import PositionRecord
    return PositionRecord(
        ticker="AAPL",
        sector="tech",
        position_value_usd=5_000_000.0,
        change_date="2024-01-01",
        change_pct=2.5,
    )


@pytest.fixture(scope="module")
def fibas_result(contract_record, position_record):
    from layer_2_intelligence.financial_systems import FIBASAnalyzer, Institution
    fa = FIBASAnalyzer()
    return fa.analyze(Institution.BLACKROCK, [contract_record], [position_record])


@pytest.fixture(scope="module")
def defi_profile():
    from layer_2_intelligence.financial_systems import DeFiTracker
    dt = DeFiTracker()
    return dt.analyze_text(
        "Liquidity pool exploit on Ethereum bridge",
        actor_name="CryptoFund",
        wallet="0xDEADBEEF",
    )


# ── Institution Enum ──────────────────────────────────────────────────

class TestInstitutionEnum:
    def test_blackrock_exists(self):
        from layer_2_intelligence.financial_systems import Institution
        assert Institution.BLACKROCK is not None

    def test_vanguard_exists(self):
        from layer_2_intelligence.financial_systems import Institution
        assert Institution.VANGUARD is not None

    def test_state_street_exists(self):
        from layer_2_intelligence.financial_systems import Institution
        assert Institution.STATE_STREET is not None

    def test_at_least_three_members(self):
        from layer_2_intelligence.financial_systems import Institution
        assert len(list(Institution)) >= 3


# ── ContractRecord ────────────────────────────────────────────────────

class TestContractRecord:
    def test_loads(self, contract_record):
        assert contract_record is not None

    def test_contract_id(self, contract_record):
        assert contract_record.contract_id == "c1"

    def test_agency(self, contract_record):
        assert contract_record.agency == "DoD"

    def test_award_value(self, contract_record):
        assert contract_record.award_value_usd == 1_500_000.0

    def test_institution_enum(self, contract_record):
        from layer_2_intelligence.financial_systems import Institution
        assert contract_record.institution == Institution.BLACKROCK


# ── PositionRecord ────────────────────────────────────────────────────

class TestPositionRecord:
    def test_loads(self, position_record):
        assert position_record is not None

    def test_ticker(self, position_record):
        assert position_record.ticker == "AAPL"

    def test_sector(self, position_record):
        assert position_record.sector == "tech"

    def test_position_value(self, position_record):
        assert position_record.position_value_usd == 5_000_000.0


# ── FIBASAnalyzer ─────────────────────────────────────────────────────

class TestFIBASAnalyzer:
    def test_analyze_returns_result(self, fibas_result):
        assert fibas_result is not None

    def test_result_has_institution(self, fibas_result):
        from layer_2_intelligence.financial_systems import Institution
        assert fibas_result.institution == Institution.BLACKROCK

    def test_result_has_composite_risk(self, fibas_result):
        assert hasattr(fibas_result, "composite_risk")
        assert isinstance(fibas_result.composite_risk, float)

    def test_composite_risk_range(self, fibas_result):
        assert 0.0 <= fibas_result.composite_risk <= 1.0

    def test_result_has_risk_tier(self, fibas_result):
        assert hasattr(fibas_result, "risk_tier")

    def test_result_has_contract_count(self, fibas_result):
        assert hasattr(fibas_result, "contract_records_analyzed")
        assert fibas_result.contract_records_analyzed >= 1

    def test_result_has_position_count(self, fibas_result):
        assert hasattr(fibas_result, "position_records_analyzed")
        assert fibas_result.position_records_analyzed >= 1

    def test_result_has_summary(self, fibas_result):
        assert hasattr(fibas_result, "summary")
        assert len(fibas_result.summary) > 0

    def test_revolving_door_param(self, contract_record, position_record):
        from layer_2_intelligence.financial_systems import FIBASAnalyzer, Institution
        fa = FIBASAnalyzer()
        r = fa.analyze(Institution.VANGUARD, [contract_record], [position_record],
                       revolving_door_count=3, board_seats_held=2, dark_pool_fraction=0.15)
        assert r is not None


# ── DeFiTracker ───────────────────────────────────────────────────────

class TestDeFiTracker:
    def test_profile_loads(self, defi_profile):
        assert defi_profile is not None

    def test_profile_actor_name(self, defi_profile):
        assert defi_profile.actor_name == "CryptoFund"

    def test_profile_wallet(self, defi_profile):
        assert defi_profile.wallet_address == "0xDEADBEEF"

    def test_profile_has_risk_tier(self, defi_profile):
        assert hasattr(defi_profile, "risk_tier")

    def test_profile_has_dwfi(self, defi_profile):
        assert hasattr(defi_profile, "dwfi")

    def test_profile_to_dict(self, defi_profile):
        d = defi_profile.to_dict()
        assert isinstance(d, dict)
        assert len(d) > 0

    def test_empty_text_analysis(self):
        from layer_2_intelligence.financial_systems import DeFiTracker
        dt = DeFiTracker()
        r = dt.analyze_text("", actor_name="Unknown")
        assert r is not None


# ── Module Exports ────────────────────────────────────────────────────

class TestExports:
    def test_fibas_analyzer_importable(self):
        from layer_2_intelligence.financial_systems import FIBASAnalyzer
        assert FIBASAnalyzer is not None

    def test_defi_tracker_importable(self):
        from layer_2_intelligence.financial_systems import DeFiTracker
        assert DeFiTracker is not None

    def test_fibas_result_importable(self):
        from layer_2_intelligence.financial_systems import FIBASResult
        assert FIBASResult is not None

    def test_defi_transaction_importable(self):
        from layer_2_intelligence.financial_systems import DeFiTransaction
        assert DeFiTransaction is not None

    def test_export_count(self):
        import layer_2_intelligence.financial_systems as m
        exports = [n for n in dir(m) if not n.startswith("_")]
        assert len(exports) >= 10


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
