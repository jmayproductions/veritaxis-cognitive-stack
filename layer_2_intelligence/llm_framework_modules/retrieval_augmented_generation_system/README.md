# Veritaxis Production RAG Ingestor

## Overview
Production-grade RAG pipeline with incremental processing and JSON-based tracking. Only processes new or changed PDFs.

## Features
- ✅ **Incremental Processing**: Automatically skips already-processed PDFs
- ✅ **JSON Logging**: Tracks all processed files in `processing_log.json`
- ✅ **MD5 Hash Verification**: Detects changed files for reprocessing
- ✅ **100% Local**: Zero API costs (HuggingFace embeddings + Ollama)
- ✅ **Batch Progress**: Real-time visualization of processing
- ✅ **Error Recovery**: Logs failures, continues processing
- ✅ **Persistent Storage**: FAISS vectorstore saved to disk

## Quick Start

### First Run (Process All PDFs)
```bash
cd "S:\veritaxis (final)"
.\quivr_venv\Scripts\activate
python quivr_rag\run_production_rag.py
```

### Subsequent Runs (Only New PDFs)
Just run the same command - it automatically detects and skips processed files!

```bash
python quivr_rag\run_production_rag.py
```

## Configuration

Set environment variables before running:

```powershell
# PDF source directory
$env:PDF_DIR = "S:\veritaxis (final)\raw_pdf"

# Batch size for processing
$env:BATCH_SIZE = "10"

# Vectorstore save location
$env:VECTORSTORE_PATH = "veritaxis_vectorstore"

# Processing log location
$env:LOG_PATH = "processing_log.json"

# Force reprocess all files (ignore log)
$env:FORCE_REPROCESS = "false"

# Run pipeline
python quivr_rag\run_production_rag.py
```

## Processing Log Format

`processing_log.json` tracks:

```json
{
  "version": "1.0",
  "created": "2025-11-08T10:30:00",
  "last_updated": "2025-11-08T11:45:00",
  "total_processed": 1253,
  "processed_files": {
    "S:\\path\\to\\file.pdf": {
      "filename": "file.pdf",
      "hash": "abc123...",
      "processed_date": "2025-11-08T10:35:00",
      "chunks": 847,
      "success": true,
      "error": null,
      "size_bytes": 1048576
    }
  },
  "processing_runs": [
    {
      "run_id": "20251108_103000",
      "start_time": "2025-11-08T10:30:00",
      "end_time": "2025-11-08T11:45:00",
      "total_files": 1253,
      "processed": 1250,
      "skipped": 0,
      "errors": 3
    }
  ]
}
```

## Use Cases

### Daily Incremental Updates
Add new PDFs to `raw_pdf` folder and run:
```bash
python quivr_rag\run_production_rag.py
```
Only new files will be processed!

### Full Reprocessing
Force reprocess all PDFs:
```bash
$env:FORCE_REPROCESS = "true"
python quivr_rag\run_production_rag.py
```

### Production Automation
Schedule with Windows Task Scheduler:
```powershell
# Create scheduled task
$action = New-ScheduledTaskAction -Execute "powershell.exe" `
    -Argument "-File S:\veritaxis (final)\run_daily_ingest.ps1"

$trigger = New-ScheduledTaskTrigger -Daily -At 2am

Register-ScheduledTask -Action $action -Trigger $trigger `
    -TaskName "Veritaxis RAG Daily Ingest" `
    -Description "Process new PDFs daily"
```

## Chat Interface

After processing, start interactive chat:
```
Start interactive chat? (Y/n): y

💬 Chat Ready
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🧠 Production RAG Chat Interface

LLM: mistral:latest (Ollama - local)
Embeddings: all-MiniLM-L6-v2 (HuggingFace)
Documents Indexed: 1253 files, 1,012,309 chunks

Commands:
  • Type your question
  • 'stats' - Show processing statistics
  • 'debug' - Show last retrieval sources
  • 'quit' - Exit

❓ You: What are the main themes in these documents?
```

## Architecture

```
production_rag_pipeline.py    # Core library with incremental logic
├── ProductionRAGPipeline     # Main pipeline class
└── ProcessingLog             # JSON tracking system

run_production_rag.py         # Auto-run ingestor script

processing_log.json           # Persistent processing state
veritaxis_vectorstore/        # FAISS index on disk
```

## Performance

- **First Run**: ~30-60 minutes for 1,253 PDFs
- **Incremental**: Seconds (only new files processed)
- **Memory**: ~2-4GB during embedding creation
- **Disk**: ~500MB for vectorstore + 100KB log file

## Troubleshooting

### "Vectorstore not found"
First run - normal. Vectorstore created automatically.

### "All PDFs already processed"
Everything up-to-date! Add new PDFs or use `FORCE_REPROCESS=true`.

### "Ollama connection failed"
Start Ollama: `ollama serve`

### Reset Everything
```powershell
Remove-Item processing_log.json
Remove-Item -Recurse veritaxis_vectorstore
python quivr_rag\run_production_rag.py
```

## Files Created

- `processing_log.json` - Processing history and file hashes
- `veritaxis_vectorstore/` - FAISS vector index
- `veritaxis_vectorstore/index.faiss` - Vector embeddings
- `veritaxis_vectorstore/index.pkl` - Document metadata

## Next Steps

1. **Automated Scheduling**: Set up Windows Task Scheduler
2. **API Endpoint**: Wrap in FastAPI for web access
3. **Multi-directory Support**: Process multiple PDF sources
4. **Email Notifications**: Alert on completion/errors
5. **Web Dashboard**: Visualize processing stats

---

**Status**: Production Ready ✅  
**Zero API Costs**: 100% Local Processing  
**Incremental**: Only New Files Processed  
