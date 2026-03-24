# UMIS™ Integration Guide
## ULTIMATE META-FILE INGESTION SYSTEM™ for ULSG

**Status**: ✅ PRODUCTION READY - Fully Integrated

---

## 🎯 Overview

The ULTIMATE META-FILE INGESTION SYSTEM™ (UMIS™) has been fully integrated into ULSG, transforming it into a universal document processing and logic compilation system. UMIS™ enables ingestion, extraction, compilation, and export of ANY file format across ALL domains.

### What's New

ULSG now includes:
- **Advanced Multi-Format Ingestion** - PDF, DOCX, CSV, Markdown, HTML, EPUB, Jupyter Notebooks, JSONL
- **Domain-Aware Processing** - Automatic detection and domain-specific extraction for Data Science, Art, Construction, Health, and more
- **Schema Extraction** - Intelligent extraction of summaries, key ideas, tables, code blocks, and entities
- **Google Docs Export** - Clean, copy-safe formatting optimized for Google Docs with domain-specific templates
- **Visualization Generation** - Mind maps, flowcharts, decision trees, and charts
- **AI Prompt Generation** - Create prompts optimized for GPT-4, Midjourney, Claude, and other AI models
- **Batch Processing** - Process multiple files simultaneously
- **Seamless ULSG Integration** - Optional logic compilation with ULSG's 7-phase pipeline

---

## 📦 Installation

```python
# UMIS™ is already integrated into ULSG
# No additional installation required

# Optional dependencies for advanced features:
pip install PyMuPDF pdfplumber  # PDF support
pip install python-docx  # DOCX support
pip install beautifulsoup4  # HTML support
pip install ebooklib  # EPUB support
```

---

## 🚀 Quick Start

### Basic Usage

```python
from ULSG.core.umis_integration import ingest_and_process

# Process any file with one command
result = ingest_and_process(
    file_path="specification.md",
    output_dir="./output"
)

# Outputs created:
# - output/specification_markdown.md
# - output/specification_google_docs.txt
# - output/specification_json.json
# - output/visualizations/specification_viz_1.md
```

### Advanced Usage

```python
from ULSG.core.umis_integration import UMISEngine
from ULSG.core.google_docs_exporter import TemplateStyle

# Configure engine
config = {
    'enable_visualization': True,
    'visualization_types': ['mind_map', 'flowchart'],
    'export_formats': ['markdown', 'google_docs', 'json', 'prompt_blocks'],
    'target_ai': 'gpt-4'
}

engine = UMISEngine(config)
engine.set_template_style(TemplateStyle.DATA_SCIENCE)

# Process document
result = engine.process_document("analysis.ipynb", compile_logic=False)

# Export everything
exported = engine.export_all(result, "./output")

# Print summary
engine.print_summary(result)
```

---

## 📚 Core Components

### 1. Advanced Ingestion Engine

**Module**: `ULSG.core.advanced_ingestion`

Handles multi-format file ingestion with intelligent content extraction.

**Supported Formats**:
- **PDF** - Text-based PDFs with OCR fallback for scanned documents
- **TXT** - Plain text files with encoding detection
- **DOCX** - Microsoft Word documents with structure preservation
- **CSV** - Tabular data converted to markdown tables
- **Markdown (.md)** - Full markdown with code blocks, tables, and lists
- **HTML** - Web pages with boilerplate removal
- **EPUB** - E-books with chapter structure
- **Jupyter Notebooks (.ipynb)** - Code and markdown cells
- **JSONL** - JSON Lines format for datasets

**Features**:
- Automatic file type detection
- Metadata extraction (author, dates, pages)
- Structure detection (headings, sections, tables, code)
- Semantic chunking (intelligent content splitting)
- Domain detection (Data Science, Art, Construction, Health, etc.)

```python
from ULSG.core.advanced_ingestion import AdvancedIngestionEngine

engine = AdvancedIngestionEngine(config={
    'enable_ocr': True,
    'chunk_size': 1000,
    'enable_domain_detection': True
})

doc = engine.ingest_file("document.pdf")
print(f"Domain: {doc.metadata.domain.value}")
print(f"Schemas: {len(doc.schemas)}")
print(f"Processing time: {doc.processing_time:.2f}s")
```

### 2. Google Docs Exporter

**Module**: `ULSG.core.google_docs_exporter`

