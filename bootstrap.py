"""
Veritaxis Cognitive Stack — Unified Bootstrap Loader
=====================================================
Single entry point for importing any module in the cognitive stack.

Usage:
    from bootstrap import CognitiveStack
    stack = CognitiveStack()

    # Access thinking paradigms
    thinker = stack.thinking.CriticalThinkingModule()

    # Access decision engine
    decision = stack.load("decision_os")

    # List all available modules
    stack.list_modules()

    # Get module info
    stack.info("geo_pol")
"""
from __future__ import annotations

import importlib
import sys
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

log = logging.getLogger("veritaxis.bootstrap")

# ─── Repository root ────────────────────────────────────────────────────────
REPO_ROOT = Path(__file__).resolve().parent

# ─── Module Registry ────────────────────────────────────────────────────────
# Maps module_id → {path, package, entry, description}

MODULE_CATALOG: Dict[str, Dict[str, Any]] = {
    # ── Layer 0: Cognitive Foundation ─────────────────────────────────────
    "quantum_thinking": {
        "path": "layer_0_thinking/quantum_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/quantum_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": ["QuantumThinkingModule", "QuantumBeliefState"],
        "layer": 0,
        "description": "Belief superposition & quantum gates",
    },
    "advanced_thinking": {
        "path": "layer_0_thinking/advanced_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/advanced_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": [
            "CriticalThinkingModule",
            "LateralThinkingModule",
            "SystemsThinkingModule",
            "ProbabilisticThinkingModule",
        ],
        "layer": 0,
        "description": "Critical, Lateral, Systems, Probabilistic thinking",
    },
    "more_thinking": {
        "path": "layer_0_thinking/more_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/more_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": [
            "BinaryThinkingModule",
            "RecursiveThinkingModule",
            "DialecticalThinkingModule",
            "AbductiveThinkingModule",
            "AnalogicalThinkingModule",
        ],
        "layer": 0,
        "description": "Binary, Recursive, Dialectical, Abductive, Analogical",
    },
    "forensic_thinking": {
        "path": "layer_0_thinking/forensic_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/forensic_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": [
            "SpectrumThinkingModule",
            "NodalThinkingModule",
            "TemporalThinkingModule",
            "EthicalThinkingModule",
            "HiveMindThinkingModule",
            "RelationalThinkingModule",
            "TributaryThinkingModule",
            "ModularThinkingModule",
            "InterdisciplinaryThinkingModule",
            "CausalThinkingModule",
            "AdversarialThinkingModule",
            "ReflexiveThinkingModule",
        ],
        "layer": 0,
        "description": "12 forensic & social paradigms",
    },
    "counterfactual_thinking": {
        "path": "layer_0_thinking/counterfactual_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/counterfactual_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": ["CounterfactualThinkingModule", "CounterfactualWorld"],
        "layer": 0,
        "description": "Counterfactual / modal world reasoning (Lewis possible worlds)",
    },
    "bayesian_thinking": {
        "path": "layer_0_thinking/bayesian_thinking.py",
        "package": None,
        "module_file": "layer_0_thinking/bayesian_thinking.py",
        "layer_dir": "layer_0_thinking",
        "entry_classes": ["BayesianThinkingModule", "BayesianHypothesis"],
        "layer": 0,
        "description": "Sequential Bayesian belief revision via Bayes theorem (Jeffreys scale)",
    },
    # ── Layer 1: Decision & Reasoning Engines ─────────────────────────────
    "decision_os": {
        "path": "layer_1_engines/decision_os",
        "package": "decision_os",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["DecisionEngine"],
        "layer": 1,
        "description": "Deterministic decision engine",
        "spec_only": True,  # Internal refs use old 'decisionos' package name
    },
    "conflict_resolution": {
        "path": "layer_1_engines/conflict_resolution",
        "package": "conflict_resolution",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["ConflictResolver"],
        "layer": 1,
        "description": "8-layer conflict resolution",
    },
    "graceful_degradation": {
        "path": "layer_1_engines/graceful_degradation_engine",
        "package": "gde",
        "layer_dir": "layer_1_engines/graceful_degradation_engine",
        "entry_classes": ["GracefulDegradationEngine"],
        "layer": 1,
        "description": "Auto-failover & degradation",
    },
    "itt_engine": {
        "path": "layer_1_engines/if_this_then_that++ engine",
        "package": "itt_engine",
        "layer_dir": "layer_1_engines/if_this_then_that++ engine",
        "entry_classes": ["ITTPlusPlus", "Signal", "Condition", "Rule"],
        "layer": 1,
        "description": "Composable conditional reasoning",
    },
    "assumption_translator": {
        "path": "layer_1_engines/assumption_to_system_translator",
        "package": "assumption_to_system_translator",
        "layer_dir": "layer_1_engines",
        "entry_classes": [],
        "layer": 1,
        "description": "Assumption to system logic pipeline",
    },
    "rag_system": {
        "path": "layer_1_engines/rag_system",
        "package": "rag_system",
        "layer_dir": "layer_1_engines",
        "entry_classes": [],
        "layer": 1,
        "description": "Production RAG with FAISS",
    },
    "universal_ingestion_engine": {
        "path": "layer_1_engines/universal_ingestion_engine",
        "package": "universal_ingestion_engine",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["UniversalIngestionEngine", "FileScanner", "TextExtractor", "TextChunker", "AIEnricher", "SafetyScanner", "EmbeddingGenerator"],
        "layer": 1,
        "description": "Multi-format document ingestion (PDF/DOCX/OCR/code) with chunking, NER, PII detection, embeddings",
    },
    "fact_verification_engine": {
        "path": "layer_1_engines/fact_verification_engine",
        "package": "fact_verification_engine",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["FactVerificationEngine", "ClaimAnalyzer", "DocumentRetriever", "SentenceRetriever", "EntailmentClassifier"],
        "layer": 1,
        "description": "Multi-stage claim verification: retrieval → entailment → verdict",
    },
    "reasoning_benchmark_engine": {
        "path": "layer_1_engines/reasoning_benchmark_engine",
        "package": "reasoning_benchmark_engine",
        "layer_dir": "layer_1_engines",
        "entry_classes": ["ReasoningBenchmarkEngine", "ReasoningTask", "ScoreBoard"],
        "layer": 1,
        "description": "Procedural reasoning challenge generator with algorithmic scoring (7 task types)",
    },
    # ── Layer 2: Intelligence Engines ─────────────────────────────────────
    "geo_pol": {
        "path": "layer_2_intelligence/geo_pol",
        "package": "geo_pol",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["GeopoliticalEngine", "AnalysisPipeline"],
        "layer": 2,
        "description": "40+ dimension geopolitical analysis",
    },
    "psych_module": {
        "path": "layer_2_intelligence/psych_module",
        "package": "psych_module",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["PsychologicalAnalyzer"],
        "layer": 2,
        "description": "170+ class psychological intelligence",
    },
    "comparative_religious": {
        "path": "layer_2_intelligence/comparative_religious_political_intelligence",
        "package": "comparative_religious_political_intelligence",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["ComparativeReligiousPoliticalEngine"],
        "layer": 2,
        "description": "Religious-political comparative analysis",
    },
    "physics_math": {
        "path": "layer_2_intelligence/physics_math_intelligence",
        "package": "physics_math_intelligence",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["PhysicsMathEngine"],
        "layer": 2,
        "description": "Game-ready physics & math",
    },
    "visual_design": {
        "path": "layer_2_intelligence/visual_design_intelligence",
        "package": "visual_design_intelligence",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": ["VisualDesignEngine"],
        "layer": 2,
        "description": "Retro visual design system",
    },
    "znie": {
        "path": "layer_2_intelligence/znie",
        "package": "znie",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": [],
        "layer": 2,
        "description": "Narrative intelligence engine",
    },
    "mindforge_osint": {
        "path": "layer_2_intelligence/mindforge_osint",
        "package": "mindforge_osint",
        "layer_dir": "layer_2_intelligence",
        "entry_classes": [],
        "layer": 2,
        "description": "Visual OSINT platform",
    },
    # ── Layer 3: Agent Infrastructure ─────────────────────────────────────
    "agents": {
        "path": "layer_3_agents",
        "package": None,
        "layer_dir": "layer_3_agents",
        "entry_classes": [],
        "layer": 3,
        "description": "158 agent specs across 36 categories",
        "spec_only": True,  # MD specs, not importable Python
    },
    # ── Layer 4: Core AI OS ───────────────────────────────────────────────
    "mayskull_core": {
        "path": "layer_4_core",
        "package": "mayskull",
        "layer_dir": "layer_4_core",
        "entry_classes": ["SystemContext"],
        "layer": 4,
        "description": "33-module AI operating system",
    },
    # ── Layer 5: Platforms ────────────────────────────────────────────────
    "codesk_ide": {
        "path": "layer_5_platforms/codesk_ide",
        "package": None,
        "layer_dir": "layer_5_platforms",
        "entry_classes": [],
        "layer": 5,
        "description": "AI-native VS Code alternative (CodeSkull IDE)",
        "spec_only": True,
    },
    "frameworks": {
        "path": "layer_5_platforms/frameworks",
        "package": None,
        "layer_dir": "layer_5_platforms",
        "entry_classes": [],
        "layer": 5,
        "description": "Enterprise framework suite",
        "spec_only": True,
    },
    "gamedev_studio": {
        "path": "layer_5_platforms/gamedev_studio",
        "package": None,
        "layer_dir": "layer_5_platforms",
        "entry_classes": [],
        "layer": 5,
        "description": "Multi-engine game development studio",
        "spec_only": True,
    },
    "audio_music": {
        "path": "layer_5_platforms/audio_music",
        "package": None,
        "layer_dir": "layer_5_platforms",
        "entry_classes": [],
        "layer": 5,
        "description": "ML audio processing toolkit",
        "spec_only": True,
    },
    # ── Layer 6: Domain Applications ──────────────────────────────────────
    "culinary_ai": {
        "path": "layer_6_domains/culinary_ai",
        "package": "culinary_ai",
        "layer_dir": "layer_6_domains",
        "entry_classes": [],
        "layer": 6,
        "description": "Culinary intelligence platform",
    },
    "memoir_engine": {
        "path": "layer_6_domains/memoir_engine",
        "package": "memoir_engine",
        "layer_dir": "layer_6_domains",
        "entry_classes": [],
        "layer": 6,
        "description": "Autobiographical tone system",
    },
    "failsafe_system": {
        "path": "layer_6_domains/failsafe_system",
        "package": "failsafe_system",
        "layer_dir": "layer_6_domains",
        "entry_classes": [],
        "layer": 6,
        "description": "JSON self-healing modules",
    },
    "system_scaffold": {
        "path": "layer_6_domains/system_scaffold",
        "package": None,
        "layer_dir": "layer_6_domains",
        "entry_classes": [],
        "layer": 6,
        "description": "System architecture generator",
        "spec_only": True,
    },
    "design_suite": {
        "path": "layer_6_domains/design_suite",
        "package": None,
        "layer_dir": "layer_6_domains",
        "entry_classes": [],
        "layer": 6,
        "description": "Typography + visual design intelligence",
        "spec_only": True,
    },
}


