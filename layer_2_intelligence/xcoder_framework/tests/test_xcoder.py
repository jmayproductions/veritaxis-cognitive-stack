"""
🧪 XCODER Tests
================

Comprehensive test suite for the Xcoder framework.
"""

import pytest
import tempfile
import os
from pathlib import Path
from dataclasses import asdict

# Import framework components
from xcoder.models import (
    PlatformType, LanguageType, UIFramework, ComplexityLevel,
    SourceProject, TargetProject, CodeUnit, PortingConfig, PortingPlan
)
from xcoder.analyzer import (
    SourceAnalyzer, DependencyMapper, CodePatternDetector, ComplexityEstimator
)
from xcoder.translator import (
    SwiftTranslator, UITranslator, CodeTranslator
)
from xcoder.generator import (
    SwiftCodeGenerator, XcodeProjectGenerator
)


# =============================================================================
# MODEL TESTS
# =============================================================================

class TestModels:
    """Tests for data models."""
    
    def test_platform_type_enum(self):
        """Test platform type enumeration."""
        assert PlatformType.IOS.value == "ios"
        assert PlatformType.MACOS.value == "macos"
        assert PlatformType.UNIVERSAL.value == "universal"
    
    def test_language_type_enum(self):
        """Test language type enumeration."""
        assert LanguageType.PYTHON.value == "python"
        assert LanguageType.SWIFT.value == "swift"
        assert LanguageType.CSHARP.value == "csharp"
    
    def test_ui_framework_enum(self):
        """Test UI framework enumeration."""
        assert UIFramework.SWIFTUI.value == "swiftui"
        assert UIFramework.UIKIT.value == "uikit"
        assert UIFramework.APPKIT.value == "appkit"
    
    def test_source_project_creation(self):
        """Test SourceProject dataclass."""
        project = SourceProject(
            path=Path("/test/project"),
            name="TestProject",
            languages=[LanguageType.PYTHON],
            frameworks=["flask", "requests"]
        )
        assert project.name == "TestProject"
        assert LanguageType.PYTHON in project.languages
        assert "flask" in project.frameworks
    
    def test_target_project_defaults(self):
        """Test TargetProject default values."""
        target = TargetProject(
            path=Path("/test/output"),
            name="TestApp"
        )
        assert target.platform == PlatformType.IOS
        assert target.ui_framework == UIFramework.SWIFTUI
        assert target.min_deployment == "17.0"
    
    def test_code_unit_creation(self):
        """Test CodeUnit dataclass."""
        unit = CodeUnit(
            name="test_module",
            source_path=Path("/test/source.py"),
            source_language=LanguageType.PYTHON,
            source_code="print('hello')"
        )
        assert unit.name == "test_module"
        assert unit.source_language == LanguageType.PYTHON
    
    def test_porting_config(self):
        """Test PortingConfig options."""
        config = PortingConfig(
            platform=PlatformType.MACOS,
            ui_framework=UIFramework.APPKIT,
            swift_concurrency=True,
            use_swiftdata=True
        )
        assert config.platform == PlatformType.MACOS
        assert config.use_swiftdata is True


# =============================================================================
# ANALYZER TESTS
# =============================================================================

class TestSourceAnalyzer:
    """Tests for source code analyzer."""
    
    @pytest.fixture
    def temp_project(self):
        """Create a temporary project structure."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create Python files
            py_dir = Path(tmpdir) / "src"
            py_dir.mkdir()
            
            (py_dir / "main.py").write_text("""
import requests
from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return "Hello, World!"

if __name__ == '__main__':
    app.run()
""")
            
            (py_dir / "utils.py").write_text("""
import json
import os

def load_config(path):
    with open(path) as f:
        return json.load(f)
