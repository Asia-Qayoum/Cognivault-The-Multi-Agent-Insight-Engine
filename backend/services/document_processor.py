"""
Document processing service for handling PDF, TXT, DOCX, and web content.
Extracts text from various document formats and prepares it for embedding.
"""

import os
import re
from typing import List, Dict, Optional
from pathlib import Path
import requests
from bs4 import BeautifulSoup
from pypdf import PdfReader
from docx import Document
import tiktoken


class DocumentProcessor:
    """Processes documents from various formats and extracts text content."""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize the document processor.
        
        Args:
            chunk_size: Maximum number of tokens per chunk
            chunk_overlap: Number of tokens to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.encoding = tiktoken.get_encoding("cl100k_base")
    
    def process_file(self, file_path: str) -> Dict[str, any]:
        """
        Process a file and extract text content.
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            Dictionary with 'content', 'metadata', and 'chunks'
        """
        file_extension = Path(file_path).suffix.lower()
        
        if file_extension == '.pdf':
            content = self._extract_from_pdf(file_path)
        elif file_extension == '.txt':
            content = self._extract_from_txt(file_path)
        elif file_extension in ['.docx', '.doc']:
            content = self._extract_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
        
        metadata = {
            'source': file_path,
            'file_name': Path(file_path).name,
            'file_type': file_extension,
            'content_length': len(content)
        }
        
        chunks = self._chunk_text(content)
        
        return {
            'content': content,
            'metadata': metadata,
            'chunks': chunks
        }
    
    def process_url(self, url: str) -> Dict[str, any]:
        """
        Process a URL and extract text content.
        
        Args:
            url: URL to process
            
        Returns:
            Dictionary with 'content', 'metadata', and 'chunks'
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer", "header"]):
                script.decompose()
            
            # Extract text
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            content = '\n'.join(chunk for chunk in chunks if chunk)
            
            metadata = {
                'source': url,
                'file_name': url,
                'file_type': '.html',
                'content_length': len(content),
                'title': soup.title.string if soup.title else None
            }
            
            chunks = self._chunk_text(content)
            
            return {
                'content': content,
                'metadata': metadata,
                'chunks': chunks
            }
        except Exception as e:
            raise ValueError(f"Error processing URL {url}: {str(e)}")
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from a PDF file."""
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            raise ValueError(f"Error reading PDF {file_path}: {str(e)}")
    
    def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from a TXT file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            raise ValueError(f"Error reading TXT file {file_path}: {str(e)}")
    
    def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from a DOCX file."""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            raise ValueError(f"Error reading DOCX file {file_path}: {str(e)}")
    
    def _chunk_text(self, text: str) -> List[Dict[str, any]]:
        """
        Split text into chunks based on token count.
        
        Args:
            text: Text to chunk
            
        Returns:
            List of chunk dictionaries with 'text' and 'metadata'
        """
        # Split by sentences first
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = ""
        current_tokens = 0
        chunk_index = 0
        
        for sentence in sentences:
            sentence_tokens = len(self.encoding.encode(sentence))
            
            if current_tokens + sentence_tokens > self.chunk_size and current_chunk:
                # Save current chunk
                chunks.append({
                    'text': current_chunk.strip(),
                    'chunk_index': chunk_index,
                    'token_count': current_tokens
                })
                chunk_index += 1
                
                # Start new chunk with overlap
                if self.chunk_overlap > 0:
                    overlap_text = self._get_overlap_text(current_chunk, self.chunk_overlap)
                    current_chunk = overlap_text + " " + sentence
                    current_tokens = len(self.encoding.encode(current_chunk))
                else:
                    current_chunk = sentence
                    current_tokens = sentence_tokens
            else:
                current_chunk += " " + sentence if current_chunk else sentence
                current_tokens += sentence_tokens
        
        # Add final chunk
        if current_chunk:
            chunks.append({
                'text': current_chunk.strip(),
                'chunk_index': chunk_index,
                'token_count': current_tokens
            })
        
        return chunks
    
    def _get_overlap_text(self, text: str, overlap_tokens: int) -> str:
        """Get the last N tokens of text for overlap."""
        tokens = self.encoding.encode(text)
        if len(tokens) <= overlap_tokens:
            return text
        overlap_token_list = tokens[-overlap_tokens:]
        return self.encoding.decode(overlap_token_list)

