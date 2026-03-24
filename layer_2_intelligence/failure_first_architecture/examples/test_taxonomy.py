"""
Unit Tests for Taxonomy System
Section 1 - Validation and classification tests.
"""

import unittest
from pathlib import Path

from ffap.taxonomy import (
    TaxonomyLoader,
    TaxonomyValidator,
    FailureClassifier,
    FailureClass,
    Severity,
    BlastRadius,
    Detectability,
)


class TestTaxonomyLoader(unittest.TestCase):
    """Test taxonomy loading and querying."""

    def setUp(self):
        self.loader = TaxonomyLoader()
        self.loader.load()

    def test_taxonomy_loads_successfully(self):
        """Taxonomy files load without errors."""
        self.assertIsNotNone(self.loader.taxonomy)
        self.assertGreater(len(self.loader.taxonomy), 0)

    def test_all_failure_classes_present(self):
        """All defined failure classes exist in taxonomy."""
        for failure_class in FailureClass:
            self.assertIn(failure_class.value, self.loader.taxonomy)

    def test_get_specific_failure(self):
        """Can retrieve specific failures by class and name."""
        cpu_exhaustion = self.loader.get_failure("infra", "cpu_exhaustion")
        self.assertIsNotNone(cpu_exhaustion)
        self.assertEqual(cpu_exhaustion.name, "cpu_exhaustion")
        self.assertEqual(cpu_exhaustion.failure_class, FailureClass.INFRA)

    def test_agent_failures_exist(self):
        """Agent-specific failures are in taxonomy."""
        hallucination = self.loader.get_failure("agent", "hallucination")
        self.assertIsNotNone(hallucination)
        self.assertEqual(hallucination.severity, Severity.HIGH)

        runaway_recursion = self.loader.get_failure("agent", "runaway_recursion")
        self.assertIsNotNone(runaway_recursion)
        self.assertEqual(runaway_recursion.severity, Severity.CRITICAL)

    def test_find_by_owner(self):
        """Can find all failures owned by a team."""
        platform_failures = self.loader.find_failures_by_owner("platform_team")
        self.assertGreater(len(platform_failures), 0)
        self.assertTrue(all(f.owner == "platform_team" for f in platform_failures))

    def test_find_by_severity(self):
        """Can find all failures of a specific severity."""
        critical_failures = self.loader.find_failures_by_severity(Severity.CRITICAL)
        self.assertGreater(len(critical_failures), 0)
        self.assertTrue(all(f.severity == Severity.CRITICAL for f in critical_failures))

    def test_risk_score_calculation(self):
        """Risk score calculation works correctly."""
        failures = self.loader.get_all_failures()

        for failure in failures:
            score = failure.risk_score()
            self.assertGreaterEqual(score, 1)
            self.assertLessEqual(score, 15)  # Max possible score

            # Existential + low detectability + non-reversible = highest risk
            if (
                failure.severity == Severity.EXISTENTIAL
                and failure.detectability == Detectability.LOW
                and not failure.reversibility
            ):
                self.assertGreater(score, 7)


