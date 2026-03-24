"""
🔍 XCODER Source Code Analyzer
===============================

Analyzes Windows source projects to understand structure,
dependencies, patterns, and complexity for porting.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Set, Tuple
from pathlib import Path
import re
import json
import ast
from datetime import datetime

from .models import (
    SourceProject, CodeUnit, Dependency, TranslationMapping,
    LanguageType, UIFramework, DependencyType, ComplexityLevel,
    PortingPlan, PortingStep, PortingStatus, PlatformType
)


# =============================================================================
# LANGUAGE DETECTION PATTERNS
# =============================================================================

LANGUAGE_EXTENSIONS = {
    ".py": LanguageType.PYTHON,
    ".pyw": LanguageType.PYTHON,
    ".cs": LanguageType.CSHARP,
    ".cpp": LanguageType.CPP,
    ".cc": LanguageType.CPP,
    ".cxx": LanguageType.CPP,
    ".c": LanguageType.C,
    ".h": LanguageType.C,
    ".hpp": LanguageType.CPP,
    ".js": LanguageType.JAVASCRIPT,
    ".jsx": LanguageType.JAVASCRIPT,
    ".ts": LanguageType.TYPESCRIPT,
    ".tsx": LanguageType.TYPESCRIPT,
    ".java": LanguageType.JAVA,
    ".kt": LanguageType.KOTLIN,
    ".rs": LanguageType.RUST,
    ".go": LanguageType.GO,
}

UI_FRAMEWORK_PATTERNS = {
    UIFramework.WPF: [
        r"<Window\s", r"xmlns=\"http://schemas.microsoft.com/winfx",
        r"\.xaml$", r"using\s+System\.Windows"
    ],
    UIFramework.WINFORMS: [
        r"System\.Windows\.Forms", r"InitializeComponent\(\)",
        r"\.Designer\.cs$", r"partial\s+class\s+\w+\s*:\s*Form"
    ],
    UIFramework.QT: [
        r"#include\s+<Q", r"QApplication", r"QWidget",
        r"\.ui$", r"Q_OBJECT"
    ],
    UIFramework.TKINTER: [
        r"import\s+tkinter", r"from\s+tkinter", r"Tk\(\)",
        r"ttk\.", r"\.mainloop\(\)"
    ],
    UIFramework.PYGAME: [
        r"import\s+pygame", r"pygame\.init\(\)", r"pygame\.display",
        r"pygame\.event", r"pygame\.sprite"
    ],
    UIFramework.ELECTRON: [
        r"electron", r"BrowserWindow", r"ipcMain",
        r"ipcRenderer", r"remote"
    ],
    UIFramework.REACT: [
        r"import\s+React", r"from\s+['\"]react['\"]",
        r"useState", r"useEffect", r"<.*\/>"
    ],
}


# =============================================================================
# SOURCE ANALYZER
# =============================================================================

class SourceAnalyzer:
    """
    Analyzes source project structure and content.
    
    Example:
        analyzer = SourceAnalyzer()
        project = analyzer.analyze_project(Path("./my_windows_app"))
        print(f"Found {len(project.code_units)} files")
        print(f"Primary language: {project.primary_language}")
    """
    
    def __init__(
        self,
        include_tests: bool = True,
        include_docs: bool = False,
        max_file_size_kb: int = 1000,
    ):
        self.include_tests = include_tests
        self.include_docs = include_docs
        self.max_file_size_kb = max_file_size_kb
        
        # Patterns to exclude
        self.exclude_dirs = {
            "__pycache__", "node_modules", ".git", ".svn",
            "venv", ".venv", "env", ".env", "build", "dist",
            "bin", "obj", ".vs", ".idea", "packages"
        }
    
    def analyze_project(self, path: Path) -> SourceProject:
        """
        Analyze a complete source project.
        
        Args:
            path: Path to project root
            
        Returns:
            SourceProject with analysis results
        """
        path = Path(path).resolve()
        
        project = SourceProject(
            name=path.name,
            path=path,
            analyzed_at=datetime.now()
        )
        
        # Discover all code files
        for file_path in self._discover_files(path):
            code_unit = self._analyze_file(file_path, path)
            if code_unit:
                project.code_units.append(code_unit)
                project.languages.add(code_unit.language)
        
        # Determine primary language
        project.primary_language = self._detect_primary_language(project)
        
        # Detect UI framework
        project.ui_framework = self._detect_ui_framework(project)
        
        # Analyze dependencies
        project.dependencies = self._analyze_dependencies(project)
        
        # Find entry points
        project.entry_points = self._find_entry_points(project)
        
        # Discover assets
        project.assets = self._discover_assets(path)
        
        # Calculate totals
        project.total_files = len(project.code_units)
        project.total_lines = sum(cu.line_count for cu in project.code_units)
        
        # Estimate overall complexity
        project.estimated_complexity = self._estimate_project_complexity(project)
        
        return project
    
    def _discover_files(self, root: Path) -> List[Path]:
        """Recursively discover source files."""
        files = []
        
        for path in root.rglob("*"):
            if path.is_file():
                # Skip excluded directories
                if any(excluded in path.parts for excluded in self.exclude_dirs):
                    continue
                
                # Skip test files if not included
                if not self.include_tests and self._is_test_file(path):
                    continue
                
                # Check file size
                try:
                    if path.stat().st_size > self.max_file_size_kb * 1024:
                        continue
                except OSError:
                    continue
                
                # Check if source file
                if path.suffix.lower() in LANGUAGE_EXTENSIONS:
                    files.append(path)
        
        return sorted(files)
    
    def _analyze_file(self, file_path: Path, project_root: Path) -> Optional[CodeUnit]:
        """Analyze a single source file."""
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return None
        
        language = LANGUAGE_EXTENSIONS.get(file_path.suffix.lower())
        if not language:
            return None
        
        code_unit = CodeUnit(
            name=file_path.name,
            path=file_path.relative_to(project_root),
            language=language,
            content=content,
        )
        
        # Language-specific analysis
        if language == LanguageType.PYTHON:
            self._analyze_python(code_unit)
        elif language == LanguageType.CSHARP:
            self._analyze_csharp(code_unit)
        elif language in [LanguageType.CPP, LanguageType.C]:
            self._analyze_cpp(code_unit)
        elif language in [LanguageType.JAVASCRIPT, LanguageType.TYPESCRIPT]:
            self._analyze_javascript(code_unit)
        
        # Estimate complexity
        code_unit.complexity = self._estimate_file_complexity(code_unit)
        
        return code_unit
    
    def _analyze_python(self, unit: CodeUnit):
        """Analyze Python source code."""
        try:
            tree = ast.parse(unit.content)
        except SyntaxError:
            unit.translation_notes.append("Syntax error - manual review required")
            unit.requires_manual_review = True
            return
        
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    unit.imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    unit.imports.append(node.module)
            elif isinstance(node, ast.ClassDef):
                unit.classes.append(node.name)
            elif isinstance(node, ast.FunctionDef):
                unit.functions.append(node.name)
            elif isinstance(node, ast.AsyncFunctionDef):
                unit.functions.append(f"async {node.name}")
    
    def _analyze_csharp(self, unit: CodeUnit):
        """Analyze C# source code."""
        # Extract using statements
        for match in re.finditer(r"using\s+([\w.]+);", unit.content):
            unit.imports.append(match.group(1))
        
        # Extract classes
        for match in re.finditer(
            r"(?:public|private|internal|protected)?\s*(?:partial\s+)?class\s+(\w+)",
            unit.content
        ):
            unit.classes.append(match.group(1))
        
        # Extract methods
        for match in re.finditer(
            r"(?:public|private|protected|internal)\s+(?:static\s+)?(?:async\s+)?(?:\w+\s+)?(\w+)\s*\(",
            unit.content
        ):
            if match.group(1) not in ["if", "for", "while", "switch", "catch"]:
                unit.functions.append(match.group(1))
    
    def _analyze_cpp(self, unit: CodeUnit):
        """Analyze C/C++ source code."""
        # Extract includes
        for match in re.finditer(r'#include\s*[<"]([^>"]+)[>"]', unit.content):
            unit.imports.append(match.group(1))
        
        # Extract classes
        for match in re.finditer(r"class\s+(\w+)", unit.content):
            unit.classes.append(match.group(1))
        
        # Extract functions
        for match in re.finditer(
            r"(?:\w+\s+)+(\w+)\s*\([^)]*\)\s*(?:const\s*)?(?:override\s*)?(?:final\s*)?{",
            unit.content
        ):
            if match.group(1) not in ["if", "for", "while", "switch"]:
                unit.functions.append(match.group(1))
    
    def _analyze_javascript(self, unit: CodeUnit):
        """Analyze JavaScript/TypeScript source code."""
        # Extract imports
        for match in re.finditer(
            r"(?:import\s+.*?from\s+['\"]([^'\"]+)['\"]|require\(['\"]([^'\"]+)['\"]\))",
            unit.content
        ):
            unit.imports.append(match.group(1) or match.group(2))
        
        # Extract classes
        for match in re.finditer(r"class\s+(\w+)", unit.content):
            unit.classes.append(match.group(1))
        
        # Extract functions
        for match in re.finditer(
            r"(?:function\s+(\w+)|(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\()",
            unit.content
        ):
            unit.functions.append(match.group(1) or match.group(2))
    
    def _detect_primary_language(self, project: SourceProject) -> LanguageType:
        """Determine the primary language of the project."""
        if not project.code_units:
            return LanguageType.PYTHON
        
        # Count lines per language
        lang_lines = {}
        for unit in project.code_units:
            lang_lines[unit.language] = lang_lines.get(unit.language, 0) + unit.line_count
        
        return max(lang_lines, key=lang_lines.get)
    
    def _detect_ui_framework(self, project: SourceProject) -> Optional[UIFramework]:
        """Detect which UI framework is used."""
        all_content = "\n".join(unit.content for unit in project.code_units)
        
        for framework, patterns in UI_FRAMEWORK_PATTERNS.items():
            matches = sum(1 for p in patterns if re.search(p, all_content))
            if matches >= 2:  # At least 2 pattern matches
                return framework
        
        return None
    
    def _analyze_dependencies(self, project: SourceProject) -> List[Dependency]:
        """Analyze project dependencies from package files."""
        dependencies = []
        
        # Check for requirements.txt (Python)
        req_file = project.path / "requirements.txt"
        if req_file.exists():
            dependencies.extend(self._parse_requirements(req_file))
        
        # Check for pyproject.toml (Python)
        pyproject = project.path / "pyproject.toml"
        if pyproject.exists():
            dependencies.extend(self._parse_pyproject(pyproject))
        
        # Check for package.json (JavaScript)
        package_json = project.path / "package.json"
        if package_json.exists():
            dependencies.extend(self._parse_package_json(package_json))
        
        # Check for .csproj files (C#)
        for csproj in project.path.rglob("*.csproj"):
            dependencies.extend(self._parse_csproj(csproj))
        
        return dependencies
    
    def _parse_requirements(self, path: Path) -> List[Dependency]:
        """Parse requirements.txt file."""
        deps = []
        try:
            content = path.read_text()
            for line in content.splitlines():
                line = line.strip()
                if line and not line.startswith("#"):
                    # Parse package==version or package>=version
                    match = re.match(r"([a-zA-Z0-9_-]+)(?:[=<>!]+(.+))?", line)
                    if match:
                        deps.append(Dependency(
                            name=match.group(1),
                            version=match.group(2) or "",
                            source_package=match.group(1)
                        ))
        except Exception:
            pass
        return deps
    
    def _parse_pyproject(self, path: Path) -> List[Dependency]:
        """Parse pyproject.toml for dependencies."""
        deps = []
        try:
            content = path.read_text()
            # Simple regex extraction (full TOML parsing would be better)
            in_deps = False
            for line in content.splitlines():
                if "dependencies" in line:
                    in_deps = True
                elif in_deps:
                    if line.startswith("["):
                        break
                    match = re.match(r'\s*"?([a-zA-Z0-9_-]+)', line)
                    if match:
                        deps.append(Dependency(
                            name=match.group(1),
                            source_package=match.group(1)
                        ))
        except Exception:
            pass
        return deps
    
    def _parse_package_json(self, path: Path) -> List[Dependency]:
        """Parse package.json for dependencies."""
        deps = []
        try:
            data = json.loads(path.read_text())
            for dep_type in ["dependencies", "devDependencies"]:
                if dep_type in data:
                    for name, version in data[dep_type].items():
                        deps.append(Dependency(
                            name=name,
                            version=version,
                            source_package=name
                        ))
        except Exception:
            pass
        return deps
    
    def _parse_csproj(self, path: Path) -> List[Dependency]:
        """Parse .csproj file for NuGet packages."""
        deps = []
        try:
            content = path.read_text()
            for match in re.finditer(
                r'<PackageReference\s+Include="([^"]+)"(?:\s+Version="([^"]+)")?',
                content
            ):
                deps.append(Dependency(
                    name=match.group(1),
                    version=match.group(2) or "",
                    source_package=match.group(1)
                ))
        except Exception:
            pass
        return deps
    
    def _find_entry_points(self, project: SourceProject) -> List[str]:
        """Find main entry points of the application."""
        entry_points = []
        
        for unit in project.code_units:
            content = unit.content
            
            # Python entry points
            if unit.language == LanguageType.PYTHON:
                if 'if __name__ == "__main__"' in content or "if __name__ == '__main__'" in content:
                    entry_points.append(str(unit.path))
            
            # C# entry points
            elif unit.language == LanguageType.CSHARP:
                if "static void Main(" in content or "static async Task Main(" in content:
                    entry_points.append(str(unit.path))
            
            # C++ entry points
            elif unit.language in [LanguageType.C, LanguageType.CPP]:
                if re.search(r"int\s+main\s*\(", content):
                    entry_points.append(str(unit.path))
            
            # JavaScript entry points
            elif unit.language in [LanguageType.JAVASCRIPT, LanguageType.TYPESCRIPT]:
                if unit.name in ["index.js", "main.js", "app.js", "index.ts", "main.ts"]:
                    entry_points.append(str(unit.path))
        
        return entry_points
    
    def _discover_assets(self, root: Path) -> List[Path]:
        """Discover asset files (images, sounds, etc.)."""
        asset_extensions = {
            ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico",
            ".mp3", ".wav", ".ogg", ".aac",
            ".mp4", ".mov", ".avi",
            ".json", ".xml", ".yaml", ".yml",
            ".ttf", ".otf", ".woff", ".woff2",
        }
        
        assets = []
        for path in root.rglob("*"):
            if path.is_file() and path.suffix.lower() in asset_extensions:
                assets.append(path)
        
        return assets
    
    def _estimate_file_complexity(self, unit: CodeUnit) -> ComplexityLevel:
        """Estimate complexity of a single file."""
        score = 0
        
        # Line count
        if unit.line_count > 500:
            score += 2
        elif unit.line_count > 200:
            score += 1
        
        # Class count
        if len(unit.classes) > 5:
            score += 2
        elif len(unit.classes) > 2:
            score += 1
        
        # Function count
        if len(unit.functions) > 20:
            score += 2
        elif len(unit.functions) > 10:
            score += 1
        
        # Complex patterns
        complex_patterns = [
            r"threading\.", r"multiprocessing\.",  # Python concurrency
            r"async\s+", r"await\s+",              # Async patterns
            r"unsafe\s*{",                          # Unsafe code
            r"extern\s+\"C\"",                      # FFI
            r"\bSocket\b", r"\bWebSocket\b",       # Networking
        ]
        
        for pattern in complex_patterns:
            if re.search(pattern, unit.content):
                score += 1
        
        # Map score to complexity level
        if score >= 6:
            return ComplexityLevel.EXTREME
        elif score >= 4:
            return ComplexityLevel.COMPLEX
        elif score >= 2:
            return ComplexityLevel.MODERATE
        elif score >= 1:
            return ComplexityLevel.SIMPLE
        else:
            return ComplexityLevel.TRIVIAL
    
    def _estimate_project_complexity(self, project: SourceProject) -> ComplexityLevel:
        """Estimate overall project complexity."""
        if not project.code_units:
            return ComplexityLevel.TRIVIAL
        
        # Average file complexity
        avg_complexity = sum(
            u.complexity.value for u in project.code_units
        ) / len(project.code_units)
        
        # Size factor
        size_factor = 0
        if project.total_lines > 10000:
            size_factor = 2
        elif project.total_lines > 5000:
            size_factor = 1
        
        # Dependency factor
        dep_factor = 0
        if len(project.dependencies) > 20:
            dep_factor = 2
        elif len(project.dependencies) > 10:
            dep_factor = 1
        
        total = avg_complexity + size_factor + dep_factor
        
        if total >= 6:
            return ComplexityLevel.EXTREME
        elif total >= 4:
            return ComplexityLevel.COMPLEX
        elif total >= 3:
            return ComplexityLevel.MODERATE
        elif total >= 2:
            return ComplexityLevel.SIMPLE
        else:
            return ComplexityLevel.TRIVIAL
    
    def _is_test_file(self, path: Path) -> bool:
        """Check if file is a test file."""
        name = path.name.lower()
        return (
            name.startswith("test_") or
            name.endswith("_test.py") or
            name.endswith(".test.js") or
            name.endswith(".spec.js") or
            "tests" in path.parts or
            "test" in path.parts
        )


