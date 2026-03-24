"""VST Agent Core Module

Production-grade JUCE/C++ audio plugin development assistant.
"""

__version__ = "1.0.0-alpha"
__author__ = "VST Agent Intelligence System"

from .agent import VSTAgent
from .config import VSTAgentConfig
from .prompt_engine import JUCEPromptEngine

__all__ = ["VSTAgent", "VSTAgentConfig", "JUCEPromptEngine"]
