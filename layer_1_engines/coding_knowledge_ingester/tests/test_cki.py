"""
Full test suite for Coding Knowledge Ingester (CKI v1.0).
88 tests across 10 test classes.
"""
from __future__ import annotations

import os
import tempfile
import textwrap
from typing import List

import pytest

from layer_1_engines.coding_knowledge_ingester import CodingKnowledgeIngester, CKIResult
from layer_1_engines.coding_knowledge_ingester.models import (
    CodeLanguage, PatternCategory,
)
from layer_1_engines.coding_knowledge_ingester.core import (
    CKIMemory, CodeChunker, CodeScanner, DependencyMapper,
    GenericParser, PatternSynthesizer, PDFCodeExtractor, PythonParser,
)
from layer_1_engines.coding_knowledge_ingester.core.pdf_code_extractor import (
    _extract_fenced_blocks, _extract_heuristic_blocks, _detect_language,
)


# ══════════════════════════════════════════════════════════════════════════════
# 1. TestCodeScanner
# ══════════════════════════════════════════════════════════════════════════════

class TestCodeScanner:
    def setup_method(self):
        self.scanner = CodeScanner()

    def test_scan_single_py_file(self, tmp_path, simple_py):
        f = tmp_path / "test_module.py"
        f.write_text(simple_py)
        records = self.scanner.scan(str(f))
        assert len(records) == 1
        assert records[0].language == CodeLanguage.PYTHON

    def test_scan_directory(self, tmp_path, simple_py, js_source):
        (tmp_path / "mod.py").write_text(simple_py)
        (tmp_path / "app.js").write_text(js_source)
        records = self.scanner.scan(str(tmp_path))
        langs = {r.language for r in records}
        assert CodeLanguage.PYTHON     in langs
        assert CodeLanguage.JAVASCRIPT in langs

    def test_language_filter(self, tmp_path, simple_py, js_source):
        (tmp_path / "mod.py").write_text(simple_py)
        (tmp_path / "app.js").write_text(js_source)
        records = self.scanner.scan(str(tmp_path), languages=["python"])
        assert all(r.language == CodeLanguage.PYTHON for r in records)

    def test_pdf_detected(self, tmp_path):
        (tmp_path / "guide.pdf").write_bytes(b"%PDF-1.4")
        records = self.scanner.scan(str(tmp_path), include_pdfs=True)
        pdfs = [r for r in records if r.is_pdf]
        assert len(pdfs) == 1

    def test_pdf_excluded_when_disabled(self, tmp_path):
        (tmp_path / "guide.pdf").write_bytes(b"%PDF-1.4")
        records = self.scanner.scan(str(tmp_path), include_pdfs=False)
        pdfs = [r for r in records if r.is_pdf]
        assert len(pdfs) == 0

    def test_excluded_dirs_skipped(self, tmp_path, simple_py):
        (tmp_path / "__pycache__").mkdir()
        (tmp_path / "__pycache__" / "cached.py").write_text(simple_py)
        records = self.scanner.scan(str(tmp_path))
        assert all("__pycache__" not in r.path for r in records)

    def test_file_size_recorded(self, tmp_path, simple_py):
        f = tmp_path / "mod.py"
        f.write_text(simple_py)
        records = self.scanner.scan(str(f))
        assert records[0].size_bytes > 0


# ══════════════════════════════════════════════════════════════════════════════
# 2. TestPDFCodeExtractor
# ══════════════════════════════════════════════════════════════════════════════

