"""
Python Parser — Stage 3a.

Full AST-based analysis of Python source files.
Uses only stdlib `ast` — zero extra dependencies.

Extracts:
  - Functions with signatures, type hints, docstrings, decorators, call graph
  - Classes with bases, methods, properties, class vars
  - Imports with stdlib/third-party classification
  - Cyclomatic complexity proxy (branch count)
"""
from __future__ import annotations

import ast
import uuid
from typing import Any, List, Optional, Set

from ..models import (
    ClassEntity, CodeLanguage, CodeModule, FunctionEntity,
    ImportEntity, ParamInfo, PatternEntity, PatternCategory,
)


# ── stdlib module names (representative set, not exhaustive) ──────────────────
_STDLIB_MODULES: Set[str] = {
    "abc", "asyncio", "collections", "contextlib", "copy", "dataclasses",
    "datetime", "decimal", "enum", "functools", "hashlib", "importlib",
    "inspect", "io", "itertools", "json", "logging", "math", "os", "pathlib",
    "pickle", "platform", "queue", "random", "re", "shutil", "signal",
    "socket", "sqlite3", "string", "struct", "subprocess", "sys", "tempfile",
    "threading", "time", "traceback", "typing", "unittest", "uuid",
    "warnings", "weakref", "xml", "zipfile",
}

_KNOWN_THIRD_PARTY: Set[str] = {
    "fastapi", "flask", "django", "starlette", "pydantic", "sqlalchemy",
    "pandas", "numpy", "scipy", "sklearn", "torch", "tensorflow",
    "requests", "httpx", "aiohttp", "celery", "redis", "boto3",
    "pytest", "click", "typer", "rich", "loguru", "yaml", "toml",
    "anthropic", "openai", "langchain",
}

# ── decorators that signal patterns ───────────────────────────────────────────
_API_DECORATORS = {"app.get", "app.post", "app.put", "app.delete", "app.patch",
                   "router.get", "router.post", "router.put", "router.delete",
                   "route", "endpoint", "view"}
_TEST_DECORATORS = {"pytest.fixture", "pytest.mark", "pytest.mark.parametrize"}
_DATACLASS_DECORATORS = {"dataclass", "dataclasses.dataclass"}
_PROPERTY_DECORATORS  = {"property", "classmethod", "staticmethod"}


def _annotation_str(node: Optional[ast.expr]) -> str:
    if node is None:
        return ""
    if hasattr(ast, "unparse"):
        try:
            return ast.unparse(node)
        except Exception:
            pass
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{_annotation_str(node.value)}.{node.attr}"
    if isinstance(node, ast.Subscript):
        return f"{_annotation_str(node.value)}[{_annotation_str(node.slice)}]"
    if isinstance(node, ast.Constant):
        return repr(node.value)
    return ""


def _docstring(node: ast.AST) -> str:
    if (isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module))
            and node.body
            and isinstance(node.body[0], ast.Expr)
            and isinstance(node.body[0].value, ast.Constant)
            and isinstance(node.body[0].value.value, str)):
        return node.body[0].value.value.strip()
    return ""


def _decorator_names(decorators: List[ast.expr]) -> List[str]:
    names: List[str] = []
    for d in decorators:
        if isinstance(d, ast.Name):
            names.append(d.id)
        elif isinstance(d, ast.Attribute):
            names.append(f"{_annotation_str(d.value)}.{d.attr}")
        elif isinstance(d, ast.Call):
            if isinstance(d.func, ast.Name):
                names.append(d.func.id)
            elif isinstance(d.func, ast.Attribute):
                names.append(f"{_annotation_str(d.func.value)}.{d.func.attr}")
    return names


def _params(args: ast.arguments) -> List[ParamInfo]:
    params: List[ParamInfo] = []
    # positional args (no default)
    n_defaults = len(args.defaults)
    n_args     = len(args.args)
    for i, arg in enumerate(args.args):
        default_idx = i - (n_args - n_defaults)
        default_val = ""
        if default_idx >= 0 and default_idx < len(args.defaults):
            d = args.defaults[default_idx]
            default_val = ast.unparse(d) if hasattr(ast, "unparse") else ""
        params.append(ParamInfo(
            name      = arg.arg,
            type_hint = _annotation_str(arg.annotation),
            default   = default_val,
        ))
    if args.vararg:
        params.append(ParamInfo(name=args.vararg.arg, is_args=True,
                                type_hint=_annotation_str(args.vararg.annotation)))
    if args.kwarg:
        params.append(ParamInfo(name=args.kwarg.arg, is_kwargs=True,
                                type_hint=_annotation_str(args.kwarg.annotation)))
    return params