# =============================================================================
# DEPENDENCY MAPPER
# =============================================================================

class DependencyMapper:
    """
    Maps source dependencies to Apple platform equivalents.
    """
    
    # Python → Swift/iOS mappings
    PYTHON_MAPPINGS = {
        "requests": Dependency(
            name="Alamofire", target_package="Alamofire",
            dependency_type=DependencyType.SPM,
            import_statement="import Alamofire"
        ),
        "flask": Dependency(
            name="Vapor", target_package="vapor/vapor",
            dependency_type=DependencyType.SPM,
            import_statement="import Vapor",
            notes="Server-side Swift framework"
        ),
        "django": Dependency(
            name="Vapor", target_package="vapor/vapor",
            dependency_type=DependencyType.SPM,
            import_statement="import Vapor",
            notes="Consider Vapor for server-side Swift"
        ),
        "numpy": Dependency(
            name="Accelerate", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import Accelerate",
            notes="Apple's high-performance math framework"
        ),
        "pandas": Dependency(
            name="TabularData", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import TabularData",
            notes="iOS 15+ / macOS 12+ only"
        ),
        "pillow": Dependency(
            name="Core Image", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import CoreImage"
        ),
        "opencv-python": Dependency(
            name="Vision", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import Vision",
            notes="Apple's computer vision framework"
        ),
        "tensorflow": Dependency(
            name="CoreML", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import CoreML",
            notes="Convert models using coremltools"
        ),
        "pytorch": Dependency(
            name="CoreML", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import CoreML",
            notes="Convert models using coremltools"
        ),
        "sqlalchemy": Dependency(
            name="Core Data", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import CoreData"
        ),
        "sqlite3": Dependency(
            name="SQLite.swift", target_package="stephencelis/SQLite.swift",
            dependency_type=DependencyType.SPM,
            import_statement="import SQLite"
        ),
        "websockets": Dependency(
            name="URLSession", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import Foundation",
            notes="Use URLSessionWebSocketTask"
        ),
        "asyncio": Dependency(
            name="Swift Concurrency", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="",
            notes="Use async/await in Swift"
        ),
        "json": Dependency(
            name="Codable", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import Foundation",
            notes="Use Swift's Codable protocol"
        ),
        "datetime": Dependency(
            name="Foundation Date", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import Foundation"
        ),
        "pygame": Dependency(
            name="SpriteKit", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import SpriteKit"
        ),
    }
    
    # JavaScript/TypeScript → Swift/iOS mappings
    JS_MAPPINGS = {
        "react": Dependency(
            name="SwiftUI", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import SwiftUI",
            notes="React concepts map well to SwiftUI"
        ),
        "axios": Dependency(
            name="URLSession", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import Foundation"
        ),
        "lodash": Dependency(
            name="Swift Standard Library", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="",
            notes="Most lodash functions have Swift equivalents"
        ),
        "moment": Dependency(
            name="Foundation Date", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import Foundation"
        ),
        "socket.io-client": Dependency(
            name="Socket.IO-Client-Swift", target_package="socketio/socket.io-client-swift",
            dependency_type=DependencyType.SPM,
            import_statement="import SocketIO"
        ),
    }
    
    # C# → Swift/iOS mappings
    CSHARP_MAPPINGS = {
        "Newtonsoft.Json": Dependency(
            name="Codable", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import Foundation",
            notes="Use Swift's Codable protocol"
        ),
        "EntityFramework": Dependency(
            name="Core Data", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import CoreData"
        ),
        "System.Net.Http": Dependency(
            name="URLSession", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import Foundation"
        ),
        "System.Drawing": Dependency(
            name="Core Graphics", target_package="",
            dependency_type=DependencyType.SYSTEM,
            import_statement="import CoreGraphics"
        ),
    }
    
    def __init__(self):
        self.mappings = {
            LanguageType.PYTHON: self.PYTHON_MAPPINGS,
            LanguageType.JAVASCRIPT: self.JS_MAPPINGS,
            LanguageType.TYPESCRIPT: self.JS_MAPPINGS,
            LanguageType.CSHARP: self.CSHARP_MAPPINGS,
        }
    
    def map_dependency(
        self,
        dep: Dependency,
        source_language: LanguageType
    ) -> Dependency:
        """Map a single dependency to its Apple equivalent."""
        lang_mappings = self.mappings.get(source_language, {})
        
        if dep.name in lang_mappings:
            mapped = lang_mappings[dep.name]
            return Dependency(
                name=mapped.name,
                version=dep.version,
                source_package=dep.source_package,
                target_package=mapped.target_package,
                dependency_type=mapped.dependency_type,
                import_statement=mapped.import_statement,
                notes=mapped.notes,
                is_available=True
            )
        
        # Unknown dependency - mark as requiring manual resolution
        return Dependency(
            name=dep.name,
            version=dep.version,
            source_package=dep.source_package,
            target_package="",
            dependency_type=DependencyType.UNAVAILABLE,
            notes=f"No known Apple equivalent for {dep.name}",
            is_available=False
        )
    
    def map_all_dependencies(
        self,
        deps: List[Dependency],
        source_language: LanguageType
    ) -> Tuple[List[Dependency], List[Dependency]]:
        """
        Map all dependencies.
        
        Returns:
            Tuple of (resolved_dependencies, unresolved_dependencies)
        """
        resolved = []
        unresolved = []
        
        for dep in deps:
            mapped = self.map_dependency(dep, source_language)
            if mapped.is_available:
                resolved.append(mapped)
            else:
                unresolved.append(mapped)
        
        return resolved, unresolved