class TestPDFCodeExtractor:
    def test_detect_python_from_code(self):
        lang = _detect_language("def hello():\n    return 'world'")
        assert lang == CodeLanguage.PYTHON

    def test_detect_javascript(self):
        lang = _detect_language("function greet(name) { return 'Hello ' + name; }")
        assert lang == CodeLanguage.JAVASCRIPT

    def test_detect_java(self):
        lang = _detect_language("public class Foo { private int x; }")
        assert lang == CodeLanguage.JAVA

    def test_detect_sql(self):
        lang = _detect_language("SELECT * FROM users WHERE id = 1;")
        assert lang == CodeLanguage.SQL

    def test_fenced_blocks_extracted(self, pdf_with_fences):
        blocks = _extract_fenced_blocks(pdf_with_fences, "test.pdf")
        assert len(blocks) >= 2

    def test_fenced_block_language(self, pdf_with_fences):
        blocks = _extract_fenced_blocks(pdf_with_fences, "test.pdf")
        assert all(b.language == CodeLanguage.PYTHON for b in blocks)

    def test_heuristic_blocks_detected(self, pdf_heuristic):
        blocks = _extract_heuristic_blocks(pdf_heuristic, "test.pdf")
        assert len(blocks) >= 1

    def test_block_has_source(self, pdf_with_fences):
        blocks = _extract_fenced_blocks(pdf_with_fences, "my_book.pdf")
        for b in blocks:
            assert b.source == "my_book.pdf"

    def test_confidence_fenced_higher(self, pdf_with_fences, pdf_heuristic):
        fenced    = _extract_fenced_blocks(pdf_with_fences, "f.pdf")
        heuristic = _extract_heuristic_blocks(pdf_heuristic, "h.pdf")
        if fenced and heuristic:
            assert fenced[0].confidence > heuristic[0].confidence


# ══════════════════════════════════════════════════════════════════════════════
# 3. TestPythonParser
# ══════════════════════════════════════════════════════════════════════════════

