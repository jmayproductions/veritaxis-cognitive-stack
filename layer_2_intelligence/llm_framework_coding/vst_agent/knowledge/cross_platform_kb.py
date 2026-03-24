"""
Cross-Platform Development Knowledge Base
Contains knowledge about cross-platform audio plugin development
"""

class CrossPlatformDevelopmentKnowledgeBase:
    """Knowledge base for cross-platform development techniques"""
    
    def __init__(self):
        self.knowledge = {
            "platform_abstraction": {
                "description": "Platform-specific code isolation and abstraction",
                "features": [
                    "Platform detection macros (Windows/macOS/Linux)",
                    "Cross-platform file system path handling",
                    "Endianness handling for binary compatibility",
                    "SIMD optimizations (SSE/AVX/NEON) with fallbacks"
                ],
                "code": "// Platform abstraction layer\n// Handles OS detection, file paths, endianness, and SIMD"
            },
            
            "build_systems": {
                "description": "Build system configuration for multiple platforms",
                "features": [
                    "CMake cross-platform configuration",
                    "Projucer project setup for multiple platforms",
                    "Compiler-specific optimization flags",
                    "macOS code signing and notarization"
                ],
                "code": "// Build configuration\n// CMake, Projucer, compiler flags, and signing"
            },
            
            "platform_features": {
                "description": "Platform-specific features and APIs",
                "features": [
                    "Windows: COM integration, registry, WASAPI",
                    "macOS: Core Audio, sandboxing, Metal, universal binaries",
                    "Linux: ALSA/JACK/PipeWire, X11/Wayland",
                    "Mobile: Touch interfaces, lifecycle management"
                ],
                "code": "// Platform-specific implementations\n// Windows, macOS, Linux, iOS/Android features"
            },
            
            "cross_platform_testing": {
                "description": "Testing across multiple platforms and architectures",
                "features": [
                    "Platform-specific test configurations",
                    "GitHub Actions CI/CD workflows",
                    "Binary compatibility verification",
                    "Regression testing across OSes"
                ],
                "code": "// Cross-platform testing framework\n// CI/CD, compatibility verification, regression tests"
            }
        }
    
    def get_knowledge(self, category: str) -> dict:
        """Retrieve knowledge for a specific category"""
        return self.knowledge.get(category, {})
    
    def get_all_categories(self) -> list:
        """Get list of all knowledge categories"""
        return list(self.knowledge.keys())
