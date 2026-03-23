"""
🔄 XCODER Hardened Loop Integration Test
=========================================

Demonstrates the complete hardened porting pipeline with:
- Input validation
- Code testing
- Error recovery
- Comprehensive debug logging
"""

import json
from pathlib import Path
from typing import Dict, Any

from xcoder import (
    # Core
    XcoderAgent, PortingConfig, XcodeConfig,
    PlatformType, UIFramework, LanguageType,
    DebugLevel,
    
    # Components
    SourceAnalyzer, CodeTranslator, Validator,
    TestHarness, SafeExecutor, DebugLogger,
    
    # Models
    CodeUnit, PortingStatus,
)


class HardenedLoopDemo:
    """Demonstrates the hardened autonomous loop."""
    
    def __init__(self, source_path: Path, output_path: Path):
        self.source = source_path
        self.output = output_path
    
    def run_full_hardened_port(self) -> Dict[str, Any]:
        """
        Run complete hardened porting with:
        ✅ Input validation
        ✅ Testing at each step
        ✅ Error recovery
        ✅ Debug logging
        ✅ Comprehensive reporting
        """
        
        # Create agent with full hardening enabled
        agent = XcoderAgent(
            config=PortingConfig(
                target_platform=PlatformType.IOS,
                target_ui=UIFramework.SWIFTUI,
                translate_tests=True,
            ),
            xcode_config=XcodeConfig(
                project_name="HardenedApp",
                organization_identifier="com.hardened",
                development_team="TEAM123456",
            ),
            debug_level=DebugLevel.DEBUG,  # Full debug output
            auto_build=True,               # Build automatically
            auto_fix=True,                 # Fix errors automatically
        )
        
        # Run porting
        result = agent.port(
            source_path=self.source,
            output_path=self.output,
            project_name="HardenedApp"
        )
        
        # Collect comprehensive report
        report = {
            "overall": {
                "success": result.success,
                "status": result.status.value,
                "duration_seconds": result.duration_seconds,
                "files_translated": result.files_translated,
                "lines_translated": result.lines_translated,
                "errors": result.errors,
            },
            "debug": agent.debug.get_report(),
            "tests": agent.tests.get_report(),
            "agent_state": {
                "phase": agent.state.phase.name if agent.state else "N/A",
                "iterations": agent.state.iteration if agent.state else 0,
                "build_attempts": agent.state.build_attempts if agent.state else 0,
                "translation_errors": agent.state.translation_errors if agent.state else [],
            }
        }
        
        return report
    
    def run_step_by_step_hardened(self) -> Dict[str, Any]:
        """
        Run step-by-step with explicit validation and testing.
        """
        
        debug = DebugLogger(DebugLevel.DEBUG)
        validator = Validator(debug)
        tests = TestHarness(debug)
        executor = SafeExecutor(debug)
        
        results = {
            "stages": {}
        }
        
        # STAGE 1: ANALYZE
        print("\n📊 STAGE 1: Analyzing source project")
        print("=" * 50)
        
        analyzer = SourceAnalyzer(self.source)
        success, project, error = executor.execute(
            analyzer.analyze,
            retry_count=2
        )
        
        if not success:
            debug.error(f"Analysis failed: {error}", category="analyze")
            return {"error": f"Analysis failed: {error}"}
        
        debug.info(
            f"Analysis complete: {project.total_files} files, {project.total_lines} lines",
            category="analyze",
            files=project.total_files,
            lines=project.total_lines
        )
        
        results["stages"]["analyze"] = {
            "success": True,
            "files": project.total_files,
            "lines": project.total_lines,
            "language": project.primary_language.value if project.primary_language else None,
        }
        
        # STAGE 2: VALIDATE SOURCES
        print("\n✅ STAGE 2: Validating source code units")
        print("=" * 50)
        
        valid_units = []
        validation_errors = []
        
        for i, unit in enumerate(project.code_units):
            is_valid, errors = validator.validate_code_unit(unit)
            
            if is_valid:
                valid_units.append(unit)
                print(f"  ✓ {unit.name}")
                debug.info(f"Unit valid: {unit.name}", category="validate")
            else:
                validation_errors.append({
                    "unit": unit.name,
                    "errors": errors
                })
                print(f"  ✗ {unit.name}: {errors[0]}")
                debug.warning(f"Unit invalid: {unit.name}", category="validate", errors=errors)
        
        print(f"\nValidation: {len(valid_units)}/{len(project.code_units)} units valid")
        
        results["stages"]["validate"] = {
            "success": True,
            "valid_units": len(valid_units),
            "total_units": len(project.code_units),
            "validation_errors": validation_errors,
        }
        
        # STAGE 3: TRANSLATE WITH TESTING
        print("\n🔄 STAGE 3: Translating code with testing")
        print("=" * 50)
        
        translator = CodeTranslator(
            source_language=project.primary_language or LanguageType.PYTHON,
            target_language=LanguageType.SWIFT,
        )
        
        translated_units = []
        translation_failures = []
        test_results = {
            "total": 0,
            "passed": 0,
            "failed": 0,
        }
        
        for i, unit in enumerate(valid_units[:5]):  # Limit for demo
            print(f"\n  [{i+1}/{min(5, len(valid_units))}] Translating {unit.name}")
            
            # Translate
            success, translated, error = executor.execute(
                translator.translate,
                args=(unit,),
                retry_count=2
            )
            
            if not success:
                translation_failures.append({
                    "unit": unit.name,
                    "error": error
                })
                print(f"      ❌ Translation failed: {error}")
                debug.error(f"Translation failed", category="translate", unit=unit.name, error=error)
                continue
            
            # Validate translated code
            is_valid, errors = validator.validate_translated_code(
                translated.translated_code,
                LanguageType.SWIFT
            )
            
            if not is_valid:
                print(f"      ⚠️  Validation failed: {errors[0]}")
                debug.warning(f"Translated code invalid", category="validate", errors=errors)
            
            # Test translated code
            all_passed = tests.run_all_tests(translated.translated_code, LanguageType.SWIFT)
            
            if all_passed:
                print(f"      ✓ All tests passed")
                debug.info(f"Tests passed for {unit.name}", category="test")
                test_results["passed"] += 1
            else:
                print(f"      ⚠️  Some tests failed")
                debug.warning(f"Tests failed for {unit.name}", category="test")
                test_results["failed"] += 1
            
            test_results["total"] += 1
            translated_units.append(translated)
        
        print(f"\nTranslation: {len(translated_units)} units translated")
        print(f"Tests: {test_results['passed']}/{test_results['total']} passed")
        
        results["stages"]["translate"] = {
            "success": True,
            "units_translated": len(translated_units),
            "translation_failures": translation_failures,
            "tests": test_results,
        }
        
        # STAGE 4: COLLECT REPORTS
        print("\n📊 STAGE 4: Final reports")
        print("=" * 50)
        
        debug_report = debug.get_report()
        test_report = tests.get_report()
        
        results["debug_summary"] = {
            "total_events": debug_report["total_events"],
            "duration_seconds": debug_report["duration_seconds"],
            "event_levels": debug_report["events_by_level"],
            "categories": debug_report["categories"],
        }
        
        results["test_summary"] = {
            "total_tests": test_report["total_tests"],
            "passed": test_report["passed"],
            "failed": test_report["failed"],
            "success_rate": test_report["success_rate"],
        }
        
        print(f"Debug events: {debug_report['total_events']}")
        print(f"Duration: {debug_report['duration_seconds']:.2f}s")
        print(f"Test success rate: {test_report['success_rate']:.1f}%")
        
        return results
    
    def save_report(self, report: Dict[str, Any], filename: str = "hardened_report.json"):
        """Save report to JSON file."""
        report_path = self.output / filename
        report_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(report_path, "w") as f:
            json.dump(report, f, indent=2)
        
        print(f"\n💾 Report saved to: {report_path}")