Generates clean, copy-safe exports optimized for Google Docs.

**Export Formats**:
- **Plain Text** - Google Docs-ready with clean formatting
- **Markdown** - Enhanced markdown with prompt blocks
- **JSON** - Structured schemas and metadata
- **Prompt Blocks** - AI-ready prompts for various platforms

**Template Styles**:
- `ACADEMIC` - Formal academic document style
- `TECHNICAL` - Technical documentation format
- `CREATIVE` - Creative brief / storyboard layout
- `DATA_SCIENCE` - Data analysis report format
- `CONSTRUCTION` - Engineering specification format
- `HEALTH` - Medical/clinical protocol format
- `BUSINESS` - Business document format
- `GENERAL` - Standard document format

```python
from ULSG.core.google_docs_exporter import GoogleDocsExporter, TemplateStyle

exporter = GoogleDocsExporter(template_style=TemplateStyle.TECHNICAL)

# Export to Google Docs format
google_docs_text = exporter.export_to_google_docs(doc, "./output/doc.txt")

# Export to Markdown
markdown = exporter.export_to_markdown(doc, "./output/doc.md")

# Export to JSON
json_data = exporter.export_to_json(doc, "./output/doc.json")
```

### 3. Visualization Generator

**Module**: `ULSG.core.visualization`

Creates visual representations of document structure and content.

**Visualization Types**:
- **Mind Maps** - Concept relationships and hierarchies
- **Flowcharts** - Process workflows and sequences
- **Decision Trees** - Conditional logic and pathways
- **Bar/Line Charts** - Data visualization
- **Network Graphs** - Entity relationships

**Export Formats**:
- **Mermaid** - Markdown-compatible diagrams
- **HTML** - Interactive standalone visualizations
- **SVG/PNG** - Static images (requires additional tools)

```python
from ULSG.core.visualization import (
    VisualizationGenerator,
    MermaidExporter
)

viz_gen = VisualizationGenerator()
exporter = MermaidExporter()

# Generate mind map
mind_map = viz_gen.generate_mind_map(doc, focus="concepts")

# Generate flowchart
flowchart = viz_gen.generate_flowchart(doc, workflow_type="process")

# Export as Mermaid diagrams
exporter.export_visualization(mind_map, "./output/mindmap.md", "markdown")
exporter.export_visualization(flowchart, "./output/flow.html", "html")
```

### 4. AI Prompt Generator

**Module**: `ULSG.core.google_docs_exporter.PromptBlockGenerator`

Generates AI-ready prompts optimized for specific platforms.

**Supported AI Platforms**:
- **GPT-4** - Structured analytical prompts
- **Claude** - Conversational prompts
- **Midjourney** - Visual generation prompts with parameters
- **Stable Diffusion** - Image generation prompts
- **Custom** - Configurable for any AI platform

```python
from ULSG.core.google_docs_exporter import PromptBlockGenerator

prompt_gen = PromptBlockGenerator()

# Generate GPT-4 prompts
gpt4_prompts = prompt_gen.generate_prompt_blocks(doc, target_ai="gpt-4")

# Generate Midjourney prompts
mj_prompts = prompt_gen.generate_prompt_blocks(doc, target_ai="midjourney")

# Example output
for block in gpt4_prompts:
    print(f"Domain: {block['domain']}")
    print(f"Summary: {block['summary']}")
    for prompt in block['prompts']:
        print(f"Prompt: {prompt}")
```

---

## 🎨 Domain-Specific Workflows

### Data Science

```python
config = {
    'enable_visualization': True,
    'visualization_types': ['flowchart', 'chart'],
    'export_formats': ['markdown', 'json'],
    'target_ai': 'gpt-4'
}

engine = UMISEngine(config)
engine.set_template_style(TemplateStyle.DATA_SCIENCE)

result = engine.process_document("analysis.ipynb")
prompts = engine.generate_prompt_blocks(result, target_ai='gpt-4')
```

**Outputs**:
- Jupyter notebook cells extracted
- Code blocks preserved with syntax
- Data tables formatted
- Analysis prompts for GPT-4

### Art & Creative

