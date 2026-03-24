"""
Test suite for Meta Framework.
Run with: pytest
"""

import pytest
from pathlib import Path
import tempfile
import shutil

from meta_framework import SystemAuditor, AuditConfig, ReportExporter
from meta_framework.models import ReadinessLevel, AuditCategory


class TestSystemAuditor:
    """Test SystemAuditor functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.config = AuditConfig.default()
        self.auditor = SystemAuditor(self.config)
        
    def test_auditor_initialization(self):
        """Test auditor can be initialized."""
        assert self.auditor is not None
        assert self.auditor.config == self.config
    
    def test_audit_invalid_path(self):
        """Test audit fails gracefully with invalid path."""
        with pytest.raises(ValueError):
            self.auditor.audit_system("/nonexistent/path")
    
    def test_audit_current_directory(self):
        """Test auditing current directory."""
        report = self.auditor.audit_system(".")
        
        assert report is not None
        assert report.overall_score >= 0
        assert report.overall_score <= 100
        assert report.overall_level in ReadinessLevel
        assert len(report.category_scores) == 4
    
    def test_category_scores(self):
        """Test that all categories are scored."""
        report = self.auditor.audit_system(".")
        
        assert AuditCategory.ARCHITECTURE in report.category_scores
        assert AuditCategory.FAILURE_HANDLING in report.category_scores
        assert AuditCategory.EXTENDABILITY in report.category_scores
        assert AuditCategory.RISK_EXPOSURE in report.category_scores


class TestAuditConfig:
    """Test AuditConfig functionality."""
    
    def test_default_config(self):
        """Test default configuration."""
        config = AuditConfig.default()
        assert config is not None
        assert config.category_weights.architecture == 0.30
    
    def test_strict_config(self):
        """Test strict configuration."""
        config = AuditConfig.strict()
        assert config.scoring_thresholds.min_documentation_coverage == 0.90
        assert config.report_config.honesty_level == "brutal"
    
    def test_lenient_config(self):
        """Test lenient configuration."""
        config = AuditConfig.lenient()
        assert config.scoring_thresholds.min_documentation_coverage == 0.50
    
    def test_category_weights_sum(self):
        """Test category weights sum to 1.0."""
        config = AuditConfig.default()
        total = (
            config.category_weights.architecture +
            config.category_weights.failure_handling +
            config.category_weights.extendability +
            config.category_weights.risk_exposure
        )
        assert abs(total - 1.0) < 0.01


class TestReportExporter:
    """Test ReportExporter functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        auditor = SystemAuditor(AuditConfig.default())
        self.report = auditor.audit_system(".")
        self.exporter = ReportExporter(self.report)
    
    def test_to_markdown(self):
        """Test markdown export."""
        markdown = self.exporter.to_markdown()
        
        assert "# System Readiness Audit Report" in markdown
        assert self.report.project_name in markdown
        assert str(self.report.overall_score) in markdown
    
    def test_to_html(self):
        """Test HTML export."""
        html = self.exporter.to_html()
        
        assert "<!DOCTYPE html>" in html
        assert self.report.project_name in html
        assert str(self.report.overall_score) in html
    
    def test_to_json(self):
        """Test JSON export."""
        import json
        json_str = self.exporter.to_json()
        data = json.loads(json_str)
        
        assert data["project_name"] == self.report.project_name
        assert data["overall_score"] == self.report.overall_score
    
    def test_to_summary(self):
        """Test summary export."""
        summary = self.exporter.to_summary()
        
        assert self.report.project_name in summary
        assert str(self.report.overall_score) in summary
    
    def test_save_to_file(self):
        """Test saving report to file."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir)
            
            # Test markdown
            md_path = self.exporter.save_to_file(output_path, "markdown")
            assert md_path.exists()
            assert md_path.suffix == ".md"
            
            # Test HTML
            html_path = self.exporter.save_to_file(output_path, "html")
            assert html_path.exists()
            assert html_path.suffix == ".html"
            
            # Test JSON
            json_path = self.exporter.save_to_file(output_path, "json")
            assert json_path.exists()
            assert json_path.suffix == ".json"


class TestReadinessLevel:
    """Test ReadinessLevel enum."""
    
    def test_emoji_properties(self):
        """Test emoji properties."""
        assert ReadinessLevel.GREEN.emoji == "🟢"
        assert ReadinessLevel.YELLOW.emoji == "🟡"
        assert ReadinessLevel.RED.emoji == "🔴"
    
    def test_label_properties(self):
        """Test label properties."""
        assert "READY" in ReadinessLevel.GREEN.label
        assert "CAUTION" in ReadinessLevel.YELLOW.label
        assert "NOT READY" in ReadinessLevel.RED.label


class TestAuditReport:
    """Test AuditReport functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        auditor = SystemAuditor(AuditConfig.default())
        self.report = auditor.audit_system(".")
    
    def test_report_structure(self):
        """Test report has required fields."""
        assert self.report.project_name
        assert self.report.project_path
        assert self.report.audit_timestamp
        assert self.report.executive_summary
        assert self.report.honest_assessment
        assert self.report.scaling_recommendation
    
    def test_production_ready_property(self):
        """Test is_production_ready property."""
        result = self.report.is_production_ready
        assert isinstance(result, bool)
    
    def test_scale_ready_property(self):
        """Test is_scale_ready property."""
        result = self.report.is_scale_ready
        assert isinstance(result, bool)
    
    def test_get_priority_actions(self):
        """Test getting priority actions."""
        actions = self.report.get_priority_actions(3)
        assert len(actions) <= 3
        
        # Check they're sorted by priority
        if len(actions) > 1:
            for i in range(len(actions) - 1):
                assert actions[i].priority <= actions[i + 1].priority
    
    def test_to_dict(self):
        """Test converting report to dictionary."""
        data = self.report.to_dict()
        
        assert isinstance(data, dict)
        assert "project_name" in data
        assert "overall_score" in data
        assert "category_scores" in data


def test_integration_full_workflow():
    """Test complete workflow from config to report."""
    # Create config
    config = AuditConfig.default()
    config.verbose = False
    
    # Run audit
    auditor = SystemAuditor(config)
    report = auditor.audit_system(".")
    
    # Check report
    assert report.overall_score >= 0
    assert report.overall_score <= 100
    
    # Export report
    exporter = ReportExporter(report)
    markdown = exporter.to_markdown()
    assert len(markdown) > 0
    
    # Check readiness
    if report.is_production_ready:
        assert report.overall_level != ReadinessLevel.RED


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
