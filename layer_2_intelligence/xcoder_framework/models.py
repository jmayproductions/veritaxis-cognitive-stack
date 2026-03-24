"""
📦 XCODER Core Data Models
===========================

Defines all data structures for the Xcode porting pipeline.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Set
from datetime import datetime
from enum import Enum, auto
from pathlib import Path
import uuid


# =============================================================================
# ENUMS - Core Type Definitions
# =============================================================================

class PlatformType(Enum):
    """Target Apple platform."""
    IOS = "ios"
    MACOS = "macos"
    TVOS = "tvos"
    WATCHOS = "watchos"
    VISIONOS = "visionos"
    CATALYST = "catalyst"  # Mac Catalyst (iPad apps on Mac)
    UNIVERSAL = "universal"  # iOS + macOS


class LanguageType(Enum):
    """Programming language."""
    # Source languages (Windows)
    PYTHON = "python"
    CSHARP = "csharp"
    CPP = "cpp"
    C = "c"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    KOTLIN = "kotlin"
    RUST = "rust"
    GO = "go"
    
    # Target languages (Apple)
    SWIFT = "swift"
    OBJECTIVE_C = "objective_c"
    OBJECTIVE_CPP = "objective_cpp"


class UIFramework(Enum):
    """UI framework type."""
    # Source frameworks (Windows)
    WPF = "wpf"
    WINFORMS = "winforms"
    UWP = "uwp"
    WIN_UI = "winui"
    QT = "qt"
    GTK = "gtk"
    ELECTRON = "electron"
    REACT = "react"
    VUE = "vue"
    ANGULAR = "angular"
    TKINTER = "tkinter"
    PYGAME = "pygame"
    
    # Target frameworks (Apple)
    SWIFTUI = "swiftui"
    UIKIT = "uikit"
    APPKIT = "appkit"
    SPRITEKIT = "spritekit"
    SCENEKIT = "scenekit"
    METAL = "metal"
    REALITYKIT = "realitykit"


class PortingStatus(Enum):
    """Status of a porting operation."""
    PENDING = "pending"
    ANALYZING = "analyzing"
    PLANNING = "planning"
    TRANSLATING = "translating"
    GENERATING = "generating"
    BUILDING = "building"
    TESTING = "testing"
    COMPLETED = "completed"
    FAILED = "failed"
    REQUIRES_REVIEW = "requires_review"


class ComplexityLevel(Enum):
    """Estimated complexity of porting task."""
    TRIVIAL = 1      # Direct translation, no logic changes
    SIMPLE = 2       # Minor adaptations needed
    MODERATE = 3     # Significant refactoring required
    COMPLEX = 4      # Major architectural changes
    EXTREME = 5      # Near-complete rewrite needed


class DependencyType(Enum):
    """Type of external dependency."""
    SYSTEM = "system"          # System framework
    COCOAPODS = "cocoapods"    # CocoaPods package
    SPM = "spm"                # Swift Package Manager
    CARTHAGE = "carthage"      # Carthage
    MANUAL = "manual"          # Manual integration
    UNAVAILABLE = "unavailable"  # No Apple equivalent


# =============================================================================
# CODE UNIT MODELS
# =============================================================================

@dataclass
class CodeUnit:
    """Represents a single code file or module."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    path: Path = field(default_factory=Path)
    language: LanguageType = LanguageType.PYTHON
    content: str = ""
    
    # Analysis results
    imports: List[str] = field(default_factory=list)
    exports: List[str] = field(default_factory=list)
    classes: List[str] = field(default_factory=list)
    functions: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    
    # Porting metadata
    complexity: ComplexityLevel = ComplexityLevel.MODERATE
    requires_manual_review: bool = False
    translation_notes: List[str] = field(default_factory=list)
    
    @property
    def line_count(self) -> int:
        return len(self.content.splitlines())


