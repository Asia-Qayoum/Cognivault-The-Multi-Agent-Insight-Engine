"""
Vector database service for storing and retrieving document embeddings.
Supports both FAISS and Chroma backends.
"""

import os
import pickle
import json
from typing import List, Dict, Optional, Tuple
import numpy as np
from pathlib import Path
from backend.config import settings


class VectorDB:
    """Vector database for semantic search using FAISS or Chroma."""
    
    def __init__(self, db_type: Optional[str] = None):
        """
        Initialize the vector database.
        
        Args:
            db_type: 'faiss' or 'chroma'. Defaults to settings value.
        """
        self.db_type = db_type or settings.vector_db_type
        self.db_path = Path(settings.vector_db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        if self.db_type == "faiss":
            self._init_faiss()
        elif self.db_type == "chroma":
            self._init_chroma()
        else:
            raise ValueError(f"Unsupported vector DB type: {self.db_type}")
    
    def _init_faiss(self):
        """Initialize FAISS vector database."""
        try:
            import faiss
            self.faiss = faiss
            self.index = None
            self.metadata_store = []
            self.dimension = 768  # Jina embedding dimension
            self.index_file = self.db_path / "faiss.index"
            self.metadata_file = self.db_path / "metadata.pkl"
            self._load_faiss()
        except ImportError:
            raise ImportError("faiss-cpu is required. Install with: pip install faiss-cpu")
    
    def _init_chroma(self):
        """Initialize Chroma vector database."""
        try:
            import chromadb
            from chromadb.config import Settings as ChromaSettings
            
            self.client = chromadb.PersistentClient(
                path=str(self.db_path / "chroma_db"),
                settings=ChromaSettings(anonymized_telemetry=False)
            )
            self.collection = self.client.get_or_create_collection(
                name="documents",
                metadata={"hnsw:space": "cosine"}
            )
        except ImportError:
            raise ImportError("chromadb is required. Install with: pip install chromadb")
    
    def _load_faiss(self):
        """Load existing FAISS index if it exists."""
        if self.index_file.exists() and self.metadata_file.exists():
            try:
                self.index = self.faiss.read_index(str(self.index_file))
                with open(self.metadata_file, 'rb') as f:
                    self.metadata_store = pickle.load(f)
            except Exception as e:
                print(f"Warning: Could not load existing FAISS index: {e}")
                self._create_new_faiss_index()
        else:
            self._create_new_faiss_index()
    
    def _create_new_faiss_index(self):
        """Create a new FAISS index."""
        # Using Inner Product (IP) for cosine similarity with normalized vectors
        # We normalize vectors before adding, so IP gives cosine similarity
        self.index = self.faiss.IndexFlatIP(self.dimension)
        self.metadata_store = []
    
    def add_documents(self, chunks: List[Dict[str, any]], metadata: Dict[str, any]):
        """
        Add document chunks to the vector database.
        
        Args:
            chunks: List of chunks with 'text' and 'embedding' keys
            metadata: Document metadata (source, file_name, etc.)
        """
        if self.db_type == "faiss":
            self._add_to_faiss(chunks, metadata)
        elif self.db_type == "chroma":
            self._add_to_chroma(chunks, metadata)
    
    def _add_to_faiss(self, chunks: List[Dict[str, any]], metadata: Dict[str, any]):
        """Add chunks to FAISS index."""
        try:
            embeddings = np.array([chunk['embedding'] for chunk in chunks], dtype=np.float32)
            
            # Normalize for cosine similarity
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            norms[norms == 0] = 1  # Avoid division by zero
            embeddings_normalized = embeddings / norms
            
            # Ensure index uses IP for cosine similarity
            if self.index is None or (self.index.ntotal == 0 and type(self.index).__name__ != 'IndexFlatIP'):
                self.index = self.faiss.IndexFlatIP(self.dimension)
            
            self.index.add(embeddings_normalized)
        except Exception as e:
            raise ValueError(f"Error adding documents to FAISS: {str(e)}")
        
        # Store metadata for each chunk
        start_idx = len(self.metadata_store)
        for i, chunk in enumerate(chunks):
            self.metadata_store.append({
                'text': chunk['text'],
                'chunk_index': chunk.get('chunk_index', start_idx + i),
                'document_metadata': metadata,
                'vector_index': start_idx + i
            })
        
        self._save_faiss()
    
    def _add_to_chroma(self, chunks: List[Dict[str, any]], metadata: Dict[str, any]):
        """Add chunks to Chroma database."""
        ids = [f"{metadata.get('file_name', 'doc')}_{i}" for i in range(len(chunks))]
        texts = [chunk['text'] for chunk in chunks]
        embeddings = [chunk['embedding'] for chunk in chunks]
        
        metadatas = []
        for i, chunk in enumerate(chunks):
            metadatas.append({
                **metadata,
                'chunk_index': chunk.get('chunk_index', i),
                'text': chunk['text'][:500]  # Store first 500 chars as metadata
            })
        
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas
        )
    
    def search(self, query_embedding: List[float], k: int = 5) -> List[Dict[str, any]]:
        """
        Search for similar documents in the vector database.
        
        Args:
            query_embedding: Query embedding vector
            k: Number of results to return
            
        Returns:
            List of dictionaries with 'text', 'metadata', 'score'
        """
        if self.db_type == "faiss":
            return self._search_faiss(query_embedding, k)
        elif self.db_type == "chroma":
            return self._search_chroma(query_embedding, k)
    
    def _search_faiss(self, query_embedding: List[float], k: int) -> List[Dict[str, any]]:
        """Search FAISS index."""
        if self.index.ntotal == 0:
            return []
        
        query_vec = np.array([query_embedding], dtype=np.float32)
        # Normalize for cosine similarity
        norm = np.linalg.norm(query_vec)
        if norm > 0:
            query_vec = query_vec / norm
        
        # Search
        distances, indices = self.index.search(query_vec, min(k, self.index.ntotal))
        
        results = []
        for i, (distance, idx) in enumerate(zip(distances[0], indices[0])):
            if idx < len(self.metadata_store):
                # Convert distance to similarity score (for cosine, higher is better)
                score = float(1 - distance) if distance <= 1 else float(1 / (1 + distance))
                results.append({
                    'text': self.metadata_store[idx]['text'],
                    'metadata': self.metadata_store[idx]['document_metadata'],
                    'chunk_index': self.metadata_store[idx]['chunk_index'],
                    'score': score,
                    'distance': float(distance)
                })
        
        return results
    
    def _search_chroma(self, query_embedding: List[float], k: int) -> List[Dict[str, any]]:
        """Search Chroma database."""
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k
        )
        
        output = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                output.append({
                    'text': results['documents'][0][i],
                    'metadata': {k: v for k, v in results['metadatas'][0][i].items() 
                               if k != 'text'},  # Remove stored text from metadata
                    'chunk_index': results['metadatas'][0][i].get('chunk_index', i),
                    'score': 1 - results['distances'][0][i],  # Convert distance to similarity
                    'distance': float(results['distances'][0][i])
                })
        
        return output
    
    def _save_faiss(self):
        """Save FAISS index and metadata to disk."""
        try:
            self.faiss.write_index(self.index, str(self.index_file))
            with open(self.metadata_file, 'wb') as f:
                pickle.dump(self.metadata_store, f)
        except Exception as e:
            print(f"Warning: Could not save FAISS index: {e}")
    
    def get_stats(self) -> Dict[str, any]:
        """Get statistics about the vector database."""
        if self.db_type == "faiss":
            return {
                'type': 'faiss',
                'total_vectors': self.index.ntotal if self.index else 0,
                'dimension': self.dimension,
                'metadata_count': len(self.metadata_store)
            }
        elif self.db_type == "chroma":
            count = self.collection.count()
            return {
                'type': 'chroma',
                'total_vectors': count,
                'collection_name': 'documents'
            }
    
    def clear(self):
        """Clear all data from the vector database."""
        if self.db_type == "faiss":
            self._create_new_faiss_index()
            if self.index_file.exists():
                self.index_file.unlink()
            if self.metadata_file.exists():
                self.metadata_file.unlink()
        elif self.db_type == "chroma":
            self.client.delete_collection(name="documents")
            self.collection = self.client.create_collection(
                name="documents",
                metadata={"hnsw:space": "cosine"}
            )

