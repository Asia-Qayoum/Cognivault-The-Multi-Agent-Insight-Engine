"""
FastAPI Backend Entry Point
CogniVault: The Multi-Agent Insight Engine API
"""

import warnings
# Suppress deprecation warnings from langchain_community
warnings.filterwarnings("ignore", category=DeprecationWarning)
warnings.filterwarnings("ignore", message=".*__modify_schema__.*")
warnings.filterwarnings("ignore", message=".*pydantic.*")

from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import os
from pathlib import Path
from datetime import datetime
import uvicorn

from backend.config import settings
from backend.services.document_processor import DocumentProcessor
from backend.services.embedding_service import EmbeddingService
from backend.services.vector_db import VectorDB
from backend.services.memory_service import MemoryService
from backend.agents.orchestrator import AgentOrchestrator
from pydantic import BaseModel


# Initialize FastAPI app
app = FastAPI(
    title="CogniVault API",
    description="Multi-Agent Insight Engine API for document ingestion, semantic search, and intelligent querying",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services (singleton pattern)
vector_db = None
embedding_service = None
document_processor = None
memory_service = None
orchestrator = None


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    global vector_db, embedding_service, document_processor, memory_service, orchestrator
    
    # Validate settings before starting
    from backend.config import validate_settings
    validate_settings()
    
    # Create necessary directories
    import os
    Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
    Path(settings.vector_db_path).mkdir(parents=True, exist_ok=True)
    Path(os.path.join(".", "database", "memories")).mkdir(parents=True, exist_ok=True)
    
    # Initialize services
    vector_db = VectorDB()
    embedding_service = EmbeddingService()
    document_processor = DocumentProcessor()
    memory_service = MemoryService()
    orchestrator = AgentOrchestrator(vector_db, embedding_service)
    
    print("✅ Services initialized successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    print("Shutting down...")


# Pydantic models for request/response
class QueryRequest(BaseModel):
    query: str
    session_id: Optional[str] = None
    agents: Optional[List[str]] = None  # ['research', 'summarization', 'critique']


class QueryResponse(BaseModel):
    response: str
    session_id: str
    confidence_score: float
    agents_used: List[str]
    sources: Optional[List[dict]] = None


class UploadResponse(BaseModel):
    message: str
    file_name: str
    chunks_processed: int
    vector_db_stats: dict


class URLRequest(BaseModel):
    url: str


# API Endpoints

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "CogniVault: The Multi-Agent Insight Engine API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "/docs": "API documentation",
            "/api/upload": "Upload documents",
            "/api/upload-url": "Upload from URL",
            "/api/query": "Query with multi-agent system",
            "/api/stats": "Get vector database statistics"
        }
    }


@app.post("/api/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload and process a document (PDF, TXT, DOCX).
    
    Args:
        file: Uploaded file
        
    Returns:
        Upload confirmation with processing details
    """
    try:
        # Validate file size
        file_content = await file.read()
        if len(file_content) > settings.max_file_size:
            raise HTTPException(status_code=400, detail="File too large")
        
        # Save file temporarily
        file_path = Path(settings.upload_dir) / file.filename
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Process document
        doc_data = document_processor.process_file(str(file_path))
        
        # Generate embeddings
        chunks_with_embeddings = embedding_service.embed_chunks(doc_data['chunks'])
        
        # Add to vector database
        vector_db.add_documents(chunks_with_embeddings, doc_data['metadata'])
        
        # Get stats
        stats = vector_db.get_stats()
        
        return UploadResponse(
            message="Document processed and added to knowledge base",
            file_name=file.filename,
            chunks_processed=len(chunks_with_embeddings),
            vector_db_stats=stats
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")
    finally:
        # Cleanup temp file
        if 'file_path' in locals() and file_path.exists():
            file_path.unlink()


@app.post("/api/upload-url", response_model=UploadResponse)
async def upload_from_url(request: URLRequest):
    """
    Process a document from a URL.
    
    Args:
        request: URLRequest with url field
        
    Returns:
        Upload confirmation with processing details
    """
    try:
        # Process URL
        doc_data = document_processor.process_url(request.url)
        
        # Generate embeddings
        chunks_with_embeddings = embedding_service.embed_chunks(doc_data['chunks'])
        
        # Add to vector database
        vector_db.add_documents(chunks_with_embeddings, doc_data['metadata'])
        
        # Get stats
        stats = vector_db.get_stats()
        
        return UploadResponse(
            message="URL processed and added to knowledge base",
            file_name=request.url,
            chunks_processed=len(chunks_with_embeddings),
            vector_db_stats=stats
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing URL: {str(e)}")


@app.post("/api/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    """
    Query the knowledge base using the multi-agent system.
    
    Args:
        request: QueryRequest with query, optional session_id and agents
        
    Returns:
        Combined response from multi-agent system
    """
    try:
        # Get or create memory
        session_id = request.session_id or f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        memory = memory_service.get_or_create_memory(session_id)
        
        # Process query with orchestrator
        result = orchestrator.process_query(
            request.query,
            memory,
            agents_to_use=request.agents
        )
        
        # Save memory
        memory_service.save_memory(memory)
        
        # Extract sources from research agent
        sources = None
        if 'research' in result.get('agent_results', {}):
            sources = result['agent_results']['research'].get('sources', [])
        
        return QueryResponse(
            response=result.get('final_response', ''),
            session_id=memory.session_id,
            confidence_score=result.get('confidence_score', 0.0),
            agents_used=result.get('agents_used', []),
            sources=sources
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")


@app.get("/api/stats")
async def get_stats():
    """Get vector database statistics."""
    try:
        stats = vector_db.get_stats()
        return {
            "vector_db": stats,
            "memory_sessions": len(memory_service.active_memories)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting stats: {str(e)}")


@app.delete("/api/clear")
async def clear_database():
    """Clear the vector database (use with caution)."""
    try:
        vector_db.clear()
        return {"message": "Vector database cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error clearing database: {str(e)}")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )

