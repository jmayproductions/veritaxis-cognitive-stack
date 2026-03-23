# 🚀 XCODER - Autonomous Xcode Agent Pipeline

**The ultimate smart Xcode agent that scales your iOS/macOS production!**

XCODER is an AI-powered autonomous agent that handles the complete pipeline of porting Windows applications to iOS and macOS. It analyzes, translates, generates, builds, and refines—automatically.

**🔌 NEW: LLM Stack Integration** - Seamlessly plugs into your existing LLM framework with unified provider interface, cost tracking, and caching!

## ✨ Features

- 🔍 **Intelligent Source Analysis** - Automatically detects languages, frameworks, dependencies
- 🔄 **Multi-Language Translation** - Python, C#, C++, JavaScript → Swift/Objective-C
- 🎨 **UI Framework Mapping** - WPF, WinForms, Qt, Tkinter, React → SwiftUI/UIKit
- 📦 **Xcode Project Generation** - Complete `.xcodeproj` with proper structure
- 🔨 **Automated Build & Test** - Builds on simulator, runs tests, fixes errors
- 🤖 **Self-Healing Pipeline** - Uses LLM to automatically fix build errors
- 📱 **Multi-Platform** - iOS, macOS, tvOS, watchOS, visionOS support
- 🔒 **Hardened & Validated** - Input validation, output testing, error recovery at every step
- 🐛 **Comprehensive Debugging** - Multi-level debug logging, detailed reports, introspection
- ✅ **Auto-Testing Loop** - Syntax, imports, naming conventions, code quality checks
- 🔄 **Error Recovery** - Automatic retry, LLM-powered fixes, iteration limits
- 🔌 **LLM Stack Adapter** - Unified interface for OpenAI, Anthropic, Ollama with cost tracking

## 🚀 Quick Start

### Installation

```bash
cd frameworks/xcoder
pip install -e .

# Install with LLM support
pip install -e .[llm]

# Install for development
pip install -e .[dev]
```

**Configuration:**

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your API keys
OPENAI_API_KEY=your_key_here
```

### Basic Usage

```python
from xcoder import autonomous_port, PlatformType, UIFramework

# Port a Windows Python app to iOS
result = autonomous_port(
    source_path="./my_windows_app",
    output_path="./my_ios_app",
    target_platform=PlatformType.IOS,
    target_ui=UIFramework.SWIFTUI,
)

print(f"Success: {result.success}")
print(f"Files translated: {result.files_translated}")
```

### CLI Usage

```bash
# Port a project
python -m xcoder port ./source ./output

# Analyze a project
python -m xcoder analyze ./my_app

# Port to macOS
python -m xcoder port ./source ./output --platform macos --ui appkit

# With LLM integration (for intelligent translation)
python -m xcoder port ./source ./output --llm openai --model gpt-4
```

## 🔒 Hardening & Safety

The framework includes comprehensive hardening for production use:

```python
from xcoder import XcoderAgent, DebugLevel

agent = XcoderAgent(
    debug_level=DebugLevel.DEBUG,  # Full debug logging
    auto_build=True,               # Build automatically
    auto_fix=True,                 # Fix errors automatically
)

result = agent.port(source_path, output_path)

# Get comprehensive reports
debug_report = agent.debug.get_report()
test_report = agent.tests.get_report()

print(f"Success rate: {test_report['success_rate']}%")
print(f"Debug events: {debug_report['total_events']}")
```

**Hardening Features:**
- ✅ **Input Validation** - Validates code units before processing
- ✅ **Output Testing** - Tests translated code for syntax, imports, naming
- ✅ **Error Recovery** - Automatic retry with exponential backoff
- ✅ **Safe Execution** - Wrapped operations with error handling
- ✅ **Debug Logging** - Multi-level logging with detailed reports
- ✅ **Test Harness** - Comprehensive testing at each stage

See [HARDENING_GUIDE.md](HARDENING_GUIDE.md) and [DEBUG_QUICK_REF.md](DEBUG_QUICK_REF.md) for full details.

## 🔌 LLM Stack Integration

XCODER includes a universal LLM adapter that plugs into your LLM framework:

```python
from xcoder import autonomous_port
from xcoder.llm_adapter import create_llm_adapter

# Create adapter with any provider
llm_adapter = create_llm_adapter(
    provider="openai",  # or anthropic, ollama, mock
    model="gpt-4",
    cache_enabled=True,
    cost_tracking_enabled=True
)

# Use with XCODER
result = autonomous_port(
    source_path="./my_app",
    output_path="./ios_app",
    llm_func=llm_adapter.get_function()
)

