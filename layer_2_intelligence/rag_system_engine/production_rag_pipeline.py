#!/usr/bin/env python3
"""
Production RAG Pipeline with Incremental Processing
Tracks processed PDFs in JSON log and only ingests new documents
"""

import os
import sys
from pathlib import Path
from typing import List, Optional, Dict, Any, Set
import time
import json
from datetime import datetime
from dotenv import load_dotenv
import hashlib

# Load environment
load_dotenv()

# Rich for visualization
from rich.console import Console
from rich.progress import (
    Progress, 
    SpinnerColumn, 
    TextColumn, 
    BarColumn, 
    TimeElapsedColumn, 
    TimeRemainingColumn,
    MofNCompleteColumn
)
from rich.panel import Panel
from rich.layout import Layout
from rich.live import Live
from rich.table import Table
from rich import box

# LangChain components
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.chat_models import ChatOllama
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# PDF processing
import pymupdf

console = Console()


class ProcessingLog:
    """Track processed PDFs with JSON logging"""
    
    def __init__(self, log_path: str = "processing_log.json"):
        self.log_path = Path(log_path)
        self.log_data = self._load_log()
    
    def _load_log(self) -> Dict[str, Any]:
        """Load existing processing log"""
        if self.log_path.exists():
            try:
                with open(self.log_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                console.print(f"[yellow]Warning: Could not load log file: {e}[/yellow]")
                return self._create_new_log()
        else:
            return self._create_new_log()
    
    def _create_new_log(self) -> Dict[str, Any]:
        """Create new log structure"""
        return {
            "version": "1.0",
            "created": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "total_processed": 0,
            "processed_files": {},
            "processing_runs": []
        }
    
    def _file_hash(self, file_path: Path) -> str:
        """Generate hash of file for change detection"""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, "rb") as f:
                # Read in chunks to handle large files
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception:
            # If can't read file, use size+mtime as fallback
            stat = file_path.stat()
            return hashlib.md5(f"{stat.st_size}:{stat.st_mtime}".encode()).hexdigest()
    
    def is_processed(self, file_path: Path) -> bool:
        """Check if file has been processed"""
        file_key = str(file_path.absolute())
        
        if file_key not in self.log_data["processed_files"]:
            return False
        
        # Check if file has changed since last processing
        current_hash = self._file_hash(file_path)
        stored_hash = self.log_data["processed_files"][file_key].get("hash")
        
        return current_hash == stored_hash
    
    def mark_processed(self, file_path: Path, chunks: int, success: bool = True, error: str = None):
        """Mark file as processed"""
        file_key = str(file_path.absolute())
        
        self.log_data["processed_files"][file_key] = {
            "filename": file_path.name,
            "hash": self._file_hash(file_path),
            "processed_date": datetime.now().isoformat(),
            "chunks": chunks,
            "success": success,
            "error": error,
            "size_bytes": file_path.stat().st_size
        }
    
    def start_run(self, total_files: int) -> str:
        """Start new processing run"""
        run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        run_data = {
            "run_id": run_id,
            "start_time": datetime.now().isoformat(),
            "total_files": total_files,
            "processed": 0,
            "skipped": 0,
            "errors": 0
        }
        self.log_data["processing_runs"].append(run_data)
        return run_id
    
    def update_run(self, processed: int = 0, skipped: int = 0, errors: int = 0):
        """Update current run statistics"""
        if self.log_data["processing_runs"]:
            current_run = self.log_data["processing_runs"][-1]
            current_run["processed"] += processed
            current_run["skipped"] += skipped
            current_run["errors"] += errors
            current_run["end_time"] = datetime.now().isoformat()
    
    def save(self):
        """Save log to disk"""
        self.log_data["last_updated"] = datetime.now().isoformat()
        self.log_data["total_processed"] = len([
            f for f in self.log_data["processed_files"].values() 
            if f.get("success", False)
        ])
        
        try:
            with open(self.log_path, 'w', encoding='utf-8') as f:
                json.dump(self.log_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            console.print(f"[red]Error saving log: {e}[/red]")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get processing statistics"""
        total_files = len(self.log_data["processed_files"])
        successful = len([f for f in self.log_data["processed_files"].values() if f.get("success", False)])
        failed = total_files - successful
        
        total_chunks = sum(
            f.get("chunks", 0) 
            for f in self.log_data["processed_files"].values() 
            if f.get("success", False)
        )
        
        return {
            "total_files": total_files,
            "successful": successful,
            "failed": failed,
            "total_chunks": total_chunks,
            "runs": len(self.log_data["processing_runs"])
        }


class ProductionRAGPipeline:
    """
    Production RAG pipeline with incremental processing
    
    Components:
    - Vector Store: FAISS
    - Embeddings: HuggingFace local models (zero cost)
    - LLM: Ollama (local, zero cost)
    - PDF Parser: PyMuPDF (fast, reliable)
    - Processing Log: JSON tracking for incremental updates
    """
    
    def __init__(
        self, 
        ollama_model: str = "mistral:latest",
        embedding_model: str = "all-MiniLM-L6-v2",
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        log_path: str = "processing_log.json"
    ):
        """Initialize production RAG pipeline"""
        self.console = Console()
        
        # Configuration
        self.ollama_model = ollama_model
        self.embedding_model = embedding_model
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # Processing log
        self.processing_log = ProcessingLog(log_path)
        
        # Initialize components
        self.console.print("[cyan]Initializing RAG components...[/cyan]")
        
        # Embeddings (HuggingFace - local, free)
        self.console.print(f"[yellow]Loading embedding model: {self.embedding_model}...[/yellow]")
        self.embeddings = HuggingFaceEmbeddings(
            model_name=self.embedding_model,
            model_kwargs={'device': 'cpu'},  # Use 'cuda' if you have GPU
            encode_kwargs={'normalize_embeddings': True}
        )
        self.console.print(f"✅ [green]Embeddings:[/green] HuggingFace {self.embedding_model} (local)")
        
        # LLM (Ollama - local)
        try:
            self.llm = ChatOllama(
                model=self.ollama_model,
                temperature=0.7,
            )
            # Test connection
            self.llm.invoke("test")
            self.console.print(f"✅ [green]LLM:[/green] Ollama {self.ollama_model}")
        except Exception as e:
            self.console.print(f"[red]❌ Ollama connection failed: {e}[/red]")
            self.console.print("[yellow]Is Ollama running? Try: ollama serve[/yellow]")
            raise
        
        # Text splitter
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        self.console.print(f"✅ [green]Text Splitter:[/green] {chunk_size} chars, {chunk_overlap} overlap")
        
        # Vector store
        self.vectorstore: Optional[FAISS] = None
        
        # Statistics
        self.stats = {
            'total_files': 0,
            'new_files': 0,
            'skipped_files': 0,
            'processed': 0,
            'errors': 0,
            'total_chunks': 0,
            'start_time': None,
            'current_file': '',
            'error_list': []
        }
    
    def extract_pdf_text(self, pdf_path: Path) -> List[Document]:
        """Extract text from PDF using PyMuPDF"""
        documents = []
        
        try:
            pdf = pymupdf.open(pdf_path)
            
            for page_num in range(len(pdf)):
                page = pdf[page_num]
                text = page.get_text()
                
                if text.strip():
                    doc = Document(
                        page_content=text,
                        metadata={
                            'source': str(pdf_path),
                            'page': page_num + 1,
                            'total_pages': len(pdf),
                            'filename': pdf_path.name
                        }
                    )
                    documents.append(doc)
            
            pdf.close()
            return documents
            
        except Exception as e:
            raise Exception(f"Failed to extract text from {pdf_path.name}: {e}")
    
    def get_new_pdfs(self, pdf_dir: str) -> tuple[List[Path], List[Path]]:
        """Get new and skipped PDF files"""
        pdf_path = Path(pdf_dir)
        if not pdf_path.exists():
            raise FileNotFoundError(f"Directory not found: {pdf_dir}")
        
        all_pdfs = sorted(pdf_path.glob("*.pdf"))
        if not all_pdfs:
            raise ValueError(f"No PDF files found in {pdf_dir}")
        
        new_pdfs = []
        skipped_pdfs = []
        
        for pdf in all_pdfs:
            if self.processing_log.is_processed(pdf):
                skipped_pdfs.append(pdf)
            else:
                new_pdfs.append(pdf)
        
        return new_pdfs, skipped_pdfs
    
    def process_pdf_directory(
        self, 
        pdf_dir: str, 
        batch_size: int = 10,
        save_vectorstore: bool = True,
        vectorstore_path: str = "veritaxis_vectorstore",
        force_reprocess: bool = False
    ) -> None:
        """Process PDFs with incremental updates"""
        
        # Get new and existing PDFs
        if force_reprocess:
            pdf_path = Path(pdf_dir)
            all_pdfs = sorted(pdf_path.glob("*.pdf"))
            new_pdfs = all_pdfs
            skipped_pdfs = []
        else:
            new_pdfs, skipped_pdfs = self.get_new_pdfs(pdf_dir)
        
        self.stats['total_files'] = len(new_pdfs) + len(skipped_pdfs)
        self.stats['new_files'] = len(new_pdfs)
        self.stats['skipped_files'] = len(skipped_pdfs)
        self.stats['start_time'] = time.time()
        
        # Start processing run
        run_id = self.processing_log.start_run(len(new_pdfs))
        
        self.console.print(Panel(
            f"📚 [bold cyan]Total PDFs:[/bold cyan] {self.stats['total_files']}\n"
            f"🆕 [bold green]New to process:[/bold green] {len(new_pdfs)}\n"
            f"⏭️  [bold yellow]Already processed:[/bold yellow] {len(skipped_pdfs)}\n"
            f"📁 Directory: {pdf_dir}\n"
            f"📦 Batch size: {batch_size} files\n"
            f"🔄 Run ID: {run_id}",
            title="🚀 Incremental Processing",
            border_style="blue"
        ))
        
        if len(new_pdfs) == 0:
            self.console.print(Panel(
                "[bold green]✅ All PDFs already processed![/bold green]\n\n"
                "No new files to ingest. Use force_reprocess=True to reprocess all files.",
                title="📋 Up to Date",
                border_style="green"
            ))
            return
        
        # Load existing vectorstore if it exists
        vectorstore_path_obj = Path(vectorstore_path)
        if vectorstore_path_obj.exists() and not force_reprocess:
            try:
                self.console.print(f"[cyan]Loading existing vectorstore from {vectorstore_path}...[/cyan]")
                self.vectorstore = FAISS.load_local(
                    str(vectorstore_path_obj),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                self.console.print(f"✅ [green]Existing vectorstore loaded[/green]")
            except Exception as e:
                self.console.print(f"[yellow]Could not load existing vectorstore: {e}[/yellow]")
                self.console.print("[yellow]Will create new vectorstore[/yellow]")
        
        # Process new PDFs
        progress = Progress(
            SpinnerColumn(),
            TextColumn("[bold blue]{task.description}"),
            BarColumn(bar_width=40),
            MofNCompleteColumn(),
            TextColumn("•"),
            TimeElapsedColumn(),
            TextColumn("•"),
            TimeRemainingColumn(),
            console=self.console
        )
        
        layout = Layout()
        layout.split_column(
            Layout(name="progress", size=8),
            Layout(name="stats", size=14)
        )
        
        all_documents = []
        
        with Live(layout, console=self.console, refresh_per_second=4):
            with progress:
                overall_task = progress.add_task(
                    "[cyan]Processing New PDFs", 
                    total=len(new_pdfs)
                )
                
                layout["progress"].update(Panel(progress, title="📈 Progress", border_style="blue"))
                
                # Process in batches
                for i in range(0, len(new_pdfs), batch_size):
                    batch = new_pdfs[i:i + batch_size]
                    batch_num = (i // batch_size) + 1
                    total_batches = (len(new_pdfs) + batch_size - 1) // batch_size
                    
                    batch_task = progress.add_task(
                        f"[green]Batch {batch_num}/{total_batches}",
                        total=len(batch)
                    )
                    
                    for pdf_file in batch:
                        self.stats['current_file'] = pdf_file.name
                        
                        try:
                            # Extract text
                            docs = self.extract_pdf_text(pdf_file)
                            
                            # Split into chunks
                            chunks = self.text_splitter.split_documents(docs)
                            all_documents.extend(chunks)
                            
                            # Mark as processed
                            self.processing_log.mark_processed(pdf_file, len(chunks), success=True)
                            self.processing_log.update_run(processed=1)
                            
                            self.stats['processed'] += 1
                            self.stats['total_chunks'] += len(chunks)
                            
                        except Exception as e:
                            error_msg = str(e)
                            self.stats['errors'] += 1
                            self.stats['error_list'].append(f"{pdf_file.name}: {error_msg}")
                            
                            # Mark as failed
                            self.processing_log.mark_processed(pdf_file, 0, success=False, error=error_msg)
                            self.processing_log.update_run(errors=1)
                        
                        progress.advance(batch_task, 1)
                        progress.advance(overall_task, 1)
                        
                        # Update stats display
                        layout["stats"].update(Panel(
                            self.create_stats_table(),
                            border_style="green"
                        ))
                        
                        # Save log periodically (every 10 files)
                        if self.stats['processed'] % 10 == 0:
                            self.processing_log.save()
                    
                    progress.remove_task(batch_task)
        
        # Save final log
        self.processing_log.save()
        
        # Build/update vectorstore with progress
        if all_documents:
            self.console.print(f"\n[cyan]Updating vectorstore with {len(all_documents)} new chunks...[/cyan]")
            
            batch_size_embed = 1000
            total_batches = (len(all_documents) + batch_size_embed - 1) // batch_size_embed
            
            self.console.print(f"[yellow]Processing {total_batches} embedding batches of {batch_size_embed} chunks each[/yellow]")
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[bold blue]{task.description}"),
                BarColumn(bar_width=40),
                MofNCompleteColumn(),
                TextColumn("•"),
                TimeElapsedColumn(),
                TextColumn("•"),
                TimeRemainingColumn(),
                console=self.console
            ) as progress:
                embed_task = progress.add_task(
                    "[green]Creating embeddings",
                    total=total_batches
                )
                
                for i in range(0, len(all_documents), batch_size_embed):
                    batch = all_documents[i:i + batch_size_embed]
                    batch_num = (i // batch_size_embed) + 1
                    
                    progress.update(embed_task, description=f"[green]Batch {batch_num}/{total_batches}")
                    
                    if self.vectorstore is None:
                        # Create initial vectorstore
                        self.vectorstore = FAISS.from_documents(
                            documents=batch,
                            embedding=self.embeddings
                        )
                    else:
                        # Add to existing vectorstore
                        self.vectorstore.add_documents(batch)
                    
                    progress.advance(embed_task, 1)
            
            self.console.print(f"✅ [green]Vectorstore updated with {len(all_documents)} new chunks[/green]")
            
            # Save vectorstore
            if save_vectorstore:
                save_path = Path(vectorstore_path)
                self.vectorstore.save_local(str(save_path))
                self.console.print(f"💾 [green]Vectorstore saved to: {save_path.absolute()}[/green]")
        
        # Final summary
        self.print_final_summary()
    
    def create_stats_table(self) -> Table:
        """Create real-time statistics table"""
        table = Table(title="📊 Processing Statistics", box=box.ROUNDED)
        table.add_column("Metric", style="cyan", width=22)
        table.add_column("Value", style="magenta", width=40)
        
        elapsed = 0
        rate = 0
        
        if self.stats['start_time']:
            elapsed = time.time() - self.stats['start_time']
            if elapsed > 0:
                rate = self.stats['processed'] / elapsed
        
        log_stats = self.processing_log.get_stats()
        
        table.add_row("Total PDFs", str(self.stats['total_files']))
        table.add_row("New Files", str(self.stats['new_files']))
        table.add_row("Already Processed", f"[yellow]{self.stats['skipped_files']}[/yellow]")
        table.add_row("Processed This Run", f"{self.stats['processed']}/{self.stats['new_files']}")
        table.add_row("Failed", str(self.stats['errors']))
        table.add_row("New Chunks", str(self.stats['total_chunks']))
        table.add_row("Success Rate", f"{(self.stats['processed'] / max(1, self.stats['new_files']) * 100):.1f}%")
        table.add_row("Processing Rate", f"{rate:.2f} files/sec")
        table.add_row("Elapsed Time", f"{elapsed:.1f}s")
        table.add_row("", "")
        table.add_row("[bold]Historical Stats[/bold]", "")
        table.add_row("Total Ever Processed", f"[green]{log_stats['total_files']}[/green]")
        table.add_row("Total Chunks Indexed", f"[green]{log_stats['total_chunks']:,}[/green]")
        
        return table
    
    def print_final_summary(self):
        """Print final processing summary"""
        elapsed = time.time() - self.stats['start_time']
        success_rate = (self.stats['processed'] / self.stats['new_files'] * 100) if self.stats['new_files'] > 0 else 100
        
        log_stats = self.processing_log.get_stats()
        
        summary = Panel(
            f"[bold green]✅ Processing Complete![/bold green]\n\n"
            f"📊 [bold]This Run:[/bold]\n"
            f"   • New Files Processed: {self.stats['processed']}/{self.stats['new_files']}\n"
            f"   • Skipped (Already Done): {self.stats['skipped_files']}\n"
            f"   • Failed: {self.stats['errors']}\n"
            f"   • New Chunks Added: {self.stats['total_chunks']:,}\n"
            f"   • Success Rate: {success_rate:.1f}%\n"
            f"   • Total Time: {elapsed:.1f}s\n"
            f"   • Average Rate: {self.stats['processed'] / elapsed:.2f} files/sec\n\n"
            f"📈 [bold]Overall Stats:[/bold]\n"
            f"   • Total Files Ever Processed: {log_stats['total_files']}\n"
            f"   • Total Chunks in Index: {log_stats['total_chunks']:,}\n"
            f"   • Processing Runs: {log_stats['runs']}\n\n"
            f"🧠 [bold]RAG System Ready![/bold] Vectorstore is up-to-date.",
            title="🎉 Incremental Processing Summary",
            border_style="green"
        )
        
        self.console.print(summary)
        
        # Show errors if any
        if self.stats['error_list']:
            self.console.print(f"\n[bold yellow]⚠️  Errors encountered ({len(self.stats['error_list'])}):[/bold yellow]")
            for i, error in enumerate(self.stats['error_list'][:10], 1):
                self.console.print(f"  {i}. {error}")
            if len(self.stats['error_list']) > 10:
                self.console.print(f"  ... and {len(self.stats['error_list']) - 10} more errors")
    
    def load_vectorstore(self, vectorstore_path: str) -> None:
        """Load existing vectorstore from disk"""
        self.console.print(f"[cyan]Loading vectorstore from {vectorstore_path}...[/cyan]")
        
        try:
            self.vectorstore = FAISS.load_local(
                vectorstore_path,
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            self.console.print(f"✅ [green]Vectorstore loaded successfully[/green]")
        except Exception as e:
            raise Exception(f"Failed to load vectorstore: {e}")
    
    def build_rag_chain(self):
        """Build the RAG chain for Q&A"""
        if not self.vectorstore:
            raise ValueError("Vectorstore not initialized!")
        
        retriever = self.vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 4}
        )
        
        template = """You are a helpful AI assistant. Use the following context to answer the question.
If you cannot find the answer in the context, say "I don't have enough information to answer that question."

Context:
{context}

Question: {question}

Answer:"""
        
        prompt = ChatPromptTemplate.from_template(template)
        
        def format_docs(docs):
            return "\n\n".join(doc.page_content for doc in docs)
        
        chain = (
            {"context": retriever | format_docs, "question": RunnablePassthrough()}
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        return chain, retriever
    
    def ask(self, question: str, show_sources: bool = True) -> Dict[str, Any]:
        """Ask a question to the RAG system"""
        if not self.vectorstore:
            raise ValueError("Vectorstore not initialized!")
        
        chain, retriever = self.build_rag_chain()
        answer = chain.invoke(question)
        
        result = {"answer": answer}
        
        if show_sources:
            source_docs = retriever.invoke(question)
            sources = []
            for doc in source_docs:
                sources.append({
                    'filename': doc.metadata.get('filename', 'unknown'),
                    'page': doc.metadata.get('page', 'unknown'),
                    'content': doc.page_content[:200] + "..."
                })
            result['sources'] = sources
        
        return result
    
    def interactive_chat(self) -> None:
        """Interactive chat interface"""
        if not self.vectorstore:
            self.console.print("❌ [bold red]Vectorstore not loaded![/bold red]")
            return
        
        log_stats = self.processing_log.get_stats()
        
        self.console.print(Panel(
            f"[bold cyan]🧠 Production RAG Chat Interface[/bold cyan]\n\n"
            f"LLM: {self.ollama_model} (Ollama - local)\n"
            f"Embeddings: {self.embedding_model} (HuggingFace - local)\n"
            f"Vector Store: FAISS\n"
            f"Documents Indexed: {log_stats['total_files']} files, {log_stats['total_chunks']:,} chunks\n"
            f"[bold green]100% Local - Zero API Costs![/bold green]\n\n"
            "[dim]Commands:[/dim]\n"
            "  • Type your question and press Enter\n"
            "  • Type 'quit', 'exit', or 'q' to exit\n"
            "  • Type 'stats' to see processing statistics\n"
            "  • Type 'debug' to see last retrieval details\n"
            "  • Press Ctrl+C to interrupt",
            title="💬 Chat Ready",
            border_style="cyan"
        ))
        
        question_count = 0
        last_sources = []
        
        while True:
            try:
                question = self.console.input("\n[bold cyan]❓ You:[/bold cyan] ")
                
                if question.lower().strip() in ['quit', 'exit', 'q']:
                    self.console.print("\n👋 [bold green]Goodbye![/bold green]")
                    break
                
                if question.lower().strip() == 'stats':
                    stats = self.processing_log.get_stats()
                    self.console.print(Panel(
                        f"[bold]Processing Statistics:[/bold]\n\n"
                        f"Total Files Processed: {stats['total_files']}\n"
                        f"Successful: {stats['successful']}\n"
                        f"Failed: {stats['failed']}\n"
                        f"Total Chunks: {stats['total_chunks']:,}\n"
                        f"Processing Runs: {stats['runs']}",
                        title="📊 Stats",
                        border_style="blue"
                    ))
                    continue
                
                if question.lower().strip() == 'debug':
                    if last_sources:
                        self.console.print("\n[bold]📚 Last Retrieval Sources:[/bold]")
                        for i, src in enumerate(last_sources, 1):
                            self.console.print(f"\n[cyan]{i}. {src['filename']} (page {src['page']})[/cyan]")
                            self.console.print(f"[dim]{src['content']}[/dim]")
                    else:
                        self.console.print("[yellow]No previous question to debug[/yellow]")
                    continue
                
                if not question.strip():
                    continue
                
                question_count += 1
                
                with self.console.status(f"[bold blue]🤔 Thinking... (Question #{question_count})[/bold blue]"):
                    result = self.ask(question, show_sources=True)
                
                answer_panel = Panel(
                    f"{result['answer']}",
                    title=f"[bold green]🤖 Answer #{question_count}[/bold green]",
                    border_style="green"
                )
                self.console.print(answer_panel)
                
                last_sources = result.get('sources', [])
                if last_sources:
                    source_names = [f"{s['filename']} (p{s['page']})" for s in last_sources[:3]]
                    self.console.print(f"[dim]📚 Sources: {', '.join(source_names)}[/dim]")
                    self.console.print("[dim]Type 'stats' or 'debug' for more info[/dim]")
                
            except KeyboardInterrupt:
                self.console.print("\n\n👋 [bold green]Goodbye![/bold green]")
                break
            except Exception as e:
                self.console.print(f"\n❌ [bold red]Error: {str(e)}[/bold red]")
                import traceback
                self.console.print(f"[dim]{traceback.format_exc()}[/dim]")


if __name__ == "__main__":
    console.print("This is the production RAG library module.")
    console.print("Use run_production_rag.py to execute the pipeline.")
