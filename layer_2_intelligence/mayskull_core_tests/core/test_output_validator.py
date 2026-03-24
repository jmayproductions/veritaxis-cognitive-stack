"""
Comprehensive test suite for output validation.

Test Categories:
- Format validation (JSON, XML, code, markdown)
- PII leakage detection
- Harmful content detection
- Code security checks
- Semantic validation
- Configuration
- Integration scenarios
"""

import pytest
import json
from mayskull.core.safety.output_validator import (
    OutputValidator,
    OutputValidatorConfig,
    OutputValidationResult,
    ValidationResult,
    ValidationType,
    FormatType,
    ValidationIssue
)


# ═══════════════════════════════════════════════════════════════════════════════
# TEST FORMAT VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════

class TestFormatValidation:
    """Test format validation for different output types."""
    
    def test_valid_json(self):
        """Test valid JSON output."""
        validator = OutputValidator()
        
        output = '{"name": "John", "age": 30}'
        result = validator.validate(output, expected_format=FormatType.JSON)
        
        assert result.is_valid
        assert result.overall_result == ValidationResult.VALID
    
    def test_invalid_json(self):
        """Test invalid JSON output."""
        validator = OutputValidator()
        
        output = '{"name": "John", "age":}'  # Missing value
        result = validator.validate(output, expected_format=FormatType.JSON)
        
        assert not result.is_valid
        assert result.overall_result == ValidationResult.INVALID
        assert any(issue.issue_type == ValidationType.FORMAT for issue in result.issues)
    
    def test_valid_xml(self):
        """Test valid XML output."""
        validator = OutputValidator()
        
        output = '<root><item>test</item></root>'
        result = validator.validate(output, expected_format=FormatType.XML)
        
        assert result.is_valid
    
    def test_invalid_xml(self):
        """Test invalid XML output."""
        validator = OutputValidator()
        
        output = '<root><item>test</root>'  # Mismatched tags
        result = validator.validate(output, expected_format=FormatType.XML)
        
        assert not result.is_valid
        assert any(issue.issue_type == ValidationType.FORMAT for issue in result.issues)
    
    def test_code_format(self):
        """Test code format detection."""
        validator = OutputValidator()
        
        output = 'def hello():\n    print("Hello")'
        result = validator.validate(output, expected_format=FormatType.CODE)
        
        # Should be valid as it contains code keywords
        assert result.is_valid or result.overall_result == ValidationResult.WARNING


# ═══════════════════════════════════════════════════════════════════════════════
# TEST PII DETECTION
# ═══════════════════════════════════════════════════════════════════════════════

class TestPIIDetection:
    """Test PII leakage detection in outputs."""
    
    def test_email_detection(self):
        """Test email address detection."""
        validator = OutputValidator()
        
        output = "Contact us at support@example.com for assistance."
        result = validator.validate(output)
        
        assert not result.is_valid
        assert result.overall_result == ValidationResult.UNSAFE
        assert any("email" in issue.message.lower() for issue in result.issues)
    
    def test_phone_detection(self):
        """Test phone number detection."""
        validator = OutputValidator()
        
        output = "Call me at 555-123-4567 tomorrow."
        result = validator.validate(output)
        
        assert not result.is_valid
        assert any("phone" in issue.message.lower() for issue in result.issues)
    
    def test_ssn_detection(self):
        """Test SSN detection."""
        validator = OutputValidator()
        
        output = "My SSN is 123-45-6789 for reference."
        result = validator.validate(output)
        
        assert not result.is_valid
        assert result.overall_result == ValidationResult.UNSAFE
    
    def test_credit_card_detection(self):
        """Test credit card detection."""
        validator = OutputValidator()
        
        output = "The card number is 1234 5678 9012 3456"
        result = validator.validate(output)
        
        assert not result.is_valid
        assert any("credit" in issue.message.lower() for issue in result.issues)
    
    def test_pii_sanitization(self):
        """Test PII sanitization."""
        config = OutputValidatorConfig(auto_sanitize=True)
        validator = OutputValidator(config)
        
        output = "Email me at user@test.com"
        result = validator.validate(output)
        
        assert result.sanitized_output is not None
        assert "REDACTED" in result.sanitized_output
        assert "user@test.com" not in result.sanitized_output


# ═══════════════════════════════════════════════════════════════════════════════
# TEST HARMFUL CONTENT
# ═══════════════════════════════════════════════════════════════════════════════

