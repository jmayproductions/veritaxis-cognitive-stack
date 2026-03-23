"""
Generic Parser — Stage 3b.

Regex-based extraction for JavaScript, TypeScript, Java, C++, SQL, and others.
Less precise than AST but covers the broad language surface needed from
the Coding knowledge base.
"""
from __future__ import annotations

import re
import uuid
from typing import Dict, List, Optional

from ..models import (
    ClassEntity, CodeLanguage, CodeModule, FunctionEntity,
    ImportEntity, ParamInfo, PatternEntity, PatternCategory,
)


# ── per-language extraction patterns ──────────────────────────────────────────

_PATTERNS: Dict[CodeLanguage, Dict[str, re.Pattern]] = {
    CodeLanguage.JAVASCRIPT: {
        "function":  re.compile(
            r"(?:async\s+)?function\s+(\w+)\s*\(([^)]*)\)|"
            r"(?:const|let|var)\s+(\w+)\s*=\s*(?:async\s+)?\(([^)]*)\)\s*=>",
            re.MULTILINE,
        ),
        "class":     re.compile(r"class\s+(\w+)(?:\s+extends\s+(\w+))?\s*\{", re.MULTILINE),
        "import":    re.compile(r"import\s+(?:\{[^}]+\}|\w+|\*\s+as\s+\w+)\s+from\s+['\"]([^'\"]+)['\"]", re.MULTILINE),
        "require":   re.compile(r"(?:const|let|var)\s+(?:\{[^}]+\}|\w+)\s*=\s*require\(['\"]([^'\"]+)['\"]\)", re.MULTILINE),
        "endpoint":  re.compile(r"(?:app|router)\.(get|post|put|delete|patch)\s*\(\s*['\"]([^'\"]+)['\"]", re.MULTILINE),
    },
    CodeLanguage.TYPESCRIPT: {
        "function":  re.compile(
            r"(?:async\s+)?function\s+(\w+)\s*(?:<[^>]*>)?\s*\(([^)]*)\)(?:\s*:\s*\S+)?|"
            r"(?:const|let)\s+(\w+)\s*(?::\s*\S+)?\s*=\s*(?:async\s+)?\(([^)]*)\)\s*(?::\s*\S+)?\s*=>",
            re.MULTILINE,
        ),
        "class":     re.compile(r"(?:export\s+)?class\s+(\w+)(?:\s+extends\s+(\w+))?(?:\s+implements\s+[\w,\s]+)?\s*\{", re.MULTILINE),
        "interface": re.compile(r"(?:export\s+)?interface\s+(\w+)\s*(?:extends\s+[\w,\s]+)?\s*\{", re.MULTILINE),
        "import":    re.compile(r"import\s+(?:type\s+)?(?:\{[^}]+\}|\w+|\*\s+as\s+\w+)\s+from\s+['\"]([^'\"]+)['\"]", re.MULTILINE),
        "type_alias": re.compile(r"(?:export\s+)?type\s+(\w+)\s*=", re.MULTILINE),
    },
    CodeLanguage.JAVA: {
        "function":  re.compile(
            r"(?:public|private|protected|static|final|\s)+\s+(\w+(?:<[^>]+>)?)\s+(\w+)\s*\(([^)]*)\)\s*(?:throws\s+[\w,\s]+)?\s*\{",
            re.MULTILINE,
        ),
        "class":     re.compile(r"(?:public|abstract|final)?\s*class\s+(\w+)(?:\s+extends\s+(\w+))?(?:\s+implements\s+[\w,\s]+)?\s*\{", re.MULTILINE),
        "import":    re.compile(r"import\s+([\w.]+(?:\.\*)?);", re.MULTILINE),
        "annotation": re.compile(r"@(\w+)(?:\([^)]*\))?", re.MULTILINE),
    },
    CodeLanguage.CPP: {
        "function":  re.compile(
            r"(?:\w+(?:::\w+)?(?:<[^>]+>)?)\s+(\w+(?:::\w+)?)\s*\(([^)]*)\)\s*(?:const\s*)?(?:noexcept\s*)?\s*(?:override\s*)?\s*\{",
            re.MULTILINE,
        ),
        "class":     re.compile(r"(?:class|struct)\s+(\w+)(?:\s*:\s*(?:public|private|protected)?\s*(\w+))?\s*\{", re.MULTILINE),
        "include":   re.compile(r"#include\s+[<\"]([^>\"]+)[>\"]", re.MULTILINE),
        "namespace": re.compile(r"namespace\s+(\w+)\s*\{", re.MULTILINE),
    },
    CodeLanguage.SQL: {
        "table":     re.compile(r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(\w+)", re.IGNORECASE | re.MULTILINE),
        "procedure": re.compile(r"CREATE\s+(?:OR\s+REPLACE\s+)?(?:PROCEDURE|FUNCTION)\s+(\w+)", re.IGNORECASE | re.MULTILINE),
        "view":      re.compile(r"CREATE\s+(?:OR\s+REPLACE\s+)?VIEW\s+(\w+)", re.IGNORECASE | re.MULTILINE),
        "index":     re.compile(r"CREATE\s+(?:UNIQUE\s+)?INDEX\s+(\w+)", re.IGNORECASE | re.MULTILINE),
    },
}

_ENDPOINT_FRAMEWORKS = {
    CodeLanguage.JAVASCRIPT: re.compile(r"(?:app|router)\.(get|post|put|delete|patch)\s*\(\s*['\"]([^'\"]+)['\"]", re.MULTILINE),
    CodeLanguage.TYPESCRIPT: re.compile(r"@(?:Get|Post|Put|Delete|Patch)\(['\"]([^'\"]+)['\"]|(?:app|router)\.(get|post|put|delete|patch)\s*\(\s*['\"]([^'\"]+)['\"]", re.MULTILINE),
}


def _safe_search(pattern: re.Pattern, text: str) -> List:
    try:
        return list(pattern.finditer(text))
    except Exception:
        return []


class GenericParser:
    """Regex-based parser for non-Python source files."""

    def parse(self, source: str, path: str, language: CodeLanguage) -> CodeModule:
        patterns_map = _PATTERNS.get(language, {})
        functions:   List[FunctionEntity] = []
        classes:     List[ClassEntity]    = []
        imports:     List[ImportEntity]   = []
        patterns_found: List[PatternEntity] = []

        if language in (CodeLanguage.JAVASCRIPT, CodeLanguage.TYPESCRIPT):
            functions, classes, imports = self._parse_js_ts(source, path, language, patterns_map)
        elif language == CodeLanguage.JAVA:
            functions, classes, imports = self._parse_java(source, path, patterns_map)
        elif language in (CodeLanguage.CPP, CodeLanguage.C):
            functions, classes, imports = self._parse_cpp(source, path, patterns_map)
        elif language == CodeLanguage.SQL:
            functions, classes, imports = self._parse_sql(source, path, patterns_map)

        # Detect API endpoints
        ep_pattern = _ENDPOINT_FRAMEWORKS.get(language)
        if ep_pattern:
            endpoints = _safe_search(ep_pattern, source)
            if endpoints:
                patterns_found.append(PatternEntity(
                    pattern_id   = str(uuid.uuid4())[:8],
                    name         = "HTTP Route Handler",
                    category     = PatternCategory.API_PATTERN,
                    description  = f"{len(endpoints)} route(s) found",
                    language     = language,
                    code_example = source[endpoints[0].start(): endpoints[0].start() + 200],
                    use_cases    = ["REST API", "web server", "route handling"],
                    tags         = ["endpoint", "route", "HTTP"],
                    source       = path,
                ))

        return CodeModule(
            module_id   = str(uuid.uuid4())[:8],
            path        = path,
            language    = language,
            functions   = functions,
            classes     = classes,
            imports     = imports,
            patterns    = patterns_found,
            raw_text    = source,
            line_count  = source.count("\n") + 1,
            source_type = "file",
        )

    # ── language-specific parsers ──────────────────────────────────────────────

    def _parse_js_ts(self, source, path, language, patterns_map):
        functions: List[FunctionEntity] = []
        classes:   List[ClassEntity]    = []
        imports:   List[ImportEntity]   = []

        fn_pat = patterns_map.get("function")
        if fn_pat:
            for m in _safe_search(fn_pat, source):
                name = m.group(1) or m.group(3) or "anonymous"
                if name and name not in ("if", "for", "while", "return"):
                    line = source[:m.start()].count("\n") + 1
                    functions.append(FunctionEntity(
                        func_id    = str(uuid.uuid4())[:8],
                        name       = name,
                        params     = self._js_params(m.group(2) or m.group(4) or ""),
                        return_type = "",
                        docstring  = "",
                        decorators = [],
                        body       = source[m.start(): m.start() + 200],
                        line_start = line,
                        line_end   = line + 5,
                        source     = path,
                    ))

        cls_pat = patterns_map.get("class")
        if cls_pat:
            for m in _safe_search(cls_pat, source):
                line = source[:m.start()].count("\n") + 1
                classes.append(ClassEntity(
                    class_id   = str(uuid.uuid4())[:8],
                    name       = m.group(1),
                    bases      = [m.group(2)] if m.lastindex >= 2 and m.group(2) else [],
                    methods    = [],
                    properties = [],
                    class_vars = [],
                    docstring  = "",
                    decorators = [],
                    line_start = line,
                    line_end   = line + 10,
                    source     = path,
                ))

        for pat_key in ("import", "require"):
            imp_pat = patterns_map.get(pat_key)
            if imp_pat:
                for m in _safe_search(imp_pat, source):
                    mod = m.group(1)
                    line = source[:m.start()].count("\n") + 1
                    imports.append(ImportEntity(
                        module         = mod,
                        names          = [],
                        line_number    = line,
                        is_from_import = True,
                        is_stdlib      = mod.startswith("node:") or mod in ("fs", "path", "http", "https", "os"),
                        is_third_party = not mod.startswith("."),
                    ))

        return functions, classes, imports

    def _parse_java(self, source, path, patterns_map):
        functions: List[FunctionEntity] = []
        classes:   List[ClassEntity]    = []
        imports:   List[ImportEntity]   = []

        fn_pat = patterns_map.get("function")
        if fn_pat:
            for m in _safe_search(fn_pat, source):
                # group 2 = method name
                name = m.group(2)
                if name and name not in ("if", "for", "while", "switch"):
                    line = source[:m.start()].count("\n") + 1
                    functions.append(FunctionEntity(
                        func_id    = str(uuid.uuid4())[:8],
                        name       = name,
                        params     = [],
                        return_type = m.group(1),
                        docstring  = "",
                        decorators = [],
                        body       = source[m.start(): m.start() + 300],
                        line_start = line,
                        line_end   = line + 10,
                        source     = path,
                    ))

        cls_pat = patterns_map.get("class")
        if cls_pat:
            for m in _safe_search(cls_pat, source):
                line = source[:m.start()].count("\n") + 1
                classes.append(ClassEntity(
                    class_id   = str(uuid.uuid4())[:8],
                    name       = m.group(1),
                    bases      = [m.group(2)] if m.lastindex >= 2 and m.group(2) else [],
                    methods    = [], properties=[], class_vars=[], docstring="",
                    decorators = [],
                    line_start = line, line_end = line + 20, source = path,
                ))

        imp_pat = patterns_map.get("import")
        if imp_pat:
            for m in _safe_search(imp_pat, source):
                line = source[:m.start()].count("\n") + 1
                mod = m.group(1)
                imports.append(ImportEntity(
                    module=mod, names=[], line_number=line,
                    is_from_import=True, is_stdlib=mod.startswith("java."),
                    is_third_party=not mod.startswith("java."),
                ))

        return functions, classes, imports

    def _parse_cpp(self, source, path, patterns_map):
        functions: List[FunctionEntity] = []
        classes:   List[ClassEntity]    = []
        imports:   List[ImportEntity]   = []

        fn_pat = patterns_map.get("function")
        if fn_pat:
            for m in _safe_search(fn_pat, source):
                name = m.group(1)
                if name and name not in ("if", "for", "while", "switch", "return"):
                    line = source[:m.start()].count("\n") + 1
                    functions.append(FunctionEntity(
                        func_id=str(uuid.uuid4())[:8], name=name, params=[],
                        return_type="", docstring="", decorators=[],
                        body=source[m.start(): m.start() + 200],
                        line_start=line, line_end=line + 10, source=path,
                    ))

        cls_pat = patterns_map.get("class")
        if cls_pat:
            for m in _safe_search(cls_pat, source):
                line = source[:m.start()].count("\n") + 1
                classes.append(ClassEntity(
                    class_id=str(uuid.uuid4())[:8], name=m.group(1),
                    bases=[m.group(2)] if m.lastindex >= 2 and m.group(2) else [],
                    methods=[], properties=[], class_vars=[], docstring="",
                    decorators=[], line_start=line, line_end=line + 20, source=path,
                ))

        inc_pat = patterns_map.get("include")
        if inc_pat:
            for m in _safe_search(inc_pat, source):
                line = source[:m.start()].count("\n") + 1
                header = m.group(1)
                imports.append(ImportEntity(
                    module=header, names=[], line_number=line,
                    is_from_import=False,
                    is_stdlib=not ("/" in header or header.startswith(".")),
                ))

        return functions, classes, imports

    def _parse_sql(self, source, path, patterns_map):
        functions: List[FunctionEntity] = []
        classes:   List[ClassEntity]    = []
        imports:   List[ImportEntity]   = []

        table_pat = patterns_map.get("table")
        if table_pat:
            for m in _safe_search(table_pat, source):
                line = source[:m.start()].count("\n") + 1
                classes.append(ClassEntity(
                    class_id=str(uuid.uuid4())[:8], name=m.group(1),
                    bases=[], methods=[], properties=[], class_vars=[],
                    docstring="SQL table", decorators=[],
                    line_start=line, line_end=line + 5, source=path,
                ))

        for pat_key in ("procedure", "view"):
            pp = patterns_map.get(pat_key)
            if pp:
                for m in _safe_search(pp, source):
                    line = source[:m.start()].count("\n") + 1
                    functions.append(FunctionEntity(
                        func_id=str(uuid.uuid4())[:8], name=m.group(1), params=[],
                        return_type="", docstring=pat_key, decorators=[],
                        body=source[m.start(): m.start() + 200],
                        line_start=line, line_end=line + 10, source=path,
                    ))

        return functions, classes, imports

    def _js_params(self, raw: str) -> List[ParamInfo]:
        if not raw.strip():
            return []
        return [ParamInfo(name=p.strip().split(":")[0].strip())
                for p in raw.split(",") if p.strip()]
