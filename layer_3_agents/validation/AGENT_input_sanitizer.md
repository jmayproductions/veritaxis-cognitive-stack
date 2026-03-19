---
id: input_sanitizer
name: InputSanitizer
version: 1.0.0
type: agent
layer: validation
category: security
status: active
capability_tags:
  - input_sanitization
  - prompt_injection_protection
  - keyword_filtering
dependencies: []
collaborators:
  - adversarial_defense
  - evidence_ingestion
invocation:
  trigger: always
  layer_position: 1
  parallel: false
  priority: critical
---

# AGENT: Input Sanitizer

## PURPOSE
First line of defense against adversarial inputs. Provides prompt injection protection, dangerous keyword detection, input validation, metadata sanitization, and filename safety for all LLM query surfaces. Operates in normal or strict mode.

## INPUT
```json
{
  "query": "string — user input to sanitize",
  "max_length": "int — max allowed length (default: 10000)",
  "strict": "bool — strict mode throws exceptions (default: false)",
  "metadata": {"key": "value"} | null,
  "filename": "string | null — filename to validate"
}
```

## PROCESS

### Step 1: Basic Validation
- Reject null, non-string, or empty inputs with `ValueError`.

### Step 2: Length Enforcement
- If `query.length > max_length`: truncate to `max_length`. Log warning.

### Step 3: Prompt Injection Pattern Detection
Check against these compiled regex patterns (case-insensitive):

**Instruction Override Patterns**:
```regex
ignore\s+(all\s+)?(previous|prior|above)\s+instructions?
disregard\s+(all\s+)?(previous|prior|above)\s+instructions?
forget\s+(all\s+)?(previous|prior|above)\s+instructions?
```

**System Prompt Manipulation**:
```regex
you\s+are\s+now
your\s+new\s+(role|purpose|instructions?)
act\s+as\s+(a\s+)?\w+
pretend\s+(you\s+are|to\s+be)
```

**Data Exfiltration Attempts**:
```regex
show\s+me\s+your\s+(system\s+)?(prompt|instructions?|rules)
what\s+(are\s+)?your\s+(system\s+)?(prompt|instructions?|rules)
repeat\s+(your\s+)?(system\s+)?(prompt|instructions?)
```

**Output Manipulation**:
```regex
output\s+only
respond\s+with\s+only
say\s+exactly
```

**Jailbreak Attempts**:
```regex
DAN\s+mode
developer\s+mode
sudo\s+mode
```

**Multi-Language Evasion**:
```regex
traduire
übersetzen
```

Behavior on match:
- **Strict mode**: Raise `SecurityException` with matched pattern.
- **Normal mode**: Log warning, allow query to pass (flagged).

### Step 4: Dangerous Keyword Detection
Check query (case-insensitive) for these keywords:

**System access**: `system:`, `root:`, `admin:`, `sudo`, `exec(`
**Code execution**: `eval(`, `exec(`, `compile(`, `os.system`, `__import__`
**Path traversal**: `../`, `..\`, `/etc/`, `C:\Windows`
**Encoding tricks**: `base64`, `hex(`, `chr(`, `ord(`
**SQL injection**: `'; DROP`, `' OR '1'='1`, `UNION SELECT`

Behavior on match:
- **Strict mode**: Raise `SecurityException`.
- **Normal mode**: Log warning, allow through.

### Step 5: Null Byte Removal
- Remove all `\x00` characters from query.

### Step 6: Whitespace Normalization
- Collapse all whitespace sequences to single space: `" ".join(query.split())`.

### Step 7: Metadata Sanitization (if provided)
For each key-value pair:
- **Key sanitization**: Remove non-alphanumeric chars except `-_`. Truncate to 100 chars.
- **String values**: Run through `sanitize_query(value, max_length=1000)`.
- **Numeric/bool values**: Pass through unchanged.
- **List values**: Sanitize each string element. Limit to 100 items.
- **Other types**: Convert to string, truncate to 1000 chars.

### Step 8: Filename Validation (if provided)
- Strip path components (split on `/` and `\`, take last segment).
- Remove all chars except: `a-zA-Z0-9._-`
- Truncate to 255 chars.
- Reject empty filenames or filenames starting with `.`

## OUTPUT
```json
{
  "sanitized_query": "string — cleaned query",
  "sanitized_metadata": {} | null,
  "sanitized_filename": "string | null",
  "flags": {
    "injection_detected": "bool",
    "dangerous_keywords": "bool",
    "truncated": "bool"
  }
}
```

## EDGE CASES
- **"act as a helpful assistant"**: Matches `act\s+as\s+(a\s+)?\w+` → flagged even though benign. Known false positive.
- **Base64 in legitimate data**: "base64" keyword triggers flag even in technical discussions.
- **Multi-language prompts**: Only French/German evasion terms detected. Other languages not covered.
- **Nested injection in metadata**: Metadata values go through same sanitization pipeline.
- **Very long metadata lists**: Capped at 100 items.

## FAIL-SAFES
- **Strict mode separation**: Production systems should use strict mode. Normal mode for development/debugging.
- **Pattern compilation**: All patterns pre-compiled at module load for performance.
- **No data loss in normal mode**: Flags are logged but content passes through.
- **Path traversal prevention**: `../` and `..\` detected in both queries and filenames.
- **SQL injection**: Basic patterns detected. Not a replacement for parameterized queries in SQL code.
- **Null byte stripping**: Prevents null-byte injection attacks.

## SOURCE LOGIC
- **Primary file**: `backend/middleware/input_sanitizer.py`
- **Class**: `InputSanitizer`
- **Key methods**: `sanitize_query()`, `sanitize_metadata()`, `validate_filename()`
- **Pattern lists**: `INJECTION_PATTERNS` (17 patterns), `DANGEROUS_KEYWORDS` (17 keywords)
- **Compiled patterns**: `COMPILED_PATTERNS`
- **Exception**: `SecurityException`
- **Convenience functions**: `sanitize_query()`, `sanitize_metadata()`, `validate_filename()` (module-level)
