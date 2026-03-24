#!/usr/bin/env python3
"""
Production RAG Ingestor - Auto-run script
Automatically processes new PDFs with incremental tracking
"""

import sys
import os
from pathlib import Path

# Add quivr_rag to path
sys.path.insert(0, str(Path(__file__).parent))

from production_rag_pipeline import ProductionRAGPipeline, console
from rich.panel import Panel

if __name__ == "__main__":
    console.print(Panel(
        "[bold blue]🧠 Veritaxis Production RAG Ingestor[/bold blue]\n"
        "[cyan]Incremental PDF Processing with JSON Tracking[/cyan]\n\n"
        "Stack: FAISS + HuggingFace Embeddings + Ollama LLM\n"
        "[bold green]100% Local - Zero API Costs![/bold green]\n"
        "✅ Only processes new/changed PDFs\n"
        "✅ Logs all processing in processing_log.json",
        title="🚀 Production Ingestor",
        border_style="blue"
    ))
    
    console.print("\n[cyan]Checking Ollama connection...[/cyan]")
    
    try:
        # Configuration
        pdf_directory = os.environ.get("PDF_DIR", r"S:\veritaxis (final)\raw_pdf")
        batch_size = int(os.environ.get("BATCH_SIZE", "10"))
        vectorstore_path = os.environ.get("VECTORSTORE_PATH", "veritaxis_vectorstore")
        log_path = os.environ.get("LOG_PATH", "processing_log.json")
        force_reprocess = os.environ.get("FORCE_REPROCESS", "false").lower() == "true"
        
        # Initialize pipeline
        pipeline = ProductionRAGPipeline(
            ollama_model="mistral:latest",
            embedding_model="all-MiniLM-L6-v2",
            chunk_size=1000,
            chunk_overlap=200,
            log_path=log_path
        )
        
        console.print()
        console.print(f"[bold cyan]Configuration:[/bold cyan]")
        console.print(f"  PDF Directory: {pdf_directory}")
        console.print(f"  Batch Size: {batch_size}")
        console.print(f"  Vectorstore Path: {vectorstore_path}")
        console.print(f"  Processing Log: {log_path}")
        console.print(f"  Force Reprocess: {force_reprocess}")
        console.print()
        
        # Process PDFs (incremental)
        pipeline.process_pdf_directory(
            pdf_dir=pdf_directory,
            batch_size=batch_size,
            save_vectorstore=True,
            vectorstore_path=vectorstore_path,
            force_reprocess=force_reprocess
        )
        
        # Ask if user wants to chat
        console.print()
        start_chat = console.input("[bold cyan]Start interactive chat? (Y/n):[/bold cyan] ").strip().lower()
        
        if start_chat != 'n':
            pipeline.interactive_chat()
        
        console.print("\n[bold green]✅ Pipeline completed successfully![/bold green]")
        sys.exit(0)
        
    except KeyboardInterrupt:
        console.print("\n\n[bold yellow]⚠️  Pipeline interrupted by user[/bold yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n❌ [bold red]Fatal error: {str(e)}[/bold red]")
        import traceback
        console.print(f"[dim]{traceback.format_exc()}[/dim]")
        sys.exit(1)
