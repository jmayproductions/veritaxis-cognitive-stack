"""
Pattern Synthesizer — Stage 5.

Analyses extracted entities across all modules to surface:
  - Reusable design patterns
  - Coding best practices
  - Agent-ready CodeSkill objects (ready-to-use templates)

Each CodeSkill is a concrete, parameterised code template that
agent systems (AME → ASC → AEE) can invoke directly.
"""
from __future__ import annotations

import re
import uuid
from typing import Any, Dict, List, Set

from ..models import (
    ClassEntity, CodeBlock, CodeLanguage, CodeModule,
    CodeSkill, FunctionEntity, PatternCategory, PatternEntity,
)


# ── built-in skill templates ───────────────────────────────────────────────────
# These are canonical patterns extracted from the coding KB and hard-coded as
# reliable starting templates. Runtime parsing supplements them.

_BUILTIN_SKILLS: List[Dict[str, Any]] = [
    {
        "name":        "FastAPI Endpoint with Pydantic",
        "language":    CodeLanguage.PYTHON,
        "description": "REST API route handler with request/response validation",
        "template":    (
            "from fastapi import APIRouter\n"
            "from pydantic import BaseModel\n\n"
            "router = APIRouter()\n\n"
            "class {RequestModel}(BaseModel):\n"
            "    {field}: {type}\n\n"
            "class {ResponseModel}(BaseModel):\n"
            "    {result_field}: {result_type}\n\n"
            "@router.{method}('/{path}')\n"
            "async def {handler_name}(request: {RequestModel}) -> {ResponseModel}:\n"
            "    # TODO: implement handler logic\n"
            "    return {ResponseModel}({result_field}=...)\n"
        ),
        "parameters":  ["RequestModel", "field", "type", "ResponseModel",
                        "result_field", "result_type", "method", "path", "handler_name"],
        "dependencies": ["fastapi", "pydantic"],
        "tags":        ["fastapi", "rest", "api", "pydantic"],
    },
    {
        "name":        "Async Python Worker",
        "language":    CodeLanguage.PYTHON,
        "description": "Async worker function with error handling and retry logic",
        "template":    (
            "import asyncio\nfrom typing import Any\n\n"
            "async def {worker_name}(\n"
            "    payload: Any,\n"
            "    max_retries: int = 3,\n"
            "    delay: float = 1.0,\n"
            ") -> Any:\n"
            "    for attempt in range(max_retries):\n"
            "        try:\n"
            "            result = await {core_operation}(payload)\n"
            "            return result\n"
            "        except Exception as e:\n"
            "            if attempt == max_retries - 1:\n"
            "                raise\n"
            "            await asyncio.sleep(delay * (attempt + 1))\n"
        ),
        "parameters":  ["worker_name", "core_operation"],
        "dependencies": [],
        "tags":        ["async", "retry", "worker", "asyncio"],
    },
    {
        "name":        "Python Dataclass with Validation",
        "language":    CodeLanguage.PYTHON,
        "description": "Type-safe dataclass with post-init validation",
        "template":    (
            "from dataclasses import dataclass, field\n"
            "from typing import List, Optional\n\n"
            "@dataclass\n"
            "class {ClassName}:\n"
            "    {field_name}: {field_type}\n"
            "    {optional_field}: Optional[{opt_type}] = None\n"
            "    items: List[str] = field(default_factory=list)\n\n"
            "    def __post_init__(self):\n"
            "        if not self.{field_name}:\n"
            "            raise ValueError('{field_name} cannot be empty')\n"
        ),
        "parameters":  ["ClassName", "field_name", "field_type", "optional_field", "opt_type"],
        "dependencies": [],
        "tags":        ["dataclass", "typing", "validation", "data model"],
    },
    {
        "name":        "Pytest Test Class",
        "language":    CodeLanguage.PYTHON,
        "description": "Pytest test class with fixtures and parametrize",
        "template":    (
            "import pytest\n"
            "from {module} import {TargetClass}\n\n"
            "@pytest.fixture\n"
            "def {fixture_name}():\n"
            "    return {TargetClass}({init_args})\n\n"
            "class Test{TargetClass}:\n"
            "    def test_{scenario}(self, {fixture_name}):\n"
            "        result = {fixture_name}.{method}({args})\n"
            "        assert result == {expected}\n\n"
            "    @pytest.mark.parametrize('{param}', [{values}])\n"
            "    def test_{param}_variants(self, {fixture_name}, {param}):\n"
            "        assert {fixture_name}.{method}({param}) is not None\n"
        ),
        "parameters":  ["module", "TargetClass", "fixture_name", "scenario",
                        "method", "args", "expected", "param", "values", "init_args"],
        "dependencies": ["pytest"],
        "tags":        ["pytest", "testing", "fixture", "parametrize"],
    },
    {
        "name":        "SQLAlchemy ORM Model",
        "language":    CodeLanguage.PYTHON,
        "description": "SQLAlchemy 2.0 declarative ORM model with relationships",
        "template":    (
            "from sqlalchemy import String, Integer, ForeignKey\n"
            "from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship\n\n"
            "class Base(DeclarativeBase):\n    pass\n\n"
            "class {ModelName}(Base):\n"
            "    __tablename__ = '{table_name}'\n\n"
            "    id:     Mapped[int]  = mapped_column(primary_key=True)\n"
            "    {field}: Mapped[{type}] = mapped_column(String(255))\n"
            "    {fk_field}_id: Mapped[int] = mapped_column(ForeignKey('{fk_table}.id'))\n\n"
            "    {relation}: Mapped[list['{RelatedModel}']] = relationship(back_populates='{back}')\n"
        ),
        "parameters":  ["ModelName", "table_name", "field", "type",
                        "fk_field", "fk_table", "relation", "RelatedModel", "back"],
        "dependencies": ["sqlalchemy"],
        "tags":        ["sqlalchemy", "orm", "database", "model"],
    },
    {
        "name":        "Express.js Route Handler",
        "language":    CodeLanguage.JAVASCRIPT,
        "description": "Express.js REST route with middleware and error handling",
        "template":    (
            "const express = require('express');\n"
            "const router = express.Router();\n\n"
            "router.{method}('/{path}', async (req, res, next) => {\n"
            "  try {\n"
            "    const { {param} } = req.{source};\n"
            "    const result = await {serviceFunction}({param});\n"
            "    res.json({ success: true, data: result });\n"
            "  } catch (error) {\n"
            "    next(error);\n"
            "  }\n"
            "});\n\n"
            "module.exports = router;\n"
        ),
        "parameters":  ["method", "path", "param", "source", "serviceFunction"],
        "dependencies": ["express"],
        "tags":        ["express", "nodejs", "route", "middleware"],
    },
    {
        "name":        "Repository Pattern",
        "language":    CodeLanguage.PYTHON,
        "description": "Clean repository pattern separating data access from business logic",
        "template":    (
            "from abc import ABC, abstractmethod\n"
            "from typing import List, Optional\n\n"
            "class {Entity}Repository(ABC):\n"
            "    @abstractmethod\n"
            "    async def find_by_id(self, id: str) -> Optional['{Entity}']:\n"
            "        ...\n\n"
            "    @abstractmethod\n"
            "    async def find_all(self) -> List['{Entity}']:\n"
            "        ...\n\n"
            "    @abstractmethod\n"
            "    async def save(self, entity: '{Entity}') -> '{Entity}':\n"
            "        ...\n\n"
            "    @abstractmethod\n"
            "    async def delete(self, id: str) -> bool:\n"
            "        ...\n"
        ),
        "parameters":  ["Entity"],
        "dependencies": [],
        "tags":        ["repository", "design pattern", "clean architecture", "abc"],
    },
    {
        "name":        "Python Context Manager",
        "language":    CodeLanguage.PYTHON,
        "description": "Custom context manager for resource lifecycle management",
        "template":    (
            "from contextlib import contextmanager\nfrom typing import Generator\n\n"
            "@contextmanager\n"
            "def {resource_name}({params}) -> Generator[{ResourceType}, None, None]:\n"
            "    resource = {ResourceType}({params})\n"
            "    try:\n"
            "        resource.open()\n"
            "        yield resource\n"
            "    finally:\n"
            "        resource.close()\n"
        ),
        "parameters":  ["resource_name", "params", "ResourceType"],
        "dependencies": [],
        "tags":        ["context manager", "resource management", "with statement"],
    },
]


