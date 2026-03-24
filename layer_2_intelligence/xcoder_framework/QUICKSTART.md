# 🚀 XCODER Quick Start Guide

Get your Windows app running on iOS/macOS in 5 minutes!

## 1️⃣ Install

```bash
cd frameworks/xcoder
pip install -e .
```

## 2️⃣ Analyze Your Project

```bash
python -m xcoder analyze ./your_windows_app
```

This shows:
- Detected language and framework
- Lines of code and complexity
- Estimated porting effort
- Dependencies that need mapping

## 3️⃣ Port It!

```bash
# Basic port to iOS
python -m xcoder port ./source ./output

# Port to macOS
python -m xcoder port ./source ./output --platform macos

# With LLM for smart translation
python -m xcoder port ./source ./output --llm openai
```

## 4️⃣ Open in Xcode

```bash
open ./output/YourApp/YourApp.xcodeproj
```

## 🐍 Python API

```python
from xcoder import autonomous_port, PlatformType

result = autonomous_port(
    source_path="./my_windows_app",
    output_path="./my_ios_app",
)

print(f"✅ Ported {result.files_translated} files!")
```

## 📱 Supported Platforms

| Platform | Flag |
|----------|------|
| iOS | `--platform ios` |
| macOS | `--platform macos` |
| tvOS | `--platform tvos` |
| watchOS | `--platform watchos` |
| visionOS | `--platform visionos` |

## 🎨 UI Frameworks

| Source | Target |
|--------|--------|
| WPF, WinForms | SwiftUI |
| Qt | SwiftUI |
| Tkinter | SwiftUI |
| React | SwiftUI |
| Pygame | SpriteKit |

## 🔧 Common Options

```bash
--name MyApp          # Project name
--bundle-id com.x.y   # Bundle identifier  
--deployment-target   # Min iOS version (default: 17.0)
--no-build            # Skip auto-build
--llm openai          # Use LLM for smart translation
```

## 📖 Next Steps

- See [README.md](README.md) for full documentation
- Run `python example.py` for detailed examples
- Check translated code in `./output/YourApp/`

---

**Happy porting!** 🎉
