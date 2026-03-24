"""
System Scaffold - Universal System Scaffold Generator

Production-ready system architecture generator creating complete,
testable system architectures in 13.5 hours vs. 6-9 weeks.

7-Prompt Pipeline:
  1. Scaffold Generator - Architectural structure (30 min)
  2. Assumptions Compiler - Audit critical assumptions (2 hr)
  3. Systems Logic Compiler - Assumptions → executable logic (1 hr)
  4. Failsafe Generator - Failure-first policies (2 hr)
  5. Telemetry Schema Generator - Complete observability (3 hr)
  6. Test Matrix Generator - 77 production test cases (3 hr)
  7. Handoff Generator - Agency-ready documentation (2 hr)

Output:
  • 5-layer architecture (separation of concerns)
  • 20 audited assumptions with failure modes
  • 20 executable system logic blocks
  • 6 failsafe policies (detection → response → recovery)
  • Complete telemetry schema (28 events, 30+ metrics)
  • 77 production-grade test cases
  • Agency-ready handoff documentation (5000+ words)

Use Cases:
  • Rapid system architecture
  • Production-ready scaffolding
  • Agency handoff packages
  • Architecture documentation
"""

__version__ = "1.0.0"

# Core scaffold generator
try:
    from .scaffold_generator import ScaffoldGenerator
    from .architecture import Architecture
except ImportError:
    ScaffoldGenerator = None

__all__ = [
    "ScaffoldGenerator",
    "Architecture",
]
