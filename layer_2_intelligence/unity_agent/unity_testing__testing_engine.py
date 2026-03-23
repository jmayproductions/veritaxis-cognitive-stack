"""
Unity Testing Engine
Generates comprehensive testing systems for Unity projects
Module #194
"""

import os
from datetime import datetime
from unity_testing.generators.unit_tests import UnitTestGenerator
from unity_testing.generators.integration_tests import IntegrationTestGenerator
from unity_testing.generators.playmode_tests import PlayModeTestGenerator
from unity_testing.generators.performance_tests import PerformanceTestGenerator


class TestingEngine:
    """Main engine for generating Unity testing systems"""
    
    def __init__(self, output_dir: str = "Generated_Testing_Systems"):
        self.output_dir = output_dir
        self.generators = {
            'UnitTests': UnitTestGenerator(),
            'IntegrationTests': IntegrationTestGenerator(),
            'PlayModeTests': PlayModeTestGenerator(),
            'PerformanceTests': PerformanceTestGenerator()
        }
        self.generated_files = {}
        
    def generate_all(self) -> dict:
        """Generate all testing systems"""
        print("=" * 80)
        print("Unity Testing Framework Generator")
        print("Module #194 - Comprehensive Testing Infrastructure")
        print("=" * 80)
        print()
        
        # Create output directory
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Generate Unit Tests
        print("Generating Unit Test Framework...")
        unit_dir = os.path.join(self.output_dir, "Unit")
        self.generated_files['UnitTests'] = self.generators['UnitTests'].generate(unit_dir)
        print(f"  ✓ TestRunner.cs")
        print(f"  ✓ MockFactory.cs")
        print(f"  ✓ AssertionHelpers.cs")
        print()
        
        # Generate Integration Tests
        print("Generating Integration Test Framework...")
        integration_dir = os.path.join(self.output_dir, "Integration")
        self.generated_files['IntegrationTests'] = self.generators['IntegrationTests'].generate(integration_dir)
        print(f"  ✓ SceneTestHarness.cs")
        print(f"  ✓ ComponentTester.cs")
        print(f"  ✓ SystemTester.cs")
        print()
        
        # Generate PlayMode Tests
        print("Generating PlayMode Test Framework...")
        playmode_dir = os.path.join(self.output_dir, "PlayMode")
        self.generated_files['PlayModeTests'] = self.generators['PlayModeTests'].generate(playmode_dir)
        print(f"  ✓ PlayModeRunner.cs")
        print(f"  ✓ GameplayTester.cs")
        print(f"  ✓ UITester.cs")
        print()
        
        # Generate Performance Tests
        print("Generating Performance Test Framework...")
        performance_dir = os.path.join(self.output_dir, "Performance")
        self.generated_files['PerformanceTests'] = self.generators['PerformanceTests'].generate(performance_dir)
        print(f"  ✓ PerformanceBenchmark.cs")
        print(f"  ✓ StressTest.cs")
        print(f"  ✓ ProfilerIntegration.cs")
        print()
        
        # Generate summary
        self._generate_summary()
        
        print("=" * 80)
        print("Testing Framework Generation Complete!")
        print(f"Output Directory: {os.path.abspath(self.output_dir)}")
        print(f"Total Systems: 12")
        print("=" * 80)
        
        return self.generated_files
    
    def _generate_summary(self):
        """Generate a markdown summary of all generated files"""
        summary_path = os.path.join(self.output_dir, "GENERATION_SUMMARY.md")
        
        with open(summary_path, 'w', encoding='utf-8') as f:
            f.write("# Unity Testing Framework - Generation Summary\n\n")
            f.write(f"**Module #194**  \n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  \n")
            f.write(f"**Version:** 1.0.0\n\n")
            
            f.write("## Overview\n\n")
            f.write("This module provides comprehensive testing infrastructure for Unity projects:\n\n")
            f.write("- **Unit Tests**: Test runner, mock factory, and assertion helpers\n")
            f.write("- **Integration Tests**: Scene testing, component testing, and system testing\n")
            f.write("- **PlayMode Tests**: Gameplay testing, UI testing, and simulation tools\n")
            f.write("- **Performance Tests**: Benchmarking, stress testing, and profiler integration\n\n")
            
            f.write("## Generated Files\n\n")
            
            total_files = 0
            for category, files in self.generated_files.items():
                f.write(f"### {category}\n\n")
                for filename in files.keys():
                    f.write(f"- `{filename}`\n")
                    total_files += 1
                f.write("\n")
            
            f.write(f"**Total Files Generated:** {total_files}\n\n")
            
            f.write("## System Breakdown\n\n")
            f.write("### Unit Test Systems (3)\n")
            f.write("1. **TestRunner**: Base class with setup/teardown, async support\n")
            f.write("2. **MockFactory**: Mock object creation and dependency injection\n")
            f.write("3. **AssertionHelpers**: Unity-specific custom assertions\n\n")
            
            f.write("### Integration Test Systems (3)\n")
            f.write("1. **SceneTestHarness**: Scene loading/unloading for tests\n")
            f.write("2. **ComponentTester**: Isolated component testing framework\n")
            f.write("3. **SystemTester**: Multi-component system testing\n\n")
            
            f.write("### PlayMode Test Systems (3)\n")
            f.write("1. **PlayModeRunner**: Runtime simulation with time control\n")
            f.write("2. **GameplayTester**: Gameplay mechanics testing utilities\n")
            f.write("3. **UITester**: Unity UI testing and interaction simulation\n\n")
            
            f.write("### Performance Test Systems (3)\n")
            f.write("1. **PerformanceBenchmark**: Execution time and memory profiling\n")
            f.write("2. **StressTest**: Load testing and stability verification\n")
            f.write("3. **ProfilerIntegration**: Unity Profiler API integration\n\n")
            
            f.write("## Features\n\n")
            f.write("- ✅ NUnit framework integration\n")
            f.write("- ✅ Unity Test Framework support\n")
            f.write("- ✅ Async test support (IEnumerator)\n")
            f.write("- ✅ Editor-only guards (#if UNITY_EDITOR)\n")
            f.write("- ✅ Automatic cleanup and resource management\n")
            f.write("- ✅ Scene lifecycle management\n")
            f.write("- ✅ Component isolation testing\n")
            f.write("- ✅ Input simulation\n")
            f.write("- ✅ Performance benchmarking\n")
            f.write("- ✅ Memory profiling\n")
            f.write("- ✅ Stress testing capabilities\n")
            f.write("- ✅ UI interaction testing\n\n")
            
            f.write("## Usage Examples\n\n")
            
            f.write("### Unit Test Example\n")
            f.write("```csharp\n")
            f.write("[TestFixture]\n")
            f.write("public class PlayerTests : TestRunner\n")
            f.write("{\n")
            f.write("    [Test]\n")
            f.write("    public void TestPlayerHealth()\n")
            f.write("    {\n")
            f.write("        var player = CreateTestGameObject(\"Player\");\n")
            f.write("        var health = AddTestComponent<HealthComponent>(player);\n")
            f.write("        \n")
            f.write("        health.TakeDamage(10);\n")
            f.write("        AssertApproximately(90, health.CurrentHealth);\n")
            f.write("    }\n")
            f.write("}\n")
            f.write("```\n\n")
            
            f.write("### Integration Test Example\n")
            f.write("```csharp\n")
            f.write("[UnityTest]\n")
            f.write("public IEnumerator TestCombatSystem()\n")
            f.write("{\n")
            f.write("    var tester = new SystemTester(\"Combat\");\n")
            f.write("    tester.AddActor(\"Player\", typeof(PlayerController));\n")
            f.write("    tester.AddActor(\"Enemy\", typeof(EnemyAI));\n")
            f.write("    tester.Setup();\n")
            f.write("    \n")
            f.write("    yield return tester.WaitForSystemState(t => \n")
            f.write("        t.GetActor(\"Enemy\") == null, 5f);\n")
            f.write("    \n")
            f.write("    tester.Teardown();\n")
            f.write("}\n")
            f.write("```\n\n")
            
            f.write("### PlayMode Test Example\n")
            f.write("```csharp\n")
            f.write("[UnityTest]\n")
            f.write("public IEnumerator TestPlayerJump()\n")
            f.write("{\n")
            f.write("    yield return GameplayTester.TestPlayerAction(\n")
            f.write("        player,\n")
            f.write("        p => p.Jump(),\n")
            f.write("        p => !p.IsGrounded);\n")
            f.write("}\n")
            f.write("```\n\n")
            
            f.write("### Performance Test Example\n")
            f.write("```csharp\n")
            f.write("[Test]\n")
            f.write("public void BenchmarkSpawning()\n")
            f.write("{\n")
            f.write("    var benchmark = new PerformanceBenchmark(\"Spawn100Enemies\");\n")
            f.write("    benchmark.Measure(() => SpawnEnemies(100));\n")
            f.write("    benchmark.AssertPerformance(maxMs: 16.0f, maxMemoryKB: 1024);\n")
            f.write("}\n")
            f.write("```\n\n")
            
            f.write("## Integration Notes\n\n")
            f.write("1. Copy generated files to `Assets/Tests/` or `Assets/Editor/Tests/`\n")
            f.write("2. Install Unity Test Framework via Package Manager\n")
            f.write("3. Create test assemblies (asmdef) for editor and play mode tests\n")
            f.write("4. Reference NUnit framework in test assemblies\n")
            f.write("5. Use Test Runner window (Window > General > Test Runner)\n\n")
            
            f.write("## Best Practices\n\n")
            f.write("- **Isolate Tests**: Each test should be independent\n")
            f.write("- **Use Setup/Teardown**: Always clean up resources\n")
            f.write("- **Mock Dependencies**: Use MockFactory for external dependencies\n")
            f.write("- **Test Edge Cases**: Cover error conditions and boundaries\n")
            f.write("- **Performance Budget**: Set realistic performance targets\n")
            f.write("- **Async Tests**: Use IEnumerator for time-dependent tests\n")
            f.write("- **Descriptive Names**: Name tests clearly (Test_WhenX_ThenY)\n\n")
            
            f.write("## Dependencies\n\n")
            f.write("- Unity Test Framework (com.unity.test-framework)\n")
            f.write("- NUnit 3.x\n")
            f.write("- Unity 2019.4 or later\n\n")
            
            f.write("---\n")
            f.write("*Generated by Unity Testing Engine - Module #194*\n")


def main():
    """Main entry point for testing engine"""
    engine = TestingEngine()
    engine.generate_all()


if __name__ == "__main__":
    main()
