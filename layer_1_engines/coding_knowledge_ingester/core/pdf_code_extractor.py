"""
PDF Code Extractor — Stage 2.

Extracts code blocks from PDFs (programming books, tutorials, docs).
Uses heuristic detection on raw text: markdown fences, indented blocks,
Python/JS/Java syntax signatures.

Strategy:
  1. Try pdfplumber (best quality)
  2. Fall back to pypdf
  3. Fall back to raw binary decode
  4. Apply code-region heuristics to extracted text
"""
from __future__ import annotations

import re
import uuid
from typing import List, Optional, Tuple

from ..models import CodeBlock, CodeLanguage, FileRecord


# ── regex patterns ─────────────────────────────────────────────────────────────

_FENCE_RE = re.compile(
    r"```(?P<lang>[a-zA-Z]*)\n(?P<code>.*?)```",
    re.DOTALL,
)

_PYTHON_SIGNALS = re.compile(
    r"^\s*(def |class |import |from |@|if __name__|async def|"
    r"with |try:|except |finally:|raise |yield |return |lambda |"
    r"#.*$)",
    re.MULTILINE,
)

_JS_SIGNALS = re.compile(
    r"^\s*(function |const |let |var |class |import |export |"
    r"async function|=>|require\()",
    re.MULTILINE,
)

_JAVA_SIGNALS = re.compile(
    r"^\s*(public |private |protected |class |interface |"
    r"@Override|import java|package )",
    re.MULTILINE,
)

_SQL_SIGNALS = re.compile(
    r"^\s*(SELECT |INSERT |UPDATE |DELETE |CREATE TABLE|DROP |ALTER |WITH )",
    re.MULTILINE | re.IGNORECASE,
)

_LANG_DETECTORS = [
    (CodeLanguage.PYTHON,     _PYTHON_SIGNALS),
    (CodeLanguage.JAVASCRIPT, _JS_SIGNALS),
    (CodeLanguage.JAVA,       _JAVA_SIGNALS),
    (CodeLanguage.SQL,        _SQL_SIGNALS),
]

_MIN_CODE_LINES   = 5
_MIN_CODE_SIGNALS = 2
_MIN_CODE_CHARS   = 150

# Natural-language prose indicators (lines starting with these are NOT code)
_PROSE_RE = re.compile(
    r"^[A-Z][a-z].{10,}[.!?]$|^\s*\w+\s+\w+\s+\w+\s+\w+\s+\w+.*[.!?]\s*$",
    re.MULTILINE,
)

def _is_mostly_prose(code: str) -> bool:
    """Return True if more than 60% of lines look like natural language prose."""
    lines = [ln for ln in code.splitlines() if ln.strip()]
    if not lines:
        return True
    prose_hits = len(_PROSE_RE.findall(code))
    return prose_hits / len(lines) > 0.6


def _extract_pdf_text(path: str) -> Optional[str]:
    """Try multiple PDF extraction backends."""
    # pdfplumber (best)
    try:
        import pdfplumber
        with pdfplumber.open(path) as pdf:
            pages = [p.extract_text() or "" for p in pdf.pages]
        return "\n\n".join(pages)
    except Exception:
        pass

    # pypdf
    try:
        from pypdf import PdfReader
        reader = PdfReader(path)
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        pass

    # PyPDF2 (legacy)
    try:
        import PyPDF2
        with open(path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            return "\n\n".join(
                page.extract_text() or "" for page in reader.pages
            )
    except Exception:
        pass

    # Raw fallback (strip binary, keep printable ASCII)
    try:
        with open(path, "rb") as f:
            raw = f.read()
        text = raw.decode("latin-1", errors="replace")
        return "".join(ch for ch in text if ch.isprintable() or ch in "\n\t ")
    except Exception:
        return None


def _detect_language(code: str) -> CodeLanguage:
    """Detect programming language from code text."""
    scores: dict = {}
    for lang, pattern in _LANG_DETECTORS:
        matches = len(pattern.findall(code))
        if matches >= 1:
            scores[lang] = matches
    if not scores:
        return CodeLanguage.GENERIC
    return max(scores, key=lambda l: scores[l])


def _extract_fenced_blocks(text: str, source: str) -> List[CodeBlock]:
    """Extract markdown-fenced code blocks (``` ... ```)."""
    blocks: List[CodeBlock] = []
    for m in _FENCE_RE.finditer(text):
        lang_str = m.group("lang").lower().strip()
        code     = m.group("code").strip()
        if len(code.splitlines()) < _MIN_CODE_LINES:
            continue
        lang = CodeLanguage.PYTHON if lang_str in ("python", "py") else (
               CodeLanguage.JAVASCRIPT if lang_str in ("javascript", "js") else (
               CodeLanguage.JAVA if lang_str == "java" else (
               CodeLanguage.SQL if lang_str == "sql" else (
               _detect_language(code)))))
        # grab up-to-100 chars of context before the fence
        start   = max(0, m.start() - 100)
        context = text[start:m.start()].strip()[-100:]
        blocks.append(CodeBlock(
            block_id   = str(uuid.uuid4())[:8],
            language   = lang,
            code       = code,
            context    = context,
            source     = source,
            confidence = 0.95,
        ))
    return blocks


def _extract_heuristic_blocks(text: str, source: str) -> List[CodeBlock]:
    """
    Detect code regions by consecutive lines matching language signals.
    Works on PDF text where markdown fences are lost.
    """
    lines  = text.splitlines()
    blocks: List[CodeBlock] = []
    i = 0
    while i < len(lines):
        # Count how many of the next N lines look like code
        chunk = "\n".join(lines[i: i + 15])
        signals = sum(len(p.findall(chunk)) for _, p in _LANG_DETECTORS)
        if signals >= _MIN_CODE_SIGNALS:
            # Extend block until we stop finding signals
            j = i + 1
            while j < len(lines) and j < i + 60:
                ext_chunk = "\n".join(lines[i: j + 1])
                s = sum(len(p.findall(ext_chunk)) for _, p in _LANG_DETECTORS)
                if s >= _MIN_CODE_SIGNALS:
                    j += 1
                else:
                    break
            code = "\n".join(lines[i:j]).strip()
            if (len(code.splitlines()) >= _MIN_CODE_LINES
                    and len(code) >= _MIN_CODE_CHARS
                    and not _is_mostly_prose(code)):
                lang    = _detect_language(code)
                context = "\n".join(lines[max(0, i - 2): i]).strip()[-100:]
                blocks.append(CodeBlock(
                    block_id   = str(uuid.uuid4())[:8],
                    language   = lang,
                    code       = code,
                    context    = context,
                    source     = source,
                    confidence = 0.65,
                ))
            i = j
        else:
            i += 1
    return blocks


class PDFCodeExtractor:
    """Extract code examples from PDF programming books and tutorials."""

    def extract(self, pdf_records: List[FileRecord]) -> List[CodeBlock]:
        all_blocks: List[CodeBlock] = []
        for record in pdf_records:
            if not record.is_pdf:
                continue
            text = _extract_pdf_text(record.path)
            if not text:
                continue
            source = record.path.split("/")[-1].split("\\")[-1]
            # Prefer fenced blocks; supplement with heuristics
            fenced    = _extract_fenced_blocks(text, source)
            heuristic = _extract_heuristic_blocks(text, source) if not fenced else []
            all_blocks.extend(fenced)
            all_blocks.extend(heuristic)
        return all_blocks