def main():
    """Run demonstration."""
    
    print("\n" + "=" * 60)
    print("🔒 XCODER HARDENED LOOP DEMONSTRATION")
    print("=" * 60)
    
    # Paths
    source_path = Path("./test_source")
    output_path = Path("./test_output")
    
    # Demo 1: Automatic hardened port
    print("\n📌 DEMO 1: Automatic Hardened Port")
    print("-" * 60)
    
    demo = HardenedLoopDemo(source_path, output_path)
    
    # Note: This would require actual source project
    # Uncomment to run:
    # report = demo.run_full_hardened_port()
    # demo.save_report(report, "auto_hardened_report.json")
    
    print("(Requires actual source project)")
    
    # Demo 2: Step-by-step hardened port
    print("\n📌 DEMO 2: Step-by-Step Hardened Port")
    print("-" * 60)
    
    # Note: This would require actual source project
    # Uncomment to run:
    # results = demo.run_step_by_step_hardened()
    # demo.save_report(results, "step_by_step_report.json")
    
    print("(Requires actual source project)")
    
    # Demo 3: Show what the hardening includes
    print("\n📌 DEMO 3: Hardening Components")
    print("-" * 60)
    
    print("\n✅ Input Validation:")
    print("  • Code unit validation (fields, size, syntax)")
    print("  • Translated code validation (brackets, quotes, imports)")
    print("  • File path validation (absolute paths)")
    
    print("\n✅ Automatic Testing:")
    print("  • Syntax checking (braces, brackets, quotes)")
    print("  • Import verification (known frameworks)")
    print("  • Naming conventions (PascalCase, camelCase)")
    print("  • Code quality metrics (line length, TODOs)")
    
    print("\n✅ Error Recovery:")
    print("  • Retry on failures (exponential backoff)")
    print("  • Auto-fix with LLM (test fixes before applying)")
    print("  • Iteration limit (prevent infinite loops)")
    
    print("\n✅ Debug Logging:")
    print("  • Multi-level debug output (SILENT to TRACE)")
    print("  • Event categorization (analyze, translate, test, build)")
    print("  • Persistent logging to file")
    print("  • Structured event data")
    
    print("\n✅ Comprehensive Reporting:")
    print("  • Debug event summary")
    print("  • Test results and success rates")
    print("  • Translation statistics")
    print("  • Build attempt tracking")
    
    print("\n" + "=" * 60)
    print("🎯 The auto-loop now includes DEBUG and TEST at every stage!")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
