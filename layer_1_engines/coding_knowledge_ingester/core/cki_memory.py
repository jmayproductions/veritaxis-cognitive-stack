"""
CKI Memory — persistent knowledge store for ingested coding intelligence.

Three layers:
  function_index  — searchable function/method registry by name + language
  skill_store     — CodeSkill templates keyed by name + tags
  pattern_index   — PatternEntity registry keyed by category + language
"""
from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List, Optional

from ..models import CodeLanguage, CodeSkill, FunctionEntity, PatternEntity


class CKIMemory:
    """Persistent coding knowledge store."""

    def __init__(self, persist_path: Optional[str] = None) -> None:
        self._path            = persist_path
        self._function_index: List[Dict] = []
        self._skill_store:    List[Dict] = []
        self._pattern_index:  List[Dict] = []
        self._run_log:        List[Dict] = []

        if persist_path and os.path.isfile(persist_path):
            self._load()

    # ── function layer ─────────────────────────────────────────────────────────

    def index_function(self, fn: FunctionEntity, language: str) -> None:
        self._function_index.append({
            "func_id":     fn.func_id,
            "name":        fn.name,
            "language":    language,
            "return_type": fn.return_type,
            "params":      [p.name for p in fn.params],
            "docstring":   fn.docstring[:200],
            "source":      fn.source,
            "timestamp":   time.time(),
        })

    def search_functions(
        self,
        query:    str,
        language: Optional[str] = None,
    ) -> List[Dict]:
        q = query.lower()
        results = [
            f for f in self._function_index
            if q in f["name"].lower() or q in f["docstring"].lower()
        ]
        if language:
            results = [f for f in results if f["language"] == language]
        return results[:20]

    def total_functions(self) -> int:
        return len(self._function_index)

    # ── skill layer ────────────────────────────────────────────────────────────

    def store_skill(self, skill: CodeSkill) -> None:
        self._skill_store.append({
            "skill_id":    skill.skill_id,
            "name":        skill.name,
            "language":    skill.language.value,
            "description": skill.description,
            "tags":        skill.tags,
            "source":      skill.source,
            "confidence":  skill.confidence,
            "template":    skill.template[:500],
            "parameters":  skill.parameters,
            "dependencies": skill.dependencies,
            "timestamp":   time.time(),
        })

    def find_skills(
        self,
        query:    str,
        language: Optional[str] = None,
        tag:      Optional[str] = None,
    ) -> List[Dict]:
        q = query.lower()
        if tag:
            # tag is the primary filter; text query is a secondary refinement
            results = [s for s in self._skill_store if tag in s["tags"]]
            if q:
                results = [
                    s for s in results
                    if q in s["name"].lower() or q in s["description"].lower()
                    or any(q in t.lower() for t in s["tags"])
                ] or results  # fall back to tag-only if text query matches nothing
        else:
            results = [
                s for s in self._skill_store
                if q in s["name"].lower() or q in s["description"].lower()
                or any(q in t.lower() for t in s["tags"])
            ]
        if language:
            results = [s for s in results if s["language"] == language]
        return sorted(results, key=lambda s: s["confidence"], reverse=True)[:10]

    def total_skills(self) -> int:
        return len(self._skill_store)

    # ── pattern layer ──────────────────────────────────────────────────────────

    def index_pattern(self, pattern: PatternEntity) -> None:
        self._pattern_index.append({
            "pattern_id": pattern.pattern_id,
            "name":       pattern.name,
            "category":   pattern.category.value,
            "language":   pattern.language.value,
            "description": pattern.description,
            "tags":       pattern.tags,
            "source":     pattern.source,
            "timestamp":  time.time(),
        })

    def find_patterns(
        self,
        category: Optional[str] = None,
        language: Optional[str] = None,
    ) -> List[Dict]:
        results = list(self._pattern_index)
        if category:
            results = [p for p in results if p["category"] == category]
        if language:
            results = [p for p in results if p["language"] == language]
        return results[:20]

    def total_patterns(self) -> int:
        return len(self._pattern_index)

    # ── run log ────────────────────────────────────────────────────────────────

    def record_run(self, run_id: str, source: str, stats: Dict[str, Any]) -> None:
        self._run_log.append({
            "run_id":    run_id,
            "source":    source,
            "stats":     stats,
            "timestamp": time.time(),
        })

    def total_runs(self) -> int:
        return len(self._run_log)

    # ── summary ────────────────────────────────────────────────────────────────

    def summary(self) -> Dict[str, Any]:
        lang_counts: Dict[str, int] = {}
        for f in self._function_index:
            lang_counts[f["language"]] = lang_counts.get(f["language"], 0) + 1
        return {
            "total_functions": self.total_functions(),
            "total_skills":    self.total_skills(),
            "total_patterns":  self.total_patterns(),
            "total_runs":      self.total_runs(),
            "languages":       lang_counts,
        }

    # ── persistence ────────────────────────────────────────────────────────────

    def save(self) -> None:
        if not self._path:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self._path)), exist_ok=True)
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump({
                "function_index": self._function_index,
                "skill_store":    self._skill_store,
                "pattern_index":  self._pattern_index,
                "run_log":        self._run_log,
            }, f, indent=2)

    def _load(self) -> None:
        with open(self._path, encoding="utf-8") as f:
            data = json.load(f)
        self._function_index = data.get("function_index", [])
        self._skill_store    = data.get("skill_store",    [])
        self._pattern_index  = data.get("pattern_index",  [])
        self._run_log        = data.get("run_log",        [])
