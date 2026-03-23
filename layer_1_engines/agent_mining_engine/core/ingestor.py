"""
Document Ingestor — loads and normalizes documents to plain text.

Supports: .md, .txt, .html, .pdf (via pdfplumber or pymupdf if installed)
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Optional


class Ingestor:
    """Load and normalize documents to clean text strings."""

    def load(self, path: str, doc_type: Optional[str] = None) -> str:
        """Load a document from disk and return normalized text."""
        p = Path(path)
        suffix = doc_type or p.suffix.lstrip(".").lower()

        if suffix == "pdf":
            return self._load_pdf(p)
        elif suffix == "html":
            return self._load_html(p)
        else:
            return self._load_text(p)

    def load_string(self, content: str) -> str:
        """Pass-through for in-memory content."""
        return content

    def _load_text(self, path: Path) -> str:
        return path.read_text(encoding="utf-8", errors="replace")

    def _load_html(self, path: Path) -> str:
        raw = path.read_text(encoding="utf-8", errors="replace")
        text = re.sub(r"<[^>]+>", " ", raw)
        text = re.sub(r"&nbsp;", " ", text)
        text = re.sub(r"&amp;", "&", text)
        text = re.sub(r"&lt;", "<", text)
        text = re.sub(r"&gt;", ">", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def _load_pdf(self, path: Path) -> str:
        try:
            import pdfplumber  # type: ignore
            with pdfplumber.open(path) as pdf:
                pages = [p.extract_text() or "" for p in pdf.pages]
            return "\n\n".join(pages)
        except ImportError:
            pass
        try:
            import fitz  # type: ignore  # pymupdf
            doc = fitz.open(str(path))
            pages = [page.get_text() for page in doc]
            return "\n\n".join(pages)
        except ImportError:
            raise RuntimeError(
                "PDF support requires pdfplumber or pymupdf. "
                "Install: pip install pdfplumber"
            )
