# Veritaxis RAG System

A production-ready Retrieval-Augmented Generation (RAG) system with incremental processing, local embeddings, and Ollama LLM integration.

## Features

- ✅ **Incremental Processing**: JSON-based tracking with MD5 hashing - only processes new/changed PDFs
- ✅ **100% Local**: HuggingFace embeddings (all-MiniLM-L6-v2) + Ollama LLM (mistral:latest)
- ✅ **Zero API Costs**: No OpenAI or cloud dependencies
- ✅ **Fast Vector Search**: FAISS CPU vectorstore with 1M+ chunk support
- ✅ **Batch Progress Tracking**: Real-time visualization with Rich library
- ✅ **Crash Recovery**: Auto-save processing log every 10 files
- ✅ **Production Ready**: Complete error handling, statistics, and interactive chat

## System Requirements

- **Python**: 3.11+ (tested on 3.11.9)
- **RAM**: 8GB minimum (16GB+ recommended for large datasets)
- **Disk**: ~2GB for embeddings model + vectorstore size
- **Ollama**: Install from https://ollama.ai

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Install Ollama Models

```bash
# Install Mistral (default LLM)
ollama pull mistral

# Or choose another model:
ollama pull llama3.1
ollama pull qwen2.5
```

### 3. Configure Environment (Optional)

Create `.env` file to customize settings:

```env
# PDF source directory (default: raw_pdf in parent directory)
PDF_DIR=S:\veritaxis (final)\raw_pdf

# Batch size for processing (default: 10)
BATCH_SIZE=10

# Vectorstore path (default: veritaxis_vectorstore)
VECTORSTORE_PATH=veritaxis_vectorstore

# Processing log path (default: processing_log.json)
LOG_PATH=processing_log.json

# Force reprocessing all files (default: false)
FORCE_REPROCESS=false
```

### 4. Run the System

```bash
# Auto-run with defaults
python run_production_rag.py

# Or use the pipeline directly
python production_rag_pipeline.py
```

## First Run vs Subsequent Runs

### First Run
- Processes all PDFs in the source directory
- Extracts text and creates chunks (1000 chars, 200 overlap)
- Generates embeddings in batches of 1000 chunks
- Creates `processing_log.json` with MD5 hashes
- Saves vectorstore to disk
- **Time**: ~10-60 minutes depending on dataset size

### Subsequent Runs
- Loads existing `processing_log.json`
- Checks MD5 hashes for all PDFs
- **Skips unchanged files** (instant)
- Only processes new/modified PDFs
- Updates vectorstore incrementally
- **Time**: Seconds (if no new files)

## Interactive Chat

After processing completes, enter the interactive chat interface:

```
You: What is the main topic discussed?
Assistant: [AI response based on your documents]

You: stats
[Displays processing statistics]

You: debug
[Shows vectorstore info and system details]

You: quit
[Exits chat]
```

## Processing Log Format

`processing_log.json` tracks all processed files:

```json
{
  "version": "1.0",
  "created": "2025-11-08T21:08:24",
  "last_updated": "2025-11-08T21:17:35",
  "total_processed": 1253,
  "processed_files": {
    "path/to/file.pdf": {
      "filename": "file.pdf",
      "hash": "md5_hash_string",
      "processed_date": "2025-11-08T21:08:37",
      "chunks": 847,
      "success": true,
      "error": null,
      "size_bytes": 1048576
    }
  },
  "processing_runs": [
    {
      "run_id": "20251108_210829",
      "start_time": "2025-11-08T21:08:29",
      "total_files": 1253,
      "processed": 1253,
      "skipped": 0,
      "errors": 0,
      "end_time": "2025-11-08T21:17:35"
    }
  ]
}
```

## Architecture

### Components

1. **ProcessingLog Class** (`production_rag_pipeline.py`)
   - MD5 hash-based file tracking
   - JSON persistence with auto-save
   - Run statistics and history

2. **ProductionRAGPipeline Class** (`production_rag_pipeline.py`)
   - HuggingFace embeddings (sentence-transformers)
   - Ollama LLM integration (ChatOllama)
   - FAISS vectorstore with incremental updates
   - Rich progress visualization
   - Interactive chat interface

3. **Auto-run Wrapper** (`run_production_rag.py`)
   - Environment variable configuration
   - Automatic pipeline execution
   - Error handling and logging

### Data Flow

```
PDFs → PyMuPDF → Text Chunks → HuggingFace Embeddings → FAISS Vectorstore
                                                              ↓
                                                    Query → Ollama LLM → Answer
```

## Customization

### Change Embedding Model

Edit `production_rag_pipeline.py`:

```python
self.embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-mpnet-base-v2"  # More accurate but slower
)
```

### Change LLM Model

Edit `production_rag_pipeline.py`:

```python
self.llm = ChatOllama(
    model="llama3.1",  # or "qwen2.5", "mixtral", etc.
    temperature=0
)
```

### Adjust Chunk Size

Edit `production_rag_pipeline.py`:

```python
self.text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1500,     # Larger chunks (default: 1000)
    chunk_overlap=300    # More overlap (default: 200)
)
```

## Troubleshooting

### "Cannot connect to Ollama"
```bash
# Check Ollama is running
ollama list

# Start Ollama service (should auto-start)
ollama serve
```

### "Out of memory during embedding"
- Reduce `BATCH_SIZE` in `.env` (default: 10)
- Use smaller embedding model
- Process fewer files at once

### "PDF extraction errors"
- Some PDFs may be corrupted (logged but skipped)
- Check `processing_log.json` for `"error": "message"`
- MuPDF warnings are usually non-fatal

### Force Reprocess All Files
```bash
# Set environment variable
$env:FORCE_REPROCESS="true"
python run_production_rag.py

# Or delete the log
Remove-Item processing_log.json
python run_production_rag.py
```

## Performance Metrics (Example Dataset)

- **Dataset**: 1,253 PDFs
- **Total Chunks**: 1,012,309
- **Extraction Time**: ~9 minutes (PyMuPDF)
- **Embedding Time**: ~45 minutes (HuggingFace all-MiniLM-L6-v2)
- **Vectorstore Size**: 1.5GB (FAISS index)
- **Query Time**: <1 second per query

## Production Deployment

### Scheduled Updates

**Windows Task Scheduler**:
```powershell
# Create scheduled task to check for new PDFs daily
schtasks /create /tn "Veritaxis RAG Update" /tr "powershell.exe -File C:\path\to\run_rag.ps1" /sc daily /st 02:00
```

**Linux Cron**:
```bash
# Add to crontab: daily at 2 AM
0 2 * * * cd /path/to/veritaxis_rag_system && /path/to/venv/bin/python run_production_rag.py
```

### API Server (Optional)

Integrate with FastAPI for web access:

```python
from fastapi import FastAPI
from production_rag_pipeline import ProductionRAGPipeline

app = FastAPI()
pipeline = ProductionRAGPipeline()

@app.post("/query")
def query(question: str):
    result = pipeline.qa_chain.invoke({"query": question})
    return {"answer": result["result"]}
```

## License

This RAG system is built with open-source components:
- LangChain (MIT)
- FAISS (MIT)
- Sentence-Transformers (Apache 2.0)
- PyMuPDF (AGPL)

## Support

For issues or questions, check:
1. This README's Troubleshooting section
2. Processing log errors: `processing_log.json`
3. LangChain documentation: https://python.langchain.com
4. Ollama models: https://ollama.ai/library

---

**Built for**: Veritaxis Knowledge Management System  
**Version**: 1.0  
**Last Updated**: November 8, 2025
