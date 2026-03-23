"""
CodeSkullAdapter — loads CodeSkull's 211 agents from
s:/Parmenion/CodeSkull_IDE/agent_configs.json into the UnifiedAgent format.
"""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..models import AgentSource, UnifiedAgent

logger = logging.getLogger(__name__)

# Default path to CodeSkull agent configs
_DEFAULT_CONFIGS = Path("s:/Parmenion/CodeSkull_IDE/agent_configs.json")

# Map CodeSkull agent key → capability tags
_KEY_CAPS: Dict[str, List[str]] = {
    # Core coding
    "copilot":       ["code_completion", "inline_suggestions", "coding"],
    "architect":     ["code_architecture", "system_design", "design_patterns"],
    "debug":         ["debugging", "root_cause_analysis", "error_tracing"],
    "refactor":      ["refactoring", "code_quality", "optimization"],
    "review":        ["code_review", "best_practices", "security_audit"],
    "doc":           ["documentation", "api_docs", "explanation"],
    "test":          ["testing", "unit_tests", "tdd", "coverage"],
    "security":      ["security", "owasp", "vulnerability_analysis"],
    "performance":   ["performance", "profiling", "optimization"],
    # Infrastructure
    "database":      ["database", "sql", "schema_design", "orm"],
    "api":           ["api_design", "rest", "graphql", "endpoints"],
    "devops":        ["devops", "ci_cd", "docker", "deployment"],
    "frontend":      ["frontend", "react", "ui", "css"],
    "backend":       ["backend", "server", "api", "microservices"],
    "mobile":        ["mobile", "ios", "android", "react_native"],
    "cloud":         ["cloud", "aws", "gcp", "azure", "kubernetes"],
    # AI/ML
    "ml":            ["machine_learning", "sklearn", "model_training"],
    "nlp":           ["nlp", "text_processing", "language_models"],
    "vision":        ["computer_vision", "image_processing", "cv"],
    "deeplearning":  ["deep_learning", "pytorch", "tensorflow", "neural_networks"],
    "rl":            ["reinforcement_learning", "reward_functions", "agents"],
    "data":          ["data_science", "pandas", "numpy", "analysis"],
    # Game dev
    "unity":         ["game_dev", "unity", "c_sharp", "game_engine"],
    "unreal":        ["game_dev", "unreal", "c_plus_plus", "game_engine"],
    "godot":         ["game_dev", "godot", "gdscript", "game_engine"],
    "gamemaker":     ["game_dev", "gamemaker", "gml", "2d_games"],
    "gamedesign":    ["game_design", "mechanics", "level_design", "balancing"],
    "visual":        ["visual_design", "ui_design", "graphics", "art"],
    "blender":       ["3d_modeling", "blender", "rendering", "animation"],
    # Meta
    "mentor":        ["mentoring", "teaching", "explanation", "learning"],
}

# Map CodeSkull key → category
_KEY_CATEGORY: Dict[str, str] = {
    "copilot": "coding", "architect": "coding", "debug": "coding",
    "refactor": "coding", "review": "coding", "doc": "coding",
    "test": "coding", "security": "security", "performance": "coding",
    "database": "infrastructure", "api": "infrastructure",
    "devops": "infrastructure", "frontend": "frontend",
    "backend": "backend", "mobile": "mobile", "cloud": "cloud",
    "ml": "ai_ml", "nlp": "ai_ml", "vision": "ai_ml",
    "deeplearning": "ai_ml", "rl": "ai_ml", "data": "data_science",
    "unity": "game_dev", "unreal": "game_dev", "godot": "game_dev",
    "gamemaker": "game_dev", "gamedesign": "game_dev",
    "visual": "design", "blender": "design", "mentor": "education",
}