# Check usage stats
stats = llm_adapter.get_stats()
print(f"Cost: ${stats['total_cost']:.2f}")
print(f"Cache hits: {stats['cache_rate']:.1%}")
```

**Adapter Features:**
- ✅ **Multiple Providers** - OpenAI, Anthropic, Ollama support
- ✅ **Cost Tracking** - Automatic token and cost tracking
- ✅ **Response Caching** - Reduce API calls and costs
- ✅ **Retry Logic** - Exponential backoff on failures
- ✅ **Universal Registry** - Compatible with framework adapter system

See [LLM_INTEGRATION_GUIDE.md](LLM_INTEGRATION_GUIDE.md) for complete integration guide.

## 🏗️ Architecture

```
XCODER Pipeline:
    ┌─────────┐    ┌─────────┐    ┌───────────┐    ┌──────────┐
    │ ANALYZE │ -> │  PLAN   │ -> │ TRANSLATE │ -> │ GENERATE │
    └─────────┘    └─────────┘    └───────────┘    └──────────┘
         │                                               │
         v                                               v
    ┌─────────────────────────────────────────────────────────┐
    │                    BUILD & TEST                          │
    └─────────────────────────────────────────────────────────┘
         │                                               │
         v                                               v
    ┌─────────────────────────────────────────────────────────┐
    │              REFINE (auto-fix errors)                    │
    └─────────────────────────────────────────────────────────┘
```

### Core Modules

| Module | Description |
|--------|-------------|
| `models.py` | Data structures for projects, code units, configs |
| `analyzer.py` | Source project analysis and dependency detection |
| `translator.py` | Code translation engines (Swift, ObjC, UI) |
| `generator.py` | Xcode project and Swift code generation |
| `builder.py` | Build management, simulator, testing |
| `agent.py` | Autonomous porting agent |
| `cli.py` | Command-line interface |

## 📖 Detailed Usage

### 1. Analyze a Project

```python
from xcoder import SourceAnalyzer, ComplexityEstimator

analyzer = SourceAnalyzer()
project = analyzer.analyze_project("./my_windows_app")

print(f"Language: {project.primary_language}")
print(f"UI Framework: {project.ui_framework}")
print(f"Files: {project.total_files}")
print(f"Complexity: {project.estimated_complexity}")

# Estimate porting effort
estimator = ComplexityEstimator()
effort = estimator.estimate_effort(project)
print(f"Estimated hours: {effort['total_hours']}")
```

### 2. Create a Porting Plan

```python
from xcoder import SourceAnalyzer, PortingConfig, PlatformType
from xcoder.agent import PortingPlanner

analyzer = SourceAnalyzer()
project = analyzer.analyze_project("./my_app")

planner = PortingPlanner()
plan = planner.create_plan(
    project,
    PortingConfig(target_platform=PlatformType.IOS)
)

for step in plan.steps:
    print(f"{step.id}. {step.name} ({step.estimated_time_minutes} min)")
```

### 3. Translate Code

```python
from xcoder import CodeTranslator, LanguageType, UIFramework

translator = CodeTranslator(
    source_language=LanguageType.PYTHON,
    target_language=LanguageType.SWIFT,
    source_ui=UIFramework.TKINTER,
    target_ui=UIFramework.SWIFTUI,
)

# Translate a code unit
swift_code = translator.translate(python_unit)
```

### 4. Generate Xcode Project

```python
from xcoder import XcodeProjectGenerator, XcodeConfig, PortingConfig
from pathlib import Path

generator = XcodeProjectGenerator(
    output_path=Path("./output"),
    config=XcodeConfig(
        project_name="MyApp",
        bundle_identifier="com.example.myapp",
    ),
)

project = generator.generate(translated_code_units)
print(f"Generated: {project.xcodeproj_path}")
```

### 5. Full Autonomous Porting with LLM

```python
from xcoder import XcoderAgent, PortingConfig, XcodeConfig, PlatformType

# Create your LLM function
def my_llm(prompt: str) -> str:
    # Use OpenAI, Anthropic, or local LLM
    import openai
    response = openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# Create agent with LLM
agent = XcoderAgent(
    llm_func=my_llm,
    config=PortingConfig(
        target_platform=PlatformType.IOS,
        deployment_target="17.0",
    ),
    xcode_config=XcodeConfig(
        project_name="MyApp",
        organization_identifier="com.mycompany",
    ),
    auto_build=True,   # Automatically build
    auto_fix=True,     # Automatically fix errors
)

