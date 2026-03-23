"""
Code Scanner — Stage 1.

Discovers source code files and PDFs in a directory tree.
Maps file extensions to CodeLanguage, returns FileRecord list.
"""
from __future__ import annotations

import os
from typing import List, Optional, Set

from ..models import CodeLanguage, FileRecord


_EXT_LANGUAGE: dict = {
    ".py":   CodeLanguage.PYTHON,
    ".js":   CodeLanguage.JAVASCRIPT,
    ".mjs":  CodeLanguage.JAVASCRIPT,
    ".cjs":  CodeLanguage.JAVASCRIPT,
    ".ts":   CodeLanguage.TYPESCRIPT,
    ".tsx":  CodeLanguage.TYPESCRIPT,
    ".java": CodeLanguage.JAVA,
    ".cpp":  CodeLanguage.CPP,
    ".cxx":  CodeLanguage.CPP,
    ".cc":   CodeLanguage.CPP,
    ".c":    CodeLanguage.C,
    ".h":    CodeLanguage.C,
    ".hpp":  CodeLanguage.CPP,
    ".sql":  CodeLanguage.SQL,
    ".go":   CodeLanguage.GO,
    ".rs":   CodeLanguage.RUST,
    ".yaml": CodeLanguage.YAML,
    ".yml":  CodeLanguage.YAML,
    ".json": CodeLanguage.JSON,
}

_CODE_EXTENSIONS  = set(_EXT_LANGUAGE.keys())
_PDF_EXTENSION    = ".pdf"
_MAX_FILE_MB      = 20


class CodeScanner:
    """Scan a path for code files and PDFs."""

    def scan(
        self,
        source_path:        str,
        languages:          Optional[List[str]] = None,
        include_pdfs:       bool = True,
        max_size_mb:        float = _MAX_FILE_MB,
        exclude_dirs:       Optional[Set[str]] = None,
    ) -> List[FileRecord]:
        allowed_langs = (
            {CodeLanguage(l) for l in languages if l in [e.value for e in CodeLanguage]}
            if languages else set(CodeLanguage)
        )
        excluded = exclude_dirs or {
            "__pycache__", ".git", "node_modules", ".venv", "venv", ".tox",
            "dist", "build", ".mypy_cache", ".pytest_cache",
        }
        max_bytes = int(max_size_mb * 1_048_576)
        records:  List[FileRecord] = []

        if os.path.isfile(source_path):
            rec = self._classify(source_path, max_bytes, allowed_langs, include_pdfs)
            if rec:
                records.append(rec)
            return records

        for root, dirs, files in os.walk(source_path):
            dirs[:] = [d for d in dirs if d not in excluded]
            for fname in files:
                fpath = os.path.join(root, fname)
                rec   = self._classify(fpath, max_bytes, allowed_langs, include_pdfs)
                if rec:
                    records.append(rec)

        return records

    # ── private ────────────────────────────────────────────────────────────────

    def _classify(
        self,
        path:         str,
        max_bytes:    int,
        allowed_langs: Set[CodeLanguage],
        include_pdfs: bool,
    ) -> Optional[FileRecord]:
        try:
            size = os.path.getsize(path)
        except OSError:
            return None

        if size > max_bytes:
            return None

        ext = os.path.splitext(path)[1].lower()

        if ext == _PDF_EXTENSION and include_pdfs:
            return FileRecord(path=path, language=CodeLanguage.GENERIC, size_bytes=size, is_pdf=True)

        if ext in _CODE_EXTENSIONS:
            lang = _EXT_LANGUAGE[ext]
            if lang in allowed_langs:
                return FileRecord(path=path, language=lang, size_bytes=size, is_pdf=False)

        return None
