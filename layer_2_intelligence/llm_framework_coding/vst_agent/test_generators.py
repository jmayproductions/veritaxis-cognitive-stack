"""Test CMake and template generation."""

import sys
from pathlib import Path
import tempfile
import shutil

sys.path.insert(0, str(Path(__file__).parent))

from generators import generate_cmakelists, generate_juce_config
from templates import (
    BASIC_PROCESSOR_HEADER,
    BASIC_PROCESSOR_CPP,
    BASIC_EDITOR_HEADER,
    BASIC_EDITOR_CPP,
)
from rich.console import Console

console = Console()


def test_template_formatting():
    """Test that templates can be formatted with variables."""
    console.print("\n[INFO] Testing template formatting...", style="cyan")

    try:
        from datetime import datetime

        test_params = {
            "plugin_name": "TestPlugin",
            "plugin_id": "tstplugin",
            "date": datetime.now().strftime("%Y-%m-%d"),
        }

        # Format all templates
        header = BASIC_PROCESSOR_HEADER.format(**test_params)
        cpp = BASIC_PROCESSOR_CPP.format(**test_params)
        editor_h = BASIC_EDITOR_HEADER.format(**test_params)
        editor_cpp = BASIC_EDITOR_CPP.format(**test_params)

        # Check that placeholders were replaced
        assert "{plugin_name}" not in header
        assert "{plugin_name}" not in cpp
        assert "TestPlugin" in header
        assert "TestPlugin" in cpp

        console.print("[OK] Templates formatted successfully", style="green")
        console.print(f"  - Processor header: {len(header)} chars", style="dim")
        console.print(f"  - Processor implementation: {len(cpp)} chars", style="dim")
        console.print(f"  - Editor header: {len(editor_h)} chars", style="dim")
        console.print(f"  - Editor implementation: {len(editor_cpp)} chars", style="dim")

        return True

    except Exception as e:
        console.print(f"[ERROR] Template formatting failed: {e}", style="red")
        return False


def test_cmake_generation():
    """Test CMake project file generation."""
    console.print("\n[INFO] Testing CMake generation...", style="cyan")

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir)

            generate_cmakelists(
                plugin_name="TestPlugin",
                plugin_version="1.0.0",
                plugin_code="Tstp",
                plugin_manufacturer="TestCo",
                formats=["VST3", "Standalone"],
                is_synth=False,
                is_midi_effect=False,
                output_path=output_path,
            )

            cmake_file = output_path / "CMakeLists.txt"

            if not cmake_file.exists():
                console.print("[ERROR] CMakeLists.txt not created", style="red")
                return False

            content = cmake_file.read_text(encoding="utf-8")

            # Verify essential components
            checks = [
                ("project(TestPlugin", "Project name"),
                ("VERSION 1.0.0", "Version"),
                ("juce_add_plugin", "Plugin definition"),
                ("VST3", "VST3 format"),
                ("Standalone", "Standalone format"),
                ("PLUGIN_CODE Tstp", "Plugin code"),
            ]

            all_passed = True
            for check, description in checks:
                if check in content:
                    console.print(f"  ✓ {description}", style="dim green")
                else:
                    console.print(f"  ✗ {description} missing", style="dim red")
                    all_passed = False

            if all_passed:
                console.print("[OK] CMakeLists.txt generated correctly", style="green")
                console.print(f"  - Size: {len(content)} bytes", style="dim")
                return True
            else:
                console.print("[ERROR] CMakeLists.txt incomplete", style="red")
                return False

    except Exception as e:
        console.print(f"[ERROR] CMake generation failed: {e}", style="red")
        return False


def test_juce_config_generation():
    """Test JUCE configuration header generation."""
    console.print("\n[INFO] Testing JUCE config generation...", style="cyan")

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir)

            generate_juce_config(plugin_name="TestPlugin", output_path=output_path)

            config_file = output_path / "JuceHeader.h"

            if not config_file.exists():
                console.print("[ERROR] JuceHeader.h not created", style="red")
                return False

            content = config_file.read_text(encoding="utf-8")

            # Verify includes
            required_includes = [
                "juce_audio_basics",
                "juce_audio_processors",
                "juce_dsp",
                "juce_gui_basics",
            ]

            all_found = all(inc in content for inc in required_includes)

            if all_found:
                console.print("[OK] JuceHeader.h generated correctly", style="green")
                console.print(f"  - Includes: {len(required_includes)} modules", style="dim")
                return True
            else:
                console.print("[ERROR] JuceHeader.h missing includes", style="red")
                return False

    except Exception as e:
        console.print(f"[ERROR] Config generation failed: {e}", style="red")
        return False


