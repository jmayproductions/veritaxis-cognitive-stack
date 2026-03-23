"""
🔄 XCODER Code Translator Engine
=================================

Translates source code from Windows languages to Swift/Objective-C.
Uses pattern matching and LLM assistance for intelligent translation.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable, Tuple
from pathlib import Path
import re
from abc import ABC, abstractmethod

from .models import (
    CodeUnit, TranslationMapping, LanguageType, UIFramework,
    PlatformType, ComplexityLevel
)


# =============================================================================
# TYPE MAPPINGS
# =============================================================================

# Python → Swift type mappings
PYTHON_TO_SWIFT_TYPES = {
    # Basic types
    "int": "Int",
    "float": "Double",
    "str": "String",
    "bool": "Bool",
    "bytes": "Data",
    "None": "nil",
    "NoneType": "Void",
    
    # Collections
    "list": "Array",
    "dict": "Dictionary",
    "set": "Set",
    "tuple": "tuple",  # Will need context for proper mapping
    "frozenset": "Set",
    
    # Optional
    "Optional": "Optional",
    
    # Common classes
    "datetime": "Date",
    "date": "Date",
    "time": "Date",
    "timedelta": "TimeInterval",
    "Path": "URL",
    "UUID": "UUID",
    "Decimal": "Decimal",
}

# C# → Swift type mappings
CSHARP_TO_SWIFT_TYPES = {
    # Basic types
    "int": "Int32",
    "long": "Int64",
    "short": "Int16",
    "byte": "UInt8",
    "float": "Float",
    "double": "Double",
    "decimal": "Decimal",
    "string": "String",
    "bool": "Bool",
    "char": "Character",
    "object": "Any",
    "void": "Void",
    
    # Nullable
    "int?": "Int32?",
    "bool?": "Bool?",
    "Nullable<T>": "T?",
    
    # Collections
    "List<T>": "[T]",
    "Dictionary<K,V>": "[K: V]",
    "HashSet<T>": "Set<T>",
    "Array": "Array",
    "IEnumerable<T>": "[T]",
    "IList<T>": "[T]",
    
    # Common classes
    "DateTime": "Date",
    "TimeSpan": "TimeInterval",
    "Guid": "UUID",
    "Uri": "URL",
    "Task": "Task",
    "Task<T>": "Task<T>",
}

# JavaScript/TypeScript → Swift type mappings
JS_TO_SWIFT_TYPES = {
    "number": "Double",
    "string": "String",
    "boolean": "Bool",
    "undefined": "nil",
    "null": "nil",
    "object": "Any",
    "Array": "Array",
    "Map": "Dictionary",
    "Set": "Set",
    "Date": "Date",
    "Promise": "Task",
    "void": "Void",
}

# C++ → Swift type mappings
CPP_TO_SWIFT_TYPES = {
    "int": "Int32",
    "long": "Int64",
    "short": "Int16",
    "char": "Int8",
    "unsigned int": "UInt32",
    "unsigned long": "UInt64",
    "float": "Float",
    "double": "Double",
    "bool": "Bool",
    "void": "Void",
    "std::string": "String",
    "std::vector": "Array",
    "std::map": "Dictionary",
    "std::set": "Set",
    "std::unique_ptr": "Optional",
    "std::shared_ptr": "class reference",
}


# =============================================================================
# API MAPPINGS
# =============================================================================

PYTHON_TO_SWIFT_APIS = {
    # Print/Logging
    "print(": "print(",
    
    # String operations
    ".upper()": ".uppercased()",
    ".lower()": ".lowercased()",
    ".strip()": ".trimmingCharacters(in: .whitespaces)",
    ".split(": ".components(separatedBy: ",
    ".join(": ".joined(separator: ",
    ".replace(": ".replacingOccurrences(of: $1, with: ",
    ".startswith(": ".hasPrefix(",
    ".endswith(": ".hasSuffix(",
    ".find(": ".firstIndex(of: ",  # Approximate
    "len(": ".count",  # Different syntax
    
    # List/Array operations
    ".append(": ".append(",
    ".extend(": ".append(contentsOf: ",
    ".pop()": ".removeLast()",
    ".insert(": ".insert(",
    ".remove(": ".removeAll(where: { $0 == ",
    ".sort()": ".sort()",
    ".reverse()": ".reverse()",
    "sorted(": ".sorted()",
    "reversed(": ".reversed()",
    
    # Dict operations
    ".keys()": ".keys",
    ".values()": ".values",
    ".items()": "",  # Use for-in with tuples
    ".get(": "[$1] ?? ",
    ".update(": ".merge(",
    
    # File operations
    "open(": "FileHandle(forReadingAtPath: ",
    ".read()": ".readDataToEndOfFile()",
    ".write(": ".write(",
    ".close()": ".closeFile()",
    
    # Math
    "abs(": "abs(",
    "min(": "min(",
    "max(": "max(",
    "sum(": ".reduce(0, +)",
    "round(": ".rounded()",
    "int(": "Int(",
    "float(": "Double(",
    "str(": "String(",
    
    # Type checking
    "isinstance(": "is ",  # Different syntax
    "type(": "type(of: ",
    
    # Iteration
    "range(": "0..<",  # Needs context
    "enumerate(": ".enumerated()",
    "zip(": "zip(",
    "map(": ".map {",
    "filter(": ".filter {",
    "reduce(": ".reduce(",
    
    # Error handling
    "try:": "do {",
    "except": "catch",
    "finally:": "defer {",
    "raise": "throw",
    
    # OOP
    "self.": "self.",
    "__init__": "init",
    "super().__init__": "super.init",
    "@property": "var",  # With getter
    "@staticmethod": "static func",
    "@classmethod": "class func",
    
    # Async
    "async def": "func ... async",
    "await ": "await ",
    "asyncio.run(": "Task { await ",
    "asyncio.gather(": "await withTaskGroup(",
}

CSHARP_TO_SWIFT_APIS = {
    # Console
    "Console.WriteLine(": "print(",
    "Console.Write(": "print(",
    "Console.ReadLine()": "readLine()",
    
    # String
    ".ToUpper()": ".uppercased()",
    ".ToLower()": ".lowercased()",
    ".Trim()": ".trimmingCharacters(in: .whitespaces)",
    ".Split(": ".components(separatedBy: ",
    ".Join(": ".joined(separator: ",
    ".Replace(": ".replacingOccurrences(of: $1, with: ",
    ".StartsWith(": ".hasPrefix(",
    ".EndsWith(": ".hasSuffix(",
    ".Contains(": ".contains(",
    ".Length": ".count",
    ".Substring(": "String(substring...)",
    "String.IsNullOrEmpty(": ".isEmpty",
    
    # Collections
    ".Add(": ".append(",
    ".AddRange(": ".append(contentsOf: ",
    ".Remove(": ".removeAll(where: { $0 == ",
    ".RemoveAt(": ".remove(at: ",
    ".Clear()": ".removeAll()",
    ".Count": ".count",
    ".FirstOrDefault()": ".first",
    ".LastOrDefault()": ".last",
    ".Where(": ".filter {",
    ".Select(": ".map {",
    ".OrderBy(": ".sorted(by: ",
    ".ToList()": "Array(",
    ".ToArray()": "Array(",
    ".Any()": "!.isEmpty",
    ".All(": ".allSatisfy {",
    
    # LINQ
    "from ": "for ",  # Different syntax
    "select ": ".map {",
    "where ": ".filter {",
    "orderby ": ".sorted(by: ",
    
    # Async
    "async Task": "async throws",
    "await ": "await ",
    "Task.Run(": "Task {",
    "Task.WhenAll(": "await withTaskGroup(",
    
    # Error handling
    "try {": "do {",
    "catch (": "catch ",
    "finally {": "defer {",
    "throw new": "throw",
    
    # Properties
    "{ get; set; }": "{ get set }",
    "{ get; }": "{ get }",
    "public ": "",  # Swift has different access model
    "private ": "private ",
    "protected ": "internal ",  # Approximate
    "internal ": "internal ",
    "static ": "static ",
    "readonly ": "let ",
    "const ": "let ",
    "virtual ": "",  # Swift methods are virtual by default
    "override ": "override ",
    "abstract ": "@objc ", # For protocols
    "sealed ": "final ",
    
    # Nullability
    "?.": "?.",
    "??": "??",
    "!": "!",
    
    # Events
    "event ": "",  # Use closures or Combine
    "delegate ": "protocol ",
}


# =============================================================================
# BASE TRANSLATOR
# =============================================================================

class BaseTranslator(ABC):
    """Base class for code translators."""
    
    def __init__(
        self,
        llm_func: Optional[Callable[[str], str]] = None,
        preserve_comments: bool = True,
    ):
        self.llm_func = llm_func
        self.preserve_comments = preserve_comments
        self.translation_log: List[TranslationMapping] = []
    
    @abstractmethod
    def translate(self, code_unit: CodeUnit) -> CodeUnit:
        """Translate a code unit to target language."""
        pass
    
    @abstractmethod
    def translate_type(self, type_str: str) -> str:
        """Translate a type annotation."""
        pass
    
    def translate_with_llm(self, code: str, context: str = "") -> str:
        """Use LLM for complex translations."""
        if not self.llm_func:
            return code
        
        prompt = f"""Translate this code to Swift. 