class TestTaxonomyValidator(unittest.TestCase):
    """Test taxonomy validation rules."""

    def setUp(self):
        self.loader = TaxonomyLoader()
        self.loader.load()
        self.validator = TaxonomyValidator(self.loader)

    def test_all_entries_are_valid(self):
        """All taxonomy entries pass validation."""
        is_valid, errors = self.validator.validate_all()

        if not is_valid:
            print("\nValidation errors found:")
            for name, entry_errors in errors.items():
                print(f"\n{name}:")
                for error in entry_errors:
                    if not error.startswith("WARNING"):
                        print(f"  - {error}")

        # Note: Warnings are okay, but actual validation errors are not
        blocking_errors = {
            name: [e for e in errs if not e.startswith("WARNING")] for name, errs in errors.items()
        }
        blocking_errors = {name: errs for name, errs in blocking_errors.items() if errs}

        self.assertEqual(len(blocking_errors), 0, f"Blocking validation errors: {blocking_errors}")

    def test_security_failures_have_immediate_response(self):
        """Security failures require immediate response."""
        security_failures = [f for f in self.loader.get_all_failures() if f.failure_class == FailureClass.SECURITY]

        for failure in security_failures:
            self.assertIn(failure.default_response, ["immediate_isolation", "immediate_escalation", "reject_and_log"])

    def test_existential_severity_has_correct_blast_radius(self):
        """Existential severity requires organization/legal blast radius."""
        existential = self.loader.find_failures_by_severity(Severity.EXISTENTIAL)

        for failure in existential:
            self.assertIn(failure.blast_radius, [BlastRadius.ORGANIZATION, BlastRadius.LEGAL])

    def test_owners_exist_in_ownership_map(self):
        """All owners are defined in ownership_map.yaml."""
        teams = self.loader.ownership_map.get("teams", {})
        all_failures = self.loader.get_all_failures()

        for failure in all_failures:
            self.assertIn(
                failure.owner, teams, f"Owner '{failure.owner}' for '{failure.name}' not found in ownership map"
            )


class TestFailureClassifier(unittest.TestCase):
    """Test failure classification."""

    def setUp(self):
        self.loader = TaxonomyLoader()
        self.loader.load()
        self.classifier = FailureClassifier(self.loader)

    def test_classify_memory_error(self):
        """MemoryError maps to memory_leak."""
        error = MemoryError("Out of memory")
        entry = self.classifier.classify(error)

        self.assertIsNotNone(entry)
        self.assertEqual(entry.name, "memory_leak")
        self.assertEqual(entry.failure_class, FailureClass.INFRA)

    def test_classify_timeout_error(self):
        """TimeoutError maps to api_timeout."""
        error = TimeoutError("Connection timeout")
        entry = self.classifier.classify(error)

        self.assertIsNotNone(entry)
        self.assertEqual(entry.name, "api_timeout")
        self.assertEqual(entry.failure_class, FailureClass.DEPENDENCY)

    def test_classify_recursion_error(self):
        """RecursionError maps to runaway_recursion."""
        error = RecursionError("Maximum recursion depth exceeded")
        entry = self.classifier.classify(error)

        self.assertIsNotNone(entry)
        self.assertEqual(entry.name, "runaway_recursion")
        self.assertEqual(entry.failure_class, FailureClass.AGENT)

    def test_classify_by_name(self):
        """Direct classification by name works."""
        entry = self.classifier.classify_by_name("agent", "hallucination")

        self.assertIsNotNone(entry)
        self.assertEqual(entry.name, "hallucination")
        self.assertEqual(entry.severity, Severity.HIGH)


class TestTaxonomyCompleteness(unittest.TestCase):
    """Test taxonomy coverage and completeness."""

    def setUp(self):
        self.loader = TaxonomyLoader()
        self.loader.load()

    def test_all_classes_have_failures(self):
        """Every failure class has at least one failure defined."""
        for failure_class in FailureClass:
            failures = [f for f in self.loader.get_all_failures() if f.failure_class == failure_class]
            self.assertGreater(
                len(failures), 0, f"Failure class '{failure_class.value}' has no failures defined"
            )

    def test_agent_class_has_critical_failures(self):
        """Agent class includes key AI/LLM failure modes."""
        agent_failure_names = [
            f.name for f in self.loader.get_all_failures() if f.failure_class == FailureClass.AGENT
        ]

        # Critical agent failures that must be present
        required = ["hallucination", "runaway_recursion", "tool_misuse", "policy_violation"]

        for required_failure in required:
            self.assertIn(required_failure, agent_failure_names)

    def test_all_severities_represented(self):
        """All severity levels are used in taxonomy."""
        all_failures = self.loader.get_all_failures()
        severities_used = {f.severity for f in all_failures}

        for severity in Severity:
            self.assertIn(severity, severities_used, f"No failures use severity '{severity.value}'")


if __name__ == "__main__":
    unittest.main()