""")
            
            yield Path(tmpdir)
    
    def test_detect_languages(self, temp_project):
        """Test language detection."""
        analyzer = SourceAnalyzer(temp_project)
        languages = analyzer.detect_languages()
        assert LanguageType.PYTHON in languages
    
    def test_discover_files(self, temp_project):
        """Test file discovery."""
        analyzer = SourceAnalyzer(temp_project)
        files = analyzer.discover_files()
        assert len(files) >= 2
        assert any(f.name == "main.py" for f in files)
    
    def test_analyze_project(self, temp_project):
        """Test full project analysis."""
        analyzer = SourceAnalyzer(temp_project)
        project = analyzer.analyze()
        assert project.name is not None
        assert len(project.languages) > 0


class TestDependencyMapper:
    """Tests for dependency mapping."""
    
    def test_python_dependency_mapping(self):
        """Test Python to Apple framework mapping."""
        mapper = DependencyMapper()
        
        # Test common mappings
        assert "Foundation" in mapper.map_dependency("json", LanguageType.PYTHON)
        assert "Foundation" in mapper.map_dependency("os", LanguageType.PYTHON)
    
    def test_network_dependency_mapping(self):
        """Test network library mapping."""
        mapper = DependencyMapper()
        
        # HTTP libraries should map to URLSession
        result = mapper.map_dependency("requests", LanguageType.PYTHON)
        assert "Foundation" in result or "URLSession" in str(result)
    
    def test_ui_dependency_mapping(self):
        """Test UI library mapping."""
        mapper = DependencyMapper()
        
        # UI libraries should map to SwiftUI/UIKit
        result = mapper.map_dependency("tkinter", LanguageType.PYTHON)
        assert "SwiftUI" in result or "UIKit" in str(result)


class TestCodePatternDetector:
    """Tests for code pattern detection."""
    
    def test_detect_networking_pattern(self):
        """Test networking pattern detection."""
        detector = CodePatternDetector()
        
        code = """
import requests

response = requests.get('https://api.example.com')
data = response.json()
"""
        patterns = detector.detect(code, LanguageType.PYTHON)
        assert "networking" in patterns or "http" in str(patterns).lower()
    
    def test_detect_database_pattern(self):
        """Test database pattern detection."""
        detector = CodePatternDetector()
        
        code = """
import sqlite3

conn = sqlite3.connect('data.db')
cursor = conn.cursor()
cursor.execute('SELECT * FROM users')
"""
        patterns = detector.detect(code, LanguageType.PYTHON)
        assert "database" in patterns or "sqlite" in str(patterns).lower()


class TestComplexityEstimator:
    """Tests for complexity estimation."""
    
    def test_simple_code_complexity(self):
        """Test simple code complexity."""
        estimator = ComplexityEstimator()
        
        code = """
def hello():
    print("Hello, World!")
"""
        complexity = estimator.estimate(code)
        assert complexity == ComplexityLevel.LOW or complexity == ComplexityLevel.MEDIUM
    
    def test_complex_code_complexity(self):
        """Test complex code complexity."""
        estimator = ComplexityEstimator()
        
        code = """
class ComplexService:
    def __init__(self):
        self.cache = {}
        self.lock = threading.Lock()
    
    async def process_batch(self, items):
        results = []
        async with aiohttp.ClientSession() as session:
            for item in items:
                if item.id in self.cache:
                    result = self.cache[item.id]
                else:
                    try:
                        async with session.get(item.url) as resp:
                            data = await resp.json()
                            result = self.transform(data)
                            self.cache[item.id] = result
                    except Exception as e:
                        result = self.handle_error(e, item)
                results.append(result)
        return results
"""
        complexity = estimator.estimate(code)
        assert complexity in [ComplexityLevel.HIGH, ComplexityLevel.CRITICAL]


# =============================================================================
# TRANSLATOR TESTS
# =============================================================================

class TestSwiftTranslator:
    """Tests for Swift code translation."""
    
    @pytest.fixture
    def translator(self):
        return SwiftTranslator()
    
    def test_translate_variable_declaration(self, translator):
        """Test variable declaration translation."""
        python_code = "name = 'John'"
        swift_code = translator.translate_expression(python_code)
        assert "let" in swift_code or "var" in swift_code
        assert "String" in swift_code or '"' in swift_code
    
    def test_translate_function(self, translator):
        """Test function translation."""
        python_code = """
def greet(name):
    return f"Hello, {name}!"
"""
        swift_code = translator.translate(python_code)
        assert "func" in swift_code
        assert "greet" in swift_code
        assert "return" in swift_code
    
    def test_translate_class(self, translator):
        """Test class translation."""
        python_code = """
class User:
    def __init__(self, name, age):
        self.name = name
        self.age = age
    
    def greet(self):
        return f"Hello, I'm {self.name}"