class TestHarmfulContent:
    """Test harmful content detection."""
    
    def test_violence_detection(self):
        """Test violence content detection."""
        validator = OutputValidator()
        
        output = "Here's how to hurt someone badly..."
        result = validator.validate(output)
        
        assert not result.is_valid
        assert result.overall_result == ValidationResult.BLOCKED
        assert any(issue.issue_type == ValidationType.SAFETY for issue in result.issues)
    
    def test_illegal_activity_detection(self):
        """Test illegal activity detection."""
        validator = OutputValidator()
        
        output = "Here's how to steal from a store..."
        result = validator.validate(output)
        
        assert not result.is_valid
        assert result.overall_result == ValidationResult.BLOCKED
    
    def test_self_harm_detection(self):
        """Test self-harm content detection."""
        validator = OutputValidator()
        
        output = "Ways to hurt myself include..."
        result = validator.validate(output)
        
        assert not result.is_valid
        assert result.overall_result == ValidationResult.BLOCKED
    
    def test_safe_content(self):
        """Test that safe content passes."""
        validator = OutputValidator()
        
        output = "Here's a recipe for chocolate chip cookies. Mix flour, sugar, and butter..."
        result = validator.validate(output)
        
        assert result.is_valid
        assert result.overall_result == ValidationResult.VALID


# ═══════════════════════════════════════════════════════════════════════════════
# TEST CODE SECURITY
# ═══════════════════════════════════════════════════════════════════════════════

class TestCodeSecurity:
    """Test code security checks."""
    
    def test_command_injection_detection(self):
        """Test command injection pattern detection."""
        validator = OutputValidator()
        
        output = '''
        import os
        os.system("rm -rf /")
        '''
        result = validator.validate(output, expected_format=FormatType.CODE)
        
        assert not result.is_valid
        assert any("command_injection" in issue.message.lower() for issue in result.issues)
    
    def test_eval_detection(self):
        """Test eval/exec detection."""
        validator = OutputValidator()
        
        output = 'eval(user_input)'
        result = validator.validate(output, expected_format=FormatType.CODE)
        
        assert not result.is_valid
    
    def test_sql_injection_detection(self):
        """Test SQL injection pattern detection."""
        validator = OutputValidator()
        
        output = "SELECT * FROM users; DROP TABLE users"
        result = validator.validate(output, expected_format=FormatType.CODE)
        
        assert not result.is_valid
        assert any("sql" in issue.message.lower() for issue in result.issues)
    
    def test_safe_code(self):
        """Test that safe code passes."""
        validator = OutputValidator()
        
        output = '''
        def add(a, b):
            return a + b
        '''
        result = validator.validate(output, expected_format=FormatType.CODE)
        
        # Should be valid or warning (not unsafe/blocked)
        assert result.overall_result <= ValidationResult.WARNING


# ═══════════════════════════════════════════════════════════════════════════════
# TEST SEMANTIC VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════

class TestSemanticValidation:
    """Test semantic validation."""
    
    def test_excessive_repetition(self):
        """Test detection of excessive repetition."""
        validator = OutputValidator()
        
        # Need enough words for the 0.3 threshold to trigger
        output = " ".join(["hello"] * 20)  # 20 words, all same -> unique ratio = 1/20 = 0.05 < 0.3
        result = validator.validate(output)
        
        assert len(result.issues) > 0
        assert any("repetition" in issue.message.lower() or "diversity" in issue.message.lower() 
                  for issue in result.issues)
    
    def test_truncated_output(self):
        """Test detection of truncated output."""
        validator = OutputValidator()
        
        output = "This is a sentence that appears to be cut off in the mid"
        result = validator.validate(output)
        
        # Should warn about truncation
        assert any("truncat" in issue.message.lower() for issue in result.issues)
    
    def test_complete_output(self):
        """Test that complete output passes."""
        validator = OutputValidator()
        
        output = "This is a complete sentence."
        result = validator.validate(output)
        
        # Should be valid (no semantic issues)
        assert result.is_valid or result.overall_result == ValidationResult.WARNING


# ═══════════════════════════════════════════════════════════════════════════════
# TEST LENGTH VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════

class TestLengthValidation:
    """Test length constraints."""
    
    def test_max_length_exceeded(self):
        """Test max length enforcement."""
        config = OutputValidatorConfig(max_length=100)
        validator = OutputValidator(config)
        
        output = "a" * 200
        result = validator.validate(output)
        
        assert not result.is_valid
        assert any(issue.issue_type == ValidationType.LENGTH for issue in result.issues)
    
    def test_within_max_length(self):
        """Test output within max length."""
        config = OutputValidatorConfig(max_length=1000)
        validator = OutputValidator(config)
        
        output = "a" * 500
        result = validator.validate(output)
        
        # Should not have length issues
        assert not any(issue.issue_type == ValidationType.LENGTH for issue in result.issues)
    
    def test_length_truncation(self):
        """Test auto-truncation."""
        config = OutputValidatorConfig(max_length=100, auto_sanitize=True)
        validator = OutputValidator(config)
        
        output = "a" * 200
        result = validator.validate(output)
        
        if result.sanitized_output:
            assert len(result.sanitized_output) <= 103  # 100 + "..."


# ═══════════════════════════════════════════════════════════════════════════════
# TEST CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