@dataclass
class TranslationMapping:
    """Maps source construct to target construct."""
    source_type: str          # e.g., "class", "function", "import"
    source_name: str          # e.g., "Dictionary", "print", "os.path"
    source_signature: str     # Full signature
    target_type: str          # Corresponding Swift type
    target_name: str          # Swift name
    target_signature: str     # Full Swift signature
    translation_strategy: str  # How to translate
    notes: str = ""
    confidence: float = 0.95


@dataclass
class Dependency:
    """External dependency information."""
    name: str
    version: str = ""
    source_package: str = ""       # Original package name
    target_package: str = ""       # Apple equivalent
    dependency_type: DependencyType = DependencyType.SPM
    import_statement: str = ""     # Swift import
    notes: str = ""
    is_available: bool = True


# =============================================================================
# PROJECT MODELS
# =============================================================================

@dataclass
class SourceProject:
    """Represents the Windows source project to port."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    path: Path = field(default_factory=Path)
    
    # Project type detection
    primary_language: LanguageType = LanguageType.PYTHON
    languages: Set[LanguageType] = field(default_factory=set)
    ui_framework: Optional[UIFramework] = None
    
    # Code units
    code_units: List[CodeUnit] = field(default_factory=list)
    entry_points: List[str] = field(default_factory=list)
    
    # Dependencies
    dependencies: List[Dependency] = field(default_factory=list)
    
    # Assets
    assets: List[Path] = field(default_factory=list)
    resources: List[Path] = field(default_factory=list)
    
    # Analysis
    total_lines: int = 0
    total_files: int = 0
    estimated_complexity: ComplexityLevel = ComplexityLevel.MODERATE
    analysis_notes: List[str] = field(default_factory=list)
    
    # Timestamps
    analyzed_at: Optional[datetime] = None


@dataclass
class TargetProject:
    """Represents the generated Xcode project."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    bundle_identifier: str = ""
    path: Path = field(default_factory=Path)
    
    # Target configuration
    platform: PlatformType = PlatformType.IOS
    platforms: Set[PlatformType] = field(default_factory=set)
    deployment_target: str = "17.0"
    swift_version: str = "5.9"
    
    # Target language
    primary_language: LanguageType = LanguageType.SWIFT
    ui_framework: UIFramework = UIFramework.SWIFTUI
    
    # Generated code
    code_units: List[CodeUnit] = field(default_factory=list)
    
    # Xcode project structure
    xcodeproj_path: Optional[Path] = None
    xcworkspace_path: Optional[Path] = None
    
    # Dependencies
    spm_packages: List[Dict[str, str]] = field(default_factory=list)
    cocoapods: List[str] = field(default_factory=list)
    
    # Timestamps
    generated_at: Optional[datetime] = None
    last_build_at: Optional[datetime] = None


@dataclass
class XcodeProject:
    """Xcode project file structure."""
    name: str
    path: Path
    
    # Project structure
    targets: List[Dict[str, Any]] = field(default_factory=list)
    configurations: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    
    # Files and groups
    source_files: List[Path] = field(default_factory=list)
    resource_files: List[Path] = field(default_factory=list)
    asset_catalogs: List[Path] = field(default_factory=list)
    
    # Signing
    team_id: str = ""
    provisioning_profile: str = ""
    
    # Build settings
    info_plist: Dict[str, Any] = field(default_factory=dict)
    entitlements: Dict[str, Any] = field(default_factory=dict)


# =============================================================================
# PORTING PLAN & RESULT
# =============================================================================

@dataclass
class PortingStep:
    """A single step in the porting plan."""
    id: int
    name: str
    description: str
    status: PortingStatus = PortingStatus.PENDING
    
    # Step details
    source_files: List[str] = field(default_factory=list)
    target_files: List[str] = field(default_factory=list)
    estimated_time_minutes: int = 0
    
    # Execution
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None
    output: str = ""