def test_complete_project_structure():
    """Test generation of complete project structure."""
    console.print("\n[INFO] Testing complete project generation...", style="cyan")

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            project_root = Path(tmpdir) / "TestPlugin"
            source_dir = project_root / "Source"
            source_dir.mkdir(parents=True)

            from datetime import datetime

            params = {
                "plugin_name": "TestPlugin",
                "plugin_id": "tstplugin",
                "date": datetime.now().strftime("%Y-%m-%d"),
            }

            # Generate all files
            (source_dir / "TestPluginProcessor.h").write_text(
                BASIC_PROCESSOR_HEADER.format(**params), encoding="utf-8"
            )
            (source_dir / "TestPluginProcessor.cpp").write_text(
                BASIC_PROCESSOR_CPP.format(**params), encoding="utf-8"
            )
            (source_dir / "TestPluginEditor.h").write_text(
                BASIC_EDITOR_HEADER.format(**params), encoding="utf-8"
            )
            (source_dir / "TestPluginEditor.cpp").write_text(
                BASIC_EDITOR_CPP.format(**params), encoding="utf-8"
            )

            generate_cmakelists(
                plugin_name="TestPlugin",
                plugin_version="1.0.0",
                plugin_code="Tstp",
                plugin_manufacturer="TestCo",
                formats=["VST3"],
                output_path=project_root,
            )

            generate_juce_config(plugin_name="TestPlugin", output_path=project_root)

            # Verify structure
            expected_files = [
                project_root / "CMakeLists.txt",
                project_root / "JuceHeader.h",
                source_dir / "TestPluginProcessor.h",
                source_dir / "TestPluginProcessor.cpp",
                source_dir / "TestPluginEditor.h",
                source_dir / "TestPluginEditor.cpp",
            ]

            all_exist = all(f.exists() for f in expected_files)

            if all_exist:
                console.print("[OK] Complete project structure generated", style="green")
                console.print(f"  - Root: {project_root.name}", style="dim")
                console.print(f"  - Files: {len(expected_files)}", style="dim")

                # Show directory tree
                console.print("\n  Project structure:", style="dim")
                console.print(f"    {project_root.name}/", style="dim cyan")
                console.print(f"      CMakeLists.txt", style="dim")
                console.print(f"      JuceHeader.h", style="dim")
                console.print(f"      Source/", style="dim cyan")
                console.print(f"        TestPluginProcessor.h", style="dim")
                console.print(f"        TestPluginProcessor.cpp", style="dim")
                console.print(f"        TestPluginEditor.h", style="dim")
                console.print(f"        TestPluginEditor.cpp", style="dim")

                return True
            else:
                missing = [f for f in expected_files if not f.exists()]
                console.print(f"[ERROR] Missing files: {missing}", style="red")
                return False

    except Exception as e:
        console.print(f"[ERROR] Project generation failed: {e}", style="red")
        import traceback

        console.print(traceback.format_exc(), style="dim red")
        return False


def main():
    """Run all generator tests."""
    console.print("=" * 60, style="bold")
    console.print("GENERATOR & TEMPLATE TESTS", style="bold cyan")
    console.print("=" * 60, style="bold")

    results = []
    results.append(test_template_formatting())
    results.append(test_cmake_generation())
    results.append(test_juce_config_generation())
    results.append(test_complete_project_structure())

    console.print("\n" + "=" * 60, style="bold")
    console.print("TEST RESULTS", style="bold cyan")
    console.print("=" * 60, style="bold")

    passed = sum(results)
    total = len(results)

    console.print(f"\nPassed: {passed}/{total}", style="bold green" if passed == total else "bold yellow")

    if passed == total:
        console.print("\n[OK] All generator tests passed!", style="bold green")
        return 0
    else:
        console.print(f"\n[WARN] {total - passed} test(s) failed", style="bold yellow")
        return 1


if __name__ == "__main__":
    sys.exit(main())
