"""
Code Chunker — Stage 6.

Splits code into semantically meaningful chunks at function/class boundaries
(not arbitrary character counts). Each chunk is complete and independently
parseable, making it ideal for embedding and retrieval.
"""
from __future__ import annotations

import uuid
from typing import Any, Dict, List

from ..models import CodeModule, FunctionEntity, ClassEntity


_MAX_CHUNK_CHARS = 2_000
_OVERLAP_LINES   = 3


def _make_chunk(
    content:    str,
    chunk_type: str,
    name:       str,
    module_path: str,
    language:   str,
    line_start: int,
    line_end:   int,
    metadata:   Dict[str, Any] = None,
) -> Dict[str, Any]:
    return {
        "chunk_id":   str(uuid.uuid4())[:8],
        "content":    content,
        "chunk_type": chunk_type,      # function | class | method | import_block | raw
        "name":       name,
        "module":     module_path,
        "language":   language,
        "line_start": line_start,
        "line_end":   line_end,
        "char_count": len(content),
        "metadata":   metadata or {},
    }


class CodeChunker:
    """Produce semantically-bounded chunks from parsed code modules."""

    def chunk(self, modules: List[CodeModule]) -> List[Dict[str, Any]]:
        chunks: List[Dict[str, Any]] = []
        for module in modules:
            chunks.extend(self._chunk_module(module))
        return chunks

    # ── private ────────────────────────────────────────────────────────────────

    def _chunk_module(self, module: CodeModule) -> List[Dict[str, Any]]:
        chunks: List[Dict[str, Any]] = []

        # Chunk 1: Import block (everything before first function/class)
        if module.imports:
            import_lines = sorted({imp.line_number for imp in module.imports})
            if import_lines:
                raw_lines = module.raw_text.splitlines()
                last_import = max(import_lines)
                import_block = "\n".join(raw_lines[:last_import])
                if import_block.strip():
                    chunks.append(_make_chunk(
                        content     = import_block[:_MAX_CHUNK_CHARS],
                        chunk_type  = "import_block",
                        name        = "imports",
                        module_path = module.path,
                        language    = module.language.value,
                        line_start  = 1,
                        line_end    = last_import,
                        metadata    = {"import_count": len(module.imports)},
                    ))

        # Chunk: one per top-level function
        for fn in module.functions:
            chunks.append(self._chunk_function(fn, module))

        # Chunk: one per class (includes methods inline)
        for cls in module.classes:
            chunks.extend(self._chunk_class(cls, module))

        # Fallback: if no structured entities, chunk raw text
        if not module.functions and not module.classes:
            chunks.extend(self._chunk_raw(module))

        return chunks

    def _chunk_function(
        self, fn: FunctionEntity, module: CodeModule
    ) -> Dict[str, Any]:
        # Prepend relevant imports as context
        third_party_imports = [
            imp for imp in module.imports if imp.is_third_party
        ]
        ctx = "\n".join(
            f"from {imp.module} import {', '.join(imp.names)}"
            if imp.is_from_import and imp.names
            else f"import {imp.module}"
            for imp in third_party_imports[:5]
        )
        content = (f"{ctx}\n\n{fn.body}" if ctx else fn.body)[:_MAX_CHUNK_CHARS]
        return _make_chunk(
            content     = content,
            chunk_type  = "function",
            name        = fn.name,
            module_path = module.path,
            language    = module.language.value,
            line_start  = fn.line_start,
            line_end    = fn.line_end,
            metadata    = {
                "is_async":    fn.is_async,
                "complexity":  fn.complexity,
                "decorators":  fn.decorators,
                "return_type": fn.return_type,
                "calls":       fn.calls[:10],
            },
        )

    def _chunk_class(
        self, cls: ClassEntity, module: CodeModule
    ) -> List[Dict[str, Any]]:
        chunks: List[Dict[str, Any]] = []
        # Class header chunk (docstring + class vars)
        raw_lines = module.raw_text.splitlines()
        cls_header_end = min(cls.line_start + 15, cls.line_end, len(raw_lines))
        class_header = "\n".join(raw_lines[cls.line_start - 1: cls_header_end])
        chunks.append(_make_chunk(
            content     = class_header[:_MAX_CHUNK_CHARS],
            chunk_type  = "class",
            name        = cls.name,
            module_path = module.path,
            language    = module.language.value,
            line_start  = cls.line_start,
            line_end    = cls_header_end,
            metadata    = {
                "bases":       cls.bases,
                "decorators":  cls.decorators,
                "method_count": len(cls.methods),
                "docstring":   cls.docstring[:100],
            },
        ))
        # Each method as its own chunk
        for method in cls.methods:
            chunks.append(_make_chunk(
                content     = method.body[:_MAX_CHUNK_CHARS],
                chunk_type  = "method",
                name        = f"{cls.name}.{method.name}",
                module_path = module.path,
                language    = module.language.value,
                line_start  = method.line_start,
                line_end    = method.line_end,
                metadata    = {
                    "class_name":  cls.name,
                    "is_async":    method.is_async,
                    "complexity":  method.complexity,
                    "decorators":  method.decorators,
                },
            ))
        return chunks

    def _chunk_raw(self, module: CodeModule) -> List[Dict[str, Any]]:
        """Fall back to fixed-size chunking for files with no parsed entities."""
        chunks: List[Dict[str, Any]] = []
        lines = module.raw_text.splitlines()
        step  = 40
        for i in range(0, len(lines), step - _OVERLAP_LINES):
            block = "\n".join(lines[i: i + step])
            if not block.strip():
                continue
            chunks.append(_make_chunk(
                content     = block[:_MAX_CHUNK_CHARS],
                chunk_type  = "raw",
                name        = f"chunk_{i}",
                module_path = module.path,
                language    = module.language.value,
                line_start  = i + 1,
                line_end    = min(i + step, len(lines)),
            ))
        return chunks
