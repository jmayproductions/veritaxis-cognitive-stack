"""
🚀 XCODER - Autonomous Xcode Agent Pipeline
============================================

The ultimate smart Xcode agent that scales iOS/macOS production
by automating Windows-to-Apple platform porting.

CORE PIPELINE:
    ANALYZE → TRANSLATE → GENERATE → BUILD → TEST → DEPLOY

CAPABILITIES:
    ✅ Cross-platform code translation (Python/C#/C++/JS → Swift/ObjC)
    ✅ UI framework mapping (WPF/WinForms/Qt → SwiftUI/UIKit/AppKit)
    ✅ Xcode project generation (.xcodeproj, .xcworkspace)
    ✅ CocoaPods/SPM dependency mapping
    ✅ Asset catalog generation
    ✅ Localization support
    ✅ Automated build & test pipeline
    ✅ App Store submission preparation

Author: JMAY Framework
Version: 1.0.0
"""

from .models import (
    # Core types
    PlatformType,
    LanguageType,
    UIFramework,
    PortingStatus,
    ComplexityLevel,
    
    # Data models
    SourceProject,
    TargetProject,
    CodeUnit,
    TranslationMapping,
    PortingPlan,
    PortingResult,
    XcodeProject,
    
    # Configurations
    PortingConfig,
    XcodeConfig,
    BuildConfig,
)

from .analyzer import (
    SourceAnalyzer,
    DependencyMapper,
    CodePatternDetector,
    ComplexityEstimator,
)

from .debug_harness import (
    DebugLogger,
    DebugLevel,
    TestHarness,
    Validator,
    SafeExecutor,
    ValidationError,
    TestFailureError,
)

from .llm_adapter import (
    LLMStackAdapter,
    LLMConfig,
    LLMResponse,
    create_llm_adapter,
    get_llm_function,
)

from .translator import (
    CodeTranslator,
    SwiftTranslator,
    ObjectiveCTranslator,
    UITranslator,
    APITranslator,
)

from .generator import (
    XcodeProjectGenerator,
    SwiftCodeGenerator,
    UICodeGenerator,
    AssetCatalogGenerator,
    InfoPlistGenerator,
)

from .builder import (
    XcodeBuildManager,
    SimulatorManager,
    TestRunner,
    CodeSigner,
)

from .agent import (
    XcoderAgent,
    PortingOrchestrator,
    autonomous_port,
)

from .cli import main as cli_main

__version__ = "1.0.0"
__author__ = "JMAY Framework"

__all__ = [
    # Core types
    "PlatformType",
    "LanguageType", 
    "UIFramework",
    "PortingStatus",
    "ComplexityLevel",
    
    # Data models
    "SourceProject",
    "TargetProject",
    "CodeUnit",
    "TranslationMapping",
    "PortingPlan",
    "PortingResult",
    "XcodeProject",
    
    # Configurations
    "PortingConfig",
    "XcodeConfig",
    "BuildConfig",
    
    # Analyzers
    "SourceAnalyzer",
    "DependencyMapper",
    "CodePatternDetector",
    "ComplexityEstimator",
    
    # Debug and testing
    "DebugLogger",
    "DebugLevel",
    "TestHarness",
    "Validator",
    "SafeExecutor",
    "ValidationError",
    "TestFailureError",
    
    # LLM integration
    "LLMStackAdapter",
    "LLMConfig",
    "LLMResponse",
    "create_llm_adapter",
    "get_llm_function",
    
    # Translators
    "CodeTranslator",
    "SwiftTranslator",
    "ObjectiveCTranslator",
    "UITranslator",
    "APITranslator",
    
    # Generators
    "XcodeProjectGenerator",
    "SwiftCodeGenerator",
    "UICodeGenerator",
    "AssetCatalogGenerator",
    "InfoPlistGenerator",
    
    # Build tools
    "XcodeBuildManager",
    "SimulatorManager",
    "TestRunner",
    "CodeSigner",
    
    # Agent
    "XcoderAgent",
    "PortingOrchestrator",
    "autonomous_port",
    
    # CLI
    "cli_main",
]
