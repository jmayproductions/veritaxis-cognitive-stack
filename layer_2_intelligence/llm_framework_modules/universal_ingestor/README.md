# 🚀 Universal Ingestor

**Production-ready, modular ingestion pipeline for documents, images, videos, and multimedia content with AI enrichment, OCR, and vector search capabilities.**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## ✨ Features

### 🔍 **Comprehensive File Discovery**
- Recursive scanning with 77GB+ dataset support
- Intelligent deduplication (content hash, fuzzy hash)
- File type detection and metadata extraction
- Progress tracking with checkpointing

### 📄 **Multi-Format Processing**
- **Documents**: PDF, TXT, MD, DOCX, RTF, HTML
- **Images**: PNG, JPG, GIF, WebP, TIFF, BMP
- **Videos**: MP4, AVI, MOV, WebM, MKV
- **Code**: Python, JavaScript, Java, C++, SQL, etc.
- **Data**: JSON, CSV, XML, YAML

### 🔧 **Advanced Preprocessing**
- **Images**: De-skew, de-noise, auto-rotate, contrast enhancement
- **Videos**: Frame extraction, keyframe detection, deduplication
- **Audio**: Feature extraction, transcription ready
- Format standardization and quality optimization

### 👁️ **OCR & Text Extraction**
- **Tesseract OCR** with hardware acceleration
- **PaddleOCR** with GPU support
- Table detection and extraction (CSV/JSON output)
- Code block recognition with syntax highlighting
- Confidence scoring and error handling

### 🤖 **AI Enrichment**
- **NER**: People, organizations, locations, dates
- **Language Detection**: Auto-translate to English
- **Keyphrase Extraction**: TF-IDF, TextRank, YAKE
- **Image Analysis**: Object detection, captioning
- **Topic Modeling**: LDA, NMF clustering

### 🛡️ **Safety & Governance**
- **PII/PHI Detection**: Emails, SSNs, phone numbers
- **Content Filtering**: NSFW, toxicity detection
- **Copyright Detection**: Watermarks, proprietary content
- **Audit Trails**: Complete processing logs

### 📊 **Vector Storage**
- **FAISS**: High-performance similarity search
- **Sentence Transformers**: State-of-the-art embeddings
- **MongoDB/SQLite**: Metadata and structured storage
- Configurable chunking strategies

### ⚡ **Performance & Scalability**
- Parallel processing with configurable workers
- GPU acceleration where applicable
- Memory-efficient processing with checkpointing
- Live progress tracking and system monitoring

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────┐    ┌─────────────────┐
│   Discovery     │───▶│ Preprocessing │───▶│   OCR & AI      │
│   • File scan   │    │ • De-skew     │    │ • Tesseract     │
│   • Dedup       │    │ • Denoise     │    │ • PaddleOCR     │
│   • Metadata    │    │ • Enhance     │    │ • NER/Topics    │
└─────────────────┘    └──────────────┘    └─────────────────┘
                                                     │
┌─────────────────┐    ┌──────────────┐    ┌─────────────────┐
│     Storage     │◀───│    Safety    │◀───│   Vectorization │
│   • FAISS       │    │ • PII detect │    │ • Embeddings    │
│   • MongoDB     │    │ • Content    │    │ • Chunking      │
│   • Files       │    │   filter     │    │ • Similarity    │
└─────────────────┘    └──────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/your-org/universal-ingestor.git
cd universal-ingestor

# Install with Poetry (recommended)
poetry install

# Or with pip
pip install -r requirements.txt
```

### 2. System Dependencies

**Windows:**
```powershell
# Install Tesseract OCR
choco install tesseract

# Or download from: https://github.com/UB-Mannheim/tesseract/wiki
```

**Linux:**
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-eng

# CentOS/RHEL
sudo yum install epel-release
sudo yum install tesseract tesseract-langpack-eng
```

**macOS:**
```bash
brew install tesseract
```

### 3. Basic Usage

```bash
# Quick start with default settings
python ingest.py --input ./documents

# Fast mode for large datasets
python ingest.py --input ./data --mode fast --workers 8

# Full processing with all AI features
python ingest.py --input ./documents --mode full

# Resume interrupted processing
python ingest.py --resume

# Discovery only (no processing)
python ingest.py --discover-only --input ./large_dataset
```

### 4. Configuration

Copy and customize the configuration:

```bash
cp config.yaml my_config.yaml
python ingest.py --config my_config.yaml --input ./documents
```

## 📖 Processing Modes

### 🏃 **Fast Mode**
- Tesseract OCR only
- No AI enrichment
- Minimal preprocessing
- ~50-100 files/minute

### ⚖️ **Balanced Mode** (Default)
- Basic AI features
- Standard preprocessing
- Good quality/speed tradeoff
- ~20-40 files/minute

### 🎯 **Full Mode**
- All features enabled
- Maximum quality
- Complete AI enrichment
- ~5-15 files/minute

### 🎬 **Frame Sparse Mode**
- Optimized for videos
- Sparse frame sampling
- Duplicate frame removal
- ~1-5 videos/minute

## 🔧 Configuration Guide

### Input/Output Settings

