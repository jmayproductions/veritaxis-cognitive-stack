# UMIS™ Quick Reference Card

## 🚀 One-Line Processing

```python
from ULSG.core.umis_integration import ingest_and_process
result = ingest_and_process("file.pdf", "./output")
```

---

## 📁 Supported Formats

| Format | Extension | Features |
|--------|-----------|----------|
| PDF | .pdf | Text extraction, OCR fallback, tables |
| Word | .docx | Structure, formatting, tables |
| Text | .txt | Encoding detection |
| Markdown | .md | Full syntax, code, tables |
| CSV | .csv | Auto-table formatting |
| HTML | .html | Text extraction, boilerplate removal |
| EPUB | .epub | Chapter structure |
| Jupyter | .ipynb | Code + markdown cells |
| JSONL | .jsonl | Dataset format |

---

## 🎯 Domain Types

- `DATA_SCIENCE` - Datasets, code, algorithms
- `ART` - Creative, visual, design
- `CONSTRUCTION` - Engineering, specs, safety
- `HEALTH` - Medical, clinical, protocols
- `TECHNICAL` - Documentation, APIs
- `BUSINESS` - Reports, proposals
- `GENERAL` - Default for all others

---

## 📤 Export Formats

```python
config = {
    'export_formats': [
        'markdown',       # Enhanced .md with prompts
        'google_docs',    # Clean .txt for Google Docs
        'json',           # Structured schemas
        'prompt_blocks'   # AI-ready prompts
    ]
}
```

---

## 📊 Visualization Types

```python
config = {
    'visualization_types': [
        'mind_map',      # Concept relationships
        'flowchart',     # Process workflows
        'decision_tree', # Conditional logic
        'chart'          # Data visualization
    ]
}
```

---

## 🤖 AI Platforms

```python
# Generate prompts for:
target_ai = 'gpt-4'         # GPT-4, GPT-3.5
target_ai = 'midjourney'    # Midjourney image gen
target_ai = 'claude'        # Claude (Anthropic)
```

---

## 🎨 Template Styles

```python
from ULSG.core.google_docs_exporter import TemplateStyle

engine.set_template_style(TemplateStyle.ACADEMIC)
engine.set_template_style(TemplateStyle.TECHNICAL)
engine.set_template_style(TemplateStyle.CREATIVE)
engine.set_template_style(TemplateStyle.DATA_SCIENCE)
engine.set_template_style(TemplateStyle.CONSTRUCTION)
engine.set_template_style(TemplateStyle.HEALTH)
```

---

## ⚙️ Quick Configurations

### Minimal (Fast)
```python
config = {
    'enable_visualization': False,
    'export_formats': ['markdown']
}
```

### Standard (Balanced)
```python
config = {
    'enable_visualization': True,
    'visualization_types': ['mind_map', 'flowchart'],
    'export_formats': ['markdown', 'google_docs', 'json']
}
```

### Maximum (Everything)
```python
config = {
    'ingestion': {
        'enable_ocr': True,
        'enable_domain_detection': True
    },
    'enable_compilation': True,
    'enable_visualization': True,
    'visualization_types': ['mind_map', 'flowchart', 'decision_tree'],
    'export_formats': ['markdown', 'google_docs', 'json', 'prompt_blocks'],
    'target_ai': 'gpt-4'
}
```

---

## 🔄 Batch Processing

```python
from ULSG.core.umis_integration import batch_ingest_and_process

results = batch_ingest_and_process(
    file_paths=['doc1.pdf', 'doc2.md', 'data.csv'],
    output_dir='./output',
    **config
)
```

---

## 🎛️ Full Control

```python
from ULSG.core.umis_integration import UMISEngine

engine = UMISEngine(config)
result = engine.process_document("file.pdf")
exported = engine.export_all(result, "./output")
engine.print_summary(result)
```

---

## 📊 Check Results

```python
# Processing info
print(f"Domain: {result.ingested_doc.metadata.domain.value}")
print(f"Schemas: {len(result.ingested_doc.schemas)}")
print(f"Time: {result.processing_time:.2f}s")

# Visualizations
print(f"Visualizations: {len(result.visualizations)}")

# Exports
for format_name in result.exports.keys():
    print(f"Exported: {format_name}")

# Full summary
engine.print_summary(result)
```

---

## 🎨 Generate Visualizations Only

```python
from ULSG.core.visualization import VisualizationGenerator, MermaidExporter
from ULSG.core.advanced_ingestion import AdvancedIngestionEngine

engine = AdvancedIngestionEngine()
doc = engine.ingest_file("file.md")

viz_gen = VisualizationGenerator()
mind_map = viz_gen.generate_mind_map(doc)
flowchart = viz_gen.generate_flowchart(doc)

exporter = MermaidExporter()
exporter.export_visualization(mind_map, "mindmap.html", "html")
exporter.export_visualization(flowchart, "flow.md", "markdown")
```

---

## 🤖 Generate AI Prompts Only

```python
from ULSG.core.google_docs_exporter import PromptBlockGenerator
from ULSG.core.advanced_ingestion import AdvancedIngestionEngine

engine = AdvancedIngestionEngine()
doc = engine.ingest_file("file.md")

prompt_gen = PromptBlockGenerator()

gpt4_prompts = prompt_gen.generate_prompt_blocks(doc, "gpt-4")
mj_prompts = prompt_gen.generate_prompt_blocks(doc, "midjourney")
claude_prompts = prompt_gen.generate_prompt_blocks(doc, "claude")
```

---

## 📂 Output Structure

```
output/
├── filename_markdown.md
├── filename_google_docs.txt
├── filename_json.json
├── filename_prompt_blocks.json
└── visualizations/
    ├── filename_viz_1.md      # Mind map
    ├── filename_viz_1.html    # Mind map (HTML)
    ├── filename_viz_2.md      # Flowchart
    └── filename_viz_3.md      # Decision tree
```

---

## 🐛 Common Issues

**PDF not loading?**
```bash
pip install PyMuPDF pdfplumber
```

**DOCX not working?**
```bash
pip install python-docx
```

**HTML parsing fails?**
```bash
pip install beautifulsoup4 lxml
```

**Need OCR?**
```bash
pip install pytesseract
# Also install Tesseract: https://github.com/tesseract-ocr/tesseract
```

---

## 📚 Documentation

- **Quick Start**: See above ⬆️
- **Full Guide**: [UMIS_GUIDE.md](UMIS_GUIDE.md)
- **Examples**: [examples/umis_examples.py](examples/umis_examples.py)
- **Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **Summary**: [UMIS_INTEGRATION_SUMMARY.md](UMIS_INTEGRATION_SUMMARY.md)

---

## 💡 Tips

1. Use domain-specific templates for best formatting
2. Enable domain detection for automatic optimization
3. Generate visualizations to understand structure
4. Batch process for efficiency with multiple files
5. Check processing summary for warnings
6. Use appropriate AI target for prompt generation
7. Export to multiple formats for flexibility

---

## ✅ Quick Checklist

- [ ] Install optional dependencies (if needed)
- [ ] Choose appropriate config
- [ ] Select template style
- [ ] Process document(s)
- [ ] Review output
- [ ] Export visualizations
- [ ] Generate AI prompts
- [ ] Check processing summary

---

**Need Help?** See [UMIS_GUIDE.md](UMIS_GUIDE.md) for complete documentation.