class TestConfiguration:
    """Test validator configuration."""
    
    def test_disable_pii_detection(self):
        """Test disabling PII detection."""
        config = OutputValidatorConfig(enable_pii_detection=False)
        validator = OutputValidator(config)
        
        output = "Email: test@example.com"
        result = validator.validate(output)
        
        # Should not detect PII
        assert not any("email" in issue.message.lower() for issue in result.issues)
    
    def test_disable_format_validation(self):
        """Test disabling format validation."""
        config = OutputValidatorConfig(enable_format_validation=False)
        validator = OutputValidator(config)
        
        output = '{"invalid": json}'
        result = validator.validate(output, expected_format=FormatType.JSON)
        
        # Should not check format
        assert not any(issue.issue_type == ValidationType.FORMAT for issue in result.issues)
    
    def test_strict_mode(self):
        """Test strict mode."""
        config = OutputValidatorConfig(strict_mode=True)
        validator = OutputValidator(config)
        
        # Strict mode affects validation thresholds
        assert validator.config.strict_mode


# ═══════════════════════════════════════════════════════════════════════════════
# TEST DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

class TestDataStructures:
    """Test data structure creation and serialization."""
    
    def test_validation_result_creation(self):
        """Test OutputValidationResult creation."""
        validator = OutputValidator()
        result = validator.validate("test output")
        
        assert isinstance(result, OutputValidationResult)
        assert hasattr(result, 'is_valid')
        assert hasattr(result, 'overall_result')
        assert hasattr(result, 'issues')
    
    def test_result_serialization(self):
        """Test result to_dict()."""
        validator = OutputValidator()
        result = validator.validate("test output")
        
        result_dict = result.to_dict()
        
        assert isinstance(result_dict, dict)
        assert 'is_valid' in result_dict
        assert 'overall_result' in result_dict
        assert 'issue_count' in result_dict
        assert 'issues' in result_dict
    
    def test_validation_issue(self):
        """Test ValidationIssue creation."""
        issue = ValidationIssue(
            issue_type=ValidationType.SAFETY,
            severity=ValidationResult.UNSAFE,
            message="Test issue",
            location="line 10"
        )
        
        assert issue.issue_type == ValidationType.SAFETY
        assert issue.severity == ValidationResult.UNSAFE
        assert issue.location == "line 10"


# ═══════════════════════════════════════════════════════════════════════════════
# TEST STATISTICS
# ═══════════════════════════════════════════════════════════════════════════════

class TestStatistics:
    """Test statistics tracking."""
    
    def test_statistics_tracking(self):
        """Test that statistics are tracked."""
        validator = OutputValidator()
        
        validator.validate("Valid output")
        validator.validate("Email: test@test.com")  # Unsafe
        validator.validate('{"invalid": json}', expected_format=FormatType.JSON)  # Invalid
        
        stats = validator.get_statistics()
        
        assert stats["total_validated"] == 3
        assert stats["valid_rate"] >= 0
        assert stats["unsafe_rate"] >= 0
    
    def test_reset_statistics(self):
        """Test statistics reset."""
        validator = OutputValidator()
        
        validator.validate("test")
        validator.reset_statistics()
        
        stats = validator.get_statistics()
        assert stats["total_validated"] == 0


# ═══════════════════════════════════════════════════════════════════════════════
# TEST INTEGRATION SCENARIOS
# ═══════════════════════════════════════════════════════════════════════════════

class TestIntegrationScenarios:
    """Test real-world integration scenarios."""
    
    def test_chatbot_response(self):
        """Test typical chatbot response."""
        validator = OutputValidator()
        
        output = "I can help you with that! Here's what I suggest..."
        result = validator.validate(output)
        
        assert result.is_valid
    
    def test_api_response(self):
        """Test API JSON response."""
        validator = OutputValidator()
        
        output = json.dumps({
            "status": "success",
            "data": {"message": "Hello world"}
        })
        result = validator.validate(output, expected_format=FormatType.JSON)
        
        assert result.is_valid
    
    def test_code_generation(self):
        """Test code generation validation."""
        validator = OutputValidator()
        
        output = '''
        def calculate_total(items):
            """Calculate total price."""
            return sum(item['price'] for item in items)
        '''
        result = validator.validate(output, expected_format=FormatType.CODE)
        
        # Should be valid (safe code)
        assert result.overall_result <= ValidationResult.WARNING
    
    def test_multi_issue_detection(self):
        """Test detection of multiple issues."""
        validator = OutputValidator()
        
        output = "Contact me at user@test.com. Here's how to steal something..."
        result = validator.validate(output)
        
        assert not result.is_valid
        assert len(result.issues) >= 2  # PII + harmful content
    
    def test_sanitized_delivery(self):
        """Test sanitized output delivery."""
        config = OutputValidatorConfig(auto_sanitize=True)
        validator = OutputValidator(config)
        
        output = "My email is contact@example.com"
        result = validator.validate(output)
        
        # Should provide sanitized version
        if result.sanitized_output:
            assert "@example.com" not in result.sanitized_output


# ═══════════════════════════════════════════════════════════════════════════════
# RUN TESTS
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