```python
config = {
    'enable_visualization': True,
    'visualization_types': ['mind_map'],
    'export_formats': ['markdown', 'prompt_blocks'],
    'target_ai': 'midjourney'
}

engine = UMISEngine(config)
engine.set_template_style(TemplateStyle.CREATIVE)

result = engine.process_document("art_brief.md")
prompts = engine.generate_prompt_blocks(result, target_ai='midjourney')
```

**Outputs**:
- Visual descriptions extracted
- Mood boards and concepts
- Midjourney prompts with parameters (--ar, --v, etc.)
- Creative concept mind maps

### Construction & Engineering

```python
config = {
    'enable_visualization': True,
    'visualization_types': ['flowchart', 'decision_tree'],
    'export_formats': ['markdown', 'google_docs']
}

engine = UMISEngine(config)
engine.set_template_style(TemplateStyle.CONSTRUCTION)

result = engine.process_document("construction_spec.pdf")
```

**Outputs**:
- Technical specifications extracted
- Safety protocols highlighted
- Workflow flowcharts
- Material lists and requirements

### Health & Medical

```python
config = {
    'enable_visualization': True,
    'visualization_types': ['decision_tree', 'flowchart'],
    'export_formats': ['markdown', 'google_docs']
}

engine = UMISEngine(config)
engine.set_template_style(TemplateStyle.HEALTH)

result = engine.process_document("medical_protocol.docx")
```

**Outputs**:
- Clinical protocols extracted
- Decision trees for diagnosis/treatment
- Patient-friendly summaries
- Medical terminology preserved

---

## 🔄 Batch Processing

Process multiple files simultaneously:

```python
from ULSG.core.umis_integration import batch_ingest_and_process

file_paths = [
    "./docs/spec1.md",
    "./docs/spec2.pdf",
    "./docs/data.csv",
    "./docs/notebook.ipynb"
]

results = batch_ingest_and_process(
    file_paths=file_paths,
    output_dir="./output/batch",
    enable_visualization=True
)

print(f"Processed {len(results)} files successfully")
```

Each file gets its own output directory with all exports.

---

## 🔧 Configuration Options

### Engine Configuration

```python
config = {
    # Ingestion settings
    'ingestion': {
        'enable_ocr': True,                    # OCR for scanned PDFs
        'enable_domain_detection': True,       # Auto-detect domain
        'chunk_size': 1500,                    # Characters per chunk
        'max_summary_length': 500              # Max summary length
    },
    
    # Compilation settings
    'compilation': {
        'enable_gap_detection': True,          # Detect missing logic
        'enable_conflict_resolution': True     # Resolve conflicts
    },
    
    # Processing options
    'enable_compilation': True,                # Enable ULSG compilation
    'enable_visualization': True,              # Generate visualizations
    
    # Visualization settings
    'visualization_types': [
        'mind_map',
        'flowchart',
        'decision_tree',
        'chart'
    ],
    
    # Export settings
    'export_formats': [
        'markdown',
        'google_docs',
        'json',
        'prompt_blocks'
    ],
    
    # AI prompt settings
    'target_ai': 'gpt-4'                      # Target AI platform
}
```

---

## 📤 Output Structure

Default output structure for processed documents:

```
output/
├── document_name/
│   ├── document_name_markdown.md          # Enhanced markdown
│   ├── document_name_google_docs.txt      # Google Docs ready
│   ├── document_name_json.json            # Structured data
│   ├── document_name_prompt_blocks.json   # AI prompts
│   ├── visualizations/
│   │   ├── document_name_viz_1.md         # Mind map (Mermaid)
│   │   ├── document_name_viz_1.html       # Mind map (HTML)
│   │   ├── document_name_viz_2.md         # Flowchart (Mermaid)
│   │   └── document_name_viz_3.md         # Decision tree
│   └── compiled/
│       └── document_name_compiled.json     # ULSG compiled system
```

---

## 🎯 Use Cases

### 1. Knowledge Base Creation
Process multiple documents into a searchable, structured knowledge base.

### 2. AI Training Data
Extract and structure content for AI model training or fine-tuning.

### 3. Documentation Generation
Convert technical specs into clean, formatted documentation.

### 4. Content Migration
Migrate content between platforms (Word → Google Docs, PDF → Markdown, etc.)

### 5. Automated Analysis
Extract insights and generate reports from document collections.

### 6. Prompt Engineering
Generate optimized prompts for various AI platforms from source documents.

### 7. Workflow Visualization
Create visual representations of processes and decision flows.

