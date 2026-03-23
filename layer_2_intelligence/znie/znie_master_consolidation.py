"""
ZNIE Master Consolidation v22.1
================================
Production orchestrator for all ZNIE subsystems.

Parallel execution via ThreadPoolExecutor, timeout handling, partial results,
and a clean async interface via asyncio.run_in_executor.

Bug fixes applied vs v22.0:
- Line 390: `manifest_data` undefined variable -> `manifest`  (FIXED)
- All `services.*` imports replaced with relative package imports
- Silent exception swallowing replaced with logged tracebacks
- Startup print() replaced with structured logging
"""

import asyncio
import json
import os
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from .znie_base import ZNIEModule, ZNIEResult
from .znie_config import get_config, ZNIEConfig
from .znie_logging import get_logger


# ── Orchestrator ───────────────────────────────────────────────────────────────

class ZNIEMasterOrchestrator(ZNIEModule):
    """
    Production orchestrator for all 22 ZNIE subsystems.

    Parallel execution, timeout handling, partial results.
    Subsystems that fail to import or raise during analysis are gracefully
    reported without preventing other systems from completing.
    """

    module_id = "orchestrator"

    # Map of logical name -> (module_filename_stem, ClassName)
    # Class names verified against actual source files.
    SUBSYSTEMS: Dict[str, tuple] = {
        "israel_algorithms":  ("znie_israel_algorithms",        "ZNIEIsraelAlgorithms"),
        "mossad_mindset":     ("znie_mossad_mindset_system",    "MossadMindsetAnalyzer"),
        "knesset":            ("znie_knesset_monitoring_system","KnessetMonitoringSystem"),
        "palestinian_pomdp":  ("znie_palestinian_pomdp_system", "PalestinianPOMDPSystem"),
        "resistance":         ("znie_resistance_module",        "ZNIEResistanceModule"),
        "hasbara":            ("znie_hasbara_ecosystem",        "HasbaraForensicSystem"),
        "adl_suppression":    ("znie_adl_suppression_systems",  "ZNIEADLSuppressionIntegration"),
        "bds_forensics":      ("znie_bds_suppression_forensics","ZNIEBDSSuppressionIntegration"),
        "aclu_adl":           ("znie_aclu_vs_adl",             "ZNIEACLUvsADL"),
        "icc_war_crimes":     ("znie_icc_war_crimes_system",    "ZNIEWarCrimeNormalizationSystem"),
        "benign_bloodbaths":  ("znie_benign_bloodbaths_system", "BenignBloodbathsSystem"),
        "israel_lobbying":    ("znie_israel_lobbying",          "ZNIEIsraelLobbying"),
        "geopolitical_ai":    ("znie_israel_geopolitical_ai",   "ZNIEIsraeliGeopoliticalAIIntegration"),
        "zionist_shield":     ("znie_zionist_shield_censorship","ZionistShieldSystem"),
        "zionist_mindsets":   ("znie_zionist_mindsets",         "ZNIEZionistMindsets"),
        "khalidi":            ("znie_palestine_khalidi",        "ZNIEPalestineKhalidi"),
        "netanyahu":          ("znie_netanyahu_decision_system","NetanyahuPredictionSystem"),
        "cia_mindset":        ("znie_cia_mindset_system",       "CIAMindsetAnalyzer"),
        "fbi_mindset":        ("znie_fbi_mindset_system",       "FBIMindsetAnalyzer"),
        "nsa_mindset":        ("znie_nsa_mindset_system",       "NSAMindsetAnalyzer"),
    }

    def _init_module(self) -> None:
        """Load all subsystems at startup; log failures and continue."""
        self._modules: Dict[str, Any] = {}
        self._load_errors: Dict[str, str] = {}
        self._load_all_modules()

    def _load_all_modules(self) -> None:
        """Attempt to import and store each subsystem class."""
        for name, (module_path, class_name) in self.SUBSYSTEMS.items():
            try:
                mod = __import__(
                    f".{module_path}",
                    package=__package__,
                    fromlist=[class_name],
                )
                cls = getattr(mod, class_name, None)
                if cls is None:
                    raise AttributeError(
                        f"Class {class_name!r} not found in {module_path}"
                    )
                self._modules[name] = cls
                self.logger.info(f"Loaded subsystem: {name}")
            except Exception as exc:
                self._load_errors[name] = str(exc)
                self.logger.warning(f"Failed to load subsystem {name}: {exc}")

    # ---- Public properties ---------------------------------------------------

    @property
    def available_systems(self) -> List[str]:
        """Return names of successfully loaded subsystems."""
        return list(self._modules.keys())

    @property
    def unavailable_systems(self) -> List[str]:
        """Return names of subsystems that failed to load."""
        return list(self._load_errors.keys())

    # ---- Analysis ------------------------------------------------------------

    def analyze(
        self,
        text: str = "",
        systems: List[str] = None,
        timeout: int = None,
        **kwargs,
    ) -> ZNIEResult:
        """
        Run specified (or all available) systems in parallel.

        Returns a ZNIEResult wrapping partial results if some systems fail or
        time out.
        """
        raw = self._run_parallel(text, systems=systems, timeout=timeout, **kwargs)
        succeeded = sum(1 for r in raw["results"].values() if "error" not in r)
        confidence = succeeded / max(len(raw["results"]), 1) * 0.9
        return self._make_result(data=raw, confidence=confidence)

    def _run_parallel(
        self,
        text: str,
        systems: List[str] = None,
        timeout: int = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """Execute subsystems in parallel and collect results."""
        target_systems = systems or self.available_systems
        effective_timeout = timeout or self.config.analysis_timeout_seconds

        results: Dict[str, Any] = {}
        start = time.perf_counter()

        with ThreadPoolExecutor(max_workers=self.config.max_parallel_workers) as executor:
            futures: Dict[Any, str] = {}

            for name in target_systems:
                if name not in self._modules:
                    results[name] = {"error": "system_unavailable", "loaded": False}
                    continue
                try:
                    # Try config kwarg first (ZNIEModule subclasses); fall back to
                    # bare instantiation for legacy classes that predate the base class.
                    try:
                        instance = self._modules[name](config=self.config)
                    except TypeError:
                        instance = self._modules[name]()
                    future = executor.submit(
                        self._run_system, name, instance, text, kwargs
                    )
                    futures[future] = name
                except Exception as exc:
                    self.logger.error(
                        f"Failed to instantiate {name}: {exc}", exc_info=True
                    )
                    results[name] = {"error": str(exc), "loaded": True, "ran": False}

            for future in as_completed(futures, timeout=effective_timeout):
                name = futures[future]
                try:
                    results[name] = future.result(timeout=1)
                except Exception as exc:
                    self.logger.error(f"System {name} raised: {exc}", exc_info=True)
                    results[name] = {"error": str(exc), "timed_out": True}

        elapsed = time.perf_counter() - start
        return {
            "results": results,
            "meta": {
                "systems_requested": len(target_systems),
                "systems_succeeded": sum(
                    1 for r in results.values() if "error" not in r
                ),
                "elapsed_seconds": round(elapsed, 3),
                "available": self.available_systems,
                "unavailable": self.unavailable_systems,
            },
        }

    def _run_system(
        self,
        name: str,
        instance: Any,
        text: str,
        kwargs: Dict,
    ) -> Dict[str, Any]:
        """Execute a single subsystem's analyze() (or run_analysis()) method safely."""
        try:
            if hasattr(instance, "analyze"):
                result = instance.analyze(text=text, **kwargs)
            elif hasattr(instance, "run_analysis"):
                result = instance.run_analysis()
            elif hasattr(instance, "export_unified_report"):
                result = instance.export_unified_report()
            else:
                return {"warning": "no_analyze_method", "type": type(instance).__name__}

            if hasattr(result, "to_dict"):
                return result.to_dict()
            if isinstance(result, dict):
                return result
            return {"result": str(result)}
        except Exception as exc:
            tb = traceback.format_exc()
            self.logger.error(f"System {name} failed: {exc}\n{tb}")
            return {"error": str(exc), "traceback": tb}

    # ---- Async interface -----------------------------------------------------

    async def analyze_async(
        self,
        text: str,
        systems: List[str] = None,
        timeout: int = None,
        **kwargs,
    ) -> ZNIEResult:
        """Async wrapper -- offloads parallel execution to a thread pool."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            lambda: self.analyze(text=text, systems=systems, timeout=timeout, **kwargs),
        )

    # ---- Manifest -----------------------------------------------------------

    def get_manifest(self) -> Dict[str, Any]:
        """Return current system manifest with real availability data."""
        return {
            "znie_version": "22.1.0",
            "total_systems": len(self.SUBSYSTEMS),
            "available": len(self._modules),
            "unavailable": len(self._load_errors),
            "availability_rate": f"{len(self._modules)}/{len(self.SUBSYSTEMS)}",
            "systems": {
                name: {
                    "status": "available" if name in self._modules else "unavailable",
                    "error": self._load_errors.get(name),
                }
                for name in self.SUBSYSTEMS
            },
        }

    def export_manifest(self, path: str = None) -> str:
        """Export manifest to JSON.  Returns the path written."""
        manifest = self.get_manifest()          # <-- FIXED: was `manifest_data` in v22.0
        manifest["generated_at"] = datetime.now(timezone.utc).isoformat()

        if not path:
            path = os.path.join(self.config.logs_dir, "znie_manifest.json")

        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=2, ensure_ascii=False)

        self.logger.info(f"Manifest exported to {path}")
        return path

    def generate_system_manifest(self) -> Dict[str, Any]:
        """Alias kept for backward compat with v22.0 callers."""
        manifest = self.get_manifest()
        return {
            "znie_master_version": "22.1.0",
            "lock_date": "2025-10-30",
            "manifest": {
                "total_systems": manifest["total_systems"],
                "systems_available": self.available_systems,
                "systems_unavailable": self.unavailable_systems,
                "availability_rate": manifest["availability_rate"],
                "core_engine_status": "N/A (integrated into score engine)",
                "integration_status": (
                    "COMPLETE" if not self._load_errors else "PARTIAL"
                ),
            },
            "system_details": manifest["systems"],
            "capabilities": {
                "narrative_analysis": True,
                "historical_forensics": "khalidi" in self._modules,
                "decision_modeling": (
                    "netanyahu" in self._modules or "knesset" in self._modules
                ),
                "suppression_detection": (
                    "adl_suppression" in self._modules
                    or "bds_forensics" in self._modules
                ),
                "war_crimes_analysis": (
                    "icc_war_crimes" in self._modules
                    or "benign_bloodbaths" in self._modules
                ),
                "geopolitical_modeling": "geopolitical_ai" in self._modules,
                "mindset_forensics": (
                    "mossad_mindset" in self._modules
                    or "zionist_mindsets" in self._modules
                ),
            },
        }


# ---- Backward-compat alias (v22.0 callers used ZNIEMasterConsolidation) ------

ZNIEMasterConsolidation = ZNIEMasterOrchestrator


# ---- CLI entry point ---------------------------------------------------------

if __name__ == "__main__":
    orchestrator = ZNIEMasterOrchestrator()
    manifest = orchestrator.generate_system_manifest()

    print("=" * 80)
    print("ZNIE MASTER CONSOLIDATION v22.1")
    print("=" * 80)
    m = manifest["manifest"]
    print(f"Version: {manifest['znie_master_version']}")
    print(f"Total Systems: {m['total_systems']}")
    print(f"Available: {len(m['systems_available'])}")
    print(f"Unavailable: {len(m['systems_unavailable'])}")
    print(f"Availability Rate: {m['availability_rate']}")
    print(f"Integration: {m['integration_status']}")

    if m["systems_available"]:
        print("\nAVAILABLE SYSTEMS:")
        for s in sorted(m["systems_available"]):
            print(f"  + {s}")

    if m["systems_unavailable"]:
        print("\nUNAVAILABLE SYSTEMS:")
        for s in sorted(m["systems_unavailable"]):
            print(f"  - {s}")

    out = orchestrator.export_manifest()
    print(f"\nManifest exported to: {out}")