# Tier assignment (mirrors CodeSkull's tier system)
_KEY_TIER: Dict[str, int] = {
    "copilot": 0, "architect": 0, "debug": 0, "refactor": 0,
    "review": 0, "doc": 0,
    "test": 1, "security": 1, "performance": 1,
    "database": 1, "api": 1, "devops": 1, "frontend": 1,
    "backend": 1, "mobile": 1, "cloud": 1,
    "ml": 1, "nlp": 1, "vision": 1, "deeplearning": 1, "rl": 1, "data": 1,
    "unity": 1, "unreal": 1, "godot": 1, "gamemaker": 1,
    "gamedesign": 1, "visual": 1, "blender": 1, "mentor": 2,
}

_ICONS = {
    "copilot": "⚡", "architect": "🏗️", "debug": "🐛",
    "refactor": "♻️", "review": "👁️", "doc": "📚",
    "test": "🧪", "security": "🔒", "performance": "⚡",
    "database": "🗄️", "api": "🔌", "devops": "🚀",
    "ml": "🧠", "nlp": "📝", "vision": "👁️",
    "deeplearning": "🔬", "rl": "🎮", "data": "📊",
    "unity": "🎮", "unreal": "🎮", "godot": "🎮",
    "gamemaker": "🎮", "gamedesign": "🎲",
    "visual": "🎨", "blender": "🎨", "mentor": "🎓",
}


def _extract_description(config: Dict[str, Any]) -> str:
    """Pull a clean description from the agent config."""
    prompt = config.get("system_prompt", "")
    if prompt:
        # First sentence of the system prompt
        first = prompt.split("\n")[0][:200]
        return first.strip()
    return config.get("description", "")


def _infer_caps(key: str, config: Dict[str, Any]) -> List[str]:
    """Infer capability tags from key + system_prompt content."""
    caps = list(_KEY_CAPS.get(key, [key]))
    prompt = (config.get("system_prompt", "") + " " + config.get("name", "")).lower()
    # Add capability tags from keywords in the prompt
    _KEYWORD_MAP = {
        "fastapi": "fastapi", "django": "django", "flask": "flask",
        "rust": "rust", "go ": "golang", "typescript": "typescript",
        "docker": "docker", "kubernetes": "kubernetes",
        "pytorch": "pytorch", "tensorflow": "tensorflow",
        "postgresql": "postgresql", "mongodb": "mongodb",
        "redis": "redis", "graphql": "graphql",
        "microservice": "microservices", "testing": "testing",
    }
    for kw, cap in _KEYWORD_MAP.items():
        if kw in prompt and cap not in caps:
            caps.append(cap)
    return caps


def load_codeskull_agents(
    configs_path: Optional[str] = None,
) -> List[UnifiedAgent]:
    """
    Load CodeSkull agents from agent_configs.json.

    Args:
        configs_path: Override path to agent_configs.json.

    Returns:
        List of UnifiedAgent instances. Returns empty list if file not found.
    """
    path = Path(configs_path) if configs_path else _DEFAULT_CONFIGS

    if not path.exists():
        logger.warning("CodeSkull agent_configs.json not found at %s", path)
        return []

    try:
        with open(path, encoding="utf-8") as f:
            data: Dict[str, Any] = json.load(f)
    except Exception as e:
        logger.error("Failed to load CodeSkull configs: %s", e)
        return []

    agents: List[UnifiedAgent] = []
    for key, config in data.items():
        caps     = _infer_caps(key, config)
        cat      = _KEY_CATEGORY.get(key, "coding")
        tier     = _KEY_TIER.get(key, 1)
        icon     = config.get("icon", _ICONS.get(key, "🤖"))
        desc     = _extract_description(config)
        name     = config.get("name", key.title())

        agents.append(UnifiedAgent(
            agent_id        = f"codeskull:{key}",
            key             = key,
            name            = name,
            source          = AgentSource.CODESKULL,
            category        = cat,
            capability_tags = caps,
            description     = desc,
            status          = "active",
            tier            = tier,
            icon            = icon,
            raw_meta        = {"key": key, "name": name, "icon": icon},
        ))

    logger.info("CodeSkull adapter: %d agents loaded", len(agents))
    return agents