class TestPythonParser:
    def setup_method(self):
        self.parser = PythonParser()

    def test_parse_returns_module(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        assert mod.language == CodeLanguage.PYTHON

    def test_functions_extracted(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        names = [f.name for f in mod.functions]
        assert "load_config" in names
        assert "fetch_data"  in names
        assert "_private_helper" in names

    def test_class_extracted(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        assert any(c.name == "Config" for c in mod.classes)

    def test_class_docstring(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        config_cls = next(c for c in mod.classes if c.name == "Config")
        assert "configuration" in config_cls.docstring.lower()

    def test_async_function_detected(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        async_fns = [f for f in mod.functions if f.is_async]
        assert any(f.name == "fetch_data" for f in async_fns)

    def test_imports_extracted(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        modules = [i.module for i in mod.imports]
        assert "os" in modules
        assert "json" in modules

    def test_stdlib_import_classified(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        stdlib = [i for i in mod.imports if i.is_stdlib]
        assert len(stdlib) >= 2

    def test_type_hints_captured(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        load_fn = next(f for f in mod.functions if f.name == "load_config")
        assert load_fn.return_type == "Config"

    def test_params_with_defaults(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        fetch = next(f for f in mod.functions if f.name == "fetch_data")
        param_names = [p.name for p in fetch.params]
        assert "url" in param_names
        assert "timeout" in param_names

    def test_complexity_computed(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        helper = next(f for f in mod.functions if f.name == "_private_helper")
        assert helper.complexity >= 2   # has an if branch

    def test_api_pattern_detected(self, fastapi_py):
        mod = self.parser.parse(fastapi_py, "routes.py")
        assert any(p.category == PatternCategory.API_PATTERN for p in mod.patterns)

    def test_test_pattern_detected(self, test_py):
        mod = self.parser.parse(test_py, "test_mod.py")
        assert any(p.category == PatternCategory.TEST_PATTERN for p in mod.patterns)

    def test_syntax_error_returns_empty_module(self):
        mod = self.parser.parse("def broken(:\n    pass", "broken.py")
        assert mod.language == CodeLanguage.PYTHON
        assert mod.functions == []

    def test_line_numbers_accurate(self, simple_py):
        mod = self.parser.parse(simple_py, "test.py")
        for fn in mod.functions:
            assert fn.line_start >= 1
            assert fn.line_end >= fn.line_start


# ══════════════════════════════════════════════════════════════════════════════
# 4. TestGenericParser
# ══════════════════════════════════════════════════════════════════════════════

class TestGenericParser:
    def setup_method(self):
        self.parser = GenericParser()

    def test_js_functions_extracted(self, js_source):
        mod = self.parser.parse(js_source, "app.js", CodeLanguage.JAVASCRIPT)
        assert len(mod.functions) >= 1

    def test_js_class_extracted(self, js_source):
        mod = self.parser.parse(js_source, "app.js", CodeLanguage.JAVASCRIPT)
        assert any(c.name == "UserService" for c in mod.classes)

    def test_js_require_as_import(self, js_source):
        mod = self.parser.parse(js_source, "app.js", CodeLanguage.JAVASCRIPT)
        modules = [i.module for i in mod.imports]
        assert "express" in modules

    def test_js_endpoint_pattern_detected(self, js_source):
        mod = self.parser.parse(js_source, "app.js", CodeLanguage.JAVASCRIPT)
        assert any(p.category == PatternCategory.API_PATTERN for p in mod.patterns)

    def test_sql_table_extracted(self, sql_source):
        mod = self.parser.parse(sql_source, "schema.sql", CodeLanguage.SQL)
        assert any(c.name in ("users", "orders") for c in mod.classes)

    def test_sql_function_extracted(self, sql_source):
        mod = self.parser.parse(sql_source, "schema.sql", CodeLanguage.SQL)
        assert any(f.name == "get_user_orders" for f in mod.functions)

    def test_language_preserved(self, js_source):
        mod = self.parser.parse(js_source, "app.js", CodeLanguage.JAVASCRIPT)
        assert mod.language == CodeLanguage.JAVASCRIPT

    def test_line_count_accurate(self, js_source):
        mod = self.parser.parse(js_source, "app.js", CodeLanguage.JAVASCRIPT)
        assert mod.line_count == js_source.count("\n") + 1


# ══════════════════════════════════════════════════════════════════════════════
# 5. TestDependencyMapper
# ══════════════════════════════════════════════════════════════════════════════

class TestDependencyMapper:
    def setup_method(self):
        self.mapper = DependencyMapper()
        self.parser = PythonParser()

    def _two_modules(self, simple_py, fastapi_py):
        m1 = self.parser.parse(simple_py,   "mod_a.py")
        m2 = self.parser.parse(fastapi_py,  "mod_b.py")
        return [m1, m2]

    def test_returns_edges(self, simple_py, fastapi_py):
        modules = self._two_modules(simple_py, fastapi_py)
        edges   = self.mapper.map(modules)
        assert len(edges) >= 1

    def test_edge_has_source_and_target(self, simple_py, fastapi_py):
        edges = self.mapper.map(self._two_modules(simple_py, fastapi_py))
        for e in edges:
            assert e.source_module
            assert e.target_module

    def test_no_duplicate_edges(self, simple_py, fastapi_py):
        edges = self.mapper.map(self._two_modules(simple_py, fastapi_py))
        pairs = [(e.source_module, e.target_module) for e in edges]
        assert len(pairs) == len(set(pairs))

    def test_summary_has_third_party(self, simple_py, fastapi_py):
        modules = self._two_modules(simple_py, fastapi_py)
        edges   = self.mapper.map(modules)
        summary = self.mapper.summary(edges, modules)
        assert "third_party_deps" in summary

    def test_summary_has_stdlib(self, simple_py, fastapi_py):
        modules = self._two_modules(simple_py, fastapi_py)
        edges   = self.mapper.map(modules)
        summary = self.mapper.summary(edges, modules)
        assert "stdlib_deps" in summary
        assert "os" in summary["stdlib_deps"] or "json" in summary["stdlib_deps"]

    def test_most_imported_list(self, simple_py, fastapi_py):
        modules = self._two_modules(simple_py, fastapi_py)
        edges   = self.mapper.map(modules)
        summary = self.mapper.summary(edges, modules)
        assert isinstance(summary["most_imported"], list)

    def test_empty_modules(self):
        edges = self.mapper.map([])
        assert edges == []


# ══════════════════════════════════════════════════════════════════════════════
# 6. TestPatternSynthesizer
# ══════════════════════════════════════════════════════════════════════════════

class TestPatternSynthesizer:
    def setup_method(self):
        self.synth  = PatternSynthesizer()
        self.parser = PythonParser()

    def test_returns_skills(self, simple_py):
        mod = self.parser.parse(simple_py, "mod.py")
        _, skills = self.synth.synthesize([mod], [])
        assert len(skills) >= 1

    def test_builtin_skills_always_present(self, simple_py):
        mod = self.parser.parse(simple_py, "mod.py")
        _, skills = self.synth.synthesize([mod], [])
        names = [s.name for s in skills]
        assert any("FastAPI" in n for n in names)
        assert any("Async" in n for n in names)

    def test_skill_has_template(self, simple_py):
        mod = self.parser.parse(simple_py, "mod.py")
        _, skills = self.synth.synthesize([mod], [])
        for skill in skills:
            assert len(skill.template) > 10

    def test_skill_has_tags(self, simple_py):
        mod = self.parser.parse(simple_py, "mod.py")
        _, skills = self.synth.synthesize([mod], [])
        for skill in skills:
            assert isinstance(skill.tags, list)

    def test_patterns_deduplicated(self, fastapi_py):
        mod = self.parser.parse(fastapi_py, "routes.py")
        patterns, _ = self.synth.synthesize([mod, mod], [])
        names = [p.name for p in patterns]
        assert len(names) == len(set(names))

    def test_pdf_blocks_become_skills(self, pdf_with_fences):
        from layer_1_engines.coding_knowledge_ingester.core.pdf_code_extractor import _extract_fenced_blocks
        blocks = _extract_fenced_blocks(pdf_with_fences, "guide.pdf")
        _, skills = self.synth.synthesize([], blocks)
        pdf_skills = [s for s in skills if "pdf-extract" in s.tags]
        assert len(pdf_skills) >= 1

    def test_repository_pattern_in_builtins(self, simple_py):
        mod = self.parser.parse(simple_py, "mod.py")
        _, skills = self.synth.synthesize([mod], [])
        names = [s.name for s in skills]
        assert any("Repository" in n for n in names)

    def test_test_skill_in_builtins(self, simple_py):
        mod = self.parser.parse(simple_py, "mod.py")
        _, skills = self.synth.synthesize([mod], [])
        names = [s.name for s in skills]
        assert any("Pytest" in n for n in names)


# ══════════════════════════════════════════════════════════════════════════════
# 7. TestCodeChunker
# ══════════════════════════════════════════════════════════════════════════════

class TestCodeChunker:
    def setup_method(self):
        self.chunker = CodeChunker()
        self.parser  = PythonParser()

    def test_returns_chunks(self, simple_py):
        mod    = self.parser.parse(simple_py, "test.py")
        chunks = self.chunker.chunk([mod])
        assert len(chunks) >= 1

    def test_function_chunks_present(self, simple_py):
        mod    = self.parser.parse(simple_py, "test.py")
        chunks = self.chunker.chunk([mod])
        types  = {c["chunk_type"] for c in chunks}
        assert "function" in types

    def test_class_chunk_present(self, simple_py):
        mod    = self.parser.parse(simple_py, "test.py")
        chunks = self.chunker.chunk([mod])
        types  = {c["chunk_type"] for c in chunks}
        assert "class" in types

    def test_method_chunk_present(self, simple_py):
        mod    = self.parser.parse(simple_py, "test.py")
        chunks = self.chunker.chunk([mod])
        types  = {c["chunk_type"] for c in chunks}
        assert "method" in types

    def test_import_block_present(self, simple_py):
        mod    = self.parser.parse(simple_py, "test.py")
        chunks = self.chunker.chunk([mod])
        types  = {c["chunk_type"] for c in chunks}
        assert "import_block" in types

    def test_chunk_has_required_fields(self, simple_py):
        mod    = self.parser.parse(simple_py, "test.py")
        chunks = self.chunker.chunk([mod])
        for c in chunks:
            assert "chunk_id"   in c
            assert "content"    in c
            assert "chunk_type" in c
            assert "language"   in c
            assert "line_start" in c

    def test_chunk_content_not_empty(self, simple_py):
        mod    = self.parser.parse(simple_py, "test.py")
        chunks = self.chunker.chunk([mod])
        for c in chunks:
            assert len(c["content"]) > 0

    def test_max_chunk_chars_respected(self, simple_py):
        mod    = self.parser.parse(simple_py, "test.py")
        chunks = self.chunker.chunk([mod])
        for c in chunks:
            assert c["char_count"] <= 2_000


# ══════════════════════════════════════════════════════════════════════════════
# 8. TestCKIMemory
# ══════════════════════════════════════════════════════════════════════════════

class TestCKIMemory:
    def test_index_and_search_function(self):
        mem = CKIMemory()
        from layer_1_engines.coding_knowledge_ingester.models import FunctionEntity
        fn  = FunctionEntity(
            func_id="f1", name="load_config", params=[], return_type="Config",
            docstring="Load config from file", decorators=[], body="def load_config(): pass",
            line_start=1, line_end=3, source="mod.py",
        )
        mem.index_function(fn, "python")
        results = mem.search_functions("load_config")
        assert len(results) >= 1
        assert results[0]["name"] == "load_config"

    def test_search_by_docstring(self):
        mem = CKIMemory()
        from layer_1_engines.coding_knowledge_ingester.models import FunctionEntity
        fn  = FunctionEntity(
            func_id="f2", name="process_data", params=[], return_type="",
            docstring="This validates the payload schema", decorators=[],
            body="def process_data(): pass", line_start=1, line_end=2, source="mod.py",
        )
        mem.index_function(fn, "python")
        results = mem.search_functions("validates")
        assert any(r["name"] == "process_data" for r in results)

    def test_store_and_find_skill(self):
        from layer_1_engines.coding_knowledge_ingester.models import CodeSkill
        mem   = CKIMemory()
        skill = CodeSkill(
            skill_id="s1", name="FastAPI Endpoint", description="REST route handler",
            language=CodeLanguage.PYTHON, template="@router.get('/')\nasync def handler(): ...",
            parameters=[], dependencies=["fastapi"], tags=["fastapi", "rest"],
        )
        mem.store_skill(skill)
        results = mem.find_skills("fastapi")
        assert len(results) >= 1

    def test_find_skill_by_tag(self):
        from layer_1_engines.coding_knowledge_ingester.models import CodeSkill
        mem = CKIMemory()
        skill = CodeSkill(
            skill_id="s2", name="Async Worker", description="Retry worker",
            language=CodeLanguage.PYTHON, template="async def worker(): ...",
            parameters=[], dependencies=[], tags=["async", "retry"],
        )
        mem.store_skill(skill)
        results = mem.find_skills("anything", tag="async")
        assert any(r["skill_id"] == "s2" for r in results)

    def test_index_pattern(self):
        from layer_1_engines.coding_knowledge_ingester.models import PatternEntity, PatternCategory
        mem = CKIMemory()
        p   = PatternEntity(
            pattern_id="p1", name="Singleton", category=PatternCategory.DESIGN_PATTERN,
            description="Ensures single instance", language=CodeLanguage.PYTHON,
            code_example="", use_cases=["config"], tags=["singleton"],
        )
        mem.index_pattern(p)
        results = mem.find_patterns(category="design_pattern")
        assert any(r["name"] == "Singleton" for r in results)

    def test_summary_counts(self):
        mem = CKIMemory()
        mem.record_run("r1", ".", {"files_scanned": 10})
        assert mem.summary()["total_runs"] == 1

    def test_json_persistence(self, tmp_path):
        path = str(tmp_path / "cki_mem.json")
        mem  = CKIMemory(persist_path=path)
        mem.record_run("r1", "path/to/code", {"functions_extracted": 42})
        mem.save()
        mem2 = CKIMemory(persist_path=path)
        assert mem2.total_runs() == 1

    def test_language_breakdown_in_summary(self):
        from layer_1_engines.coding_knowledge_ingester.models import FunctionEntity
        mem = CKIMemory()
        for i in range(3):
            fn = FunctionEntity(
                func_id=f"f{i}", name=f"fn_{i}", params=[], return_type="",
                docstring="", decorators=[], body="pass", line_start=1, line_end=1,
            )
            mem.index_function(fn, "python")
        summary = mem.summary()
        assert summary["languages"].get("python", 0) == 3


# ══════════════════════════════════════════════════════════════════════════════
# 9. TestCodingKnowledgeIngester
# ══════════════════════════════════════════════════════════════════════════════

class TestCodingKnowledgeIngester:
    def test_ingest_single_py_file(self, tmp_path, simple_py, cki):
        f = tmp_path / "mod.py"
        f.write_text(simple_py, encoding="utf-8")
        result = cki.ingest(str(f), extract_from_pdfs=False)
        assert isinstance(result, CKIResult)

    def test_functions_in_result(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        assert result.stats.functions_extracted >= 3

    def test_classes_in_result(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        assert result.stats.classes_extracted >= 1

    def test_skills_always_present(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        assert len(result.skills) >= 8   # builtin skills always present

    def test_dependency_graph_built(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        assert isinstance(result.dependency_graph, list)

    def test_multi_language_directory(self, tmp_path, simple_py, js_source, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        (tmp_path / "app.js").write_text(js_source, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        langs = {m.language for m in result.modules}
        assert CodeLanguage.PYTHON     in langs
        assert CodeLanguage.JAVASCRIPT in langs

    def test_language_filter_in_ingest(self, tmp_path, simple_py, js_source, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        (tmp_path / "app.js").write_text(js_source, encoding="utf-8")
        result = cki.ingest(str(tmp_path), languages=["python"], extract_from_pdfs=False)
        assert all(m.language == CodeLanguage.PYTHON for m in result.modules)

    def test_stats_populated(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        assert result.stats.files_scanned >= 1
        assert result.stats.duration_ms   >= 0

    def test_memory_updated_after_ingest(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        cki.ingest(str(tmp_path), extract_from_pdfs=False)
        assert cki.memory.total_functions() >= 3
        assert cki.memory.total_skills()    >= 8

    def test_find_skills_query(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        cki.ingest(str(tmp_path), extract_from_pdfs=False)
        skills = cki.find_skills("fastapi")
        assert len(skills) >= 1

    def test_find_functions_query(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        cki.ingest(str(tmp_path), extract_from_pdfs=False)
        results = cki.find_functions("load_config")
        assert any(r["name"] == "load_config" for r in results)

    def test_find_patterns_query(self, tmp_path, fastapi_py, cki):
        (tmp_path / "routes.py").write_text(fastapi_py, encoding="utf-8")
        cki.ingest(str(tmp_path), extract_from_pdfs=False)
        results = cki.find_patterns(category="api_pattern")
        assert len(results) >= 1

    def test_report_is_string(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        rpt = cki.report(result)
        assert isinstance(rpt, str)

    def test_report_contains_key_sections(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        rpt = cki.report(result)
        assert "FILES"    in rpt
        assert "ENTITIES" in rpt
        assert "SKILLS"   in rpt

    def test_report_contains_run_id(self, tmp_path, simple_py, cki):
        (tmp_path / "mod.py").write_text(simple_py, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        rpt = cki.report(result)
        assert result.run_id in rpt

    def test_ingest_sql_file(self, tmp_path, sql_source, cki):
        (tmp_path / "schema.sql").write_text(sql_source, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        assert any(m.language == CodeLanguage.SQL for m in result.modules)

    def test_fastapi_pattern_found(self, tmp_path, fastapi_py, cki):
        (tmp_path / "routes.py").write_text(fastapi_py, encoding="utf-8")
        result = cki.ingest(str(tmp_path), extract_from_pdfs=False)
        all_patterns = result.patterns + [
            p for m in result.modules for p in m.patterns
        ]
        assert any(p.category == PatternCategory.API_PATTERN for p in all_patterns)

    def test_ingest_full_stack_module(self, cki):
        """Smoke test: ingest our own codebase."""
        stack_path = os.path.join(
            os.path.dirname(__file__), "..", "..", "agent_mining_engine"
        )
        if not os.path.isdir(stack_path):
            pytest.skip("agent_mining_engine not found")
        result = cki.ingest(
            os.path.normpath(stack_path),
            languages        = ["python"],
            extract_from_pdfs = False,
        )
        assert result.stats.functions_extracted >= 5
        assert len(result.skills) >= 8


# ══════════════════════════════════════════════════════════════════════════════
# 10. TestRegistryEntry
# ══════════════════════════════════════════════════════════════════════════════

class TestRegistryEntry:
    def test_get_cki_agent_structure(self):
        from layer_1_engines.coding_knowledge_ingester import get_cki_agent
        agent = get_cki_agent()
        assert agent["id"]    == "coding_knowledge_ingester"
        assert "capabilities" in agent
        assert "input_types"  in agent
        assert "engine"       in agent

    def test_capabilities_cover_all_stages(self):
        from layer_1_engines.coding_knowledge_ingester import get_cki_agent
        caps = get_cki_agent()["capabilities"]
        assert "python_ast_parsing"     in caps
        assert "pdf_code_extraction"    in caps
        assert "pattern_synthesis"      in caps
        assert "semantic_code_chunking" in caps