Preserve the logic and structure. Use modern Swift idioms.

Context: {context}

Source Code:
```
{code}
```

Swift Translation:
```swift"""
        
        response = self.llm_func(prompt)
        
        # Extract code from response
        if "```" in response:
            code_blocks = re.findall(r"```(?:swift)?\n?(.*?)```", response, re.DOTALL)
            if code_blocks:
                return code_blocks[0].strip()
        
        return response.strip()


# =============================================================================
# SWIFT TRANSLATOR
# =============================================================================

class SwiftTranslator(BaseTranslator):
    """
    Translates source code to Swift.
    
    Example:
        translator = SwiftTranslator()
        swift_unit = translator.translate(python_unit)
    """
    
    def __init__(
        self,
        source_language: LanguageType = LanguageType.PYTHON,
        llm_func: Optional[Callable[[str], str]] = None,
        use_swift_concurrency: bool = True,
        target_ios_version: str = "17.0",
    ):
        super().__init__(llm_func)
        self.source_language = source_language
        self.use_swift_concurrency = use_swift_concurrency
        self.target_ios_version = target_ios_version
        
        # Select type mappings based on source language
        self.type_mappings = {
            LanguageType.PYTHON: PYTHON_TO_SWIFT_TYPES,
            LanguageType.CSHARP: CSHARP_TO_SWIFT_TYPES,
            LanguageType.JAVASCRIPT: JS_TO_SWIFT_TYPES,
            LanguageType.TYPESCRIPT: JS_TO_SWIFT_TYPES,
            LanguageType.CPP: CPP_TO_SWIFT_TYPES,
            LanguageType.C: CPP_TO_SWIFT_TYPES,
        }.get(source_language, PYTHON_TO_SWIFT_TYPES)
        
        # Select API mappings
        self.api_mappings = {
            LanguageType.PYTHON: PYTHON_TO_SWIFT_APIS,
            LanguageType.CSHARP: CSHARP_TO_SWIFT_APIS,
        }.get(source_language, PYTHON_TO_SWIFT_APIS)
    
    def translate(self, code_unit: CodeUnit) -> CodeUnit:
        """Translate entire code unit to Swift."""
        translated = CodeUnit(
            name=self._translate_filename(code_unit.name),
            path=Path(str(code_unit.path).replace(
                code_unit.path.suffix,
                ".swift"
            )),
            language=LanguageType.SWIFT,
            content="",
            imports=self._translate_imports(code_unit.imports),
            classes=code_unit.classes,
            functions=code_unit.functions,
            complexity=code_unit.complexity,
        )
        
        # Translate content
        if self.llm_func and code_unit.complexity.value >= ComplexityLevel.MODERATE.value:
            # Use LLM for complex code
            translated.content = self.translate_with_llm(
                code_unit.content,
                f"Translating from {self.source_language.value}"
            )
        else:
            # Use pattern-based translation for simpler code
            translated.content = self._pattern_translate(code_unit.content)
        
        # Add Swift header
        translated.content = self._add_swift_header(translated)
        
        return translated
    
    def translate_type(self, type_str: str) -> str:
        """Translate a type annotation to Swift."""
        # Direct mapping
        if type_str in self.type_mappings:
            return self.type_mappings[type_str]
        
        # Generic types (e.g., List[int] → [Int])
        generic_match = re.match(r"(\w+)\[(.+)\]", type_str)
        if generic_match:
            container = generic_match.group(1)
            inner = generic_match.group(2)
            
            if container.lower() in ["list", "array"]:
                return f"[{self.translate_type(inner)}]"
            elif container.lower() in ["dict", "dictionary"]:
                if "," in inner:
                    key, value = inner.split(",", 1)
                    return f"[{self.translate_type(key.strip())}: {self.translate_type(value.strip())}]"
            elif container.lower() in ["set"]:
                return f"Set<{self.translate_type(inner)}>"
            elif container.lower() in ["optional"]:
                return f"{self.translate_type(inner)}?"
        
        # Union types (e.g., str | None → String?)
        if "|" in type_str:
            parts = [p.strip() for p in type_str.split("|")]
            if "None" in parts or "null" in parts:
                non_none = [p for p in parts if p not in ["None", "null"]]
                if len(non_none) == 1:
                    return f"{self.translate_type(non_none[0])}?"
        
        # Default: capitalize first letter
        return type_str.capitalize() if type_str[0].islower() else type_str
    
    def _translate_filename(self, name: str) -> str:
        """Convert filename to Swift convention."""
        # Remove original extension and add .swift
        base = Path(name).stem
        # Convert snake_case to PascalCase
        parts = base.split("_")
        pascal = "".join(p.capitalize() for p in parts)
        return f"{pascal}.swift"
    
    def _translate_imports(self, imports: List[str]) -> List[str]:
        """Translate import statements to Swift."""
        swift_imports = set(["Foundation"])  # Always include Foundation
        
        import_mappings = {
            # Python
            "os": "Foundation",
            "sys": "Foundation",
            "json": "Foundation",
            "datetime": "Foundation",
            "pathlib": "Foundation",
            "typing": "",  # No import needed
            "dataclasses": "",  # Use struct
            "enum": "",  # Use enum
            "re": "Foundation",  # NSRegularExpression
            "asyncio": "",  # Native async/await
            "collections": "",  # Native collections
            "functools": "",  # Native functions
            "itertools": "",  # Native functions
            "math": "Foundation",
            "random": "Foundation",
            "uuid": "Foundation",
            "hashlib": "CryptoKit",
            "urllib": "Foundation",
            "requests": "Foundation",  # Or Alamofire
            "sqlite3": "SQLite3",
            "tkinter": "SwiftUI",
            "pygame": "SpriteKit",
            
            # C#
            "System": "Foundation",
            "System.Collections.Generic": "",
            "System.Linq": "",
            "System.Threading.Tasks": "",
            "System.IO": "Foundation",
            "System.Net.Http": "Foundation",
            "System.Text.Json": "Foundation",
            "Microsoft.EntityFrameworkCore": "CoreData",
        }
        
        for imp in imports:
            # Get the base module
            base_module = imp.split(".")[0]
            
            if base_module in import_mappings:
                mapped = import_mappings[base_module]
                if mapped:
                    swift_imports.add(mapped)
            else:
                # Unknown import - might need manual resolution
                pass
        
        return sorted(swift_imports)
    
    def _pattern_translate(self, content: str) -> str:
        """Apply pattern-based translation rules."""
        result = content
        
        # Apply API mappings
        for pattern, replacement in self.api_mappings.items():
            if "$1" in replacement:
                # Complex replacement - skip for now
                continue
            result = result.replace(pattern, replacement)
        
        # Translate Python-specific constructs
        if self.source_language == LanguageType.PYTHON:
            result = self._translate_python_constructs(result)
        elif self.source_language == LanguageType.CSHARP:
            result = self._translate_csharp_constructs(result)
        
        return result
    
    def _translate_python_constructs(self, content: str) -> str:
        """Translate Python-specific syntax to Swift."""
        result = content
        
        # Class definitions
        result = re.sub(
            r"class\s+(\w+)(?:\((\w+)\))?:",
            lambda m: f"class {m.group(1)}" + 
                      (f": {m.group(2)}" if m.group(2) and m.group(2) != "object" else "") +
                      " {",
            result
        )
        
        # Function definitions
        result = re.sub(
            r"def\s+(\w+)\s*\((.*?)\)(?:\s*->\s*(\w+))?:",
            lambda m: self._translate_python_function(m),
            result
        )
        
        # Async function definitions
        result = re.sub(
            r"async\s+def\s+(\w+)\s*\((.*?)\)(?:\s*->\s*(\w+))?:",
            lambda m: f"func {m.group(1)}({self._translate_params(m.group(2))}) async" +
                      (f" -> {self.translate_type(m.group(3))}" if m.group(3) else "") +
                      " {",
            result
        )
        
        # Variable annotations
        result = re.sub(
            r"(\w+):\s*(\w+(?:\[.*?\])?)\s*=",
            lambda m: f"var {m.group(1)}: {self.translate_type(m.group(2))} =",
            result
        )
        
        # Constants (ALL_CAPS)
        result = re.sub(
            r"^([A-Z_][A-Z0-9_]*)\s*=\s*(.+)$",
            r"let \1 = \2",
            result,
            flags=re.MULTILINE
        )
        
        # f-strings to string interpolation
        result = re.sub(
            r'f"([^"]*)"',
            lambda m: '"' + re.sub(r'\{([^}]+)\}', r'\\(\1)', m.group(1)) + '"',
            result
        )
        result = re.sub(
            r"f'([^']*)'",
            lambda m: '"' + re.sub(r'\{([^}]+)\}', r'\\(\1)', m.group(1)) + '"',
            result
        )
        
        # List comprehensions to map/filter
        result = re.sub(
            r"\[(\w+)\s+for\s+(\w+)\s+in\s+(\w+)\]",
            r"\3.map { \2 in \1 }",
            result
        )
        
        # Dictionary literals
        result = re.sub(r"{\s*}", "Dictionary<String, Any>()", result)
        
        # None to nil
        result = result.replace(" None", " nil")
        result = result.replace("(None", "(nil")
        result = result.replace("=None", "= nil")
        
        # True/False to true/false
        result = result.replace(" True", " true")
        result = result.replace(" False", " false")
        result = result.replace("(True", "(true")
        result = result.replace("(False", "(false")
        result = result.replace("=True", "= true")
        result = result.replace("=False", "= false")
        
        # and/or to &&/||
        result = re.sub(r"\s+and\s+", " && ", result)
        result = re.sub(r"\s+or\s+", " || ", result)
        result = re.sub(r"\s+not\s+", " !", result)
        
        # if/elif/else
        result = re.sub(r"if\s+(.+):", r"if \1 {", result)
        result = re.sub(r"elif\s+(.+):", r"} else if \1 {", result)
        result = re.sub(r"else:", "} else {", result)
        
        # for loops
        result = re.sub(
            r"for\s+(\w+)\s+in\s+range\((\d+)\):",
            r"for \1 in 0..<\2 {",
            result
        )
        result = re.sub(
            r"for\s+(\w+)\s+in\s+range\((\d+),\s*(\d+)\):",
            r"for \1 in \2..<\3 {",
            result
        )
        result = re.sub(r"for\s+(.+)\s+in\s+(.+):", r"for \1 in \2 {", result)
        
        # while loops
        result = re.sub(r"while\s+(.+):", r"while \1 {", result)
        
        # try/except
        result = re.sub(r"try:", "do {", result)
        result = re.sub(r"except\s*(\w+)?(?:\s+as\s+(\w+))?:", 
                        lambda m: "} catch" + (f" let {m.group(2) or 'error'}" if m.group(1) else "") + " {",
                        result)
        
        # return
        # Already compatible
        
        # Comments
        result = re.sub(r"#(.*)$", r"//\1", result, flags=re.MULTILINE)
        
        # Docstrings to Swift comments
        result = re.sub(r'"""(.+?)"""', r'/// \1', result, flags=re.DOTALL)
        result = re.sub(r"'''(.+?)'''", r'/// \1', result, flags=re.DOTALL)
        
        return result
    
    def _translate_python_function(self, match) -> str:
        """Translate a Python function definition."""
        name = match.group(1)
        params = match.group(2)
        return_type = match.group(3)
        
        # Translate __init__ to init
        if name == "__init__":
            name = "init"
        
        # Translate parameters
        swift_params = self._translate_params(params)
        
        # Build function signature
        sig = f"func {name}({swift_params})"
        if return_type:
            sig += f" -> {self.translate_type(return_type)}"
        sig += " {"
        
        return sig
    
    def _translate_params(self, params: str) -> str:
        """Translate function parameters."""
        if not params.strip():
            return ""
        
        swift_params = []
        for param in params.split(","):
            param = param.strip()
            if not param or param == "self":
                continue
            
            # Check for type annotation
            if ":" in param:
                name, type_hint = param.split(":", 1)
                name = name.strip()
                type_hint = type_hint.strip()
                
                # Check for default value
                if "=" in type_hint:
                    type_hint, default = type_hint.split("=", 1)
                    type_hint = type_hint.strip()
                    default = default.strip()
                    swift_type = self.translate_type(type_hint)
                    swift_params.append(f"{name}: {swift_type} = {default}")
                else:
                    swift_type = self.translate_type(type_hint)
                    swift_params.append(f"{name}: {swift_type}")
            elif "=" in param:
                name, default = param.split("=", 1)
                name = name.strip()
                default = default.strip()
                swift_params.append(f"{name}: Any = {default}")
            else:
                swift_params.append(f"{param}: Any")
        
        return ", ".join(swift_params)
    
    def _translate_csharp_constructs(self, content: str) -> str:
        """Translate C#-specific syntax to Swift."""
        result = content
        
        # Class definitions
        result = re.sub(
            r"(?:public\s+)?class\s+(\w+)(?:\s*:\s*(\w+))?",
            lambda m: f"class {m.group(1)}" + 
                      (f": {m.group(2)}" if m.group(2) else ""),
            result
        )
        
        # Struct definitions
        result = re.sub(
            r"(?:public\s+)?struct\s+(\w+)",
            r"struct \1",
            result
        )
        
        # Interface to protocol
        result = re.sub(
            r"(?:public\s+)?interface\s+(\w+)",
            r"protocol \1",
            result
        )
        
        # var to var, but handle type inference
        result = re.sub(
            r"var\s+(\w+)\s*=",
            r"var \1 =",
            result
        )
        
        # String interpolation
        result = re.sub(
            r'\$"([^"]*)"',
            lambda m: '"' + re.sub(r'\{([^}]+)\}', r'\\(\1)', m.group(1)) + '"',
            result
        )
        
        # Lambda expressions
        result = re.sub(
            r"\(([^)]*)\)\s*=>\s*\{",
            r"{ (\1) in",
            result
        )
        result = re.sub(
            r"(\w+)\s*=>\s*([^;{]+)",
            r"{ \1 in \2 }",
            result
        )
        
        # Null checks
        result = result.replace("!= null", "!= nil")
        result = result.replace("== null", "== nil")
        
        # new keyword
        result = re.sub(r"\bnew\s+(\w+)\(", r"\1(", result)
        result = re.sub(r"\bnew\s+(\w+)\s*\{", r"\1(", result)
        
        # Arrays
        result = re.sub(r"\bnew\s+\w+\[\d*\]", "[]", result)
        
        return result
    
    def _add_swift_header(self, unit: CodeUnit) -> str:
        """Add Swift file header with imports."""
        header_lines = [
            "//",
            f"// {unit.name}",
            "// Auto-generated by XCODER",
            "//",
            "",
        ]
        
        # Add imports
        for imp in unit.imports:
            header_lines.append(f"import {imp}")
        
        header_lines.append("")
        header_lines.append("")
        
        return "\n".join(header_lines) + unit.content


