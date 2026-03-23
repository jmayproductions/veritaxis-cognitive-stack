"""
CodingOS Symbol Indexer — go-to-definition and find-references.

Extracts functions, classes, imports from Python (AST) and
JS/TS/Java/C++ (regex). Adapted from CodeSkull/Parmenion.
"""
from __future__ import annotations

import ast
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from ..models import Symbol

logger = logging.getLogger(__name__)

_JS_FUNC_RE  = re.compile(r'(?:^|[\s;{])(?:async\s+)?function\s+(\w+)\s*\(', re.MULTILINE)
_JS_CLASS_RE = re.compile(r'\bclass\s+(\w+)(?:\s+extends\s+\w+)?\s*\{')
_ARROW_RE    = re.compile(r'(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s*)?\(')

_JAVA_METHOD_RE  = re.compile(r'(?:public|private|protected|static|\s)+[\w<>\[\]]+\s+(\w+)\s*\(')
_JAVA_CLASS_RE   = re.compile(r'\b(?:class|interface|enum)\s+(\w+)')

_CPP_FUNC_RE     = re.compile(r'[\w:*&]+\s+(\w+)\s*\([^;]*\)\s*(?:const)?\s*\{')
_CPP_CLASS_RE    = re.compile(r'\b(?:class|struct)\s+(\w+)')


