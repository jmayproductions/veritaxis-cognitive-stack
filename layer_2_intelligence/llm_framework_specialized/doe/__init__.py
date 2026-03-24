"""
DOE - Design of Experiments & Statistical Analysis (Veritaxis)

Production-grade design of experiments framework for systematic
testing and optimization.

Features:
  • Experimental design generation
  • Statistical analysis
  • Multi-variate optimization
  • A/B testing frameworks
  • Hypothesis testing
  • Result visualization
  • Report generation

Design Types:
  • Full factorial
  • Fractional factorial
  • Response surface
  • Latin hypercube
  • Taguchi methods

Use Cases:
  • LLM prompt optimization
  • Model parameter tuning
  • System performance testing
  • Feature evaluation
"""

__version__ = "1.0.0"

# Core DOE
try:
    from .veritaxis import Veritaxis, Experiment
except ImportError:
    Veritaxis = None

__all__ = [
    "Veritaxis",
    "Experiment",
]