# =============================================================================
# OBJECTIVE-C TRANSLATOR
# =============================================================================

class ObjectiveCTranslator(BaseTranslator):
    """
    Translates source code to Objective-C.
    Used for legacy compatibility or specific platform requirements.
    """
    
    def __init__(
        self,
        source_language: LanguageType = LanguageType.PYTHON,
        llm_func: Optional[Callable[[str], str]] = None,
    ):
        super().__init__(llm_func)
        self.source_language = source_language
    
    def translate(self, code_unit: CodeUnit) -> CodeUnit:
        """Translate to Objective-C."""
        # For complex translations, always use LLM
        if self.llm_func:
            content = self.translate_with_llm(
                code_unit.content,
                "Translate to Objective-C with proper memory management"
            )
        else:
            content = f"// TODO: Translate {code_unit.name} to Objective-C\n" + code_unit.content
        
        return CodeUnit(
            name=self._translate_filename(code_unit.name),
            path=Path(str(code_unit.path).replace(
                code_unit.path.suffix,
                ".m"
            )),
            language=LanguageType.OBJECTIVE_C,
            content=content,
            classes=code_unit.classes,
            functions=code_unit.functions,
        )
    
    def translate_type(self, type_str: str) -> str:
        """Translate to Objective-C types."""
        objc_types = {
            "int": "NSInteger",
            "float": "CGFloat",
            "str": "NSString *",
            "string": "NSString *",
            "bool": "BOOL",
            "list": "NSArray *",
            "dict": "NSDictionary *",
            "None": "nil",
        }
        return objc_types.get(type_str.lower(), f"{type_str} *")
    
    def _translate_filename(self, name: str) -> str:
        """Convert filename to Objective-C convention."""
        base = Path(name).stem
        parts = base.split("_")
        pascal = "".join(p.capitalize() for p in parts)
        return f"{pascal}.m"