def _complexity(node: ast.AST) -> int:
    """Cyclomatic complexity proxy = 1 + branches."""
    branch_types = (ast.If, ast.For, ast.While, ast.ExceptHandler,
                    ast.With, ast.AsyncFor, ast.AsyncWith)
    return 1 + sum(1 for _ in ast.walk(node) if isinstance(_, branch_types))


def _calls(node: ast.AST) -> List[str]:
    seen: Set[str] = set()
    for n in ast.walk(node):
        if isinstance(n, ast.Call):
            if isinstance(n.func, ast.Name):
                seen.add(n.func.id)
            elif isinstance(n.func, ast.Attribute):
                seen.add(n.func.attr)
    return sorted(seen)[:20]


def _parse_function(
    node: ast.FunctionDef | ast.AsyncFunctionDef,
    source_lines: List[str],
    source: str,
    class_name: str = "",
) -> FunctionEntity:
    body_lines = source_lines[node.lineno - 1: node.end_lineno]
    return FunctionEntity(
        func_id    = str(uuid.uuid4())[:8],
        name       = node.name,
        params     = _params(node.args),
        return_type = _annotation_str(node.returns),
        docstring  = _docstring(node),
        decorators = _decorator_names(node.decorator_list),
        body       = "\n".join(body_lines),
        line_start = node.lineno,
        line_end   = node.end_lineno,
        is_async   = isinstance(node, ast.AsyncFunctionDef),
        is_method  = bool(class_name),
        class_name = class_name,
        complexity  = _complexity(node),
        source     = source,
        calls      = _calls(node),
    )


def _parse_class(
    node: ast.ClassDef,
    source_lines: List[str],
    source: str,
) -> ClassEntity:
    bases   = [_annotation_str(b) for b in node.bases]
    methods: List[FunctionEntity] = []
    props:   List[str] = []
    cvars:   List[str] = []

    for item in node.body:
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
            methods.append(_parse_function(item, source_lines, source, node.name))
            if "property" in _decorator_names(item.decorator_list):
                props.append(item.name)
        elif isinstance(item, ast.Assign):
            for t in item.targets:
                if isinstance(t, ast.Name):
                    cvars.append(t.id)
        elif isinstance(item, ast.AnnAssign) and isinstance(item.target, ast.Name):
            cvars.append(item.target.id)

    return ClassEntity(
        class_id   = str(uuid.uuid4())[:8],
        name       = node.name,
        bases      = bases,
        methods    = methods,
        properties = props,
        class_vars = cvars,
        docstring  = _docstring(node),
        decorators = _decorator_names(node.decorator_list),
        line_start = node.lineno,
        line_end   = node.end_lineno,
        source     = source,
    )


def _parse_imports(tree: ast.Module) -> List[ImportEntity]:
    imports: List[ImportEntity] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top_level = alias.name.split(".")[0]
                imports.append(ImportEntity(
                    module         = alias.name,
                    names          = [],
                    alias          = alias.asname or "",
                    line_number    = node.lineno,
                    is_from_import = False,
                    is_stdlib      = top_level in _STDLIB_MODULES,
                    is_third_party = top_level in _KNOWN_THIRD_PARTY,
                ))
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            top = mod.split(".")[0]
            names = [a.name for a in node.names]
            imports.append(ImportEntity(
                module         = mod,
                names          = names,
                alias          = node.names[0].asname or "" if len(node.names) == 1 else "",
                line_number    = node.lineno,
                is_from_import = True,
                is_stdlib      = top in _STDLIB_MODULES,
                is_third_party = top in _KNOWN_THIRD_PARTY,
            ))
    return imports


