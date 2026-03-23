"""
Coding Knowledge Ingester (CKI v1.0)

Domain: Masterful ingestion of Python and multi-language source code

Provides full AST-level analysis for Python, regex-based parsing for
JavaScript/TypeScript/Java/C++/SQL, code block extraction from PDFs,
dependency graph construction, pattern synthesis, and agent-ready
CodeSkill templates.

Usage:
    from layer_1_engines.coding_knowledge_ingester import CodingKnowledgeIngester

    cki = CodingKnowledgeIngester()

    # Ingest an entire coding knowledge base (PDFs + source files)
    result = cki.ingest(
        source_path = "S:/Knowledge_base/Coding",
        extract_from_pdfs = True,
    )

    # Ingest live source code from the stack
    result = cki.ingest(
        source_path = "s:/Stack Template/module_bench/thinking_module/thinking_types",
        languages   = ["python"],
        extract_from_pdfs = False,
    )

    print(cki.report(result))

    # Query the knowledge store
    skills = cki.find_skills("fastapi")
    fns    = cki.find_functions("parser", language="python")
"""
from __future__ import annotations

import logging
import os
import time
import uuid
from typing import Any, Dict, List, Optional

from .models import (
    CKIResult, CKIStats, CodeBlock, CodeLanguage, CodeModule,
    CodeSkill, DependencyEdge, PatternEntity,
)
from .core import (
    CKIMemory, CodeChunker, CodeScanner, DependencyMapper,
    GenericParser, PatternSynthesizer, PDFCodeExtractor, PythonParser,
)

__version__ = "1.0.0"
logger = logging.getLogger(__name__)

_PYTHON_ONLY = {CodeLanguage.PYTHON}