# Run porting
result = agent.port(
    source_path="./windows_app",
    output_path="./ios_app",
)

print(f"Success: {result.success}")
print(f"Build passed: {result.build_successful}")
```

## 🔄 Translation Mappings

### Python → Swift

| Python | Swift |
|--------|-------|
| `list` | `Array` |
| `dict` | `Dictionary` |
| `str` | `String` |
| `int` | `Int` |
| `float` | `Double` |
| `None` | `nil` |
| `def func():` | `func name()` |
| `class Foo:` | `class Foo` |
| `async def` | `async func` |
| `@property` | `var { get }` |

### C# → Swift

| C# | Swift |
|----|-------|
| `List<T>` | `[T]` |
| `Dictionary<K,V>` | `[K: V]` |
| `string` | `String` |
| `int?` | `Int?` |
| `Task` | `async` |
| `LINQ` | `.filter`, `.map` |

### UI Framework Mappings

| Source | Target |
|--------|--------|
| WPF StackPanel | VStack/HStack |
| WPF Grid | VStack/Grid |
| WinForms Button | Button |
| Tkinter Label | Text |
| React useState | @State |
| React Component | View |

## 📦 Dependency Mapping

XCODER automatically maps common dependencies:

| Source | Apple Equivalent |
|--------|------------------|
| `requests` | URLSession / Alamofire |
| `numpy` | Accelerate |
| `pandas` | TabularData |
| `PIL/Pillow` | Core Image |
| `opencv` | Vision |
| `tensorflow` | CoreML |
| `sqlite3` | SQLite.swift / SwiftData |
| `pygame` | SpriteKit |

## 🔧 Configuration

### PortingConfig

```python
PortingConfig(
    target_platform=PlatformType.IOS,
    target_platforms={PlatformType.IOS, PlatformType.MACOS},
    deployment_target="17.0",
    target_language=LanguageType.SWIFT,
    swift_version="5.9",
    use_swift_concurrency=True,
    target_ui=UIFramework.SWIFTUI,
    support_dark_mode=True,
    preserve_comments=True,
    translate_tests=True,
    generate_previews=True,
    prefer_spm=True,
)
```

### XcodeConfig

```python
XcodeConfig(
    organization_name="My Company",
    organization_identifier="com.mycompany",
    project_name="MyApp",
    bundle_identifier="com.mycompany.myapp",
    version="1.0.0",
    build_number="1",
    capabilities=["camera", "photos", "location"],
    team_id="XXXXXXXXXX",
    automatic_signing=True,
)
```

## 🔨 Build & Test

XCODER can automatically build and test on macOS with Xcode:

```python
from xcoder import XcodeBuildManager, SimulatorManager, TestRunner

# Build
builder = XcodeBuildManager(project_path)
result = builder.build(destination="platform=iOS Simulator,name=iPhone 15 Pro")

# Run on simulator
sim = SimulatorManager()
devices = sim.get_available_devices()
sim.boot_simulator(devices[0]["udid"])
sim.install_app(devices[0]["udid"], app_path)
sim.launch_app(devices[0]["udid"], bundle_id)

# Run tests
tester = TestRunner(project_path)
test_result = tester.run_tests()
print(f"Passed: {test_result.passed}, Failed: {test_result.failed}")
```

## 📁 Generated Project Structure

```
MyApp/
├── MyApp.xcodeproj/
│   └── project.pbxproj
├── MyApp/
│   ├── MyAppApp.swift
│   ├── ContentView.swift
│   ├── Models/
│   │   └── *.swift
│   ├── Views/
│   │   └── *.swift
│   ├── Services/
│   │   └── *.swift
│   ├── Assets.xcassets/
│   │   ├── AppIcon.appiconset/
│   │   └── AccentColor.colorset/
│   └── Info.plist
└── Package.swift (if using SPM dependencies)
```

## 🤖 LLM Integration

For best results, use an LLM for intelligent translation:

```python
# OpenAI
import openai
def openai_llm(prompt):
    response = openai.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# Anthropic
from anthropic import Anthropic
client = Anthropic()
def anthropic_llm(prompt):
    response = client.messages.create(
        model="claude-3-opus-20240229",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text

# Use with agent
agent = XcoderAgent(llm_func=openai_llm)
```

## ⚙️ Requirements

- Python 3.9+
- For building: macOS with Xcode 15+ and Command Line Tools
- Optional: LLM API key for intelligent translation

## 📜 License

MIT License - Use freely for any purpose.

---

**Built by JMAY Framework** | Scale your iOS production! 🚀