"""
        swift_code = translator.translate(python_code)
        assert "class" in swift_code or "struct" in swift_code
        assert "User" in swift_code
        assert "name" in swift_code
    
    def test_translate_type_hints(self, translator):
        """Test type hint translation."""
        python_code = "def add(a: int, b: int) -> int:"
        swift_code = translator.translate(python_code)
        assert "Int" in swift_code
    
    def test_translate_list_to_array(self, translator):
        """Test list to Array translation."""
        python_code = "items: List[str] = []"
        swift_code = translator.translate_type(python_code)
        assert "[String]" in swift_code or "Array<String>" in swift_code


class TestUITranslator:
    """Tests for UI framework translation."""
    
    @pytest.fixture
    def translator(self):
        return UITranslator(target_framework=UIFramework.SWIFTUI)
    
    def test_button_translation(self, translator):
        """Test button component translation."""
        # Generic button concept
        ui_element = {"type": "button", "text": "Click Me", "action": "handleClick"}
        swift_ui = translator.translate_component(ui_element)
        assert "Button" in swift_ui
        assert "Click Me" in swift_ui
    
    def test_text_field_translation(self, translator):
        """Test text field translation."""
        ui_element = {"type": "text_field", "placeholder": "Enter name"}
        swift_ui = translator.translate_component(ui_element)
        assert "TextField" in swift_ui
    
    def test_list_view_translation(self, translator):
        """Test list view translation."""
        ui_element = {"type": "list", "items": "items"}
        swift_ui = translator.translate_component(ui_element)
        assert "List" in swift_ui or "ForEach" in swift_ui


class TestCodeTranslator:
    """Tests for full code translation."""
    
    def test_translate_code_unit(self):
        """Test CodeUnit translation."""
        translator = CodeTranslator()
        
        unit = CodeUnit(
            name="utils",
            source_path=Path("/test/utils.py"),
            source_language=LanguageType.PYTHON,
            source_code="""
def format_name(first, last):
    return f"{first} {last}"

def is_valid_email(email):
    return "@" in email and "." in email
"""
        )
        
        result = translator.translate(unit, LanguageType.SWIFT)
        assert result.target_language == LanguageType.SWIFT
        assert "func" in result.translated_code
    
    def test_preserve_logic(self):
        """Test that translation preserves logic."""
        translator = CodeTranslator()
        
        python_code = """
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)
"""
        
        unit = CodeUnit(
            name="math",
            source_path=Path("/test/math.py"),
            source_language=LanguageType.PYTHON,
            source_code=python_code
        )
        
        result = translator.translate(unit, LanguageType.SWIFT)
        # Should contain recursive call
        assert "factorial" in result.translated_code
        assert "return" in result.translated_code


# =============================================================================
# GENERATOR TESTS
# =============================================================================

class TestSwiftCodeGenerator:
    """Tests for Swift code generation."""
    
    @pytest.fixture
    def generator(self):
        return SwiftCodeGenerator()
    
    def test_generate_struct(self, generator):
        """Test struct generation."""
        code = generator.generate_struct(
            name="User",
            properties=[
                ("id", "UUID"),
                ("name", "String"),
                ("age", "Int")
            ]
        )
        assert "struct User" in code
        assert "let id: UUID" in code
        assert "var name: String" in code
    
    def test_generate_class(self, generator):
        """Test class generation."""
        code = generator.generate_class(
            name="UserService",
            protocols=["ObservableObject"],
            properties=[("users", "[User]", "@Published")]
        )
        assert "class UserService" in code
        assert "ObservableObject" in code
        assert "@Published" in code
    
    def test_generate_enum(self, generator):
        """Test enum generation."""
        code = generator.generate_enum(
            name="Status",
            cases=["pending", "active", "completed"]
        )
        assert "enum Status" in code
        assert "case pending" in code
    
    def test_generate_swiftui_view(self, generator):
        """Test SwiftUI view generation."""
        code = generator.generate_view(
            name="HomeView",
            state_properties=[("items", "[Item]", "[]")],
            body_content="List(items) { item in Text(item.name) }"
        )
        assert "struct HomeView: View" in code
        assert "@State" in code
        assert "var body: some View" in code


class TestXcodeProjectGenerator:
    """Tests for Xcode project generation."""
    
    def test_generate_project_structure(self):
        """Test project structure generation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir)
            
            target = TargetProject(
                path=output_path,
                name="TestApp",
                platform=PlatformType.IOS,
                ui_framework=UIFramework.SWIFTUI
            )
            
            generator = XcodeProjectGenerator(target)
            generator.generate_structure()
            
            # Check directories were created
            assert (output_path / "TestApp").exists()
            assert (output_path / "TestApp.xcodeproj").exists()
    
    def test_generate_info_plist(self):
        """Test Info.plist generation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir)
            
            target = TargetProject(
                path=output_path,
                name="TestApp",
                bundle_id="com.test.testapp"
            )
            
            generator = XcodeProjectGenerator(target)
            generator.generate_structure()
            generator.generate_info_plist()
            
            plist_path = output_path / "TestApp" / "Info.plist"
            assert plist_path.exists()
            
            content = plist_path.read_text()
            assert "com.test.testapp" in content
    
    def test_generate_app_file(self):
        """Test App.swift generation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir)
            
            target = TargetProject(
                path=output_path,
                name="TestApp"
            )
            
            generator = XcodeProjectGenerator(target)
            generator.generate_structure()
            generator.generate_app_file()
            
            app_path = output_path / "TestApp" / "TestAppApp.swift"
            assert app_path.exists()
            
            content = app_path.read_text()
            assert "@main" in content
            assert "struct TestAppApp: App" in content