# =============================================================================
# UI TRANSLATOR
# =============================================================================

class UITranslator:
    """
    Translates UI code between frameworks.
    
    Supports:
        - WPF/XAML → SwiftUI
        - WinForms → UIKit/AppKit
        - Tkinter → SwiftUI
        - Qt → SwiftUI/UIKit
        - React → SwiftUI
    """
    
    def __init__(
        self,
        source_framework: UIFramework,
        target_framework: UIFramework = UIFramework.SWIFTUI,
        llm_func: Optional[Callable[[str], str]] = None,
    ):
        self.source_framework = source_framework
        self.target_framework = target_framework
        self.llm_func = llm_func
    
    def translate_ui(self, content: str) -> str:
        """Translate UI code."""
        if self.llm_func:
            return self._translate_with_llm(content)
        
        # Pattern-based translation for common cases
        if self.source_framework == UIFramework.WPF:
            return self._translate_wpf(content)
        elif self.source_framework == UIFramework.WINFORMS:
            return self._translate_winforms(content)
        elif self.source_framework == UIFramework.TKINTER:
            return self._translate_tkinter(content)
        elif self.source_framework == UIFramework.REACT:
            return self._translate_react(content)
        
        return content
    
    def _translate_with_llm(self, content: str) -> str:
        """Use LLM for UI translation."""
        prompt = f"""Translate this {self.source_framework.value} UI code to {self.target_framework.value}.

Requirements:
- Preserve layout structure
- Map controls to equivalent SwiftUI views
- Handle data binding appropriately
- Use modern SwiftUI patterns

Source ({self.source_framework.value}):
```
{content}
```

{self.target_framework.value} code:
```swift"""
        
        response = self.llm_func(prompt)
        
        if "```" in response:
            blocks = re.findall(r"```(?:swift)?\n?(.*?)```", response, re.DOTALL)
            if blocks:
                return blocks[0].strip()
        
        return response
    
    def _translate_wpf(self, xaml: str) -> str:
        """Translate WPF XAML to SwiftUI."""
        # Map WPF controls to SwiftUI views
        mappings = {
            "<Window": "struct ContentView: View {\n    var body: some View {",
            "</Window>": "    }\n}",
            "<StackPanel": "VStack {",
            "</StackPanel>": "}",
            "<Grid>": "VStack {  // Grid",
            "</Grid>": "}",
            "<Button": "Button(",
            "</Button>": ")",
            "<TextBlock": "Text(",
            "</TextBlock>": ")",
            "<TextBox": "TextField(",
            "</TextBox>": ")",
            "<Image": "Image(",
            "</Image>": ")",
            "<ListView": "List {",
            "</ListView>": "}",
            "Content=": "action:",
            "Text=": "",
            'Margin="': ".padding(",
            'Background="': ".background(",
        }
        
        result = xaml
        for wpf, swiftui in mappings.items():
            result = result.replace(wpf, swiftui)
        
        return result
    
    def _translate_winforms(self, code: str) -> str:
        """Translate WinForms to SwiftUI."""
        # This is a simplified example
        return f"""import SwiftUI

struct ContentView: View {{
    // TODO: Translate WinForms controls
    var body: some View {{
        VStack {{
            Text("Translated from WinForms")
        }}
    }}
}}
"""
    
    def _translate_tkinter(self, code: str) -> str:
        """Translate Tkinter to SwiftUI."""
        mappings = {
            "Tk()": "ContentView()",
            "Label(": "Text(",
            "Button(": "Button(",
            "Entry(": "TextField(",
            "Text(": "TextEditor(",
            "Frame(": "VStack {",
            ".pack()": "",
            ".grid(": "// Grid layout",
            ".mainloop()": "",
        }
        
        result = code
        for tk, swiftui in mappings.items():
            result = result.replace(tk, swiftui)
        
        return result
    
    def _translate_react(self, code: str) -> str:
        """Translate React to SwiftUI."""
        # React concepts map well to SwiftUI
        mappings = {
            "useState": "@State var",
            "useEffect": ".onAppear",
            "useContext": "@EnvironmentObject",
            "useRef": "@State",
            "<div": "VStack",
            "</div>": "}",
            "<span": "HStack {",
            "</span>": "}",
            "<button": "Button(",
            "</button>": ")",
            "<img": "Image(",
            "</img>": ")",
            "<input": "TextField(",
            "</input>": ")",
            "className=": "",
            "onClick=": "action:",
            "onChange=": "onEditingChanged:",
        }
        
        result = code
        for react, swiftui in mappings.items():
            result = result.replace(react, swiftui)
        
        return result


