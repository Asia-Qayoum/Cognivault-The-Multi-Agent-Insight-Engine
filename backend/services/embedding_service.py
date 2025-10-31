"""
Embedding service using Jina Embeddings API.
Converts text chunks into vector embeddings for semantic search.
"""

import os
import requests
from typing import List, Dict, Optional
import numpy as np
from backend.config import settings


class EmbeddingService:
    """Service for generating embeddings using Jina API."""
    
    def __init__(self):
        """Initialize the embedding service with Jina API key."""
        self.api_key = settings.jina_api_key
        self.api_url = "https://api.jina.ai/v1/embeddings"
        self.model = "jina-embeddings-v2-base-en"  # Jina's base embedding model
        
        if not self.api_key:
            raise ValueError("JINA_API_KEY is required. Please set it in .env file.")
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text string.
        
        Args:
            text: Text to embed
            
        Returns:
            List of float values representing the embedding vector
        """
        try:
            if not text or not text.strip():
                raise ValueError("Text cannot be empty")
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            payload = {
                "model": self.model,
                "input": [text],
                "task": "text-matching"
            }
            
            response = requests.post(self.api_url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            if "data" in result and len(result["data"]) > 0:
                return result["data"][0]["embedding"]
            else:
                raise ValueError("Invalid response from Jina API")
        
        except requests.exceptions.Timeout:
            raise ValueError("Jina API request timed out. Please try again.")
        except requests.exceptions.RequestException as e:
            raise ValueError(f"Error calling Jina API: {str(e)}")
        except Exception as e:
            raise ValueError(f"Unexpected error generating embedding: {str(e)}")
    
    def embed_batch(self, texts: List[str], batch_size: int = 10) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batches.
        
        Args:
            texts: List of texts to embed
            batch_size: Number of texts to process per API call
            
        Returns:
            List of embedding vectors
        """
        all_embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            try:
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {self.api_key}"
                }
                
                payload = {
                    "model": self.model,
                    "input": batch,
                    "task": "text-matching"
                }
                
                response = requests.post(self.api_url, json=payload, headers=headers, timeout=60)
                response.raise_for_status()
                
                result = response.json()
                if "data" in result:
                    batch_embeddings = [item["embedding"] for item in result["data"]]
                    all_embeddings.extend(batch_embeddings)
                else:
                    raise ValueError("Invalid response from Jina API")
            
            except requests.exceptions.RequestException as e:
                raise ValueError(f"Error calling Jina API for batch {i}: {str(e)}")
        
        return all_embeddings
    
    def embed_chunks(self, chunks: List[Dict[str, any]]) -> List[Dict[str, any]]:
        """
        Generate embeddings for document chunks.
        
        Args:
            chunks: List of chunk dictionaries with 'text' key
            
        Returns:
            List of chunks with added 'embedding' key
        """
        texts = [chunk['text'] for chunk in chunks]
        embeddings = self.embed_batch(texts)
        
        # Add embeddings to chunks
        for i, chunk in enumerate(chunks):
            chunk['embedding'] = embeddings[i]
        
        return chunks
    
    def get_embedding_dimension(self) -> int:
        """Get the dimension of embeddings produced by this service."""
        # Jina v2 base model produces 768-dimensional embeddings
        return 768