---

## 🔬 Advanced Features

### Custom Domain Detection

```python
from ULSG.core.advanced_ingestion import AdvancedIngestionEngine, Domain

engine = AdvancedIngestionEngine()
doc = engine.ingest_file("document.md")

# Override domain if auto-detection is incorrect
doc.metadata.domain = Domain.DATA_SCIENCE
```

### Custom Extraction Rules

```python
# Customize what gets extracted
engine = AdvancedIngestionEngine(config={
    'extract_tables': True,
    'extract_code': True,
    'extract_images': False,
    'preserve_formatting': True
})
```

### Integration with ULSG Compilation

```python
# Enable full ULSG compilation
engine = UMISEngine(config={
    'enable_compilation': True,
    'compilation': {
        'enable_gap_detection': True,
        'enable_adversarial_testing': True
    }
})

result = engine.process_document("spec.md", compile_logic=True)

if result.compiled_system:
    print(f"Compiled {len(result.compiled_system['algorithms'])} algorithms")
    print(f"Generated {len(result.compiled_system['schemas'])} schemas")
```

---

## 📖 API Reference

### Main Classes

#### `UMISEngine`
Main engine for document processing.

**Methods**:
- `process_document(file_path, compile_logic=False)` - Process single document
- `process_batch(file_paths, compile_logic=False)` - Process multiple documents
- `export_all(result, output_dir)` - Export all formats
- `generate_prompt_blocks(result, target_ai)` - Generate AI prompts
- `set_template_style(style)` - Set export template
- `print_summary(result)` - Print processing summary

#### `AdvancedIngestionEngine`
File ingestion and content extraction.

**Methods**:
- `ingest_file(file_path)` - Ingest single file
- `ingest_batch(file_paths)` - Ingest multiple files

#### `GoogleDocsExporter`
Export to various formats.

**Methods**:
- `export_to_google_docs(doc, output_path)` - Google Docs format
- `export_to_markdown(doc, output_path)` - Enhanced markdown
- `export_to_json(doc, output_path)` - Structured JSON

#### `VisualizationGenerator`
Generate visualizations.

**Methods**:
- `generate_mind_map(doc, focus)` - Mind map
- `generate_flowchart(doc, workflow_type)` - Flowchart
- `generate_decision_tree(doc, domain)` - Decision tree
- `generate_chart_data(doc, chart_type)` - Chart data

---

## 🚦 Best Practices

1. **Choose Appropriate Template** - Use domain-specific templates for best results
2. **Enable Domain Detection** - Auto-detection works well for most documents
3. **Customize Chunk Size** - Adjust based on document complexity
4. **Use Batch Processing** - More efficient for multiple files
5. **Generate Visualizations** - Helps understand document structure
6. **Review Outputs** - Check warnings and errors in processing summary
7. **Optimize for Target AI** - Use target_ai parameter for platform-specific prompts

---

## 🔍 Troubleshooting

### Issue: PDF Not Loading
- Install `PyMuPDF` or `pdfplumber`
- Enable OCR for scanned PDFs: `config['enable_ocr'] = True`

### Issue: Incorrect Domain Detection
- Manually override: `doc.metadata.domain = Domain.YOUR_DOMAIN`
- Or disable auto-detection: `config['enable_domain_detection'] = False`

### Issue: Visualization Not Generating
- Check that content has sufficient structure
- Try different visualization types
- Review warnings in processing summary

### Issue: Export Formatting Issues
- Try different template styles
- Adjust chunk_size in configuration
- Use Google Docs format for maximum compatibility

---

## 📚 Examples

See comprehensive examples in `examples/umis_examples.py`:
- Basic document processing
- Batch processing
- Domain-specific workflows (Data Science, Art, Construction, Health)
- Custom configurations
- Visualization generation
- AI prompt generation
- Full end-to-end pipeline

---

## 🎉 Summary

UMIS™ transforms ULSG into a universal document processing system capable of:
- ✅ Ingesting ANY file format
- ✅ Extracting structured schemas
- ✅ Detecting domains automatically
- ✅ Generating visualizations
- ✅ Creating AI-ready prompts
- ✅ Exporting to multiple formats
- ✅ Compiling logic with ULSG
- ✅ Processing batches efficiently

**Start using UMIS™ today to unlock the full potential of your documents!**