# =============================================================================
# API TRANSLATOR
# =============================================================================

class APITranslator:
    """
    Translates API calls and patterns to Apple frameworks.
    """
    
    def __init__(
        self,
        llm_func: Optional[Callable[[str], str]] = None,
        target_ios_version: str = "17.0",
    ):
        self.llm_func = llm_func
        self.target_ios_version = target_ios_version
    
    def translate_networking(self, code: str, source_lang: LanguageType) -> str:
        """Translate networking code to URLSession."""
        template = '''
import Foundation

func fetchData() async throws -> Data {
    let url = URL(string: "https://api.example.com/data")!
    let (data, response) = try await URLSession.shared.data(from: url)
    
    guard let httpResponse = response as? HTTPURLResponse,
          httpResponse.statusCode == 200 else {
        throw URLError(.badServerResponse)
    }
    
    return data
}
'''
        
        if self.llm_func:
            prompt = f"""Convert this networking code to Swift using URLSession with async/await.

Source ({source_lang.value}):
```
{code}
```

Requirements:
- Use async/await (Swift 5.5+)
- Proper error handling with throws
- Use Codable for JSON parsing
- Handle HTTP status codes

Swift code:
```swift"""
            
            response = self.llm_func(prompt)
            if "```" in response:
                blocks = re.findall(r"```(?:swift)?\n?(.*?)```", response, re.DOTALL)
                if blocks:
                    return blocks[0].strip()
            return response
        
        return template
    
    def translate_database(self, code: str, source_lang: LanguageType) -> str:
        """Translate database code to Core Data or SwiftData."""
        if self.llm_func:
            prompt = f"""Convert this database code to SwiftData (iOS 17+).

Source ({source_lang.value}):
```
{code}
```

Requirements:
- Use @Model macro for models
- Use ModelContext for operations
- Proper relationship handling
- SwiftUI integration

Swift code:
```swift"""
            
            response = self.llm_func(prompt)
            if "```" in response:
                blocks = re.findall(r"```(?:swift)?\n?(.*?)```", response, re.DOTALL)
                if blocks:
                    return blocks[0].strip()
            return response
        
        return "// TODO: Convert database code to SwiftData"
    
    def translate_concurrency(self, code: str, source_lang: LanguageType) -> str:
        """Translate concurrency code to Swift Concurrency."""
        if self.llm_func:
            prompt = f"""Convert this concurrent/async code to Swift Concurrency.

Source ({source_lang.value}):
```
{code}
```

Requirements:
- Use async/await for async operations
- Use actors for shared mutable state
- Use TaskGroup for parallel operations
- Proper MainActor usage for UI updates

Swift code:
```swift"""
            
            response = self.llm_func(prompt)
            if "```" in response:
                blocks = re.findall(r"```(?:swift)?\n?(.*?)```", response, re.DOTALL)
                if blocks:
                    return blocks[0].strip()
            return response
        
        return "// TODO: Convert to Swift Concurrency"