```yaml
input:
  base_path: "./input_data"
  include_patterns:
    - "**/*.pdf"
    - "**/*.png"
    - "**/*.jpg"
  max_file_size: 524288000  # 500MB
  min_file_size: 100

output:
  base_path: "./output"
  text_format: "txt"        # txt, json, jsonl
  metadata_format: "json"   # json, csv, parquet
```

### OCR Configuration

```yaml
ocr:
  primary_engine: "tesseract"    # tesseract, paddleocr
  fallback_engine: "paddleocr"
  
  tesseract:
    path: "C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
    language: "eng"
    min_confidence: 30
  
  table_extraction:
    enabled: true
    output_format: "csv"         # csv, json, html
```

### AI Enrichment

```yaml
ai_enrichment:
  enabled: true
  
  ner:
    enabled: true
    extract_entities: ["PERSON", "ORG", "DATE"]
  
  image_analysis:
    object_detection: true
    captioning: true
    nsfw_detection: true
```

### Performance Tuning

```yaml
processing:
  max_workers: 4
  chunk_size: 100
  use_gpu: true
  gpu_batch_size: 32
  
  # Memory management
  max_memory_usage: 0.8
  garbage_collect_interval: 1000
```

## 📊 Output Structure

```
output/
├── vectors/
│   ├── faiss_index.bin         # FAISS vector index
│   └── embeddings.npy          # Raw embeddings
├── metadata/
│   ├── file_catalog.json       # Complete file inventory
│   ├── documents.db            # SQLite metadata database
│   └── processing_stats.json   # Processing statistics
├── extracted_text/
│   ├── pdf_text/              # Extracted PDF text
│   ├── ocr_text/              # OCR results
│   └── code_text/             # Source code content
├── extracted_images/
│   ├── pdf_images/            # Images from PDFs
│   └── video_frames/          # Video frame extracts
├── logs/
│   └── ingestion_YYYYMMDD_HHMMSS.log
└── checkpoints/
    └── ingestion_checkpoint.json
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=ingestor --cov=loaders --cov=preprocessing

# Test specific modules
pytest tests/test_discovery.py
pytest tests/test_ocr.py
pytest tests/test_preprocessing.py

# Performance benchmarks
pytest tests/test_performance.py -v
```

## 🔍 Monitoring & Debugging

### System Statistics

```bash
python ingest.py --stats
```

### Configuration Validation

```bash
python ingest.py --validate-config
```

### Log Analysis

```bash
# Real-time log monitoring
tail -f output/logs/ingestion_*.log

# Error analysis
grep "ERROR" output/logs/ingestion_*.log

# Performance metrics
grep "Processing rate" output/logs/ingestion_*.log
```

## 🎯 Use Cases

### 📚 **Document Management**
```bash
# Ingest legal documents with full AI analysis
python ingest.py --input ./legal_docs --mode full

# Fast document catalog for compliance
python ingest.py --input ./contracts --mode fast --discover-only
```

### 🖼️ **Image Processing**
```bash
# Process photos with OCR and object detection
python ingest.py --input ./photos --mode balanced

# Extract text from screenshots and diagrams
python ingest.py --input ./screenshots --mode full
```

### 🎬 **Video Content**
```bash
# Extract frames and analyze video content
python ingest.py --input ./videos --mode frame_sparse

# Process tutorial videos with frame analysis
python ingest.py --input ./tutorials --mode full
```

### 💻 **Code Analysis**
```bash
# Index source code repositories
python ingest.py --input ./codebase --mode fast

# Full analysis with documentation extraction
python ingest.py --input ./project --mode balanced
```

## 🚀 Performance Tips

### 🏃 **Speed Optimization**
- Use `--mode fast` for large datasets
- Increase `--workers` based on CPU cores
- Enable GPU acceleration in config
- Use SSD storage for output directory

### 💾 **Memory Management**
- Adjust `max_memory_usage` in config
- Enable checkpointing for large jobs
- Use `chunk_size` to control batch processing
- Monitor with `--stats` command

### 🎯 **Quality vs Speed**
- Use `full` mode for critical documents
- Enable table extraction for structured data
- Configure confidence thresholds appropriately
- Review failed files in checkpoint data

## 🔧 Development

### Setting up Development Environment

```bash
# Install development dependencies
poetry install --with dev

# Setup pre-commit hooks
pre-commit install

# Run code formatting
black .
isort .

# Run type checking
mypy ingestor/ loaders/ preprocessing/
```

### Adding New File Types

1. Create loader in `loaders/` directory
2. Extend `LoaderManager` registration
3. Add preprocessing support if needed
4. Update configuration schema
5. Add tests

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Support

- **Documentation**: [GitHub Wiki](https://github.com/your-org/universal-ingestor/wiki)
- **Issues**: [GitHub Issues](https://github.com/your-org/universal-ingestor/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/universal-ingestor/discussions)

## 🙏 Acknowledgments

- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) for text recognition
- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) for advanced OCR
- [Sentence Transformers](https://www.sbert.net/) for embeddings
- [FAISS](https://github.com/facebookresearch/faiss) for vector search
- [LangChain](https://python.langchain.com/) for document processing
- [Rich](https://github.com/Textualize/rich) for beautiful terminal output

---

⭐ **Star this repo if you find it useful!** ⭐