"""
Specialized Module - Domain-Specific Frameworks

Advanced specialized frameworks for specific use cases.

Sub-modules:
  • doe - Design of Experiments & Statistical Analysis (Veritaxis)
  • failure_first - Failure-First Architecture Pack (FFAP)
"""

__version__ = "1.0.0"

from . import doe
from . import failure_first

__all__ = [
    "doe",
    "failure_first",
]