# =============================================================================
# CODE PATTERN DETECTOR
# =============================================================================

class CodePatternDetector:
    """
    Detects common code patterns that require special porting attention.
    """
    
    PATTERNS = {
        "networking": {
            "patterns": [
                r"requests\.", r"urllib\.", r"aiohttp\.",
                r"HttpClient", r"WebClient",
                r"fetch\(", r"axios\.",
            ],
            "swift_approach": "Use URLSession with async/await",
            "complexity_impact": 1,
        },
        "database": {
            "patterns": [
                r"sqlite3\.", r"SQLAlchemy", r"mongoose",
                r"EntityFramework", r"Sequelize",
            ],
            "swift_approach": "Use SwiftData (iOS 17+) or Core Data",
            "complexity_impact": 2,
        },
        "concurrency": {
            "patterns": [
                r"threading\.", r"multiprocessing\.",
                r"async\s+def", r"await\s+",
                r"Task\.", r"Thread\.",
                r"Promise\.", r"async\s+function",
            ],
            "swift_approach": "Use Swift Concurrency (async/await, actors)",
            "complexity_impact": 2,
        },
        "file_system": {
            "patterns": [
                r"os\.path\.", r"pathlib\.",
                r"File\.", r"Directory\.",
                r"fs\.", r"path\.",
            ],
            "swift_approach": "Use FileManager with sandbox awareness",
            "complexity_impact": 1,
        },
        "serialization": {
            "patterns": [
                r"json\.", r"pickle\.", r"yaml\.",
                r"JsonSerializer", r"JSON\.parse",
            ],
            "swift_approach": "Use Codable protocol with JSONEncoder/Decoder",
            "complexity_impact": 1,
        },
        "ui_binding": {
            "patterns": [
                r"INotifyPropertyChanged", r"MVVM",
                r"useState", r"useEffect",
                r"@observable", r"@action",
            ],
            "swift_approach": "Use @State, @Binding, @Observable in SwiftUI",
            "complexity_impact": 1,
        },
        "native_apis": {
            "patterns": [
                r"ctypes\.", r"P/Invoke", r"DllImport",
                r"ffi\.", r"napi\.",
            ],
            "swift_approach": "May require complete reimplementation",
            "complexity_impact": 3,
        },
    }
    
    def detect_patterns(self, project: SourceProject) -> Dict[str, List[str]]:
        """
        Detect patterns in project.
        
        Returns:
            Dict mapping pattern names to lists of files where found
        """
        detected = {name: [] for name in self.PATTERNS}
        
        for unit in project.code_units:
            for pattern_name, pattern_info in self.PATTERNS.items():
                for regex in pattern_info["patterns"]:
                    if re.search(regex, unit.content):
                        detected[pattern_name].append(str(unit.path))
                        break
        
        # Remove empty entries
        return {k: v for k, v in detected.items() if v}
    
    def get_porting_notes(self, detected_patterns: Dict[str, List[str]]) -> List[str]:
        """Generate porting notes based on detected patterns."""
        notes = []
        
        for pattern_name, files in detected_patterns.items():
            pattern_info = self.PATTERNS[pattern_name]
            notes.append(
                f"⚠️ {pattern_name.upper()}: Found in {len(files)} files. "
                f"{pattern_info['swift_approach']}"
            )
        
        return notes