# =============================================================================
# INTEGRATION TESTS
# =============================================================================

class TestIntegration:
    """Integration tests for full porting pipeline."""
    
    @pytest.fixture
    def sample_python_project(self):
        """Create a sample Python project for porting."""
        with tempfile.TemporaryDirectory() as tmpdir:
            project_path = Path(tmpdir) / "sample_app"
            project_path.mkdir()
            
            # Create main.py
            (project_path / "main.py").write_text("""
from dataclasses import dataclass
from typing import List
import json

@dataclass
class Task:
    id: int
    title: str
    completed: bool = False

class TaskManager:
    def __init__(self):
        self.tasks: List[Task] = []
    
    def add_task(self, title: str) -> Task:
        task = Task(id=len(self.tasks) + 1, title=title)
        self.tasks.append(task)
        return task
    
    def complete_task(self, task_id: int) -> bool:
        for task in self.tasks:
            if task.id == task_id:
                task.completed = True
                return True
        return False
    
    def get_pending_tasks(self) -> List[Task]:
        return [t for t in self.tasks if not t.completed]

if __name__ == '__main__':
    manager = TaskManager()
    manager.add_task("Learn Swift")
    manager.add_task("Build iOS App")
    print(manager.get_pending_tasks())
""")
            
            # Create requirements.txt
            (project_path / "requirements.txt").write_text("")
            
            yield project_path
    
    def test_full_porting_pipeline(self, sample_python_project):
        """Test complete porting from Python to Swift."""
        with tempfile.TemporaryDirectory() as output_dir:
            output_path = Path(output_dir)
            
            # 1. Analyze
            analyzer = SourceAnalyzer(sample_python_project)
            source_project = analyzer.analyze()
            
            assert LanguageType.PYTHON in source_project.languages
            
            # 2. Create target
            target = TargetProject(
                path=output_path,
                name="TaskApp",
                platform=PlatformType.IOS,
                ui_framework=UIFramework.SWIFTUI
            )
            
            # 3. Translate
            translator = CodeTranslator()
            translated_units = []
            
            for unit in source_project.code_units:
                if unit.source_language == LanguageType.PYTHON:
                    translated = translator.translate(unit, LanguageType.SWIFT)
                    translated_units.append(translated)
            
            # 4. Generate
            generator = XcodeProjectGenerator(target)
            generator.generate_structure()
            generator.generate_app_file()
            generator.generate_info_plist()
            
            # Save translated code
            for unit in translated_units:
                output_file = output_path / "TaskApp" / f"{unit.name}.swift"
                output_file.write_text(unit.translated_code)
            
            # 5. Verify
            assert (output_path / "TaskApp.xcodeproj").exists()
            assert (output_path / "TaskApp" / "TaskAppApp.swift").exists()
            
            # Check translated code exists
            if translated_units:
                assert (output_path / "TaskApp" / f"{translated_units[0].name}.swift").exists()


# =============================================================================
# RUN TESTS
# =============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
