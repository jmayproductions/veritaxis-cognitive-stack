#!/usr/bin/env python3
"""
Veritaxis Production RAG API Server
FastAPI wrapper for production_rag_pipeline.py
Integrates with LLMCopilot.tsx frontend
"""

import os
import sys
from pathlib import Path
from typing import Optional, List, Dict, Any
import asyncio
import json
from datetime import datetime

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel
from enum import Enum
from dotenv import load_dotenv

# Import production RAG
from production_rag_pipeline import ProductionRAGPipeline, console
from rich.panel import Panel

load_dotenv()

# Initialize FastAPI
app = FastAPI(
    title="Veritaxis Production RAG API",
    description="Production RAG with FAISS + HuggingFace + Ollama",
    version="1.0.0"
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global RAG pipeline (lazy loaded)
_pipeline: Optional[ProductionRAGPipeline] = None

# Request Models
class ChatMode(str, Enum):
    SIMPLE = "simple"
    RAG_ENHANCED = "rag_enhanced"
    ANALYTICAL = "analytical"
    FORENSIC = "forensic"
    CODE = "code"
    RESEARCH = "research"

class ChatRequest(BaseModel):
    message: str
    mode: str = "rag_enhanced"
    enable_rag: bool = True
    enable_analysis: bool = False
    temperature: float = 0.7
    model: str = "mistral:latest"
    session_id: Optional[str] = None

class RAGSearchRequest(BaseModel):
    query: str
    top_k: int = 5
    min_score: float = 0.5

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: Optional[str] = None

# Initialize Pipeline
def get_pipeline() -> ProductionRAGPipeline:
    """Lazy load the RAG pipeline"""
    global _pipeline
    
    if _pipeline is None:
        console.print("[cyan]Initializing Production RAG Pipeline...[/cyan]")
        
        vectorstore_path = os.getenv("VECTORSTORE_PATH", "veritaxis_vectorstore")
        ollama_model = os.getenv("OLLAMA_MODEL", "mistral:latest")
        embedding_model = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        
        _pipeline = ProductionRAGPipeline(
            ollama_model=ollama_model,
            embedding_model=embedding_model,
            chunk_size=1000,
            chunk_overlap=200
        )
        
        # Load existing vectorstore
        if Path(vectorstore_path).exists():
            _pipeline.load_vectorstore(vectorstore_path)
            console.print(f"[green]✅ Vectorstore loaded from {vectorstore_path}[/green]")
        else:
            raise Exception(f"Vectorstore not found at {vectorstore_path}. Run run_production_rag.py first!")
    
    return _pipeline

# Health Check
@app.get("/health")
async def health_check():
    """Check if RAG system is ready"""
    
    try:
        pipeline = get_pipeline()
        log_stats = pipeline.processing_log.get_stats()
        
        return {
            "status": "healthy",
            "rag_system": "production",
            "vectorstore": "loaded",
            "total_documents": log_stats['total_files'],
            "total_chunks": log_stats['total_chunks'],
            "ollama_model": pipeline.ollama_model,
            "embedding_model": pipeline.embedding_model,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )

# RAG Search Only
@app.post("/api/rag/search")
async def rag_search(request: RAGSearchRequest):
    """Search knowledge base without LLM generation"""
    
    try:
        pipeline = get_pipeline()
        
        if not pipeline.vectorstore:
            raise HTTPException(status_code=503, detail="Vectorstore not initialized")
        
        # Search vectorstore
        docs = pipeline.vectorstore.similarity_search(
            request.query,
            k=request.top_k
        )
        
        results = []
        for doc in docs:
            results.append({
                "content": doc.page_content,
                "filename": doc.metadata.get('filename', 'unknown'),
                "page": doc.metadata.get('page', 'unknown'),
                "chunk_id": doc.metadata.get('chunk_id', None)
            })
        
        return {
            "query": request.query,
            "results": results,
            "count": len(results)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Non-Streaming Chat
@app.post("/api/chat/message")
async def chat_message(request: ChatRequest):
    """Non-streaming chat endpoint"""
    
    try:
        pipeline = get_pipeline()
        
        # If RAG disabled, direct LLM call
        if not request.enable_rag:
            response = pipeline.llm.invoke(request.message)
            return {
                "answer": response,
                "mode": request.mode,
                "sources": [],
                "rag_enabled": False
            }
        
        # RAG-enhanced response
        result = pipeline.ask(
            question=request.message,
            show_sources=True
        )
        
        return {
            "answer": result['answer'],
            "sources": result.get('sources', []),
            "mode": request.mode,
            "rag_enabled": True,
            "metadata": {
                "model": pipeline.ollama_model,
                "timestamp": datetime.now().isoformat()
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Streaming Chat (SSE)
@app.post("/api/chat/stream")
async def chat_stream(request: ChatRequest):
    """Streaming chat with Server-Sent Events (SSE)"""
    
    async def event_generator():
        try:
            pipeline = get_pipeline()
            
            # If RAG disabled, stream LLM response directly
            if not request.enable_rag:
                response = pipeline.llm.invoke(request.message)
                
                # Stream word by word
                words = response.split()
                for word in words:
                    yield f"data: {json.dumps({'delta': word + ' ', 'type': 'content'})}\n\n"
                    await asyncio.sleep(0.05)  # Simulate streaming
                
                yield f"data: {json.dumps({'done': True})}\n\n"
                return
            
            # RAG-enhanced response
            # First, get sources
            docs = pipeline.vectorstore.similarity_search(request.message, k=4)
            sources = []
            for doc in docs:
                sources.append({
                    "filename": doc.metadata.get('filename', 'unknown'),
                    "page": doc.metadata.get('page', 'unknown'),
                    "content": doc.page_content[:200] + "..."
                })
            
            # Send sources first
            yield f"data: {json.dumps({'sources': sources, 'type': 'sources'})}\n\n"
            
            # Get answer
            result = pipeline.ask(request.message, show_sources=False)
            answer = result['answer']
            
            # Stream answer word by word
            words = answer.split()
            for word in words:
                yield f"data: {json.dumps({'delta': word + ' ', 'type': 'content'})}\n\n"
                await asyncio.sleep(0.05)  # Smooth streaming
            
            # Final done signal with metadata
            yield f"data: {json.dumps({
                'done': True,
                'metadata': {
                    'sources_count': len(sources),
                    'model': pipeline.ollama_model,
                    'timestamp': datetime.now().isoformat()
                }
            })}\n\n"
        
        except Exception as e:
            error_msg = str(e)
            console.print(f"[red]Error in streaming: {error_msg}[/red]")
            yield f"data: {json.dumps({'error': error_msg})}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )

# API Info
@app.get("/")
async def root():
    """API information"""
    return {
        "name": "Veritaxis Production RAG API",
        "version": "1.0.0",
        "system": "FAISS + HuggingFace + Ollama",
        "endpoints": {
            "health": "GET /health",
            "chat_stream": "POST /api/chat/stream",
            "chat_message": "POST /api/chat/message",
            "rag_search": "POST /api/rag/search"
        },
        "docs": "/docs",
        "status": "running"
    }

# Startup
@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    console.print(Panel(
        "[bold green]🚀 Veritaxis Production RAG API Starting...[/bold green]\n\n"
        "System: FAISS + HuggingFace + Ollama\n"
        "Location: veritaxis_rag_system/\n"
        "[bold]100% Local - Zero API Costs![/bold]",
        title="Production RAG API",
        border_style="green"
    ))
    
    try:
        # Pre-load pipeline
        pipeline = get_pipeline()
        stats = pipeline.processing_log.get_stats()
        
        console.print(f"\n[green]✅ RAG System Ready![/green]")
        console.print(f"   Documents: {stats['total_files']:,}")
        console.print(f"   Chunks: {stats['total_chunks']:,}")
        console.print(f"   Model: {pipeline.ollama_model}")
        console.print()
    except Exception as e:
        console.print(f"\n[red]❌ Failed to initialize RAG: {e}[/red]")
        console.print("[yellow]Run 'python run_production_rag.py' first to build vectorstore![/yellow]\n")

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("API_PORT", "8001"))
    host = os.getenv("API_HOST", "0.0.0.0")
    
    console.print(f"\n[bold cyan]Starting API server on http://{host}:{port}[/bold cyan]")
    console.print(f"[dim]API docs at http://{host}:{port}/docs[/dim]\n")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )
