"""
PixelSynth Module Organization & Analysis Tool
==============================================
Scans entire workspace for Python modules, analyzes integration status,
and provides comprehensive organizational recommendations.

Follows Jordan's instruction guidelines:
- UTF-8 encoding
- ASCII logging ([OK], [WARN], [ERROR])
- Type hints for all functions
- Comprehensive error handling
"""

import os
import re
import json
import ast
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict
import hashlib


@dataclass
class ModuleInfo:
    """Information about a Python module."""
    path: str
    relative_path: str
    category: str  # m3, m4, m5, m6, test, doc, util, workflow, backend, frontend
    name: str
    size_bytes: int
    line_count: int
    has_docstring: bool
    has_main: bool
    imports: List[str]
    classes: List[str]
    functions: List[str]
    is_integrated: bool
    integration_location: Optional[str]
    hash: str


@dataclass
class OrganizationReport:
    """Complete organization analysis report."""
    total_files: int
    categorized_modules: Dict[str, List[ModuleInfo]]
    integrated_modules: List[ModuleInfo]
    unintegrated_modules: List[ModuleInfo]
    duplicate_candidates: List[Tuple[str, List[str]]]
    test_coverage: Dict[str, bool]
    recommendations: List[str]


class ModuleScanner:
    """Scan and analyze all Python modules in workspace."""
    
    def __init__(self, workspace_root: str = "S:\\dev\\PixelSynth"):
        self.workspace_root = Path(workspace_root)
        self.modules: List[ModuleInfo] = []
        
        # Known integration points
        self.integration_files = [
            "backend/orchestrator/pixelsynth_os.py",
            "backend/engines/unified_game_asset_pipeline.py"
        ]
        
        # Category patterns
        self.category_patterns = {
            "m3": [r"scripts/modules/m3/.*\.py"],
            "m4": [r"scripts/modules/m4/.*\.py"],
            "m5": [r"scripts/modules/m5/.*\.py"],
            "m6": [r"scripts/modules/m6/.*\.py"],
            "m7": [r"scripts/modules/m7/.*\.py"],
            "m8": [r"scripts/modules/m8/.*\.py"],
            "test": [r"test_.*\.py", r"tests/.*\.py", r".*/tests/.*\.py"],
            "backend": [r"backend/.*\.py"],
            "frontend": [r"frontend/.*\.py"],
            "workflow": [r"workflows/.*\.py"],
            "utility": [r"scripts/utils.*\.py", r"scripts/.*_tools\.py"],
            "pixeldump": [r"scripts/pixeldump/.*\.py"],
            "lighting": [r"scripts/lighting/.*\.py"],
            "console": [r"scripts/console/.*\.py"],
            "research": [r"scripts/research/.*\.py"],
            "production": [r"scripts/production/.*\.py"],
            "training": [r"scripts/training.*\.py"],
            "external": [r"utils/.*\.py", r"models/.*\.py", r"raw_gifs/.*\.py"],
        }
        
        # Directories to skip
        self.skip_dirs = {
            "__pycache__", ".git", ".venv", "node_modules", 
            ".pytest_cache", "build", "dist", "*.egg-info"
        }
        
    def scan_all_modules(self) -> List[ModuleInfo]:
        """Scan all Python files in workspace."""
        print("[INFO] Starting comprehensive module scan...")
        print(f"[INFO] Workspace root: {self.workspace_root}")
        
        all_py_files = []
        for root, dirs, files in os.walk(self.workspace_root):
            # Skip excluded directories
            dirs[:] = [d for d in dirs if d not in self.skip_dirs]
            
            for file in files:
                if file.endswith(".py"):
                    full_path = Path(root) / file
                    all_py_files.append(full_path)
        
        print(f"[OK] Found {len(all_py_files)} Python files")
        
        # Analyze each file
        for idx, file_path in enumerate(all_py_files):
            if (idx + 1) % 100 == 0:
                print(f"[INFO] Analyzed {idx + 1}/{len(all_py_files)} files...")
            
            try:
                module_info = self.analyze_module(file_path)
                if module_info:
                    self.modules.append(module_info)
            except Exception as e:
                print(f"[WARN] Failed to analyze {file_path}: {e}")
        
        print(f"[OK] Successfully analyzed {len(self.modules)} modules")
        return self.modules
    
    def analyze_module(self, file_path: Path) -> Optional[ModuleInfo]:
        """Analyze a single Python module."""
        try:
            # Read file
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Get relative path
            try:
                rel_path = file_path.relative_to(self.workspace_root)
            except ValueError:
                rel_path = file_path
            
            rel_path_str = str(rel_path).replace("\\", "/")
            
            # Categorize
            category = self.categorize_module(rel_path_str)
            
            # Parse AST
            try:
                tree = ast.parse(content)
                has_docstring = ast.get_docstring(tree) is not None
                has_main = any(
                    isinstance(node, ast.If) and 
                    isinstance(node.test, ast.Compare) and
                    any(isinstance(comp, ast.Eq) for comp in node.test.ops)
                    for node in ast.walk(tree)
                )
                
                # Extract imports
                imports = []
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        imports.extend(alias.name for alias in node.names)
                    elif isinstance(node, ast.ImportFrom):
                        if node.module:
                            imports.append(node.module)
                
                # Extract classes and functions
                classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
                functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
                
            except SyntaxError:
                has_docstring = False
                has_main = False
                imports = []
                classes = []
                functions = []
            
            # Check integration status
            is_integrated, integration_loc = self.check_integration(rel_path_str, content)
            
            # Calculate hash
            file_hash = hashlib.md5(content.encode()).hexdigest()
            
            return ModuleInfo(
                path=str(file_path),
                relative_path=rel_path_str,
                category=category,
                name=file_path.stem,
                size_bytes=len(content.encode('utf-8')),
                line_count=content.count('\n') + 1,
                has_docstring=has_docstring,
                has_main=has_main,
                imports=imports[:20],  # Limit to first 20
                classes=classes[:10],
                functions=functions[:20],
                is_integrated=is_integrated,
                integration_location=integration_loc,
                hash=file_hash
            )
            
        except Exception as e:
            print(f"[ERROR] Failed to analyze {file_path}: {e}")
            return None
    
    def categorize_module(self, rel_path: str) -> str:
        """Categorize module based on path patterns."""
        for category, patterns in self.category_patterns.items():
            for pattern in patterns:
                if re.search(pattern, rel_path):
                    return category
        return "other"
    
    def check_integration(self, rel_path: str, content: str) -> Tuple[bool, Optional[str]]:
        """Check if module is integrated into main orchestrators."""
        # Check M3/M4/M5/M6 modules
        if "scripts/modules/" in rel_path:
            module_match = re.search(r"(m[3-8])_(\d+)", rel_path)
            if module_match:
                series = module_match.group(1)
                num = module_match.group(2)
                
                # Check integration files
                for integration_file in self.integration_files:
                    full_path = self.workspace_root / integration_file
                    if full_path.exists():
                        try:
                            with open(full_path, 'r', encoding='utf-8') as f:
                                integration_content = f.read()
                            
                            # Look for module references
                            patterns = [
                                f"{series.upper()}_{num}",
                                f"{series}_{num}",
                                f"from scripts.modules.{series}.{rel_path.split('/')[-1][:-3]}",
                            ]
                            
                            for pattern in patterns:
                                if pattern in integration_content:
                                    return True, integration_file
                        except (IOError, OSError, UnicodeDecodeError):
                            pass
        
        return False, None
    
    def find_duplicates(self) -> List[Tuple[str, List[str]]]:
        """Find potential duplicate modules by content hash."""
        print("[INFO] Analyzing for duplicate content...")
        
        hash_groups = defaultdict(list)
        for module in self.modules:
            # Only check modules with substantial content
            if module.line_count > 20:
                hash_groups[module.hash].append(module.relative_path)
        
        duplicates = [
            (hash_val, paths) 
            for hash_val, paths in hash_groups.items() 
            if len(paths) > 1
        ]
        
        print(f"[OK] Found {len(duplicates)} potential duplicate groups")
        return duplicates
    
    def generate_report(self) -> OrganizationReport:
        """Generate comprehensive organization report."""
        print("[INFO] Generating organization report...")
        
        # Categorize modules
        categorized = defaultdict(list)
        for module in self.modules:
            categorized[module.category].append(module)
        
        # Split integrated/unintegrated
        integrated = [m for m in self.modules if m.is_integrated]
        unintegrated = [m for m in self.modules if not m.is_integrated and m.category in ["m3", "m4", "m5", "m6", "m7", "m8"]]
        
        # Test coverage
        test_coverage = {}
        module_files = {m.name for m in self.modules if m.category in ["m3", "m4", "m5", "m6"]}
        test_files = {m.name.replace("test_", "") for m in self.modules if m.category == "test"}
        for module_name in module_files:
            test_coverage[module_name] = module_name in test_files
        
        # Find duplicates
        duplicates = self.find_duplicates()
        
        # Generate recommendations
        recommendations = self.generate_recommendations(categorized, integrated, unintegrated, duplicates)
        
        report = OrganizationReport(
            total_files=len(self.modules),
            categorized_modules=dict(categorized),
            integrated_modules=integrated,
            unintegrated_modules=unintegrated,
            duplicate_candidates=duplicates,
            test_coverage=test_coverage,
            recommendations=recommendations
        )
        
        print("[OK] Report generation complete")
        return report
    
    def generate_recommendations(
        self,
        categorized: Dict[str, List[ModuleInfo]],
        integrated: List[ModuleInfo],
        unintegrated: List[ModuleInfo],
        duplicates: List[Tuple[str, List[str]]]
    ) -> List[str]:
        """Generate organizational recommendations."""
        recs = []
        
        # M-series module recommendations
        m_series_counts = {
            f"m{i}": len([m for m in categorized.get(f"m{i}", [])]) 
            for i in range(3, 9)
        }
        
        recs.append(f"[MODULES] Found {sum(m_series_counts.values())} total M-series modules:")
        for series, count in m_series_counts.items():
            recs.append(f"  - {series.upper()}: {count} modules")
        
        # Integration status
        recs.append(f"\n[INTEGRATION] {len(integrated)} modules integrated, {len(unintegrated)} unintegrated")
        if unintegrated:
            recs.append(f"  Priority: Review {len([m for m in unintegrated if m.category == 'm6'])} M6 modules")
        
        # Test coverage
        test_count = len(categorized.get("test", []))
        module_count = sum(m_series_counts.values())
        coverage_pct = (test_count / module_count * 100) if module_count > 0 else 0
        recs.append(f"\n[TESTING] {test_count} test files ({coverage_pct:.1f}% coverage)")
        
        # Duplicates
        if duplicates:
            recs.append(f"\n[CLEANUP] {len(duplicates)} duplicate file groups detected")
            recs.append("  Action: Review and consolidate duplicate implementations")
        
        # Directory organization
        backend_count = len(categorized.get("backend", []))
        workflow_count = len(categorized.get("workflow", []))
        utility_count = len(categorized.get("utility", []))
        external_count = len(categorized.get("external", []))
        
        recs.append(f"\n[ORGANIZATION]")
        recs.append(f"  - Backend: {backend_count} files")
        recs.append(f"  - Workflows: {workflow_count} files")
        recs.append(f"  - Utilities: {utility_count} files")
        recs.append(f"  - External: {external_count} files")
        
        # Suggested structure
        recs.append(f"\n[RECOMMENDED STRUCTURE]")
        recs.append("  /backend/              - Core orchestrators (pixelsynth_os.py, unified_pipeline.py)")
        recs.append("  /backend/modules/      - Active M3-M8 modules (integrated only)")
        recs.append("  /backend/engines/      - Specialized engines (lighting, console, etc)")
        recs.append("  /tests/                - All test files (organized by module)")
        recs.append("  /workflows/            - High-level workflow scripts")
        recs.append("  /archive/              - Deprecated/duplicate/experimental code")
        recs.append("  /docs/                 - Documentation only (no .py files)")
        recs.append("  /external/             - Third-party dependencies")
        
        return recs
    
    def export_report(self, report: OrganizationReport, output_dir: str = "reports"):
        """Export report to multiple formats."""
        output_path = self.workspace_root / output_dir
        output_path.mkdir(exist_ok=True)
        
        # JSON export (full data)
        json_path = output_path / "module_organization_report.json"
        print(f"[INFO] Exporting JSON report to {json_path}")
        
        report_dict = {
            "total_files": report.total_files,
            "categorized_modules": {
                cat: [asdict(m) for m in modules]
                for cat, modules in report.categorized_modules.items()
            },
            "integrated_modules": [asdict(m) for m in report.integrated_modules],
            "unintegrated_modules": [asdict(m) for m in report.unintegrated_modules],
            "duplicate_candidates": report.duplicate_candidates,
            "test_coverage": report.test_coverage,
            "recommendations": report.recommendations
        }
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(report_dict, f, indent=2)
        
        print(f"[OK] JSON report exported")
        
        # Markdown summary
        md_path = output_path / "MODULE_ORGANIZATION_SUMMARY.md"
        print(f"[INFO] Exporting Markdown summary to {md_path}")
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write("# PixelSynth Module Organization Report\n\n")
            f.write(f"**Generated:** {Path(__file__).name}\n\n")
            f.write(f"**Total Python Files:** {report.total_files}\n\n")
            
            f.write("## Module Categories\n\n")
            for category, modules in sorted(report.categorized_modules.items()):
                f.write(f"### {category.upper()} ({len(modules)} files)\n\n")
                for module in modules[:10]:  # Show first 10
                    status = "[INTEGRATED]" if module.is_integrated else ""
                    f.write(f"- `{module.relative_path}` {status}\n")
                if len(modules) > 10:
                    f.write(f"- ... and {len(modules) - 10} more\n")
                f.write("\n")
            
            f.write("## Recommendations\n\n")
            for rec in report.recommendations:
                f.write(f"{rec}\n")
            
            if report.unintegrated_modules:
                f.write("\n## Unintegrated M-Series Modules\n\n")
                for module in report.unintegrated_modules:
                    f.write(f"- `{module.relative_path}` ({module.category.upper()})\n")
        
        print(f"[OK] Markdown summary exported")
        
        # CSV export (for spreadsheet analysis)
        csv_path = output_path / "module_inventory.csv"
        print(f"[INFO] Exporting CSV inventory to {csv_path}")
        
        with open(csv_path, 'w', encoding='utf-8') as f:
            f.write("Relative Path,Category,Name,Lines,Integrated,Integration Location,Has Tests,Has Docstring\n")
            for module in self.modules:
                has_test = module.name in report.test_coverage and report.test_coverage[module.name]
                f.write(f'"{module.relative_path}",{module.category},{module.name},'
                       f'{module.line_count},{module.is_integrated},"{module.integration_location or ""}",'
                       f'{has_test},{module.has_docstring}\n')
        
        print(f"[OK] CSV inventory exported")
        print(f"\n[OK] All reports exported to {output_path}/")


def main():
    """Run comprehensive module scan and organization analysis."""
    print("=" * 70)
    print("PixelSynth Module Organization & Analysis Tool")
    print("=" * 70)
    print()
    
    scanner = ModuleScanner()
    
    # Scan all modules
    modules = scanner.scan_all_modules()
    
    # Generate report
    report = scanner.generate_report()
    
    # Export reports
    scanner.export_report(report)
    
    # Print summary
    print("\n" + "=" * 70)
    print("ORGANIZATION SUMMARY")
    print("=" * 70)
    for rec in report.recommendations:
        print(rec)
    
    print("\n" + "=" * 70)
    print(f"[OK] Analysis complete! Found {report.total_files} Python files")
    print(f"[OK] Reports exported to reports/ directory")
    print("=" * 70)


if __name__ == "__main__":
    main()