# =============================================================================
# MAIN CODE TRANSLATOR
# =============================================================================

class CodeTranslator:
    """
    Main translator that orchestrates all translation components.
    
    Example:
        translator = CodeTranslator(
            source_language=LanguageType.PYTHON,
            target_language=LanguageType.SWIFT,
            llm_func=my_llm
        )
        
        swift_unit = translator.translate(python_unit)
    """
    
    def __init__(
        self,
        source_language: LanguageType = LanguageType.PYTHON,
        target_language: LanguageType = LanguageType.SWIFT,
        source_ui: Optional[UIFramework] = None,
        target_ui: UIFramework = UIFramework.SWIFTUI,
        llm_func: Optional[Callable[[str], str]] = None,
        target_ios_version: str = "17.0",
    ):
        self.source_language = source_language
        self.target_language = target_language
        self.source_ui = source_ui
        self.target_ui = target_ui
        self.llm_func = llm_func
        
        # Initialize translators
        if target_language == LanguageType.SWIFT:
            self.code_translator = SwiftTranslator(
                source_language=source_language,
                llm_func=llm_func,
                target_ios_version=target_ios_version,
            )
        else:
            self.code_translator = ObjectiveCTranslator(
                source_language=source_language,
                llm_func=llm_func,
            )
        
        if source_ui:
            self.ui_translator = UITranslator(
                source_framework=source_ui,
                target_framework=target_ui,
                llm_func=llm_func,
            )
        else:
            self.ui_translator = None
        
        self.api_translator = APITranslator(
            llm_func=llm_func,
            target_ios_version=target_ios_version,
        )
    
    def translate(self, code_unit: CodeUnit) -> CodeUnit:
        """Translate a code unit."""
        return self.code_translator.translate(code_unit)
    
    def translate_all(self, code_units: List[CodeUnit]) -> List[CodeUnit]:
        """Translate multiple code units."""
        return [self.translate(unit) for unit in code_units]