class CodingKnowledgeIngester:
    """
    7-stage Coding Intelligence Pipeline.

    Stages:
        1. Code Scanner         — discover .py / .js / .ts / .java / .cpp / .sql + PDFs
        2. PDF Code Extractor   — extract code blocks from programming books
        3. Python Parser (AST)  — full AST analysis of .py files
        4. Generic Parser       — regex analysis of JS / TS / Java / C++ / SQL
        5. Dependency Mapper    — cross-module import graph
        6. Pattern Synthesizer  — design patterns + agent-ready CodeSkill templates
        7. Code Chunker         — semantic chunks at function/class boundaries
    """

    def __init__(self, memory_path: Optional[str] = None) -> None:
        self.scanner    = CodeScanner()
        self.pdf        = PDFCodeExtractor()
        self.py_parser  = PythonParser()
        self.gen_parser = GenericParser()
        self.dep_mapper = DependencyMapper()
        self.synthesizer = PatternSynthesizer()
        self.chunker    = CodeChunker()
        self.memory     = CKIMemory(persist_path=memory_path)

    # ── Main entry point ───────────────────────────────────────────────────────

    def ingest(
        self,
        source_path:       str,
        languages:         Optional[List[str]] = None,
        extract_from_pdfs: bool = True,
        max_size_mb:       float = 20.0,
        context:           Optional[Dict[str, Any]] = None,
    ) -> CKIResult:
        """
        Run the full 7-stage CKI pipeline on a directory or file.

        Args:
            source_path:       path to directory or single file
            languages:         list of language strings to include (None = all)
            extract_from_pdfs: whether to mine code blocks from PDF books
            max_size_mb:       skip files larger than this
            context:           extra metadata

        Returns:
            CKIResult with modules, skills, patterns, dependency_graph, chunks
        """
        t0     = time.perf_counter()
        run_id = str(uuid.uuid4())[:8]

        logger.info("CKI [%s]: ingesting %s", run_id, source_path)

        # ── Stage 1: Code Scanner ──────────────────────────────────────────────
        all_records = self.scanner.scan(
            source_path,
            languages    = languages,
            include_pdfs = extract_from_pdfs,
            max_size_mb  = max_size_mb,
        )
        pdf_records  = [r for r in all_records if r.is_pdf]
        code_records = [r for r in all_records if not r.is_pdf]

        # ── Stage 2: PDF Code Extraction ───────────────────────────────────────
        code_blocks: List[CodeBlock] = []
        if extract_from_pdfs and pdf_records:
            code_blocks = self.pdf.extract(pdf_records)
            logger.info("CKI [%s]: %d code blocks from %d PDFs",
                        run_id, len(code_blocks), len(pdf_records))

        # ── Stage 3 + 4: Parse all code files ─────────────────────────────────
        modules: List[CodeModule] = []

        for record in code_records:
            try:
                source = _read_file(record.path)
            except Exception:
                continue

            if record.language == CodeLanguage.PYTHON:
                mod = self.py_parser.parse(source, record.path)
            else:
                mod = self.gen_parser.parse(source, record.path, record.language)
            modules.append(mod)

        # Also parse Python blocks extracted from PDFs — only keep blocks that
        # yield at least one function or class (filters out malformed snippets)
        if extract_from_pdfs:
            for block in code_blocks:
                if block.language == CodeLanguage.PYTHON and len(block.code) >= 150:
                    mod = self.py_parser.parse(block.code, f"[PDF] {block.source}")
                    if mod.functions or mod.classes:
                        mod.source_type = "pdf_extract"
                        modules.append(mod)

        # ── Stage 5: Dependency Mapping ────────────────────────────────────────
        dependency_graph = self.dep_mapper.map(modules)

        # ── Stage 6: Pattern Synthesis ─────────────────────────────────────────
        patterns, skills = self.synthesizer.synthesize(modules, code_blocks)

        # ── Stage 7: Code Chunking ─────────────────────────────────────────────
        _chunks = self.chunker.chunk(modules)   # stored internally / for embeddings

        # ── Persist to memory ──────────────────────────────────────────────────
        for mod in modules:
            for fn in mod.functions:
                self.memory.index_function(fn, mod.language.value)
            for cls in mod.classes:
                for method in cls.methods:
                    self.memory.index_function(method, mod.language.value)
            for p in mod.patterns:
                self.memory.index_pattern(p)

        for skill in skills:
            self.memory.store_skill(skill)
        for pattern in patterns:
            self.memory.index_pattern(pattern)

        duration_ms = int((time.perf_counter() - t0) * 1_000)
        stats = CKIStats(
            files_scanned       = len(all_records),
            pdfs_processed      = len(pdf_records),
            code_blocks_found   = len(code_blocks),
            functions_extracted = sum(len(m.functions) for m in modules),
            classes_extracted   = sum(len(m.classes)   for m in modules),
            imports_mapped      = sum(len(m.imports)   for m in modules),
            patterns_found      = len(patterns),
            skills_synthesized  = len(skills),
            duration_ms         = duration_ms,
        )

        self.memory.record_run(run_id, source_path, {
            "files_scanned":       stats.files_scanned,
            "functions_extracted": stats.functions_extracted,
            "skills_synthesized":  stats.skills_synthesized,
        })
        self.memory.save()

        logger.info(
            "CKI [%s]: done in %dms — files=%d fns=%d classes=%d skills=%d",
            run_id, duration_ms,
            len(all_records),
            stats.functions_extracted,
            stats.classes_extracted,
            stats.skills_synthesized,
        )

        return CKIResult(
            run_id           = run_id,
            source_path      = source_path,
            modules          = modules,
            skills           = skills,
            patterns         = patterns,
            dependency_graph = dependency_graph,
            code_blocks      = code_blocks,
            stats            = stats,
        )

    # ── Knowledge query API ────────────────────────────────────────────────────

    def find_skills(
        self,
        query:    str,
        language: Optional[str] = None,
        tag:      Optional[str] = None,
    ) -> List[Dict]:
        """Query synthesised CodeSkills by keyword, language, or tag."""
        return self.memory.find_skills(query, language, tag)

    def find_functions(
        self,
        query:    str,
        language: Optional[str] = None,
    ) -> List[Dict]:
        """Search indexed functions by name or docstring."""
        return self.memory.search_functions(query, language)

    def find_patterns(
        self,
        category: Optional[str] = None,
        language: Optional[str] = None,
    ) -> List[Dict]:
        """List patterns by category and/or language."""
        return self.memory.find_patterns(category, language)

    # ── Reporting ──────────────────────────────────────────────────────────────

    def report(self, result: CKIResult) -> str:
        s = result.stats
        lines = [
            f"CKI INGESTION REPORT — run_id={result.run_id}",
            f"Source:  {result.source_path}",
            f"",
            f"FILES:     {s.files_scanned} scanned  |  "
            f"{s.pdfs_processed} PDFs  |  "
            f"{s.code_blocks_found} code blocks extracted",
            f"",
            f"ENTITIES EXTRACTED:",
            f"  Functions : {s.functions_extracted}",
            f"  Classes   : {s.classes_extracted}",
            f"  Imports   : {s.imports_mapped}",
            f"  Patterns  : {s.patterns_found}",
            f"  Skills    : {s.skills_synthesized}",
        ]

        # Language breakdown
        by_lang: Dict[str, int] = {}
        for m in result.modules:
            by_lang[m.language.value] = by_lang.get(m.language.value, 0) + 1
        if by_lang:
            lines += ["", "LANGUAGE BREAKDOWN:"]
            for lang, count in sorted(by_lang.items(), key=lambda x: x[1], reverse=True):
                lines.append(f"  {lang:12s}: {count} modules")

        # Top skills
        if result.skills:
            lines += ["", f"SKILLS ({len(result.skills)}):"]
            for skill in result.skills[:8]:
                lines.append(
                    f"  [{skill.language.value:12s}] {skill.name[:50]}"
                    f"  deps={skill.dependencies[:3]}"
                )

        # Dependency summary
        if result.dependency_graph:
            dep_sum = self.dep_mapper.summary(result.dependency_graph, result.modules)
            third_party = dep_sum.get("third_party_deps", [])[:8]
            if third_party:
                lines += ["", f"THIRD-PARTY DEPENDENCIES: {', '.join(third_party)}"]

        lines += ["", f"Duration: {s.duration_ms}ms"]
        return "\n".join(lines)


# ── private helpers ────────────────────────────────────────────────────────────

def _read_file(path: str) -> str:
    for enc in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
        try:
            with open(path, encoding=enc) as f:
                return f.read()
        except (UnicodeDecodeError, OSError):
            continue
    return ""


__all__ = ["CodingKnowledgeIngester", "CKIResult"]


def get_cki_agent() -> Dict[str, Any]:
    return {
        "id":      "coding_knowledge_ingester",
        "name":    "Coding Knowledge Ingester",
        "version": __version__,
        "capabilities": [
            "python_ast_parsing", "multi_language_parsing", "pdf_code_extraction",
            "dependency_mapping", "pattern_synthesis", "skill_templating",
            "semantic_code_chunking", "function_search", "knowledge_persistence",
        ],
        "input_types":  [".py", ".js", ".ts", ".java", ".cpp", ".c", ".sql", ".go", ".rs", ".pdf"],
        "engine":       CodingKnowledgeIngester,
    }