class SymbolIndexer:
    """
    Indexes symbols from source files.

    Maintains:
      symbols   : file_path → [Symbol]
      symbol_map: name      → [Symbol]   (all occurrences)
    """

    def __init__(self) -> None:
        self.symbols:    Dict[str, List[Symbol]] = {}
        self.symbol_map: Dict[str, List[Symbol]] = {}

    # ── Python ────────────────────────────────────────────────────────────────

    def index_python_file(self, file_path: Path) -> List[Symbol]:
        try:
            source = file_path.read_text(encoding="utf-8", errors="ignore")
            tree   = ast.parse(source, filename=str(file_path))
        except SyntaxError as e:
            logger.warning("Syntax error in %s: %s", file_path.name, e)
            return []
        except Exception as e:
            logger.error("Failed to parse %s: %s", file_path.name, e)
            return []

        symbols: List[Symbol] = []
        # Pass 1: collect class names for method parent assignment
        class_ranges: Dict[str, tuple] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_ranges[node.name] = (node.lineno, getattr(node, "end_lineno", node.lineno))

        for node in ast.walk(tree):
            sym = self._py_symbol(node, file_path, class_ranges)
            if sym:
                symbols.append(sym)

        self._register(str(file_path), symbols)
        logger.debug("Indexed %d symbols from %s", len(symbols), file_path.name)
        return symbols

    def _py_symbol(
        self,
        node:         ast.AST,
        file_path:    Path,
        class_ranges: Dict[str, tuple],
    ) -> Optional[Symbol]:
        fp = str(file_path)

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            parent = self._find_class_parent(node.lineno, class_ranges)
            return Symbol(
                name      = node.name,
                type      = "method" if parent else "function",
                file_path = fp,
                line      = node.lineno,
                col       = node.col_offset,
                end_line  = getattr(node, "end_lineno", None),
                docstring = ast.get_docstring(node),
                parent    = parent,
                signature = self._py_sig(node),
            )

        if isinstance(node, ast.ClassDef):
            return Symbol(
                name      = node.name,
                type      = "class",
                file_path = fp,
                line      = node.lineno,
                col       = node.col_offset,
                end_line  = getattr(node, "end_lineno", None),
                docstring = ast.get_docstring(node),
            )

        if isinstance(node, ast.Import):
            if node.names:
                alias = node.names[0]
                return Symbol(
                    name      = alias.asname or alias.name,
                    type      = "import",
                    file_path = fp,
                    line      = node.lineno,
                )

        if isinstance(node, ast.ImportFrom):
            if node.module:
                return Symbol(
                    name      = node.module,
                    type      = "import",
                    file_path = fp,
                    line      = node.lineno,
                )

        return None

    def _py_sig(self, node) -> str:
        args = [a.arg for a in node.args.args]
        if node.args.vararg:
            args.append(f"*{node.args.vararg.arg}")
        if node.args.kwarg:
            args.append(f"**{node.args.kwarg.arg}")
        return f"{node.name}({', '.join(args)})"

    def _find_class_parent(self, lineno: int, class_ranges: Dict[str, tuple]) -> Optional[str]:
        for cls_name, (start, end) in class_ranges.items():
            if start < lineno <= end:
                return cls_name
        return None

    # ── JavaScript / TypeScript ───────────────────────────────────────────────

    def index_js_file(self, file_path: Path) -> List[Symbol]:
        try:
            source = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            logger.error("Failed to read %s: %s", file_path.name, e)
            return []

        symbols: List[Symbol] = []
        fp = str(file_path)

        for m in _JS_FUNC_RE.finditer(source):
            line = source[:m.start()].count("\n") + 1
            symbols.append(Symbol(name=m.group(1), type="function", file_path=fp, line=line))

        for m in _JS_CLASS_RE.finditer(source):
            line = source[:m.start()].count("\n") + 1
            symbols.append(Symbol(name=m.group(1), type="class", file_path=fp, line=line))

        for m in _ARROW_RE.finditer(source):
            name = m.group(1)
            if name not in {s.name for s in symbols}:
                line = source[:m.start()].count("\n") + 1
                symbols.append(Symbol(name=name, type="function", file_path=fp, line=line))

        self._register(fp, symbols)
        return symbols

    # ── Java ─────────────────────────────────────────────────────────────────

    def index_java_file(self, file_path: Path) -> List[Symbol]:
        try:
            source = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            logger.error("Failed to read %s: %s", file_path.name, e)
            return []

        symbols: List[Symbol] = []
        fp = str(file_path)

        for m in _JAVA_CLASS_RE.finditer(source):
            line = source[:m.start()].count("\n") + 1
            symbols.append(Symbol(name=m.group(1), type="class", file_path=fp, line=line))

        for m in _JAVA_METHOD_RE.finditer(source):
            name = m.group(1)
            if name not in {"if", "for", "while", "switch", "catch"}:
                line = source[:m.start()].count("\n") + 1
                symbols.append(Symbol(name=name, type="function", file_path=fp, line=line))

        self._register(fp, symbols)
        return symbols

    # ── C / C++ ───────────────────────────────────────────────────────────────

    def index_cpp_file(self, file_path: Path) -> List[Symbol]:
        try:
            source = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            logger.error("Failed to read %s: %s", file_path.name, e)
            return []

        symbols: List[Symbol] = []
        fp = str(file_path)

        for m in _CPP_CLASS_RE.finditer(source):
            line = source[:m.start()].count("\n") + 1
            symbols.append(Symbol(name=m.group(1), type="class", file_path=fp, line=line))

        for m in _CPP_FUNC_RE.finditer(source):
            name = m.group(1)
            if name not in {"if", "for", "while", "switch"}:
                line = source[:m.start()].count("\n") + 1
                symbols.append(Symbol(name=name, type="function", file_path=fp, line=line))

        self._register(fp, symbols)
        return symbols

    # ── Workspace ─────────────────────────────────────────────────────────────

    def index_workspace(
        self,
        workspace_root: Path,
        extensions:     Optional[Set[str]] = None,
    ) -> int:
        if extensions is None:
            extensions = {".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".cpp", ".c", ".h"}

        _SKIP = {"node_modules", ".next", "__pycache__", ".git", "dist", "build", ".venv"}

        total = 0
        for ext in extensions:
            for fp in workspace_root.rglob(f"*{ext}"):
                if any(p in fp.parts for p in _SKIP):
                    continue
                if ext == ".py":
                    syms = self.index_python_file(fp)
                elif ext in (".js", ".ts", ".tsx", ".jsx"):
                    syms = self.index_js_file(fp)
                elif ext == ".java":
                    syms = self.index_java_file(fp)
                elif ext in (".cpp", ".c", ".h"):
                    syms = self.index_cpp_file(fp)
                else:
                    syms = []
                total += len(syms)

        logger.info("Workspace indexed — %d symbols total", total)
        return total

    # ── Query API ─────────────────────────────────────────────────────────────

    def find_symbol(self, name: str) -> List[Symbol]:
        return self.symbol_map.get(name, [])

    def get_definition(self, name: str, file_path: Optional[str] = None) -> Optional[Symbol]:
        candidates = self.find_symbol(name)
        if not candidates:
            return None
        if file_path:
            for s in candidates:
                if s.file_path == file_path:
                    return s
        return candidates[0]

    def find_in_file(self, file_path: str) -> List[Symbol]:
        return self.symbols.get(file_path, [])

    def search(self, query: str, max_results: int = 20) -> List[Symbol]:
        q = query.lower()
        results: List[Symbol] = []
        for name, syms in self.symbol_map.items():
            if q in name.lower():
                results.extend(syms)
        return results[:max_results]

    def stats(self) -> Dict[str, Any]:
        total = sum(len(v) for v in self.symbols.values())
        by_type: Dict[str, int] = {}
        for syms in self.symbols.values():
            for s in syms:
                by_type[s.type] = by_type.get(s.type, 0) + 1
        return {
            "total_symbols":  total,
            "files_indexed":  len(self.symbols),
            "unique_names":   len(self.symbol_map),
            "by_type":        by_type,
        }

    def clear(self) -> None:
        self.symbols.clear()
        self.symbol_map.clear()

    # ── Internal ──────────────────────────────────────────────────────────────

    def _register(self, file_path: str, symbols: List[Symbol]) -> None:
        self.symbols[file_path] = symbols
        for s in symbols:
            self.symbol_map.setdefault(s.name, []).append(s)
