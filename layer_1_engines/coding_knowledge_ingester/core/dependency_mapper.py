"""
Dependency Mapper — Stage 4.

Builds a cross-module import graph from all parsed CodeModules.
Classifies each import as: stdlib | third_party | local
Returns DependencyEdge list + summary statistics.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Set, Tuple

from ..models import CodeModule, DependencyEdge, ImportEntity


def _module_key(path: str) -> str:
    """Convert file path to a dotted module name."""
    base = os.path.splitext(path)[0]
    return base.replace("\\", "/").replace("/", ".")


class DependencyMapper:
    """Map imports across all parsed modules into a dependency graph."""

    def map(self, modules: List[CodeModule]) -> List[DependencyEdge]:
        # Build a set of known local module keys
        local_keys: Set[str] = set()
        for m in modules:
            local_keys.add(_module_key(m.path))
            local_keys.add(os.path.basename(os.path.splitext(m.path)[0]))

        edges: List[DependencyEdge] = []
        seen:  Set[Tuple[str, str]] = set()

        for module in modules:
            src_key = _module_key(module.path)
            for imp in module.imports:
                target_key = imp.module.split(".")[0] if imp.module else ""
                if not target_key:
                    continue

                edge_key = (src_key, target_key)
                if edge_key in seen:
                    continue
                seen.add(edge_key)

                edges.append(DependencyEdge(
                    source_module = src_key,
                    target_module = imp.module,
                    import_names  = imp.names or [imp.module],
                ))

        return edges

    def summary(self, edges: List[DependencyEdge], modules: List[CodeModule]) -> Dict[str, Any]:
        """Produce a dependency summary."""
        all_targets: Set[str] = {e.target_module for e in edges}
        # count third-party vs stdlib
        third_party: Set[str] = set()
        stdlib:      Set[str] = set()
        for m in modules:
            for imp in m.imports:
                if imp.is_third_party:
                    third_party.add(imp.module.split(".")[0])
                elif imp.is_stdlib:
                    stdlib.add(imp.module.split(".")[0])

        return {
            "total_edges":        len(edges),
            "unique_targets":     len(all_targets),
            "third_party_deps":   sorted(third_party),
            "stdlib_deps":        sorted(stdlib),
            "most_imported":      self._most_imported(edges),
        }

    def _most_imported(self, edges: List[DependencyEdge]) -> List[str]:
        counts: Dict[str, int] = {}
        for e in edges:
            top = e.target_module.split(".")[0]
            counts[top] = counts.get(top, 0) + 1
        sorted_mods = sorted(counts, key=lambda m: counts[m], reverse=True)
        return sorted_mods[:10]