def _detect_patterns(
    functions: List[FunctionEntity],
    classes: List[ClassEntity],
    imports: List[ImportEntity],
    source: str,
) -> List[PatternEntity]:
    patterns: List[PatternEntity] = []

    # API endpoints
    api_fns = [f for f in functions if any(d in _API_DECORATORS for d in f.decorators)]
    if api_fns:
        patterns.append(PatternEntity(
            pattern_id   = str(uuid.uuid4())[:8],
            name         = "REST API Endpoint",
            category     = PatternCategory.API_PATTERN,
            description  = f"Defines {len(api_fns)} HTTP endpoint(s)",
            language     = CodeLanguage.PYTHON,
            code_example = api_fns[0].body[:300] if api_fns else "",
            use_cases    = ["web API", "microservice", "REST endpoint"],
            tags         = ["fastapi", "flask", "endpoint"],
            source       = source,
        ))

    # Test functions
    test_fns = [f for f in functions if f.name.startswith("test_")]
    if test_fns:
        patterns.append(PatternEntity(
            pattern_id   = str(uuid.uuid4())[:8],
            name         = "Pytest Test Suite",
            category     = PatternCategory.TEST_PATTERN,
            description  = f"Contains {len(test_fns)} test function(s)",
            language     = CodeLanguage.PYTHON,
            code_example = test_fns[0].body[:300] if test_fns else "",
            use_cases    = ["unit testing", "integration testing"],
            tags         = ["pytest", "testing", "tdd"],
            source       = source,
        ))

    # Dataclasses
    dc_classes = [c for c in classes if any(d in _DATACLASS_DECORATORS for d in c.decorators)]
    if dc_classes:
        patterns.append(PatternEntity(
            pattern_id   = str(uuid.uuid4())[:8],
            name         = "Python Dataclass",
            category     = PatternCategory.DATA_MODEL,
            description  = f"Defines {len(dc_classes)} dataclass(es)",
            language     = CodeLanguage.PYTHON,
            code_example = "",
            use_cases    = ["data modeling", "DTOs", "typed structures"],
            tags         = ["dataclass", "typing", "data model"],
            source       = source,
        ))

    # Async patterns
    async_fns = [f for f in functions if f.is_async]
    if async_fns:
        patterns.append(PatternEntity(
            pattern_id   = str(uuid.uuid4())[:8],
            name         = "Async/Await Pattern",
            category     = PatternCategory.ASYNC_PATTERN,
            description  = f"Uses async/await in {len(async_fns)} function(s)",
            language     = CodeLanguage.PYTHON,
            code_example = async_fns[0].body[:200] if async_fns else "",
            use_cases    = ["async I/O", "concurrency", "non-blocking operations"],
            tags         = ["async", "await", "asyncio"],
            source       = source,
        ))

    return patterns


class PythonParser:
    """Parse Python source files using stdlib ast."""

    def parse(self, source: str, path: str = "<string>") -> CodeModule:
        try:
            tree = ast.parse(source)
        except SyntaxError as e:
            return CodeModule(
                module_id   = str(uuid.uuid4())[:8],
                path        = path,
                language    = CodeLanguage.PYTHON,
                functions   = [],
                classes     = [],
                imports     = [],
                patterns    = [],
                raw_text    = source,
                line_count  = source.count("\n") + 1,
                source_type = "file",
            )

        source_lines = source.splitlines()
        functions:   List[FunctionEntity] = []
        classes:     List[ClassEntity]    = []

        for node in ast.iter_child_nodes(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                functions.append(_parse_function(node, source_lines, path))
            elif isinstance(node, ast.ClassDef):
                c = _parse_class(node, source_lines, path)
                classes.append(c)
                # Also expose class methods at module level for search
                functions.extend(c.methods)

        imports  = _parse_imports(tree)
        patterns = _detect_patterns(functions, classes, imports, path)

        return CodeModule(
            module_id   = str(uuid.uuid4())[:8],
            path        = path,
            language    = CodeLanguage.PYTHON,
            functions   = [f for f in functions if not f.is_method],
            classes     = classes,
            imports     = imports,
            patterns    = patterns,
            raw_text    = source,
            line_count  = len(source_lines),
            source_type = "file",
        )
