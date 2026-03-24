# ULSG Input Template Specification

The ULSG system can accept specifications in multiple formats. This document defines the **structured template format** for creating logic system specifications.

## Template Location

The base template is located at: `S:\Stack Template\Modules\LOGIC TEMPLATE.md`

## Template Structure

```markdown
Title: [TYPE]_[TOPIC]
Domain: [Insert Main Domain e.g., Politics_Geopolitics]
Type: [LogicSystem | Schema | Algorithm | PromptEngine | DetectionModel]
IdeologyTags: ["Tag1", "Tag2"]  # Optional but powerful for context shifts
Region: [Global | USA | MiddleEast | LatAm | etc.]
Author: JMAY x GPT
LastUpdated: [2025-07-21]
Version: v1.0
UseCase: [e.g. Detect false narratives in media coverage]
---

# [TYPE]: [Human-Friendly Title]

## Purpose
Short, high-impact description of what this logic type does and why it exists.

---

## Core Components

### 1. Logic Block Name v1.0
- **Description:** What does this logic do?
- **Inputs:** What triggers or data does it need?
- **Process:** What's the step-by-step or key principles?
- **Output:** What does it generate or influence?
- **Formula / Pseudocode:** (if applicable)

---

### 2. Logic Block Name vX.X
[repeat structure]

---

## JSON Format (for LLM injection)

```json
{
  "title": "[TYPE]_[TOPIC]",
  "domain": "[Your Domain]",
  "type": "[LogicSystem]",
  "region": "[Region]",
  "ideology_tags": ["Tag1", "Tag2"],
  "version": "v1.0",
  "logic_blocks": [
    {
      "name": "Logic Block Name",
      "description": "Short summary",
      "inputs": ["input_1", "input_2"],
      "process": "Describe the internal logic flow",
      "output": "What this produces or affects",
      "formula": "if-any"
    }
  ]
}
```
```

## ULSG Integration

### How ULSG Processes This Template

The ULSG compiler recognizes this structured format and extracts:

1. **Metadata** (Title, Domain, Type, Tags, etc.)
   - Maps to `CompiledSystem.metadata`
   
2. **Logic Blocks** → **Logic Nodes**
   - Each "Logic Block" becomes a `LogicNode`
   - Description → node metadata
   - Inputs → node inputs
   - Process → algorithm steps
   - Output → node outputs
   - Formula → mathematical formula

3. **JSON Format** → **Direct Import**
   - Can be directly loaded as structured input
   - Bypasses text parsing for faster compilation

### Usage with ULSG

#### Method 1: Compile from Template File

```python
from ULSG.core.compiler import ULSGCompiler

compiler = ULSGCompiler()
document = compiler.load_document("my_logic_system.md")
system = compiler.compile(document)
```

#### Method 2: Compile from JSON Format

```python
import json
from ULSG.core.compiler import ULSGCompiler

# Load JSON section from template
with open("logic_spec.json", "r") as f:
    spec_json = json.load(f)

compiler = ULSGCompiler()
document = {
    "source": "json_template",
    "content": json.dumps(spec_json),
    "type": "json",
    "loaded_at": datetime.utcnow().isoformat()
}

system = compiler.compile(document)
```

### Enhanced Extraction for Template Format

The ULSG Phase 1 (Ingestion) can be enhanced to recognize this template:

```python
# In phase1_ingestion.py, add template detection:

def _extract_from_template(self, content: str) -> Dict[str, Any]:
    """Extract entities from structured template format"""
    
    # Extract metadata
    metadata = {}
    for line in content.split('\n')[:20]:  # Check header
        if ':' in line and not line.startswith('#'):
            key, value = line.split(':', 1)
            metadata[key.strip()] = value.strip()
    
    # Extract logic blocks
    logic_blocks = []
    current_block = {}
    
    for line in content.split('\n'):
        if line.startswith('### ') and 'Logic Block' in line:
            if current_block:
                logic_blocks.append(current_block)
            current_block = {"name": line.strip('# ')}
        elif current_block:
            if '**Description:**' in line:
                current_block["description"] = line.split('**Description:**')[1].strip()
            elif '**Inputs:**' in line:
                current_block["inputs"] = line.split('**Inputs:**')[1].strip()
            elif '**Process:**' in line:
                current_block["process"] = line.split('**Process:**')[1].strip()
            elif '**Output:**' in line:
                current_block["output"] = line.split('**Output:**')[1].strip()
            elif '**Formula' in line:
                current_block["formula"] = line.split(':**')[1].strip() if ':**' in line else ""
    
    if current_block:
        logic_blocks.append(current_block)
    
    return {
        "metadata": metadata,
        "logic_blocks": logic_blocks,
        "template_format": True
    }
```

## Benefits of This Template

1. **Structured Input** - Well-defined sections make extraction reliable
2. **Metadata Rich** - Domain, region, tags for context
3. **Version Control** - Built-in versioning
4. **JSON Export** - Direct machine-readable format
5. **Human Readable** - Easy to write and review
6. **ULSG Compatible** - Maps perfectly to ULSG phases

## Example: Converting Template to ULSG System

### Input Template:
```markdown
Title: ETHICS_COMPLIANCE_CHECKER
Domain: Business_Ethics
Type: LogicSystem
Region: Global
Version: v1.0
UseCase: Evaluate business decisions for ethical compliance

## Core Components

### 1. Deception Detector v1.0
- **Description:** Identifies misleading or deceptive practices
- **Inputs:** Business action description, context
- **Process:** Check for transparency violations, false claims
- **Output:** Deception score (0-1), flagged violations
- **Formula:** score = 1 - (violations_count / max_violations)
```

### ULSG Compilation Output:

```python
{
  "system_id": "ulsg_system_20251231_123456",
  "logic_nodes": [
    {
      "id": "node_001",
      "type": "scorer",
      "logic": {
        "algorithm": "deception_detection",
        "parameters": {
          "check_transparency": true,
          "check_false_claims": true
        },
        "formula": "score = 1 - (violations_count / max_violations)"
      },
      "inputs": [
        {"name": "action_description", "type": "text"},
        {"name": "context", "type": "object"}
      ],
      "outputs": [
        {"name": "deception_score", "type": "number"},
        {"name": "violations", "type": "array"}
      ]
    }
  ],
  "formulas": {
    "deception_score": "score = 1 - (violations_count / max_violations)"
  }
}
```

## Recommendation

**YES - Add this template to ULSG as an official input format:**

1. Copy template to ULSG directory: `ULSG/templates/logic_template.md`
2. Enhance Phase 1 to detect and parse this format
3. Add documentation showing template usage
4. Create example using this template format

This template provides a **structured, production-ready format** that aligns perfectly with ULSG's compilation pipeline!
