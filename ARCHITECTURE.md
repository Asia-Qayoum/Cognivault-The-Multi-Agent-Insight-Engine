# CogniVault Architecture Documentation

## System Architecture

### High-Level Overview

The Multi-Agent AI Knowledge Companion is built on a modular, service-oriented architecture that separates concerns across multiple layers:

1. **Frontend Layer**: Streamlit web interface
2. **API Layer**: FastAPI REST API
3. **Service Layer**: Document processing, embeddings, vector DB, memory
4. **Agent Layer**: LangChain-based multi-agent system
5. **Storage Layer**: Vector database (FAISS/Chroma) and JSON-based memory

### Component Details

#### 1. Document Ingestion Pipeline

```
User Upload (PDF/TXT/DOCX/URL)
    ↓
DocumentProcessor
    ├── Extract text content
    ├── Chunk text (1000 tokens, 200 overlap)
    └── Generate metadata
    ↓
EmbeddingService (Jina API)
    ├── Generate embeddings (768-dim vectors)
    └── Batch processing (10 docs/batch)
    ↓
VectorDB (FAISS/Chroma)
    ├── Store embeddings
    ├── Store metadata
    └── Index for fast retrieval
```

#### 2. Multi-Agent System

```
User Query
    ↓
AgentOrchestrator
    ↓
    ├── Research Agent
    │   ├── Search vector DB (semantic search)
    │   ├── Retrieve top-k documents
    │   └── Optional: Web search (Google)
    │
    ├── Summarization Agent
    │   ├── Condense content
    │   ├── Preserve key facts
    │   └── Add citations
    │
    └── Critique Agent
        ├── Evaluate bias
        ├── Check logical consistency
        └── Identify gaps
    ↓
Combined Response
```

#### 3. Conversation Flow

```
Session Start
    ↓
ConversationMemory created
    ↓
User Query → Memory.add_message('user', query)
    ↓
AgentOrchestrator.process_query()
    ├── Research Agent → Memory.add_message('assistant', output, 'Research Agent')
    ├── Summarization Agent → Memory.add_message('assistant', output, 'Summarization Agent')
    └── Critique Agent → Memory.add_message('assistant', output, 'Critique Agent')
    ↓
Combined Response → Memory.add_message('assistant', final_response, 'System')
    ↓
MemoryService.save_memory() → JSON file
```

## Data Flow

### Query Processing Flow

1. **User submits query** via Streamlit frontend
2. **Frontend** sends POST request to `/api/query`
3. **FastAPI backend** receives query and session_id
4. **MemoryService** retrieves or creates ConversationMemory
5. **AgentOrchestrator** coordinates agent execution:
   - Research Agent searches vector DB
   - Summarization Agent processes findings
   - Critique Agent evaluates content
6. **Results combined** into coherent response
7. **Response returned** to frontend with sources and confidence score
8. **Memory persisted** to disk

### Document Processing Flow

1. **User uploads file** or provides URL
2. **Frontend** sends file/URL to `/api/upload` or `/api/upload-url`
3. **DocumentProcessor** extracts text content
4. **Text chunked** into manageable pieces
5. **EmbeddingService** generates vector embeddings
6. **VectorDB** stores embeddings and metadata
7. **Confirmation returned** to user

## Technology Choices

### Why FastAPI?
- High performance (async support)
- Automatic API documentation (Swagger)
- Type validation with Pydantic
- Easy CORS configuration

### Why Streamlit?
- Rapid prototyping
- Built-in widgets and UI components
- Easy integration with data visualization
- No HTML/CSS/JS needed

### Why LangChain?
- Agent framework with tool support
- Memory management
- Prompt templating
- OpenAI integration

### Why Jina Embeddings?
- High-quality semantic embeddings
- Simple API
- Good performance
- Free tier available

### Why FAISS/Chroma?
- **FAISS**: Fast similarity search, good for large datasets
- **Chroma**: Persistent storage, easier metadata management
- Both support cosine similarity search

## Security Considerations

1. **API Keys**: Stored in `.env`, never committed
2. **File Upload**: Size limits, type validation
3. **CORS**: Configured for development (should restrict in production)
4. **Input Validation**: Pydantic models for all API requests
5. **Error Handling**: Graceful error messages without exposing internals

## Scalability Considerations

### Current Limitations
- Single-process FastAPI server
- Local file storage
- In-memory vector database (FAISS) or local Chroma
- No distributed processing

### Potential Improvements
- Add Redis for distributed memory storage
- Use distributed vector DB (Pinecone, Weaviate)
- Horizontal scaling with multiple FastAPI instances
- Background job processing for large document ingestion
- Database for metadata instead of JSON files

## Performance Optimizations

1. **Batch Embedding**: Process multiple chunks in single API call
2. **Lazy Loading**: Vector DB loaded only when needed
3. **Caching**: Conversation memory cached in active_memories dict
4. **Chunking Strategy**: Overlap prevents information loss at boundaries
5. **FAISS Index**: Fast approximate nearest neighbor search

## Error Handling Strategy

1. **Service Layer**: Try-except blocks with specific error messages
2. **API Layer**: HTTPException with appropriate status codes
3. **Frontend**: User-friendly error messages
4. **Logging**: Errors logged to file and console
5. **Graceful Degradation**: System continues if optional features fail

## Testing Recommendations

1. **Unit Tests**: Each service class independently
2. **Integration Tests**: Test document processing pipeline
3. **API Tests**: Test all endpoints with various inputs
4. **Agent Tests**: Test each agent's output quality
5. **End-to-End Tests**: Full workflow from upload to query

## Deployment Considerations

### Development
- Local FastAPI server (uvicorn)
- Local Streamlit app
- Local file storage

### Production
- Use production ASGI server (Gunicorn with Uvicorn workers)
- Deploy Streamlit on Streamlit Cloud or Docker
- Use cloud storage (S3) for documents
- Use managed vector database service
- Add authentication/authorization
- Set up monitoring and logging
- Configure proper CORS origins