@dataclass
class PortingPlan:
    """Complete porting plan with ordered steps."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    source: Optional[SourceProject] = None
    target_platform: PlatformType = PlatformType.IOS
    target_ui: UIFramework = UIFramework.SWIFTUI
    
    # Planning
    steps: List[PortingStep] = field(default_factory=list)
    total_estimated_minutes: int = 0
    
    # Translation mappings
    type_mappings: Dict[str, str] = field(default_factory=dict)
    api_mappings: Dict[str, str] = field(default_factory=dict)
    ui_mappings: Dict[str, str] = field(default_factory=dict)
    
    # Dependencies to add
    required_packages: List[Dependency] = field(default_factory=list)
    
    # Risk assessment
    high_risk_items: List[str] = field(default_factory=list)
    manual_review_items: List[str] = field(default_factory=list)
    
    # Timestamps
    created_at: datetime = field(default_factory=datetime.now)
    
    @property
    def current_step_index(self) -> int:
        """Get index of current step being executed."""
        for i, step in enumerate(self.steps):
            if step.status in [PortingStatus.PENDING, PortingStatus.ANALYZING]:
                return i
        return len(self.steps)
    
    @property
    def progress_percentage(self) -> float:
        """Get porting progress as percentage."""
        if not self.steps:
            return 0.0
        completed = sum(1 for s in self.steps if s.status == PortingStatus.COMPLETED)
        return (completed / len(self.steps)) * 100


@dataclass
class PortingResult:
    """Result of a completed porting operation."""
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    
    # Source and target
    source_project: Optional[SourceProject] = None
    target_project: Optional[TargetProject] = None
    
    # Status
    status: PortingStatus = PortingStatus.PENDING
    success: bool = False
    
    # Metrics
    files_translated: int = 0
    lines_translated: int = 0
    translation_accuracy: float = 0.0
    
    # Issues
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    manual_fixes_required: List[str] = field(default_factory=list)
    
    # Build results
    build_successful: bool = False
    tests_passed: int = 0
    tests_failed: int = 0
    
    # Timestamps
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    duration_seconds: float = 0.0


# =============================================================================
# CONFIGURATION MODELS
# =============================================================================

@dataclass
class PortingConfig:
    """Configuration for porting operation."""
    # Target platform
    target_platform: PlatformType = PlatformType.IOS
    target_platforms: Set[PlatformType] = field(default_factory=lambda: {PlatformType.IOS})
    deployment_target: str = "17.0"
    
    # Language preferences
    target_language: LanguageType = LanguageType.SWIFT
    swift_version: str = "5.9"
    use_swift_concurrency: bool = True
    
    # UI preferences
    target_ui: UIFramework = UIFramework.SWIFTUI
    support_dark_mode: bool = True
    use_sf_symbols: bool = True
    
    # Code style
    indentation: str = "    "  # 4 spaces
    max_line_length: int = 120
    generate_documentation: bool = True
    
    # Porting behavior
    preserve_comments: bool = True
    translate_tests: bool = True
    generate_previews: bool = True  # SwiftUI previews
    
    # Dependencies
    prefer_spm: bool = True  # Swift Package Manager over CocoaPods
    auto_resolve_dependencies: bool = True


@dataclass
class XcodeConfig:
    """Xcode project configuration."""
    # Organization
    organization_name: str = ""
    organization_identifier: str = "com.example"
    
    # Project settings
    project_name: str = ""
    bundle_identifier: str = ""
    version: str = "1.0.0"
    build_number: str = "1"
    
    # Capabilities
    capabilities: List[str] = field(default_factory=list)
    
    # Signing
    team_id: str = ""
    automatic_signing: bool = True
    
    # Assets
    app_icon_name: str = "AppIcon"
    accent_color_name: str = "AccentColor"
    
    # Launch
    launch_screen_type: str = "storyboard"  # or "swiftui"


@dataclass
class BuildConfig:
    """Build configuration."""
    # Build type
    configuration: str = "Debug"  # or "Release"
    
    # Destinations
    destination: str = "platform=iOS Simulator,name=iPhone 15 Pro"
    
    # Options
    clean_build: bool = False
    parallel_build: bool = True
    
    # Code signing
    skip_signing: bool = False
    export_options: Dict[str, Any] = field(default_factory=dict)
    
    # Archive
    archive_path: Optional[Path] = None
    export_path: Optional[Path] = None