class CognitiveStack:
    """Unified access point for the Veritaxis Cognitive Stack.

    Provides lazy-loading of all 33 modules with discovery, metadata,
    and Python import capabilities.
    """

    def __init__(self) -> None:
        self._repo_root = REPO_ROOT
        self._loaded: Dict[str, Any] = {}
        self._ensure_path()

    def _ensure_path(self) -> None:
        """Add repo root and parent to sys.path for package imports."""
        root_str = str(self._repo_root)
        if root_str not in sys.path:
            sys.path.insert(0, root_str)
        # Parent package (thinking_module/) needed for relative imports
        parent_str = str(self._repo_root.parent)
        if parent_str not in sys.path:
            sys.path.insert(0, parent_str)
        # Grandparent (module_bench/) for full package resolution
        grandparent_str = str(self._repo_root.parent.parent)
        if grandparent_str not in sys.path:
            sys.path.insert(0, grandparent_str)
        self._bootstrap_parent_packages()

    def _bootstrap_parent_packages(self) -> None:
        """Pre-register parent packages to enable relative imports
        without triggering broken parent __init__.py files."""
        import types
        # Register thinking_module as a namespace package (skip its __init__)
        if "thinking_module" not in sys.modules:
            pkg = types.ModuleType("thinking_module")
            pkg.__path__ = [str(self._repo_root.parent)]
            pkg.__package__ = "thinking_module"
            sys.modules["thinking_module"] = pkg
        # Register thinking_module.core
        if "thinking_module.core" not in sys.modules:
            core_path = self._repo_root.parent / "core"
            if core_path.is_dir():
                try:
                    spec = importlib.util.spec_from_file_location(
                        "thinking_module.core",
                        str(core_path / "__init__.py"),
                        submodule_search_locations=[str(core_path)],
                    )
                    if spec and spec.loader:
                        mod = importlib.util.module_from_spec(spec)
                        mod.__package__ = "thinking_module.core"
                        sys.modules["thinking_module.core"] = mod
                        spec.loader.exec_module(mod)
                except Exception:
                    pass
        # Register thinking_module.core.base
        if "thinking_module.core.base" not in sys.modules:
            base_file = self._repo_root.parent / "core" / "base.py"
            if base_file.is_file():
                try:
                    spec = importlib.util.spec_from_file_location(
                        "thinking_module.core.base",
                        str(base_file),
                    )
                    if spec and spec.loader:
                        mod = importlib.util.module_from_spec(spec)
                        mod.__package__ = "thinking_module.core"
                        sys.modules["thinking_module.core.base"] = mod
                        spec.loader.exec_module(mod)
                except Exception:
                    pass
        # Register thinking_module.thinking_types as this package
        if "thinking_module.thinking_types" not in sys.modules:
            pkg = types.ModuleType("thinking_module.thinking_types")
            pkg.__path__ = [str(self._repo_root)]
            pkg.__package__ = "thinking_module.thinking_types"
            sys.modules["thinking_module.thinking_types"] = pkg

    # ─── Module Loading ──────────────────────────────────────────────────

    def load(self, module_id: str) -> Any:
        """Import and return a module by its registry ID.

        Args:
            module_id: Key from MODULE_CATALOG (e.g., "decision_os", "geo_pol")

        Returns:
            The imported Python module, or None if import fails.
        """
        if module_id in self._loaded:
            return self._loaded[module_id]

        entry = MODULE_CATALOG.get(module_id)
        if entry is None:
            log.error("Unknown module_id: %s", module_id)
            return None

        # Spec-only modules have broken imports but valid documentation
        if entry.get("spec_only"):
            log.info("%s is spec-only (read %s/README.md)", module_id, entry["path"])
            return None

        package = entry.get("package")
        if package is None:
            # Layer 0 thinking files use relative imports (from ..core.base).
            # Register them as thinking_module.thinking_types.<stem> so that
            # '..' still resolves to thinking_module, regardless of physical location.
            module_file = entry.get("module_file", "")
            stem = Path(module_file).stem  # e.g. "quantum_thinking"
            qualified = f"thinking_module.thinking_types.{stem}"
            abs_file = self._repo_root / module_file
            try:
                spec = importlib.util.spec_from_file_location(
                    qualified,
                    str(abs_file),
                )
                if spec and spec.loader:
                    mod = importlib.util.module_from_spec(spec)
                    mod.__package__ = "thinking_module.thinking_types"
                    sys.modules[qualified] = mod
                    spec.loader.exec_module(mod)
                    self._loaded[module_id] = mod
                    return mod
            except Exception as e:
                log.warning("Could not import %s: %s", stem, e)
                return None

        # Package import: add the layer dir to sys.path so the package name
        # resolves without the layer_N_xxx prefix.
        # e.g. layer_2_intelligence/ is on path → "geo_pol" resolves directly.
        layer_dir = entry.get("layer_dir", entry["path"])
        layer_dir_abs = self._repo_root / layer_dir
        layer_dir_str = str(layer_dir_abs)
        if layer_dir_str not in sys.path:
            sys.path.insert(0, layer_dir_str)
        # Also add the specific module dir for packages that live deeper
        # (e.g. gde lives inside graceful_degradation_engine/)
        pkg_dir = self._repo_root / entry["path"]
        pkg_dir_str = str(pkg_dir)
        if pkg_dir_str not in sys.path and pkg_dir != layer_dir_abs:
            sys.path.insert(0, pkg_dir_str)

        try:
            mod = importlib.import_module(package)
            self._loaded[module_id] = mod
            return mod
        except (ImportError, TypeError, AttributeError, ValueError) as e:
            log.warning("Could not import %s: %s", package, e)
            return None

    def load_class(self, module_id: str, class_name: str) -> Optional[type]:
        """Import a specific class from a module.

        Args:
            module_id: Module registry ID
            class_name: Class name to extract

        Returns:
            The class object, or None if not found.
        """
        mod = self.load(module_id)
        if mod is None:
            return None
        return getattr(mod, class_name, None)

    # ─── Thinking Paradigms (Convenience) ────────────────────────────────

    @property
    def thinking(self) -> Any:
        """Access all 32 thinking paradigm classes via the root package."""
        if "_thinking" not in self._loaded:
            try:
                # Load all 4 thinking engines via the bootstrap loader
                # (layer_0_thinking/__init__.py exports all 32 classes)
                self.load("quantum_thinking")
                self.load("advanced_thinking")
                self.load("more_thinking")
                self.load("forensic_thinking")
                self.load("counterfactual_thinking")
                self.load("bayesian_thinking")
                # Pull classes from loaded modules
                qt = self._loaded.get("quantum_thinking")
                at = self._loaded.get("advanced_thinking")
                mt = self._loaded.get("more_thinking")
                ft = self._loaded.get("forensic_thinking")
                cft = self._loaded.get("counterfactual_thinking")
                bt = self._loaded.get("bayesian_thinking")
                CounterfactualThinkingModule = getattr(cft, "CounterfactualThinkingModule", None)
                CounterfactualWorld = getattr(cft, "CounterfactualWorld", None)
                BayesianThinkingModule = getattr(bt, "BayesianThinkingModule", None)
                BayesianHypothesis = getattr(bt, "BayesianHypothesis", None)
                QuantumThinkingModule = getattr(qt, "QuantumThinkingModule", None)
                QuantumBeliefState = getattr(qt, "QuantumBeliefState", None)
                CriticalThinkingModule = getattr(at, "CriticalThinkingModule", None)
                LateralThinkingModule = getattr(at, "LateralThinkingModule", None)
                SystemsThinkingModule = getattr(at, "SystemsThinkingModule", None)
                ProbabilisticThinkingModule = getattr(at, "ProbabilisticThinkingModule", None)
                BinaryThinkingModule = getattr(mt, "BinaryThinkingModule", None)
                RecursiveThinkingModule = getattr(mt, "RecursiveThinkingModule", None)
                DialecticalThinkingModule = getattr(mt, "DialecticalThinkingModule", None)
                AbductiveThinkingModule = getattr(mt, "AbductiveThinkingModule", None)
                AnalogicalThinkingModule = getattr(mt, "AnalogicalThinkingModule", None)
                SpectrumThinkingModule = getattr(ft, "SpectrumThinkingModule", None)
                NodalThinkingModule = getattr(ft, "NodalThinkingModule", None)
                TemporalThinkingModule = getattr(ft, "TemporalThinkingModule", None)
                EthicalThinkingModule = getattr(ft, "EthicalThinkingModule", None)
                HiveMindThinkingModule = getattr(ft, "HiveMindThinkingModule", None)
                RelationalThinkingModule = getattr(ft, "RelationalThinkingModule", None)
                TributaryThinkingModule = getattr(ft, "TributaryThinkingModule", None)
                ModularThinkingModule = getattr(ft, "ModularThinkingModule", None)
                InterdisciplinaryThinkingModule = getattr(ft, "InterdisciplinaryThinkingModule", None)
                CausalThinkingModule = getattr(ft, "CausalThinkingModule", None)
                AdversarialThinkingModule = getattr(ft, "AdversarialThinkingModule", None)
                ReflexiveThinkingModule = getattr(ft, "ReflexiveThinkingModule", None)

                class _ThinkingNamespace:
                    pass

                ns = _ThinkingNamespace()
                for name, cls in locals().items():
                    if name.endswith("Module") or name == "QuantumBeliefState":
                        setattr(ns, name, cls)
                self._loaded["_thinking"] = ns
            except ImportError as e:
                log.warning("Could not load thinking modules: %s", e)
                return None
        return self._loaded["_thinking"]

    # ─── Discovery ───────────────────────────────────────────────────────

    def list_modules(self, layer: Optional[int] = None) -> List[Dict[str, Any]]:
        """List all registered modules, optionally filtered by layer.

        Args:
            layer: If specified, only return modules at this layer (0-7).

        Returns:
            List of module metadata dicts.
        """
        results = []
        for mid, entry in MODULE_CATALOG.items():
            if layer is not None and entry.get("layer") != layer:
                continue
            results.append(
                {
                    "id": mid,
                    "layer": entry.get("layer"),
                    "path": entry.get("path"),
                    "description": entry.get("description"),
                    "entry_classes": entry.get("entry_classes", []),
                    "loaded": mid in self._loaded,
                }
            )
        return results

    def info(self, module_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed info about a module.

        Args:
            module_id: Module registry ID.

        Returns:
            Full metadata dict, or None if not found.
        """
        entry = MODULE_CATALOG.get(module_id)
        if entry is None:
            return None
        result = {"id": module_id, **entry}
        result["absolute_path"] = str(self._repo_root / entry["path"])
        result["loaded"] = module_id in self._loaded
        return result

    def layers(self) -> Dict[int, List[str]]:
        """Return modules grouped by layer."""
        grouped: Dict[int, List[str]] = {}
        for mid, entry in MODULE_CATALOG.items():
            layer = entry.get("layer", -1)
            grouped.setdefault(layer, []).append(mid)
        return dict(sorted(grouped.items()))

    # ─── Agent Spec Access ───────────────────────────────────────────────

    def agent_spec_path(self, agent_id: str) -> Optional[Path]:
        """Find the .md spec file for a given agent ID.

        Args:
            agent_id: Agent identifier (e.g., "decision_engine", "planner_agent").

        Returns:
            Path to the agent .md file, or None if not found.
        """
        agents_dir = self._repo_root / "layer_3_agents"
        for md_file in agents_dir.rglob("*.md"):
            if md_file.stem == agent_id or md_file.stem.replace("-", "_") == agent_id:
                return md_file
        return None

    def list_agent_categories(self) -> List[str]:
        """List all agent spec categories (subdirectories of layer_3_agents/)."""
        agents_dir = self._repo_root / "layer_3_agents"
        return sorted(
            d.name
            for d in agents_dir.iterdir()
            if d.is_dir() and not d.name.startswith("_")
        )

    # ─── Config Access ───────────────────────────────────────────────────

    @property
    def config_dir(self) -> Path:
        return self._repo_root / "layer_3_agents" / "config"

    @property
    def tool_bindings_path(self) -> Path:
        return self.config_dir / "tool_bindings.yaml"

    @property
    def model_routing_path(self) -> Path:
        return self.config_dir / "model_routing.yaml"

    # ─── String Representation ───────────────────────────────────────────

    def __repr__(self) -> str:
        loaded_count = len(self._loaded)
        total = len(MODULE_CATALOG)
        return (
            f"CognitiveStack("
            f"modules={total}, "
            f"loaded={loaded_count}, "
            f"root='{self._repo_root}')"
        )

    def status(self) -> str:
        """Return a human-readable status summary."""
        lines = [
            "═══ Veritaxis Cognitive Stack ═══",
            f"Root: {self._repo_root}",
            f"Modules: {len(MODULE_CATALOG)}",
            f"Loaded: {len(self._loaded)}",
            "",
        ]
        for layer_num, module_ids in self.layers().items():
            lines.append(f"Layer {layer_num}:")
            for mid in module_ids:
                entry = MODULE_CATALOG[mid]
                loaded = "●" if mid in self._loaded else "○"
                lines.append(f"  {loaded} {mid}: {entry['description']}")
            lines.append("")
        return "\n".join(lines)


# ─── CLI Entry Point ─────────────────────────────────────────────────────────

def main() -> None:
    """CLI: Print stack status or load a module."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Veritaxis Cognitive Stack Bootstrap"
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="status",
        choices=["status", "list", "info", "layers", "agents"],
        help="Command to execute",
    )
    parser.add_argument("--module", "-m", help="Module ID for info command")
    parser.add_argument("--layer", "-l", type=int, help="Filter by layer number")
    args = parser.parse_args()

    stack = CognitiveStack()

    if args.command == "status":
        print(stack.status())
    elif args.command == "list":
        for m in stack.list_modules(layer=args.layer):
            print(f"  [{m['layer']}] {m['id']}: {m['description']}")
    elif args.command == "info":
        if not args.module:
            print("Usage: bootstrap.py info --module <module_id>")
            return
        info = stack.info(args.module)
        if info:
            for k, v in info.items():
                print(f"  {k}: {v}")
        else:
            print(f"Module '{args.module}' not found")
    elif args.command == "layers":
        for layer_num, mids in stack.layers().items():
            print(f"\nLayer {layer_num}:")
            for mid in mids:
                print(f"  - {mid}")
    elif args.command == "agents":
        cats = stack.list_agent_categories()
        print(f"Agent categories ({len(cats)}):")
        for c in cats:
            print(f"  - {c}")


if __name__ == "__main__":
    main()