class PatternSynthesizer:
    """Synthesise CodeSkills from module analysis + PDF code blocks."""

    def synthesize(
        self,
        modules:     List[CodeModule],
        code_blocks: List[CodeBlock],
    ) -> tuple[List[PatternEntity], List[CodeSkill]]:
        all_patterns: List[PatternEntity] = []
        all_skills:   List[CodeSkill]     = []

        # Collect patterns from all parsed modules
        for module in modules:
            all_patterns.extend(module.patterns)

        # Synthesise skills from PDF-extracted code blocks
        pdf_skills = self._skills_from_blocks(code_blocks)
        all_skills.extend(pdf_skills)

        # Always include built-in skills (canonical templates)
        all_skills.extend(self._builtin_skills())

        # Deduplicate patterns by name
        seen: Set[str] = set()
        unique_patterns: List[PatternEntity] = []
        for p in all_patterns:
            if p.name not in seen:
                seen.add(p.name)
                unique_patterns.append(p)

        return unique_patterns, all_skills

    # ── private ────────────────────────────────────────────────────────────────

    def _builtin_skills(self) -> List[CodeSkill]:
        return [
            CodeSkill(
                skill_id     = str(uuid.uuid4())[:8],
                name         = s["name"],
                description  = s["description"],
                language     = s["language"],
                template     = s["template"],
                parameters   = s["parameters"],
                dependencies = s["dependencies"],
                tags         = s["tags"],
                source       = "CKI built-in knowledge base",
                confidence   = 1.0,
            )
            for s in _BUILTIN_SKILLS
        ]

    def _skills_from_blocks(self, blocks: List[CodeBlock]) -> List[CodeSkill]:
        """
        Convert high-confidence PDF code blocks into skills if they represent
        a complete, reusable pattern (function definition, class, etc.).
        """
        skills: List[CodeSkill] = []
        for block in blocks:
            if block.confidence < 0.9:
                continue
            if len(block.code) < 200:
                continue
            if len(block.code.splitlines()) < 5:
                continue
            # Only promote blocks that look like complete definitions
            has_def = bool(re.search(r"(def |class |function |const \w+ =)", block.code))
            if not has_def:
                continue

            # Extract a name from the first def/class line
            m = re.search(r"(?:def|class|function)\s+(\w+)", block.code)
            name = m.group(1) if m else "extracted_snippet"

            skills.append(CodeSkill(
                skill_id     = str(uuid.uuid4())[:8],
                name         = f"{name} (from {block.source})",
                description  = block.context[:100] or f"{block.language.value} pattern",
                language     = block.language,
                template     = block.code[:600],
                parameters   = [],
                dependencies = [],
                tags         = [block.language.value, "pdf-extract"],
                source       = block.source,
                confidence   = block.confidence,
            ))
        return skills[:50]   # cap PDF skills at 50 to avoid noise