# =============================================================================
# COMPLEXITY ESTIMATOR
# =============================================================================

class ComplexityEstimator:
    """
    Estimates porting effort and complexity.
    """
    
    # Base hours per 100 lines of code by complexity
    HOURS_PER_100_LINES = {
        ComplexityLevel.TRIVIAL: 0.5,
        ComplexityLevel.SIMPLE: 1.0,
        ComplexityLevel.MODERATE: 2.0,
        ComplexityLevel.COMPLEX: 4.0,
        ComplexityLevel.EXTREME: 8.0,
    }
    
    def estimate_effort(self, project: SourceProject) -> Dict[str, Any]:
        """
        Estimate porting effort.
        
        Returns:
            Dict with time estimates and breakdowns
        """
        total_hours = 0.0
        file_estimates = []
        
        for unit in project.code_units:
            hours = (unit.line_count / 100) * self.HOURS_PER_100_LINES[unit.complexity]
            total_hours += hours
            file_estimates.append({
                "file": str(unit.path),
                "lines": unit.line_count,
                "complexity": unit.complexity.name,
                "estimated_hours": round(hours, 1),
            })
        
        # Add overhead for integration and testing
        integration_hours = total_hours * 0.3
        testing_hours = total_hours * 0.2
        
        return {
            "translation_hours": round(total_hours, 1),
            "integration_hours": round(integration_hours, 1),
            "testing_hours": round(testing_hours, 1),
            "total_hours": round(total_hours + integration_hours + testing_hours, 1),
            "total_days": round((total_hours + integration_hours + testing_hours) / 8, 1),
            "file_breakdown": sorted(
                file_estimates,
                key=lambda x: x["estimated_hours"],
                reverse=True
            )[:20],  # Top 20 most complex files
        }
