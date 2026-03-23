"""
Models for Coding Knowledge Ingester (CKI v1.0).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class CodeLanguage(str, Enum):
    PYTHON     = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA       = "java"
    CPP        = "cpp"
    C          = "c"
    SQL        = "sql"
    GO         = "go"
    RUST       = "rust"
    YAML       = "yaml"
    JSON       = "json"
    GENERIC    = "generic"


class PatternCategory(str, Enum):
    DESIGN_PATTERN  = "design_pattern"
    API_PATTERN     = "api_pattern"
    ERROR_HANDLING  = "error_handling"
    DATA_MODEL      = "data_model"
    TEST_PATTERN    = "test_pattern"
    ASYNC_PATTERN   = "async_pattern"
    ALGORITHM       = "algorithm"
    ARCHITECTURE    = "architecture"


@dataclass
class ParamInfo:
    name:         str
    type_hint:    str  = ""
    default:      str  = ""
    is_args:      bool = False
    is_kwargs:    bool = False


@dataclass
class FunctionEntity:
    func_id:       str
    name:          str
    params:        List[ParamInfo]
    return_type:   str
    docstring:     str
    decorators:    List[str]
    body:          str           # full source of the function
    line_start:    int
    line_end:      int
    is_async:      bool = False
    is_method:     bool = False
    class_name:    str  = ""
    complexity:    int  = 1      # cyclomatic complexity proxy
    source:        str  = ""     # file path or PDF title
    calls:         List[str] = field(default_factory=list)   # function names called


@dataclass
class ClassEntity:
    class_id:    str
    name:        str
    bases:       List[str]
    methods:     List[FunctionEntity]
    properties:  List[str]
    class_vars:  List[str]
    docstring:   str
    decorators:  List[str]
    line_start:  int
    line_end:    int
    source:      str = ""


@dataclass
class ImportEntity:
    module:         str
    names:          List[str]    # what is imported ([] = import whole module)
    alias:          str  = ""
    line_number:    int  = 0
    is_from_import: bool = False
    is_stdlib:      bool = False
    is_third_party: bool = False


@dataclass
class PatternEntity:
    pattern_id:   str
    name:         str
    category:     PatternCategory
    description:  str
    language:     CodeLanguage
    code_example: str
    use_cases:    List[str]
    tags:         List[str]
    source:       str = ""


@dataclass
class CodeSkill:
    skill_id:     str
    name:         str
    description:  str
    language:     CodeLanguage
    template:     str            # ready-to-use code template
    parameters:   List[str]     # template placeholders to fill
    dependencies: List[str]     # pip/npm packages required
    tags:         List[str]
    source:       str = ""
    confidence:   float = 1.0


@dataclass
class CodeBlock:
    """A code block extracted from a PDF or document."""
    block_id:   str
    language:   CodeLanguage
    code:       str
    context:    str              # surrounding text / heading
    source:     str             # PDF filename
    page:       int  = 0
    confidence: float = 0.8


@dataclass
class FileRecord:
    path:       str
    language:   CodeLanguage
    size_bytes: int
    is_pdf:     bool = False


@dataclass
class CodeModule:
    module_id:   str
    path:        str
    language:    CodeLanguage
    functions:   List[FunctionEntity]
    classes:     List[ClassEntity]
    imports:     List[ImportEntity]
    patterns:    List[PatternEntity]
    raw_text:    str
    line_count:  int
    source_type: str = "file"    # file | pdf_extract


@dataclass
class DependencyEdge:
    source_module: str
    target_module: str
    import_names:  List[str]


@dataclass
class CKIStats:
    files_scanned:      int
    pdfs_processed:     int
    code_blocks_found:  int
    functions_extracted: int
    classes_extracted:  int
    imports_mapped:     int
    patterns_found:     int
    skills_synthesized: int
    duration_ms:        int


@dataclass
class CKIResult:
    run_id:           str
    source_path:      str
    modules:          List[CodeModule]
    skills:           List[CodeSkill]
    patterns:         List[PatternEntity]
    dependency_graph: List[DependencyEdge]
    code_blocks:      List[CodeBlock]      # from PDFs
    stats:            CKIStats
